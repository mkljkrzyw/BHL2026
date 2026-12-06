"""Narzędzia agenta: cała matematyka i dostęp do danych. Model językowy niczego tu nie liczy.

Każda funkcja zwraca słownik z polem `zrodlo`, żeby agent mógł zacytować, skąd jest każda liczba.
Funkcje są zwykłym Pythonem — można je testować bez modelu i bez IDE (patrz test_smoke.py).
"""
from __future__ import annotations

import json
import re
import shutil
import sqlite3
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import yaml

import forecast
import montecarlo

BASE = Path(__file__).resolve().parent.parent          # katalog główny repo (ten plik leży w src/)
CONFIG = BASE / "data" / "grid_config.yaml"            # dane szpitala: rejestr obwodów
PROCEDURES = BASE / "data" / "PROCEDURY_SIECIOWE.md"
RUNTIME = BASE / "runtime"                             # pliki generowane w trakcie pracy (poza gitem)
DB = RUNTIME / "telemetry.db"
BLACKBOX = RUNTIME / "blackbox.jsonl"
BACKUPS = RUNTIME / "backups"
RUNTIME.mkdir(exist_ok=True)

DEFAULT_SCENARIO = {
    "godzina_blackoutu": 9.0,      # ile godzin trwa już blackout
    "godzina_doby": 22.0,          # zegar (do prognozy obciążenia)
    "paliwo_l": 1300.0,            # odczyt czujnika poziomu / ręczny wpis
    "pacjenci_OIOM": 0,            # DODATKOWI pacjenci ponad obciążenie bazowe
    "pacjenci_SOR": 0,
    "sale_blok": 0,
    "agregat_B_sprawny": 1,
    "dostawa_min_h": 12.0,         # przedział dostawy podany przez dyżurnego
    "dostawa_max_h": 16.0,
}


# ---------- dane ----------

def load_config() -> dict:
    return yaml.safe_load(CONFIG.read_text(encoding="utf-8"))


def all_circuits(cfg: dict) -> list[dict]:
    out = []
    for floor in cfg["pietra"]:
        for c in floor["obwody"]:
            # YAML czyta ON/OFF jako True/False — normalizujemy do tekstu
            stan = "ON" if c["stan"] in (True, "ON") else "OFF"
            out.append({**c, "stan": stan, "pietro": floor["pietro"], "rozdzielnia": floor["rozdzielnia"]})
    return out


def _db() -> sqlite3.Connection:
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS scenario (key TEXT PRIMARY KEY, value REAL)")
    con.execute("CREATE TABLE IF NOT EXISTS telemetry (ts REAL, data TEXT)")
    return con


def read_scenario() -> dict:
    with _db() as con:
        rows = dict(con.execute("SELECT key, value FROM scenario").fetchall())
    return {**DEFAULT_SCENARIO, **rows}


def write_scenario(**values) -> dict:
    with _db() as con:
        for k, v in values.items():
            con.execute("INSERT OR REPLACE INTO scenario (key, value) VALUES (?, ?)", (k, float(v)))
    return read_scenario()


def log_blackbox(event: str, data: dict) -> None:
    """Czarna skrzynka: dopisuje jedną linię JSON na każde zdarzenie (append-only)."""
    rec = {"czas": datetime.now().isoformat(timespec="seconds"), "zdarzenie": event, **data}
    with BLACKBOX.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


# ---------- fizyka ----------

def patient_load_kw(cfg: dict, sc: dict) -> float:
    rate = cfg["obciazenie_na_pacjenta_kw"]
    return (sc["pacjenci_OIOM"] * rate["OIOM"] + sc["pacjenci_SOR"] * rate["SOR"]
            + sc["sale_blok"] * rate["blok_operacyjny_sala"])


def total_load_kw(cfg: dict, sc: dict, off: set[str] = frozenset(), on: set[str] = frozenset()) -> float:
    base = sum(c["kw"] for c in all_circuits(cfg)
               if (c["stan"] == "ON" or c["id"] in on) and c["id"] not in off)
    return base + patient_load_kw(cfg, sc)


def running_generators(cfg: dict, sc: dict) -> list[dict]:
    gens = [g for g in cfg["agregaty"] if g["sprawny"]]
    if not sc.get("agregat_B_sprawny", 1):
        gens = [g for g in gens if g["id"] != "B"]
    return gens


