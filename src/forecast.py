"""Prognoza zmienności obciążenia w ciągu doby.

Wersja startowa: mnożnik godzinowy uśredniony z profilu szpitala (data/hospital_load_profile.csv),
a jeśli pliku nie ma — przybliżony profil wbudowany (noc niżej, przedpołudnie wyżej).
Następny krok (osoba od danych): zamienić na model scikit-learn (godzina, dzień tygodnia, temperatura)
uczony na profilu szpitala z DOE i zapisać błąd prognozy do Monte Carlo.
"""
from __future__ import annotations

import csv
from functools import lru_cache
from pathlib import Path

PROFILE = Path(__file__).resolve().parent.parent / "data" / "hospital_load_profile.csv"

# Przybliżenie do czasu podpięcia danych DOE (średnia = 1.0).
_FALLBACK = [0.86, 0.84, 0.83, 0.83, 0.84, 0.88, 0.95, 1.04, 1.10, 1.13, 1.14, 1.14,
             1.13, 1.12, 1.11, 1.09, 1.06, 1.03, 1.00, 0.98, 0.95, 0.92, 0.90, 0.88]


@lru_cache(maxsize=1)
def hourly_profile() -> tuple[float, ...]:
    """Średni mnożnik obciążenia dla każdej godziny doby (0–23), znormalizowany do średniej 1.0.

    Oczekiwany CSV: kolumny `hour` (0–23) i `load_kw` (np. wyciąg z profilu DOE „Hospital”).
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
