# Wyspa Energetyczna

Lokalny agent AI, który podczas wielodniowego blackoutu pomaga dyżurnemu elektrykowi szpitala zdecydować, co odciąć, gdy rośnie obciążenie albo kończy się paliwo. Działa w pełni offline: model językowy z Ollamy, rozmowa w JetBrains IDE przez ACP (wtyczka Air).

BEST Hacking League 2026, tor AI (JetBrains).

**Dokumentacja dla zespołu i agentów:**
- [PROJEKT.md](docs/PROJEKT.md): problem, pomysł, decyzje, scenariusz demo, pakiety pracy.
- [ARCHITEKTURA.md](docs/ARCHITEKTURA.md): struktura kodu, formaty danych, API narzędzi, jak dodawać zmiany.
- [DO_ZROBIENIA.md](docs/DO_ZROBIENIA.md): weryfikacja faktów, norm i danych o agregatach przed slajdami.

## Problem

Wielodniowe blackouty to już nie teoria. Burze, sabotaż, awarie systemowe i cyberataki wyłączały prąd na dni (Irlandia 2025, Berlin 2026, Ukraina). Szpital ma na taką sytuację agregat i UPS, ale wymogi kończą się na pierwszej dobie. Rozporządzenie MZ wymaga agregatu z autostartem (§ 42, Dz.U. 2022 poz. 402), ale nie określa zapasu paliwa, choć dla wody wymaga 12 godzin (§ 41). Norma PN-HD 60364-7-710 wymaga, żeby wybrane obwody bezpieczeństwa wytrzymały na zasilaniu awaryjnym co najmniej 24 h; reszty szpitala i czasu po pierwszej dobie nie reguluje. Automatyka (SZR) przełącza zasilanie w sekundy. Co dalej, gdy po kilkunastu godzinach kończy się paliwo, przyjeżdżają ranni albo pada jeden z agregatów, nie mówi nikt.

Wtedy decyzję podejmuje ręcznie dyżurny w rozdzielni, często w nocy i bez łączności z kierownikiem. W 8 z 15 szpitali skontrolowanych przez NIK nie było nawet instrukcji eksploatacji rozdzielni i agregatów (NIK P/25/057, 2026). Dyżurny musi sam zestawić stan paliwa, obciążenie, kartę agregatu, opisy obwodów i procedury. Nie ma też wiedzy medycznej, żeby ocenić, czy lodówkę z lekami można odłączyć.

Źródła i szczegóły: [docs/research/](docs/research/).

## Co robi agent

1. Odczytuje stan: paliwo, obciążenie agregatów, pacjentów, obwody na każdym piętrze.
2. Liczy narzędziami (nie w „głowie” modelu): bilans mocy, czas pracy na paliwie z krzywej spalania z karty agregatu i prognozy obciążenia w ciągu doby, szansę dotrwania do dostawy (Monte Carlo).
3. Proponuje plan odciążenia według priorytetów zatwierdzonych przez szpital i podaje checklistę przełączeń w rozdzielniach.
4. Obwodów, które wymagają wiedzy medycznej, nie odcina. Daje dyżurnemu gotowe pytanie z liczbami, które ten przekazuje lekarzowi osobiście albo radiotelefonem (mail i telefony w blackoucie nie działają). Odpowiedź lekarza dyżurny wpisuje w Air.
5. Cytuje źródło każdej liczby i każdego zalecenia (`[źródło: calc_balance()]`, `[PROCEDURY_SIECIOWE.md §3.3]`).
6. Gdy dyżurny potwierdzi wykonanie przełączeń, proponuje zmianę rejestru stanu rozdzielni: diff w IDE i okno zgody (`session/request_permission`). Przed zapisem robi kopię zapasową, a każdy krok trafia do czarnej skrzynki (`blackbox.jsonl`).

Agent doradza, człowiek przełącza.

## Architektura

```
JetBrains IDE (Air)  ◄── ACP / stdio ──►  agent.py ──► Ollama (qwen3:14b, lokalnie)
                                             │
                                             ▼
                                          tools.py ─── forecast.py (prognoza obciążenia)
                                             │    └─── montecarlo.py (ryzyko do dostawy)
                     ┌───────────────────────┼──────────────────────────┐
              grid_config.yaml       telemetry.db (SQLite)     PROCEDURY_SIECIOWE.md
              (rejestr obwodów)       ▲            ▲            (procedury, cytaty §)
                                      │            │
                               simulator.py   dashboard.py (Streamlit, suwaki „co jeśli”)
                                                                   blackbox.jsonl + backups/
```

