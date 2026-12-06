"""Monte Carlo: jaka jest szansa, że paliwa starczy do dostawy.

Losujemy (Q26, wariant b):
  1. czas dostawy — równomiernie z przedziału podanego przez dyżurnego,
  2. spalanie — ±SPREAD wokół karty katalogowej (wiek agregatu, temperatura).
Błąd prognozy obciążenia dołożymy, gdy powstanie model ML (forecast.py).
Koszt: 10 000 losowań w numpy to milisekundy CPU.
"""
from __future__ import annotations

import numpy as np

N = 10_000
BURN_SPREAD = 0.07  # ±7% (odchylenie standardowe względne spalania)


def chance_fuel_lasts(runtime_h: float, delivery_min_h: float, delivery_max_h: float, seed: int = 42) -> dict:
    rng = np.random.default_rng(seed)
    delivery = rng.uniform(delivery_min_h, max(delivery_min_h, delivery_max_h), N)
    burn_factor = np.clip(rng.normal(1.0, BURN_SPREAD, N), 0.7, 1.3)
    runtime = runtime_h / burn_factor  # więcej spalania = krócej
    ok = runtime >= delivery
    return {
        "szansa_dotrwania_pct": round(float(100 * ok.mean()), 1),
        "czas_pracy_p10_p50_p90_h": [round(float(np.percentile(runtime, p)), 1) for p in (10, 50, 90)],
        "liczba_symulacji": N,
    }