def burn_rate_l_h(gen: dict, load_kw: float) -> float:
    """Spalanie z krzywej karty katalogowej (interpolacja liniowa, poniżej 25% przyjmujemy wartość z 25%)."""
    pts = sorted((float(k), float(v)) for k, v in gen["spalanie_l_h"].items())
    pct = 100.0 * load_kw / gen["moc_kw"]
    return float(np.interp(pct, [p for p, _ in pts], [v for _, v in pts]))


def generator_state(cfg: dict, sc: dict, load_kw: float) -> list[dict]:
    gens = running_generators(cfg, sc)
    if not gens:
        return []
    share = load_kw / len(gens)  # równy podział obciążenia między pracujące agregaty
    return [{
        "id": g["id"], "moc_kw": g["moc_kw"], "obciazenie_kw": round(share, 1),
        "obciazenie_pct": round(100 * share / g["moc_kw"], 1),
        "spalanie_l_h": round(burn_rate_l_h(g, share), 1),
    } for g in gens]


def runtime_hours(cfg: dict, sc: dict, load_kw: float, fuel_l: float | None = None) -> float:
    """Czas pracy na paliwie, godzina po godzinie, z prognozą zmienności obciążenia w ciągu doby."""
    fuel = sc["paliwo_l"] if fuel_l is None else fuel_l
    gens = running_generators(cfg, sc)
    if not gens or fuel <= 0:
        return 0.0
    patients = patient_load_kw(cfg, sc)
    base = load_kw - patients
    capacity = sum(g["moc_kw"] for g in gens)
    t, step, hour = 0.0, 0.25, sc["godzina_doby"]
    while fuel > 0 and t < 24 * 14:
        load = base * forecast.load_multiplier(hour) + patients
        if load > capacity:
            return round(t, 2)  # przeciążenie ponad 100%: zabezpieczenia wyłączą agregaty
        burn = sum(g["spalanie_l_h"] for g in generator_state(cfg, sc, load)) * step
        if burn >= fuel:
            return round(t + step * fuel / burn, 2)
        fuel -= burn
        t += step
        hour = (hour + step) % 24
    return round(t, 2)


# ---------- narzędzia wywoływane przez agenta ----------

def get_status() -> dict:
    cfg, sc = load_config(), read_scenario()
    load = total_load_kw(cfg, sc)
    floors = {}
    for c in all_circuits(cfg):
        f = floors.setdefault(f"piętro {c['pietro']} ({c['rozdzielnia']})", {"wlaczone_kw": 0, "odciete": []})
        if c["stan"] == "ON":
            f["wlaczone_kw"] += c["kw"]
        else:
            f["odciete"].append(c["id"])
    return {
        "zrodlo": "telemetry.db (scenariusz/symulator) + grid_config.yaml + tools.get_status()",
        "godzina_blackoutu": sc["godzina_blackoutu"],
        "paliwo_l": round(sc["paliwo_l"], 1),
        "dodatkowi_pacjenci": {"OIOM": sc["pacjenci_OIOM"], "SOR": sc["pacjenci_SOR"], "sale_blok": sc["sale_blok"]},
        "obciazenie_od_pacjentow_kw": round(patient_load_kw(cfg, sc), 1),
        "obciazenie_calkowite_kw": round(load, 1),
        "agregaty": generator_state(cfg, sc, load),
        "czas_do_konca_paliwa_h": runtime_hours(cfg, sc, load),
        "dostawa_paliwa_h": [sc["dostawa_min_h"], sc["dostawa_max_h"]],
        "pietra": floors,
    }


