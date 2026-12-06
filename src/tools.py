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
from contextvars import ContextVar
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

# ZAŁOŻENIA scenariusza demo (nie dane pomiarowe): w prawdziwym szpitalu te wartości podaje dyżurny
# albo czujniki. Źródła danych technicznych: README, sekcja „Zbiór danych”.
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


# Stan bazowy: do niego wraca `simulator.py reset` (całość) i nowy czat agenta (tylko klucze z `nowy_czat_przywraca`).
BASELINE_FILE = BASE / "data" / "stan_bazowy.yaml"
_PACJENCI_KLUCZE = ["pacjenci_OIOM", "pacjenci_SOR", "sale_blok"]


def load_baseline() -> tuple[dict, list[str]]:
    """(stan bazowy, klucze przywracane przy nowym czacie). Brak pliku = DEFAULT_SCENARIO i sami pacjenci.
    Nieznany klucz w pliku to błąd (literówka nie może po cichu zostać zignorowana)."""
    raw = yaml.safe_load(BASELINE_FILE.read_text(encoding="utf-8")) if BASELINE_FILE.exists() else None
    raw = raw or {}
    stan = {**DEFAULT_SCENARIO, **(raw.get("stan_bazowy") or {})}
    klucze = list(raw.get("nowy_czat_przywraca") or _PACJENCI_KLUCZE)
    bad = sorted((set(stan) | set(klucze)) - set(DEFAULT_SCENARIO))
    if bad:
        raise ValueError(f"{BASELINE_FILE.name}: nieznane klucze {', '.join(bad)}. Dozwolone: {', '.join(DEFAULT_SCENARIO)}.")
    return stan, klucze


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


# Scenariusz jednej sesji panelu na hostingu (każdy użytkownik ma własny). None = wspólna baza telemetry.db,
# jak lokalnie obok Air. Ustawia go tylko dashboard.py w trybie hostingu; agent, symulator i testy używają bazy.
_SCENARIUSZ_SESJI: ContextVar[dict | None] = ContextVar("scenariusz_sesji", default=None)


def ustaw_scenariusz_sesji(sc: dict | None) -> None:
    """Od teraz read_scenario/write_scenario w tym wątku działają na słowniku `sc` (nie kopiują go), a nie na bazie."""
    _SCENARIUSZ_SESJI.set(sc)


def zwolnij_scenariusz_sesji() -> None:
    """Powrót do wspólnej bazy telemetry.db."""
    _SCENARIUSZ_SESJI.set(None)


def read_scenario() -> dict:
    sesja = _SCENARIUSZ_SESJI.get()
    if sesja is not None:
        return {**DEFAULT_SCENARIO, **sesja}
    with _db() as con:
        rows = dict(con.execute("SELECT key, value FROM scenario").fetchall())
    return {**DEFAULT_SCENARIO, **rows}


def write_scenario(**values) -> dict:
    sesja = _SCENARIUSZ_SESJI.get()
    if sesja is not None:
        sesja.update({k: float(v) for k, v in values.items()})  # jak baza: wartości jako liczby rzeczywiste
        return read_scenario()
    with _db() as con:
        for k, v in values.items():
            con.execute("INSERT OR REPLACE INTO scenario (key, value) VALUES (?, ?)", (k, float(v)))
    return read_scenario()


# Agent przyjmuje dowolną liczbę >= 0 (suwaki panelu mają własne granice i same przycinają wyświetlaną wartość).
# Czy agregaty to udźwigną, mówi infeasibility(), nie ucinanie liczby.
_PACJENCI = {"oiom": ("pacjenci_OIOM", "OIOM"), "sor": ("pacjenci_SOR", "SOR"), "sale": ("sale_blok", "sale")}


