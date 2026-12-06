"""Prognoza zmienności obciążenia w ciągu doby.

Mnożnik godzinowy z rzeczywistego profilu szpitali: data/hospital_load_profile.csv.
Źródło: NREL ComStock, „End-Use Load Profiles for the U.S. Building Stock”, wydanie 2025/comstock_amy2018_release_3,
typ budynku hospital, stan Michigan (klimat zbliżony do Polski), wariant bazowy, pogoda 2018, 13 modeli
reprezentujących ok. 1,03 mln m² szpitali. Plik buduje scripts/pobierz_profil_szpitala.py (opis w README, „Zbiór danych”).
Ten zbiór zastępuje starszy DOE „Commercial and Residential Hourly Load Profiles for all TMY3 Locations”.
Następny krok: model scikit-learn (godzina, dzień tygodnia, temperatura) i jego błąd prognozy w Monte Carlo.
"""
from __future__ import annotations

import csv
from functools import lru_cache
from pathlib import Path

PROFILE = Path(__file__).resolve().parent.parent / "data" / "hospital_load_profile.csv"

# Kopia tego samego profilu (kolumna load_kw z pliku CSV, znormalizowana do średniej 1.0),
# na wypadek braku pliku. Szczyt 11:00 (1,48), minimum 3:00 (0,79).
_FALLBACK = [0.804, 0.799, 0.794, 0.789, 0.830, 0.811, 0.854, 0.959, 1.132, 1.333, 1.458, 1.477,
             1.469, 1.454, 1.213, 1.009, 0.917, 0.879, 0.855, 0.849, 0.844, 0.833, 0.825, 0.813]


@lru_cache(maxsize=1)
def hourly_profile() -> tuple[float, ...]:
    """Średni mnożnik obciążenia dla każdej godziny doby (0–23), znormalizowany do średniej 1.0.

    CSV: kolumny `hour` (0–23) i `load_kw` (średni pobór szpitala, kW na 1000 m², cały rok).
    Kolumny `load_kw_zima` i `load_kw_lato` są informacyjne (blackout zimą: zmienność dobowa podobna, poziom niższy).
    """
    if not PROFILE.exists():
        return tuple(_FALLBACK)
    sums, counts = [0.0] * 24, [0] * 24
    with PROFILE.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            h = int(float(row["hour"])) % 24
            sums[h] += float(row["load_kw"])
            counts[h] += 1
    means = [s / c if c else 0.0 for s, c in zip(sums, counts)]
    avg = sum(means) / 24
    return tuple(m / avg for m in means)


def load_multiplier(hour: float) -> float:
    return hourly_profile()[int(hour) % 24]