def calc_balance(off_circuits: list[str] | None = None) -> dict:
    """Bilans mocy i paliwa dla wariantu: obecny stan minus podane obwody."""
    cfg, sc = load_config(), read_scenario()
    off = set(off_circuits or [])
    load = total_load_kw(cfg, sc, off=off)
    gens = generator_state(cfg, sc, load)
    limit = cfg["szpital"]["bezpieczne_obciazenie_agregatu_pct"]
    capacity = sum(g["moc_kw"] for g in running_generators(cfg, sc)) * limit / 100
    rt = runtime_hours(cfg, sc, load)
    return {
        "zrodlo": "tools.calc_balance() na danych z grid_config.yaml i telemetry.db",
        "wariant_odciete": sorted(off),
        "obciazenie_kw": round(load, 1),
        "limit_bezpieczny_kw": round(capacity, 1),
        "nadwyzka_ponad_limit_kw": round(max(0.0, load - capacity), 1),
        "agregaty": gens,
        "czas_do_konca_paliwa_h": rt,
        "dotrwamy_do_dostawy_min": rt >= sc["dostawa_min_h"],
        "dotrwamy_do_dostawy_max": rt >= sc["dostawa_max_h"],
    }


def _checklist(circuits: list[dict], state: str) -> list[str]:
    verb = "WYŁĄCZ" if state == "OFF" else "ZAŁĄCZ"
    return [f"{i}. {c['rozdzielnia']}, wyłącznik {c['wylacznik']}: {verb} — {c['nazwa']} ({c['kw']} kW). "
            f"Odczekaj 30 s i sprawdź obciążenie agregatu [PROCEDURY_SIECIOWE.md §4.1–4.2]"
            for i, c in enumerate(circuits, 1)]


def propose_shedding(target_runtime_h: float | None = None) -> dict:
    """Zachłanny dobór odcięć: najpierw priorytet 3 (od najniższej wagi), potem priorytet 2 jako pytania do lekarza.

    Cel: obciążenie <= limit bezpieczny ORAZ czas pracy >= target_runtime_h (domyślnie górna granica dostawy).
    """
    cfg, sc = load_config(), read_scenario()
    target = float(target_runtime_h if target_runtime_h is not None else sc["dostawa_max_h"])
    on = [c for c in all_circuits(cfg) if c["stan"] == "ON" and c["priorytet"] > 1]
    order = sorted(on, key=lambda c: (-c["priorytet"], c["waga"]))
    min_pct = cfg["szpital"]["minimalne_obciazenie_agregatu_pct"]

    chosen, doctor = [], []

    def ok(off_ids):
        b = calc_balance(off_ids)
        return b["nadwyzka_ponad_limit_kw"] == 0 and b["czas_do_konca_paliwa_h"] >= target, b

    done, bal = ok([])
    for c in order:
        if done:
            break
        trial = [x["id"] for x in chosen] + [c["id"]]
        b = calc_balance(trial)
        if b["agregaty"] and min(g["obciazenie_pct"] for g in b["agregaty"]) < min_pct:
            continue  # nie schodzimy poniżej minimum agregatu (§3.2)
        if c["decyzja_lekarza"]:
            doctor.append(c)
        chosen.append(c)
        done, bal = ok(trial)

    auto = [c for c in chosen if not c["decyzja_lekarza"]]
    return {
        "zrodlo": "tools.propose_shedding() — dobór zachłanny wg priorytet/waga z grid_config.yaml, §2–§3 procedur",
        "cel_czas_pracy_h": target,
        "cel_osiagniety": done,
        "uwaga": "Cel liczony łącznie z obwodami z listy wymaga_decyzji_lekarza — bez zgody lekarza go nie osiągniemy."
                 if doctor else "Cel osiągalny bez decyzji lekarza.",
        "odciac_bez_zgody_lekarza": [{"id": c["id"], "nazwa": c["nazwa"], "kw": c["kw"]} for c in auto],
        "wymaga_decyzji_lekarza": [
            {"id": c["id"], "nazwa": c["nazwa"], "kw": c["kw"],
             "pytanie": f"Czy można odłączyć: {c['nazwa']} ({c['kw']} kW)? Bez tego plan nie domyka bilansu."}
            for c in doctor],
        "checklista_rozdzielnia": _checklist(auto, "OFF"),
        "bilans_po_planie": bal,
    }