def set_patients(oiom: int | None = None, sor: int | None = None, sale: int | None = None,
                 tryb: str = "ustaw") -> dict:
    """Zapisuje w scenariuszu liczbę dodatkowych pacjentów. tryb="ustaw": podane liczby zastępują stare (stan teraz);
    tryb="dodaj": podane liczby doliczają się do obecnych (kto przyjechał jeszcze). Sumę liczy kod, nie model."""
    if tryb not in ("ustaw", "dodaj"):
        raise ValueError(f"Nieznany tryb: {tryb!r} (ustaw albo dodaj).")
    sc, new, zmiany = read_scenario(), {}, {}
    for arg, v in (("oiom", oiom), ("sor", sor), ("sale", sale)):
        if v is None:
            continue
        key, nazwa = _PACJENCI[arg]
        try:
            n = float(v)
            if isinstance(v, bool) or n != int(n):
                raise ValueError
        except (TypeError, ValueError, OverflowError):
            raise ValueError(f"{nazwa}: {v!r} to nie liczba całkowita.") from None
        if n < 0:
            raise ValueError(f"{nazwa}: {v} jest ujemne, liczba pacjentów to 0 albo więcej.")
        if tryb == "dodaj":
            n += sc[key]
        new[key], zmiany[nazwa] = n, [int(sc[key]), int(n)]
    if not new:
        raise ValueError("Podaj co najmniej jedną liczbę: oiom, sor albo sale.")
    write_scenario(**new)
    return {"zrodlo": "tools.set_patients() — zapis do scenariusza w telemetry.db", "tryb": tryb, "zmiany": zmiany}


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
    """Spalanie z krzywej karty katalogowej, interpolacja liniowa.

    Poniżej pierwszego punktu (25%) przyjmujemy wartość z 25% (ostrożnie: agregat pali też na biegu jałowym).
    Powyżej ostatniego punktu (100%) przedłużamy krzywą nachyleniem ostatniego odcinka, zamiast ją ucinać.
    Ucięcie zaniżało spalanie przeciążonego agregatu i wydłużało czas pracy po awarii drugiego agregatu.
    Sama praca powyżej 100% mocy jest niemożliwa; pilnuje tego runtime_detail().
    """
    pts = sorted((float(k), float(v)) for k, v in gen["spalanie_l_h"].items())
    xs, ys = [p for p, _ in pts], [v for _, v in pts]
    pct = 100.0 * load_kw / gen["moc_kw"]
    if pct > xs[-1] and len(xs) > 1:
        slope = (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
        return ys[-1] + slope * (pct - xs[-1])
    return float(np.interp(pct, xs, ys))


def capacity_kw(cfg: dict, sc: dict, pct: float = 100.0) -> float:
    """Łączna moc pracujących agregatów przy `pct` procentach mocy znamionowej."""
    return sum(g["moc_kw"] for g in running_generators(cfg, sc)) * pct / 100


def overload_kw(cfg: dict, sc: dict, load_kw: float) -> float:
    """Ile kW brakuje do 100% mocy pracujących agregatów (0 = nie ma przeciążenia)."""
    return round(max(0.0, load_kw - capacity_kw(cfg, sc)), 1)


def load_at_hour(cfg: dict, sc: dict, load_kw: float, hour: float) -> float:
    """Obciążenie o danej godzinie: obwody × profil dobowy (forecast.py), pacjenci bez mnożnika."""
    patients = patient_load_kw(cfg, sc)
    return (load_kw - patients) * forecast.load_multiplier(hour) + patients


def generator_state(cfg: dict, sc: dict, load_kw: float) -> list[dict]:
    gens = running_generators(cfg, sc)
    if not gens:
        return []
    share = load_kw / len(gens)  # równy podział obciążenia między pracujące agregaty
    return [{
        "id": g["id"], "moc_kw": g["moc_kw"], "obciazenie_kw": round(share, 1),
        "obciazenie_pct": round(100 * share / g["moc_kw"], 1),
        "spalanie_l_h": round(burn_rate_l_h(g, share), 1),
        "przeciazony": share > g["moc_kw"],
    } for g in gens]


def runtime_detail(cfg: dict, sc: dict, load_kw: float, fuel_l: float | None = None) -> dict:
    """Czas pracy w krokach po 15 min, z profilem dobowym obciążenia, i to, co ten czas kończy.

    `ogranicza`:
      "paliwo"           — kończy się paliwo;
      "przeciazenie"     — agregaty nie uniosą obciążenia (od razu albo gdy w ciągu doby wzrośnie), wyłączą się;
      "brak_agregatow"   — żaden agregat nie pracuje;
      "horyzont_14_dni"  — paliwa starcza na dłużej niż horyzont symulacji.
    `load_kw` to średni pobór (kW obwodów z grid_config.yaml + pacjenci). Przeciążenie sprawdzamy w każdym kwadransie
    na obciążeniu z profilem dobowym (load_at_hour), bo tyle agregaty muszą dać w danej chwili. Już przy t = 0,
    więc przeciążenie od razu daje czas 0 h.
    """
    fuel = sc["paliwo_l"] if fuel_l is None else fuel_l
    if not running_generators(cfg, sc):
        return {"czas_h": 0.0, "ogranicza": "brak_agregatow"}
    cap = capacity_kw(cfg, sc)
    if fuel <= 0:
        return {"czas_h": 0.0, "ogranicza": "paliwo"}
    t, step, hour = 0.0, 0.25, sc["godzina_doby"]
    while t < 24 * 14:
        load = load_at_hour(cfg, sc, load_kw, hour)
        if load > cap:
            return {"czas_h": round(t, 2), "ogranicza": "przeciazenie"}
        burn = sum(g["spalanie_l_h"] for g in generator_state(cfg, sc, load)) * step
        if burn >= fuel:
            return {"czas_h": round(t + step * fuel / burn, 2), "ogranicza": "paliwo"}
        fuel -= burn
        t += step
        hour = (hour + step) % 24
    return {"czas_h": round(t, 2), "ogranicza": "horyzont_14_dni"}


def runtime_hours(cfg: dict, sc: dict, load_kw: float, fuel_l: float | None = None) -> float:
    """Czas pracy w godzinach (krótszy z: do końca paliwa, do przeciążenia). Szczegóły: runtime_detail()."""
    return runtime_detail(cfg, sc, load_kw, fuel_l)["czas_h"]


def overload_now_and_peak(cfg: dict, sc: dict, load_kw: float) -> dict:
    """Przeciążenie [kW ponad 100% mocy agregatów] teraz i w szczycie najbliższej doby (profil dobowy)."""
    hour = sc["godzina_doby"]
    now = load_at_hour(cfg, sc, load_kw, hour)
    peak = max(load_at_hour(cfg, sc, load_kw, (hour + h) % 24) for h in range(24))
    return {"teraz_kw": overload_kw(cfg, sc, now), "szczyt_kw": overload_kw(cfg, sc, peak)}


def _clock(sc: dict, after_h: float) -> str:
    """Godzina na zegarze za `after_h` godzin, np. 22:00 + 9 h -> „07:00”."""
    minutes = round(((sc["godzina_doby"] + after_h) % 24) * 60)
    return f"{minutes // 60 % 24:02d}:{minutes % 60:02d}"


def _overload_note(sc: dict, over: dict, rt: dict) -> str | None:
    """Ostrzeżenie dla operatora: przeciążenie teraz albo za kilka godzin (zanim skończy się paliwo)."""
    if over["teraz_kw"]:
        return (f"PRZECIĄŻENIE: pracujące agregaty nie uniosą obciążenia, brakuje {over['teraz_kw']} kW mocy. "
                f"Zabezpieczenie wyłączy agregat. Natychmiast odciąć co najmniej {over['teraz_kw']} kW "
                f"(cel: do 80% mocy), dopiero potem liczyć paliwo [PROCEDURY_SIECIOWE.md §3.1, §3.3].")
    if rt["ogranicza"] == "przeciazenie":
        return (f"PRZECIĄŻENIE ZA {rt['czas_h']} h (ok. {_clock(sc, rt['czas_h'])}): obciążenie rośnie w ciągu doby "
                f"i przekroczy moc pracujących agregatów, w szczycie o {over['szczyt_kw']} kW. Zabezpieczenie wyłączy "
                f"wtedy agregat. Odciąć co najmniej {over['szczyt_kw']} kW przed tą godziną "
                f"(cel: do 80% mocy) [PROCEDURY_SIECIOWE.md §3.1, §3.3].")
    return None


def infeasibility(cfg: dict, sc: dict) -> dict | None:
    """Czy da się cokolwiek zrobić: obciążenie po odcięciu WSZYSTKICH obwodów priorytetu 2 i 3 (priorytet 1 się nie odcina,
    §1.4) kontra moc pracujących agregatów w szczycie doby. None = plan odcięcia ma sens; słownik = nic nie pomoże."""
    off = {c["id"] for c in all_circuits(cfg) if c["priorytet"] > 1}
    load = total_load_kw(cfg, sc, off=off)
    peak_h = max(range(24), key=lambda h: load_at_hour(cfg, sc, load, (sc["godzina_doby"] + h) % 24))
    peak = load_at_hour(cfg, sc, load, (sc["godzina_doby"] + peak_h) % 24)
    cap = capacity_kw(cfg, sc)
    if peak <= cap:
        return None
    patients = patient_load_kw(cfg, sc)
    budget = max(0.0, cap - (peak - patients))          # tyle kW zostaje agregatom na samych pacjentów
    rate = cfg["obciazenie_na_pacjenta_kw"]
    return {"brakuje_kw": round(peak - cap, 1), "godzina_szczytu": _clock(sc, peak_h),
            "pacjenci_kw": round(patients, 1), "podstawa_po_odcieciu_kw": round(peak - patients, 1),
            "moc_agregatow_kw": round(cap, 1), "zmiescimy_kw": round(budget, 1),
            "zmiescimy_oiom": int(budget / rate["OIOM"]), "zmiescimy_sor": int(budget / rate["SOR"]),
            "zmiescimy_sale": int(budget / rate["blok_operacyjny_sala"])}


def power_budget() -> dict:
    """Budżet mocy: co z całego szpitala mieści się w limicie 80% i w 100% mocy pracujących agregatów.

    Liczy WSZYSTKIE obwody niezależnie od ich stanu ON/OFF, żeby budżet nie zależał od już wykonanego odcinania."""
    cfg, sc = load_config(), read_scenario()
    moc = capacity_kw(cfg, sc)
    limit = capacity_kw(cfg, sc, cfg["szpital"]["bezpieczne_obciazenie_agregatu_pct"])
    pacjenci = patient_load_kw(cfg, sc)
    kw_p = {p: sum(c["kw"] for c in all_circuits(cfg) if c["priorytet"] == p) for p in (1, 2, 3)}
    godziny = [(sc["godzina_doby"] + h) % 24 for h in range(24)]
    poziomy, suma = [], 0.0
    for nazwa, p in (("tylko życie", 1), ("plus priorytet 2", 2), ("wszystko", 3)):
        suma += kw_p[p]
        szczyt = max(load_at_hour(cfg, sc, suma + pacjenci, g) for g in godziny)
        poziomy.append({"nazwa": nazwa, "kw_srednio": round(suma + pacjenci, 1), "kw_szczyt": round(szczyt, 1),
                        "miesci_w_limicie": szczyt <= limit, "miesci_w_mocy": szczyt <= moc})
    zapas = max(0.0, limit - poziomy[0]["kw_szczyt"])
    rate = cfg["obciazenie_na_pacjenta_kw"]
    m = forecast.load_multiplier(max(godziny, key=forecast.load_multiplier))
    return {
        "zrodlo": "tools.power_budget() na danych z grid_config.yaml i telemetry.db",
        "moc_agregatow_kw": round(moc, 1), "limit_bezpieczny_kw": round(limit, 1),
        "obciazenie_teraz_kw": round(load_at_hour(cfg, sc, total_load_kw(cfg, sc), sc["godzina_doby"]), 1),
        "poziomy": poziomy,
        "zapas_po_poziomie_1_kw": round(zapas, 1),
        "zmiescimy_sale": int(zapas / rate["blok_operacyjny_sala"]), "zmiescimy_oiom": int(zapas / rate["OIOM"]),
        "zmiescimy_sor": int(zapas / rate["SOR"]),
        # szczyt „wszystko” rozbity na warstwy (obwody × mnożnik szczytu + pacjenci), suma = poziomy[2].kw_szczyt
        "warstwy_kw": {"priorytet1": round(kw_p[1] * m, 1), "priorytet2": round(kw_p[2] * m, 1),
                       "priorytet3": round(kw_p[3] * m, 1), "pacjenci": round(pacjenci, 1)},
    }


# ---------- narzędzia wywoływane przez agenta ----------

def get_status() -> dict:
    cfg, sc = load_config(), read_scenario()
    load = total_load_kw(cfg, sc)
    now = load_at_hour(cfg, sc, load, sc["godzina_doby"])
    over = overload_now_and_peak(cfg, sc, load)
    rt = runtime_detail(cfg, sc, load)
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
        "obciazenie_calkowite_kw": round(load, 1),        # średni pobór włączonych obwodów + pacjenci
        "obciazenie_teraz_kw": round(now, 1),             # to samo × profil dobowy o bieżącej godzinie
        "moc_agregatow_kw": round(capacity_kw(cfg, sc), 1),
        "przeciazenie_kw": over["teraz_kw"],              # ile kW brakuje TERAZ (0 = agregaty dają radę)
        "agregaty": generator_state(cfg, sc, now),        # stan teraz: tak liczy się spalanie i czas pracy
        "czas_do_konca_paliwa_h": rt["czas_h"],
        "czas_ogranicza": rt["ogranicza"],
        "dostawa_paliwa_h": [sc["dostawa_min_h"], sc["dostawa_max_h"]],
        "pietra": floors,
        "uwaga": _overload_note(sc, over, rt),
    }