- **LLM** rozumie komunikat operatora, wybiera narzędzia, tłumaczy plan i cytuje źródła.
- **Narzędzia** (`tools.py`) liczą wszystko deterministycznie.
- **Symulator** zastępuje czujniki. W rzeczywistości dane pochodzą ze sterowników agregatów (Modbus), analizatorów w rozdzielni albo z ręcznego wpisu dyżurnego.

## Uruchomienie

Wymagania: Python 3.12, zalecany [uv](https://docs.astral.sh/uv/) (bez niego skrypt użyje `venv` i `pip`, tylko wolniej).

### 1. Instalacja (jednorazowo, w katalogu repo)

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1 -Test
```

**macOS / Linux:**
```bash
bash setup.sh --test
```

Co robi ta komenda:

| Część | Znaczenie |
|---|---|
| `powershell` | Uruchamia nowy proces PowerShella tylko dla tego skryptu |
| `-ExecutionPolicy Bypass` | Pozwala uruchomić skrypt `.ps1` tylko w tym jednym procesie. Windows domyślnie blokuje skrypty; ustawienia systemu się nie zmieniają |
| `-File setup.ps1` | Skrypt do uruchomienia |
| `-Test` | Na końcu uruchamia też `tests/test_smoke.py`. Bez tej flagi skrypt tylko instaluje |

Kroki skryptu:
1. Tworzy `.venv` z Pythonem 3.12. Jeśli `.venv` już istnieje, zostaje.
2. Instaluje pakiety z `requirements.txt` (pierwszy raz kilka minut, potem sekundy).
3. Sprawdza, czy pakiety się importują (`Pakiety OK`).
4. Z `-Test`: uruchamia `tests/test_smoke.py`. Oczekiwany wynik: dwie linie `OK agent…` i `OK ACP stdio…`. Test resetuje scenariusz w `telemetry.db` do stanu „po wypadku”.
5. Ostrzega, jeśli nie ma Ollamy.
6. Wypisuje gotowy wpis do `acp.json` z Twoimi ścieżkami.

Skrypt można uruchamiać wielokrotnie, np. po zmianie `requirements.txt`.

### 2. Włączenie venv (w każdym nowym terminalu)

```powershell
.venv\Scripts\Activate.ps1          # Windows, PowerShell
.venv\Scripts\activate.bat          # Windows, cmd
source .venv/Scripts/activate       # Windows, Git Bash
source .venv/bin/activate           # macOS / Linux
```

Po włączeniu na początku linii terminala widać `(.venv)`, a `python` i `streamlit` biorą pakiety z projektu. Wyłączenie: `deactivate`.

Jeśli PowerShell odpowie „running scripts is disabled on this system”, jednorazowo pozwól na lokalne skrypty dla swojego konta:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

VS Code i PyCharm włączają `.venv` same w terminalu wbudowanym, jeśli wybrany jest interpreter `.venv` (VS Code: `Ctrl+Shift+P` → „Python: Select Interpreter”).

### 3. Praca (venv włączony)

```bash
python src/simulator.py reset           # scenariusz startowy
python src/simulator.py wypadek         # wypadek masowy
python tests/test_smoke.py                # test bez Ollamy i bez IDE, przed każdym commitem
streamlit run src/dashboard.py          # panel „co jeśli” w przeglądarce
```

Bez włączania venv działa to samo z pełną ścieżką: `.venv\Scripts\python.exe tests/test_smoke.py` (Windows) albo `.venv/bin/python tests/test_smoke.py` (macOS/Linux).

### 4. Model i IDE

Agent z prawdziwym modelem potrzebuje [Ollamy](https://ollama.com/download) (osobna instalacja, nie pakiet Pythona), a potem `ollama pull qwen3:14b`.

Podłączenie do JetBrains IDE: wpis wypisany przez skrypt wklej do `~/.jetbrains/acp.json` (wzór: `acp.json.example`) i wybierz agenta „Wyspa Energetyczna” w Air. IDE samo uruchamia `agent.py` przez Pythona z `.venv`, więc do tego venv nie trzeba włączać.

## Scenariusz demo

1. `src/simulator.py reset`: 9. godzina blackoutu, 1300 l paliwa, dostawa za 12–16 h.
2. `src/simulator.py wypadek`: wypadek masowy, 4 pacjentów na OIOM, 14 na SOR, 2 sale operacyjne.
3. W Air: „Wypadek masowy, przyjmujemy 20 osób. Co odcinamy?”. Agent liczy: paliwa na ok. 11,9 h, szansa dotrwania do dostawy bliska zera. Proponuje odciąć obwody priorytetu 3 (pralnia, klimatyzacja, windy, kuchnia, rezonans) z checklistą, a o zabiegi planowe pyta lekarza.
4. „Zrobione.” → diff `grid_config.yaml` i okno zgody w IDE → zapis, kopia zapasowa, wpis w czarnej skrzynce. Panel obok zmienia kolory.
5. (opcjonalnie) „Przyjechało 2000 l” → `propose_restore` mówi, co można z powrotem włączyć.

Drugi scenariusz (README, nie na scenie): `src/simulator.py awaria_B`, czyli pada agregat B i trzeba natychmiast zejść z obciążeniem.

## Zbiór danych

Szpital jest fikcyjny, ale każda liczba jednostkowa pochodzi z publicznego źródła. Źródło jest też w komentarzu przy wartości w `data/grid_config.yaml`. Liczba urządzeń i powierzchnie oddziałów to założenia dla szpitala powiatowego ok. 25 000 m². Każdy szpital wpisuje własne.

- **Profil dobowy obciążenia (`data/hospital_load_profile.csv`, `src/forecast.py`):** NREL ComStock, „End-Use Load Profiles for the U.S. Building Stock”, wydanie `2025/comstock_amy2018_release_3`, typ budynku `hospital`, stan Michigan (klimat zbliżony do Polski), wariant bazowy, pogoda rzeczywista z 2018 r. Agregat 13 modeli reprezentujących ok. 1,03 mln m² szpitali. Plik: [up0-mi-hospital.csv](https://oedi-data-lake.s3.amazonaws.com/nrel-pds-building-stock/end-use-load-profiles-for-us-building-stock/2025/comstock_amy2018_release_3/timeseries_aggregates/by_state/upgrade=0/state=MI/up0-mi-hospital.csv) (publiczny, AWS Open Data). Z 35 040 kwadransów liczymy średni pobór dla każdej godziny doby w kW na 1000 m² (kolumny `load_kw` cały rok, `load_kw_zima`, `load_kw_lato`). Średnio 24,8 W/m², minimum o 3:00 (0,79 średniej), szczyt o 11:00 (1,48 średniej). Plik odtwarza `python scripts/pobierz_profil_szpitala.py`. Ten zbiór zastępuje starszy DOE „Commercial and Residential Hourly Load Profiles for all TMY3 Locations”, który ma znane błędy. Jedyny znany błąd wydania wpływający na wyniki dotyczy Kalifornii, nie Michigan.
- **Spalanie agregatu (`agregaty.spalanie_l_h`):** Caterpillar C15, 500 kVA / 400 ekW standby, 50 Hz, 400 V, karta Performance No. DM8491-03 z 19.07.2017: 33,4 / 55,3 / 77,9 / 103,7 l/h przy 25 / 50 / 75 / 100% obciążenia, z wentylatorem ([PDF](https://cdn.shopify.com/s/files/1/0531/1715/7528/files/C15_Standby_500kVA_LowBSFC_400V_Standard_994a4569-9492-406b-9a59-a25ff4a79c0d.pdf), kopia karty Caterpillar u dystrybutora). Kontrola krzyżowa: Cummins C500 D5e (QSX15-G8), 30 / 53 / 81 / 111 l/h ([PDF](https://abyaran.com/pdf/cummins/genset/DS-C500-D5e.pdf)).
- **Minimalne obciążenie agregatu 30%:** Caterpillar, [„The Impact of Generator Set Underloading”](https://www.cat.com/en_US/by-industry/electric-power/Articles/White-papers/the-impact-of-generator-set-underloading.html).
- **Rozrzut spalania w Monte Carlo (+5%):** tolerancja zużycia paliwa podana w karcie Cummins C500D5P, [PSBU/013/KTAA19 Rev. 4](https://www.cummins.com/sites/default/files/2022-01/PSBU-013-K19_500kVA_Rev-4_Updated.pdf). Losowanie zostaje, bo czasu dostawy i rzeczywistego spalania nie znamy dokładnie. Ziarno jest stałe (`seed=42`), więc wynik jest powtarzalny.
- **Przyrost mocy na pacjenta (`obciazenie_na_pacjenta_kw`):**
  - Stanowisko przy łóżku: OIOM 236 W (respirator, monitor, pompy, nawilżacz), stanowisko bez nawilżacza 161 W jako przybliżenie stanowiska SOR (nie znaleźliśmy pomiaru dla SOR). Drinhaus i in., [Intensive Care Med 2023;49:437–439](https://doi.org/10.1007/s00134-023-07013-y).
  - Badania diagnostyczne, energia na badanie: TK 1,2 kWh (średnia z roku, z przygotowaniem pacjenta), Heye i in., [Radiology 2020;295:593–605](https://doi.org/10.1148/radiol.2020192084); USG 9 Wh/min × 19,9 min = 0,18 kWh i RTG klatki 10 Wh, McAlister i in., [Lancet Reg Health West Pac 2022;24:100459](https://doi.org/10.1016/j.lanwpc.2022.100459), tab. 1. Liczba badań na pacjenta i czas, w którym są robione, to założenia zespołu (do potwierdzenia z lekarzem).
  - OIOM 0,27 kW: 0,24 kW stanowiska + 1 RTG i pół TK na dobę (0,61 kWh / 24 h = 0,03 kW).
  - SOR 0,51 kW: 0,16 kW stanowiska + TK, USG i RTG w pierwszych 4 h (1,39 kWh / 4 h = 0,35 kW).
  - Sala operacyjna 13,3 kW: wentylacja sali przy pełnej mocy z ogrzewaniem elektrycznym 108 MWh/rok = 12,3 kW, [NHS England, Estates Technical Bulletin 2026/1](https://www.england.nhs.uk/wp-content/uploads/2026/07/PRN02301-netb-2026-1-energy-savings-in-theatres-v1.1.pdf), tab. 1. Do tego urządzenia sali ok. 1,0 kW: szczyt 1,76 W/ft² z [NREL/TP-5500-61064](https://www.nrel.gov/docs/fy14osti/61064.pdf) × 55 m².
- **Moce obwodów (`pietra`):** liczba urządzeń (założenie) × moc z karty producenta albo powierzchnia (założenie) × wskaźnik W/m² z ComStock:
  - OIOM: 8 stanowisk × 1,77 kW (42,4 kWh na pacjento-dzień z całym budynkiem, Bardoult i in., [Ann Intensive Care 2025](https://doi.org/10.1186/s13613-025-01445-z));
  - tomograf SOR: 88 kWh na dobę (TK pracujący 24 h, razem z czekaniem na pacjenta) / 24 h = 3,7 kW, Heye i in., [Radiology 2020](https://doi.org/10.1148/radiol.2020192084);
  - kuchnia: 2 × RATIONAL iCombi Pro 10-1/1 E, 18,9 kW ([karta danych](https://toolbox.rational-online.com/direct-download/1556415/160967/DS_Karta%20danych_iCombiPro_10-11_EG_Standard_pl-PL.pdf));
  - pralnia: 2 × Electrolux Professional WH6-20, 18,5 kW ([karta](https://tools.electroluxprofessional.com/Mirror/Doc/ELS/PDS/PDS_WH6-20_438908684_EN.pdf));
  - windy: 4 × KONE TranSys 2000 kg, silnik 6 kW ([broszura](https://www.kone.com.au/Images/KONE%20TranSys%2019.1_tcm46-18460.pdf));
  - sterylizatornia: 2 × Getinge GSS67H (67H17) z elektryczną wytwornicą pary, 13,1 kW przy pełnym wsadzie, szczyt 68 kW ([specyfikacja](https://www.getinge.com/dam/hospital/documents/english/gss67h-steam-sterilizer-product-specification-en-non_us_canada.pdf));
  - dializa: 10 × Fresenius 6008 CAREsystem, ok. 8 A przy 230 V ([dane techniczne](https://freseniusmedicalcare.com/content/dam/fresenius-medical-care/canada/pdf/6008-CAREsystem-Technical-Data.pdf));
  - bank krwi i apteka: po 4 chłodziarki klasy Helmer iB125, 4,2 A przy 230 V ([karta](https://www.helmerinc.com/sites/default/files/2019-04/ib125-technical-data-sheet-380298-1.pdf));
  - rezonans: średnio 12 kW, szczyt 33–54 kW, roczny pomiar dwóch aparatów MRI w szpitalu ([NREL/TP-5500-61064](https://www.nrel.gov/docs/fy14osti/61064.pdf));
  - tlen: generator PSA 12 Nm³/h × 1,2 kWh/Nm³ ([PATH/CHAI 2021](https://media.path.org/documents/O2_generation_and_storage_PSA_VSA_v1.pdf)). Szpital ze zbiornikiem tlenu ciekłego ma tu prawie 0 kW;
  - SOR, pompy, oddziały, klimatyzacja korytarzy: powierzchnia × średnie wskaźniki ComStock dla szpitali w Michigan (razem 24,8; oświetlenie 3,74; urządzenia 11,42; chłodzenie 3,68; wentylatory 3,85; pompy 1,00 W/m²).
- **Założenia scenariusza (nie dane):** godzina blackoutu, stan paliwa, liczba dodatkowych pacjentów, przedział dostawy paliwa, pojemność zbiornika, limit 80% mocy agregatu, priorytety i wagi obwodów. Są w `src/tools.py` (`DEFAULT_SCENARIO`), `src/simulator.py` i `data/grid_config.yaml`, opisane tam jako założenia.
- **Priorytety i procedury:** przykładowa konfiguracja zespołu, oparta na praktykach z Ukrainy, Gazy i Libanu oraz raporcie NIK P/25/057. Każdy szpital wpisuje własne.

## Struktura

| Plik | Co robi |
|---|---|
| `src/agent.py` | Serwer ACP (stdio), pętla model ↔ narzędzia, diff i prośba o zgodę |
| `src/tools.py` | Wszystkie obliczenia i dostęp do danych |
| `src/forecast.py` | Mnożnik obciążenia według godziny doby (do zamiany na model scikit-learn) |
| `src/montecarlo.py` | Szansa dotrwania do dostawy (10 000 losowań) |
| `src/simulator.py` | Scenariusze i upływ czasu zamiast prawdziwych czujników |
| `src/dashboard.py` | Panel z suwakami „co jeśli” |
| `tests/test_smoke.py` | Test bez Ollamy i IDE |
| `data/grid_config.yaml` | Rejestr obwodów po piętrach, priorytety, agregaty |
| `data/hospital_load_profile.csv` | Profil dobowy obciążenia szpitala (NREL ComStock), czyta go `forecast.py` |
| `scripts/pobierz_profil_szpitala.py` | Pobiera dane NREL i odtwarza `hospital_load_profile.csv` |
| `data/PROCEDURY_SIECIOWE.md` | Procedury z numerami §, cytowane przez agenta |
| `runtime/` | Generowane w trakcie pracy, poza gitem: `telemetry.db` (scenariusz), `blackbox.jsonl` (czarna skrzynka), `backups/` (kopie rejestru) |
| `docs/` | Pomysł i decyzje (`PROJEKT.md`), budowa kodu (`ARCHITEKTURA.md`), weryfikacja (`DO_ZROBIENIA.md`, `weryfikacja/`), źródła (`research/`) |

## Rozwój

- Odczyt na żywo ze sterowników agregatów i analizatorów po Modbus (tylko odczyt).
- Model scikit-learn do prognozy obciążenia i jego błąd w Monte Carlo.
- Optymalizator harmonogramu (`scipy.optimize.milp`): rotacja obwodów w czasie, wyłączenie jednego z agregatów, gdy oba pracują przy niskim obciążeniu.
- Termometry lodówek z lekami: czas do przekroczenia 8°C dla lekarza.
- Osobny, energooszczędny węzeł awaryjny poza główną serwerownią.