def propose_restore(fuel_added_l: float) -> dict:
    """Po dostawie paliwa: co można z powrotem włączyć, zaczynając od priorytetu 2 (§5.3)."""
    cfg, sc = load_config(), read_scenario()
    fuel = sc["paliwo_l"] + float(fuel_added_l)
    target = sc["dostawa_max_h"]
    off = [c for c in all_circuits(cfg) if c["stan"] == "OFF"]
    order = sorted(off, key=lambda c: (c["priorytet"], -c["waga"]))
    limit = sum(g["moc_kw"] for g in running_generators(cfg, sc)) * cfg["szpital"]["bezpieczne_obciazenie_agregatu_pct"] / 100
    back = []
    for c in order:
        ids = {x["id"] for x in back} | {c["id"]}
        load = total_load_kw(cfg, sc, on=ids)
        if load <= limit and runtime_hours(cfg, sc, load, fuel) >= target:
            back.append(c)
    load = total_load_kw(cfg, sc, on={c["id"] for c in back})
    return {
        "zrodlo": "tools.propose_restore() — §5.3 procedur, krzywa spalania z grid_config.yaml",
        "paliwo_po_dostawie_l": round(fuel, 1),
        "mozna_zalaczyc": [{"id": c["id"], "nazwa": c["nazwa"], "kw": c["kw"]} for c in back],
        "checklista_rozdzielnia": _checklist(back, "ON"),
        "czas_do_konca_paliwa_po_h": runtime_hours(cfg, sc, load, fuel),
    }


def risk_until_delivery(off_circuits: list[str] | None = None) -> dict:
    """Monte Carlo: szansa, że paliwa starczy do dostawy (losowany czas dostawy i spalanie)."""
    cfg, sc = load_config(), read_scenario()
    load = total_load_kw(cfg, sc, off=set(off_circuits or []))
    rt = runtime_hours(cfg, sc, load)
    res = montecarlo.chance_fuel_lasts(rt, sc["dostawa_min_h"], sc["dostawa_max_h"])
    return {"zrodlo": "montecarlo.chance_fuel_lasts() — 10 000 losowań", "wariant_odciete": sorted(off_circuits or []),
            "czas_nominalny_h": rt, **res}


def search_procedures(query: str, limit: int = 3) -> dict:
    """Proste wyszukiwanie słów kluczowych w PROCEDURY_SIECIOWE.md. Zwraca paragraf i jego numer."""
    words = [w for w in re.findall(r"\w+", query.lower()) if len(w) > 3]
    hits = []
    for line in PROCEDURES.read_text(encoding="utf-8").splitlines():
        m = re.match(r"§(\d+\.\d+)\.\s*(.*)", line)
        if not m:
            continue
        text = m.group(2).lower()
        score = sum(1 for w in words if w[:5] in text)  # tani „stemming” po polsku
        if score:
            hits.append((score, m.group(1), m.group(2)))
    hits.sort(key=lambda h: -h[0])
    return {"zrodlo": "PROCEDURY_SIECIOWE.md",
            "wyniki": [{"paragraf": f"§{p}", "tresc": t, "cytat": f"[PROCEDURY_SIECIOWE.md §{p}]"} for _, p, t in hits[:limit]]}


# ---------- zmiana rejestru stanu (zawsze przez diff + zgodę w agent.py) ----------

def build_state_change(circuit_ids: list[str], state: str) -> tuple[str, str, str]:
    """Zwraca (ścieżka, stary_tekst, nowy_tekst) pliku grid_config.yaml ze zmienionym polem `stan`."""
    old = CONFIG.read_text(encoding="utf-8")
    new = old
    for cid in circuit_ids:
        pattern = re.compile(r"(\{id: " + re.escape(cid) + r",.*?stan: )(ON|OFF)(\})")
        new, n = pattern.subn(lambda m: m.group(1) + state + m.group(3), new)
        if n != 1:
            raise ValueError(f"Nie znaleziono obwodu {cid} w grid_config.yaml")
    return str(CONFIG), old, new


def apply_state_change(new_text: str, reason: str, circuit_ids: list[str], state: str) -> dict:
    BACKUPS.mkdir(exist_ok=True)
    backup = BACKUPS / f"grid_config.{time.strftime('%Y%m%d-%H%M%S')}.yaml"
    shutil.copy2(CONFIG, backup)  # automatyczna kopia przed krytyczną zmianą
    CONFIG.write_text(new_text, encoding="utf-8")
    log_blackbox("zmiana_stanu_rozdzielni", {"obwody": circuit_ids, "stan": state, "powod": reason,
                                             "kopia": str(backup.name)})
    return {"zrodlo": "grid_config.yaml", "zapisano": True, "kopia_zapasowa": backup.name}