def _off_set(cfg: dict, off_circuits) -> set[str]:
    """Zbiór ID do odcięcia. Pojedynczy string to jedno ID; nieznane ID to błąd (model zmyśla np. P1-STERYL)."""
    ids = {off_circuits} if isinstance(off_circuits, str) else set(off_circuits or [])
    bad = sorted(ids - {c["id"] for c in all_circuits(cfg)})
    if bad:
        raise ValueError(f"Nieznane ID obwodów: {', '.join(bad)}. Poprawne ID zwraca propose_shedding().")
    return ids


def calc_balance(off_circuits: list[str] | None = None) -> dict:
    """Bilans mocy i paliwa dla wariantu: obecny stan minus podane obwody."""
    cfg, sc = load_config(), read_scenario()
    off = _off_set(cfg, off_circuits)
    load = total_load_kw(cfg, sc, off=off)
    gens = generator_state(cfg, sc, load)
    capacity = capacity_kw(cfg, sc, cfg["szpital"]["bezpieczne_obciazenie_agregatu_pct"])
    over = overload_now_and_peak(cfg, sc, load)
    rt = runtime_detail(cfg, sc, load)
    return {
        "zrodlo": "tools.calc_balance() na danych z grid_config.yaml i telemetry.db",
        "wariant_odciete": sorted(off),
        "obciazenie_kw": round(load, 1),                  # średni pobór obwodów (bez profilu dobowego)
        "limit_bezpieczny_kw": round(capacity, 1),
        "nadwyzka_ponad_limit_kw": round(max(0.0, load - capacity), 1),
        "moc_agregatow_kw": round(capacity_kw(cfg, sc), 1),
        "przeciazenie_kw": over["teraz_kw"],
        "agregaty": gens,
        "czas_do_konca_paliwa_h": rt["czas_h"],
        "czas_ogranicza": rt["ogranicza"],
        "dotrwamy_do_dostawy_min": rt["czas_h"] >= sc["dostawa_min_h"],
        "dotrwamy_do_dostawy_max": rt["czas_h"] >= sc["dostawa_max_h"],
        "uwaga": _overload_note(sc, over, rt),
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
    load_now = total_load_kw(cfg, sc)
    over_now = overload_now_and_peak(cfg, sc, load_now)["teraz_kw"]
    rt_now = runtime_detail(cfg, sc, load_now)
    load_auto = total_load_kw(cfg, sc, off={c["id"] for c in auto})
    rt_auto = runtime_detail(cfg, sc, load_auto)
    notes = []
    if over_now:
        notes.append(f"PILNE: agregaty są przeciążone o {over_now} kW. Checklistę wykonać natychmiast [§3.1, §3.3].")
    elif rt_now["ogranicza"] == "przeciazenie":
        notes.append(f"PILNE: za {rt_now['czas_h']} h (ok. {_clock(sc, rt_now['czas_h'])}) obciążenie przekroczy moc "
                     f"agregatów. Checklistę wykonać przed tą godziną [§3.1, §3.3].")
    if rt_auto["ogranicza"] == "przeciazenie":
        szczyt = overload_now_and_peak(cfg, sc, load_auto)["szczyt_kw"]
        notes.append(f"Sama checklista nie usuwa przeciążenia: za {rt_auto['czas_h']} h (ok. {_clock(sc, rt_auto['czas_h'])}) "
                     f"zabraknie {szczyt} kW. Pytania do lekarza są pilne; jeśli i to nie wystarczy, "
                     f"natychmiast zawiadomić lekarza dyżurnego i kierownika zmiany [§1.4].")
    if not done:
        notes.append("Cel nie jest osiągalny nawet po odcięciu wszystkich obwodów priorytetu 2 i 3 [§1.4].")
    notes.append("Cel liczony łącznie z obwodami z listy wymaga_decyzji_lekarza — bez zgody lekarza go nie osiągniemy."
                 if doctor else "Cel osiągalny bez decyzji lekarza.")
    return {
        "zrodlo": "tools.propose_shedding() — dobór zachłanny wg priorytet/waga z grid_config.yaml, §2–§3 procedur",
        "niewykonalne": infeasibility(cfg, sc),           # słownik = nawet pełne odcięcie nie uratuje agregatów
        "cel_czas_pracy_h": target,
        "cel_osiagniety": done,
        "przeciazenie_przed_planem_kw": over_now,
        "uwaga": " ".join(notes),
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
    limit = capacity_kw(cfg, sc, cfg["szpital"]["bezpieczne_obciazenie_agregatu_pct"])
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
    off = _off_set(cfg, off_circuits)
    load = total_load_kw(cfg, sc, off=off)
    rt = runtime_detail(cfg, sc, load)
    over = overload_now_and_peak(cfg, sc, load)
    res = montecarlo.chance_fuel_lasts(rt["czas_h"], sc["dostawa_min_h"], sc["dostawa_max_h"])
    return {"zrodlo": "montecarlo.chance_fuel_lasts() — 10 000 losowań", "wariant_odciete": sorted(off),
            "czas_nominalny_h": rt["czas_h"], "czas_ogranicza": rt["ogranicza"], "przeciazenie_kw": over["teraz_kw"],
            **res, "uwaga": _overload_note(sc, over, rt)}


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
