"""Monte Carlo: jaka jest szansa, że paliwa starczy do dostawy.

Losowanie jest tu celowe: niepewnych wielkości nie znamy co do minuty ani litra, więc liczymy szansę.
Ziarno generatora jest stałe (seed=42), więc te same dane wejściowe zawsze dają ten sam wynik.

Losujemy (Q26, wariant b):
  1. czas dostawy — równomiernie z przedziału podanego przez dyżurnego (to ZAŁOŻENIE scenariusza, nie dana),
  2. spalanie — mnożnik z przedziału tolerancji karty katalogowej: zużycie paliwa podawane jest
     z tolerancją +5% (Cummins, karta C500D5P, PSBU/013/KTAA19 Rev. 4: „+5% tolerance”), czyli
     rzeczywiste spalanie leży między wartością z karty a wartością o 5% wyższą.
Błąd prognozy obciążenia dołożymy, gdy powstanie model ML (forecast.py).
Koszt: 10 000 losowań w numpy to milisekundy CPU.
"""
from __future__ import annotations

import numpy as np

N = 10_000
BURN_TOLERANCE = 0.05  # +5% tolerancji zużycia paliwa z karty katalogowej producenta


def chance_fuel_lasts(runtime_h: float, delivery_min_h: float, delivery_max_h: float, seed: int = 42) -> dict:
    rng = np.random.default_rng(seed)
    delivery = rng.uniform(delivery_min_h, max(delivery_min_h, delivery_max_h), N)
    burn_factor = rng.uniform(1.0, 1.0 + BURN_TOLERANCE, N)
    runtime = runtime_h / burn_factor  # więcej spalania = krócej
    ok = runtime >= delivery
    return {
        "szansa_dotrwania_pct": round(float(100 * ok.mean()), 1),
        "czas_pracy_p10_p50_p90_h": [round(float(np.percentile(runtime, p)), 1) for p in (10, 50, 90)],
        "liczba_symulacji": N,
    }
