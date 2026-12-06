"""Buduje data/hospital_load_profile.csv z publicznego zbioru NREL ComStock (End-Use Load Profiles for the U.S. Building Stock).

Źródło (publiczny odczyt, bez klucza):
  s3://oedi-data-lake/nrel-pds-building-stock/end-use-load-profiles-for-us-building-stock/
      2025/comstock_amy2018_release_3/timeseries_aggregates/by_state/upgrade=0/state=MI/up0-mi-hospital.csv
  https://oedi-data-lake.s3.amazonaws.com/<ten sam klucz>
Stan: Michigan (klimat zbliżony do Polski: zimny, kontynentalny), typ budynku: hospital, wariant bazowy (upgrade 0),
pogoda rzeczywista 2018 (AMY2018), krok 15 min, znacznik czasu = koniec przedziału, czas standardowy (bez DST).

Wynik: 24 wiersze, średni pobór energii elektrycznej o danej godzinie doby w kW na 1000 m² powierzchni szpitala
(load_kw = cały rok; load_kw_zima = XII–II; load_kw_lato = VI–VIII). forecast.py używa kolumny load_kw.

Uruchom:  python scripts/pobierz_profil_szpitala.py
"""
import csv
import io
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

URL = ("https://oedi-data-lake.s3.amazonaws.com/nrel-pds-building-stock/end-use-load-profiles-for-us-building-stock/"
       "2025/comstock_amy2018_release_3/timeseries_aggregates/by_state/upgrade=0/state=MI/up0-mi-hospital.csv")
OUT = Path(__file__).resolve().parent.parent / "data" / "hospital_load_profile.csv"
SQFT_TO_M2 = 0.09290304


def main():
    text = urllib.request.urlopen(URL, timeout=300).read().decode("utf-8")
    rows = list(csv.DictReader(io.StringIO(text)))
    area_1000m2 = float(rows[0]["floor_area_represented"]) * SQFT_TO_M2 / 1000
    seasons = {"load_kw": lambda m: True, "load_kw_zima": lambda m: m in (12, 1, 2), "load_kw_lato": lambda m: m in (6, 7, 8)}
    sums = {k: [0.0] * 24 for k in seasons}
    counts = {k: [0] * 24 for k in seasons}
    for r in rows:
        start = datetime.fromisoformat(r["timestamp"]) - timedelta(minutes=15)  # znacznik = koniec przedziału
        kw = float(r["out.electricity.total.energy_consumption.kwh"]) * 4     # kWh w 15 min -> kW
        for k, ok in seasons.items():
            if ok(start.month):
                sums[k][start.hour] += kw / area_1000m2
                counts[k][start.hour] += 1
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hour", *seasons])
        for h in range(24):
            w.writerow([h, *(round(sums[k][h] / counts[k][h], 2) for k in seasons)])
    print(f"Zapisano {OUT} (modele: {rows[0]['models_used']}, powierzchnia {area_1000m2 * 1000:,.0f} m²)")


if __name__ == "__main__":
    main()
