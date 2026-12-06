"""Symulator szpitala na zasilaniu awaryjnym (zastępuje prawdziwe czujniki i sterowniki agregatów).

Użycie:
  python src/simulator.py reset            # scenariusz startowy: 9. godzina blackoutu, 1300 l paliwa
  python src/simulator.py wypadek          # wypadek masowy: +4 OIOM, +14 SOR, 2 sale operacyjne
  python src/simulator.py awaria_B         # drugi scenariusz: pada agregat B
  python src/simulator.py run              # pętla: co 2 s ubywa paliwa i płynie czas (1 s = 1 min symulacji)

W rzeczywistości te dane przychodziłyby ze sterowników agregatów (Modbus), analizatorów w rozdzielni
albo z ręcznego wpisu dyżurnego.
"""
from __future__ import annotations

import json
import sys
import time

import tools

TICK_S = 2.0
SIM_MINUTES_PER_TICK = 2.0  # 2 s rzeczywiste = 2 min symulacji
WYPADEK = {"pacjenci_OIOM": 4, "pacjenci_SOR": 14, "sale_blok": 2}  # wypadek masowy; panel na hostingu startuje od niego


def reset():
    with tools._db() as con:
        con.execute("DELETE FROM scenario")
    print(json.dumps(tools.write_scenario(**tools.load_baseline()[0]), ensure_ascii=False, indent=1))


def event(name: str):
    if name == "wypadek":
        sc = tools.write_scenario(**WYPADEK)
    elif name == "awaria_B":
        sc = tools.write_scenario(agregat_B_sprawny=0)
    else:
        raise SystemExit(f"Nieznane zdarzenie: {name}")
    tools.log_blackbox("zdarzenie_symulatora", {"nazwa": name})
    print(json.dumps(sc, ensure_ascii=False, indent=1))


def run():
    print("Symulator działa (Ctrl+C kończy).", file=sys.stderr)
    while True:
        st = tools.get_status()
        hours = SIM_MINUTES_PER_TICK / 60
        burn = sum(g["spalanie_l_h"] for g in st["agregaty"]) * hours
        sc = tools.read_scenario()
        tools.write_scenario(
            paliwo_l=max(0.0, sc["paliwo_l"] - burn),
            godzina_blackoutu=sc["godzina_blackoutu"] + hours,
            godzina_doby=(sc["godzina_doby"] + hours) % 24,
        )
        with tools._db() as con:
            con.execute("INSERT INTO telemetry (ts, data) VALUES (?, ?)", (time.time(), json.dumps(st)))
        print(f"paliwo {st['paliwo_l']:.0f} l | obciążenie teraz {st['obciazenie_teraz_kw']} kW | "
              f"zostało {st['czas_do_konca_paliwa_h']} h ({st['czas_ogranicza']})", file=sys.stderr)
        if st["uwaga"]:  # przeciążenie teraz albo za kilka godzin
            print(f"  ! {st['uwaga']}", file=sys.stderr)
        time.sleep(TICK_S)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    {"reset": reset, "run": run}.get(cmd, lambda: event(cmd))()
