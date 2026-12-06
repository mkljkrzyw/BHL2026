# Blackout Pilot

Lokalny agent AI, który podczas wielodniowego blackoutu pomaga dyżurnemu elektrykowi szpitala zdecydować, co odciąć, gdy rośnie obciążenie albo kończy się paliwo. Działa w pełni offline: model językowy z Ollamy, rozmowa w JetBrains IDE przez ACP (wtyczka Air).

BEST Hacking League 2026, tor AI (JetBrains).

> **Ten plik jest dokumentacją projektu.** Regulamin wymaga dokumentacji z informacją o wykorzystanym zbiorze danych: opis zbioru, jego źródło, licencja, sposób przetworzenia i miejsce użycia są w sekcji [Zbiór danych](#zbiór-danych).

**Spis treści:** [Problem](#problem) · [Co robi agent](#co-robi-agent) · [Architektura](#architektura) · [Zbiór danych](#zbiór-danych) · [Narzędzia agenta](#narzędzia-agenta) · [Panel na żywo](#panel-na-żywo) · [Uruchomienie](#uruchomienie) · [Scenariusz demo](#scenariusz-demo) · [Struktura](#struktura) · [Ograniczenia](#ograniczenia) · [Rozwój](#rozwój)

## Problem

Wielodniowe blackouty to już nie teoria. Burze, sabotaż, awarie systemowe i cyberataki wyłączały prąd na dni (Irlandia 2025, Berlin 2026, Ukraina). Szpital ma na taką sytuację agregat i UPS, ale wymogi kończą się na pierwszej dobie. Rozporządzenie MZ wymaga agregatu z autostartem (§ 42, Dz.U. 2022 poz. 402), ale nie określa zapasu paliwa, choć dla wody wymaga 12 godzin (§ 41). Norma PN-HD 60364-7-710 wymaga, żeby wybrane obwody bezpieczeństwa wytrzymały na zasilaniu awaryjnym co najmniej 24 h; reszty szpitala i czasu po pierwszej dobie nie reguluje. Automatyka (SZR) przełącza zasilanie w sekundy. Co dalej, gdy po kilkunastu godzinach kończy się paliwo, przyjeżdżają ranni albo pada jeden z agregatów, nie mówi nikt.

Wtedy decyzję podejmuje ręcznie dyżurny w rozdzielni, często w nocy i bez łączności z kierownikiem. W 8 z 15 szpitali skontrolowanych przez NIK nie było nawet instrukcji eksploatacji rozdzielni i agregatów (NIK P/25/057, 2026). Dyżurny musi sam zestawić stan paliwa, obciążenie, kartę agregatu, opisy obwodów i procedury. Nie ma też wiedzy medycznej, żeby ocenić, czy lodówkę z lekami można odłączyć.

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
JetBrains IDE (Air)  ◄── ACP / stdio ──►  src/agent.py ──► Ollama (qwen3:14b, lokalnie)
                                               │
                                               ▼
                                          src/tools.py ─── src/forecast.py ◄── data/hospital_load_profile.csv
                                               │      └─── src/montecarlo.py       (zbiór NREL ComStock)
               ┌───────────────────────────────┼───────────────────────────────┐
      data/grid_config.yaml          runtime/telemetry.db (SQLite)     data/PROCEDURY_SIECIOWE.md
      (rejestr obwodów)                ▲                ▲              (procedury, cytaty §)
                                       │                │
                              src/simulator.py    src/dashboard.py (panel na żywo, suwaki „co jeśli”)
                                                  runtime/blackbox.jsonl + runtime/backups/
```

- **LLM** rozumie komunikat operatora, wybiera narzędzia, tłumaczy plan i cytuje źródła.
- **Narzędzia** (`src/tools.py`) liczą wszystko deterministycznie. Plan odcięcia, checklistę i potwierdzenia zapisu pisze kod, nie model.
- **Symulator** zastępuje czujniki. W rzeczywistości dane pochodzą ze sterowników agregatów (Modbus), analizatorów w rozdzielni albo z ręcznego wpisu dyżurnego.

## Zbiór danych

Szpital jest fikcyjny, ale każda liczba jednostkowa pochodzi z publicznego źródła. Dane dzielą się na cztery grupy: zbiór pomiarowo-symulacyjny NREL ComStock (profil dobowy obciążenia), dane techniczne z kart katalogowych i publikacji, założenia scenariusza oraz procedury. Źródło każdej wartości jest też w komentarzu przy niej w [`data/grid_config.yaml`](data/grid_config.yaml).

### 1. Główny zbiór: NREL ComStock, profil obciążenia szpitala

| | |
|---|---|
| **Nazwa** | End-Use Load Profiles for the U.S. Building Stock, część ComStock (budynki niemieszkalne) |
| **Wydawca** | NREL (National Renewable Energy Laboratory), U.S. Department of Energy; udostępniony w Open Energy Data Initiative (OEDI) i AWS Open Data |
| **Wydanie** | `2025/comstock_amy2018_release_3`, wariant bazowy (`upgrade=0`), pogoda rzeczywista z 2018 r. (AMY2018) |
| **Wycinek, którego używamy** | typ budynku `hospital`, stan Michigan (klimat zimny, kontynentalny, zbliżony do Polski); agregat 13 modeli reprezentujących ok. 1,03 mln m² szpitali |
| **Plik źródłowy** | [up0-mi-hospital.csv](https://oedi-data-lake.s3.amazonaws.com/nrel-pds-building-stock/end-use-load-profiles-for-us-building-stock/2025/comstock_amy2018_release_3/timeseries_aggregates/by_state/upgrade=0/state=MI/up0-mi-hospital.csv), publiczny, bez klucza |
| **Rozmiar i rozdzielczość** | 35 040 wierszy: cały rok 2018 co 15 minut |
| **Użyta kolumna** | `out.electricity.total.energy_consumption.kwh` (energia elektryczna budynku w kwadransie) i `floor_area_represented` (powierzchnia w ft²) |
| **Licencja** | CC BY 4.0 według [katalogu data.gov](https://catalog.data.gov/dataset/end-use-load-profiles-for-the-u-s-building-stock); [rejestr AWS](https://registry.opendata.aws/nrel-pds-building-stock/) podaje „ComStock License”. Do potwierdzenia przed publikacją poza konkursem |

**Jak go przetwarzamy.** Skrypt [`scripts/pobierz_profil_szpitala.py`](scripts/pobierz_profil_szpitala.py) pobiera plik, zamienia kWh z każdego kwadransa na moc w kW (× 4), dzieli przez powierzchnię w tysiącach m² i uśrednia według godziny doby. Wynik to [`data/hospital_load_profile.csv`](data/hospital_load_profile.csv), 24 wiersze:

| Kolumna | Znaczenie |
|---|---|
| `hour` | godzina doby, 0–23 |
| `load_kw` | średni pobór o tej godzinie w kW na 1000 m², cały rok |
| `load_kw_zima` | to samo dla grudnia–lutego |
| `load_kw_lato` | to samo dla czerwca–sierpnia |

**Gdzie go używamy.** [`src/forecast.py`](src/forecast.py) czyta kolumnę `load_kw` i zamienia ją na mnożnik obciążenia (średnia 1,0). [`src/tools.py`](src/tools.py) mnoży przez niego moc obwodów w każdym kwadransie symulacji czasu pracy, więc agent wie, że rano obciążenie rośnie, a w nocy spada. Ten sam zbiór dał wskaźniki W/m², z których policzyliśmy moc oddziałów i klimatyzacji (podsekcja 2).

**Najważniejsze wartości.** Średnio 24,8 W/m². Minimum o 3:00 (0,79 średniej), szczyt o 11:00 (1,48 średniej).

**Dlaczego ten zbiór.** Zastępuje starszy DOE „Commercial and Residential Hourly Load Profiles for all TMY3 Locations”, który ma znane błędy. Jedyny znany błąd wydania ComStock wpływający na wyniki dotyczy Kalifornii, nie Michigan.

**Ograniczenia.** To wynik kalibrowanego modelu budynków w USA, a nie pomiar w polskim szpitalu. Profil dotyczy pracy z sieci, a nie na agregatach w czasie blackoutu. Dla demo to wystarcza, bo używamy tylko kształtu doby (mnożnika), a nie bezwzględnych kW.

**Jak odtworzyć:** `python scripts/pobierz_profil_szpitala.py` (potrzebny internet, kilka minut).

### 2. Dane techniczne z kart katalogowych i publikacji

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

### 3. Dane syntetyczne: scenariusz i symulator

To założenia, nie pomiary: godzina blackoutu, stan paliwa, liczba dodatkowych pacjentów, przedział dostawy paliwa, pojemność zbiornika, limit 80% mocy agregatu, liczba urządzeń i powierzchnie oddziałów (szpital powiatowy ok. 25 000 m²), priorytety i wagi obwodów. Stan startowy jest w [`data/stan_bazowy.yaml`](data/stan_bazowy.yaml): wraca do niego `simulator.py reset`, a każdy nowy czat agenta przywraca z niego liczbę pacjentów. Pozostałe założenia są w `src/simulator.py` i `data/grid_config.yaml`, opisane tam jako założenia; `src/tools.py` (`DEFAULT_SCENARIO`) trzyma wartości domyślne i listę dozwolonych kluczy. W trakcie pracy symulator zapisuje stan w `runtime/telemetry.db` (SQLite, tabela `scenario` z parami klucz–wartość i tabela `telemetry` z odczytami). W prawdziwym szpitalu te wartości podają czujniki albo dyżurny. Każdy szpital wpisuje własne.

### 4. Procedury

[`data/PROCEDURY_SIECIOWE.md`](data/PROCEDURY_SIECIOWE.md): przykładowe procedury zasilania awaryjnego z numerami §, które agent cytuje. Opracowanie zespołu oparte na praktykach z Ukrainy, Gazy i Libanu oraz raporcie NIK P/25/057. Każdy szpital wpisuje własne.

## Narzędzia agenta

Model językowy nie liczy. Wybiera jedno z tych narzędzi (`src/tools.py`), a wynik pokazuje ze źródłem.

| Narzędzie | Co robi |
|---|---|
| `get_status` | Aktualny stan: paliwo, agregaty (obciążenie %, spalanie, przeciążenie), pacjenci, obciążenie pięter, czas do końca paliwa i co go ogranicza |
| `calc_balance` | Bilans mocy i czas pracy na paliwie dla wariantu z odciętymi obwodami |
| `propose_shedding` | Dobór obwodów do odcięcia według priorytetów, checklista do rozdzielni i pytania do lekarza |
| `risk_until_delivery` | Monte Carlo (10 000 losowań): szansa, że paliwa starczy do dostawy |
| `propose_restore` | Po dostawie paliwa: które obwody można z powrotem załączyć |
| `search_procedures` | Szuka paragrafu w procedurach i zwraca numer § z treścią |
| `commit_switching` | Zapisuje w rejestrze rozdzielni przełączenia, które dyżurny już wykonał. Wymaga zgody w IDE |
| `set_patients` | Zapisuje liczbę poszkodowanych podaną przez dyżurnego (OIOM, SOR, sale operacyjne). Domyślnie dolicza ich do obecnych („przyjechało jeszcze 5”); słowa „łącznie”, „razem”, „jednak”, „od zera” ustawiają liczbę od nowa. O trybie decyduje kod ze zdania dyżurnego, nie model, i kod też liczy sumę |

## Panel na żywo

`src/dashboard.py` (Streamlit) stoi obok okna Air i co 2 s czyta te same pliki co agent. Nie używa modelu AI: wszystkie liczby liczy `tools.py`. Pokazuje:

- pasek alarmu (przeciążenie, paliwo do dostawy, liczba obwodów do odcięcia i pytań do lekarza);
- godziny paliwa, szansę dotrwania do dostawy i okno dostawy, pod nimi obciążenie agregatów;
- budżet mocy: co mieści się w limicie 80% i w 100% mocy agregatów;
- „Czy zdążymy przed dostawą?”: czas pracy pesymistycznie, typowo i optymistycznie na tle okna dostawy;
- rozdzielnie na piętrach: każdy obwód jako klocek w kolorze kategorii, z numerem kroku planu;
- plan odciążenia z pytaniami do lekarza;
- czarną skrzynkę: ostatnie kroki agenta i symulatora zwykłymi zdaniami.

Suwaki „co jeśli” w pasku bocznym zmieniają paliwo, liczbę pacjentów, sale operacyjne, sprawność agregatu B i okno dostawy. Zapisują tylko po ruchu człowieka, więc nie nadpisują zmian agenta. Panel dopasowuje się do szerokości: pełny ekran, pół ekranu 1920×1080 obok Air, tablet i telefon.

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
4. Z `-Test`: uruchamia `tests/test_smoke.py`. Oczekiwany wynik: 20 linii zaczynających się od `OK`, ostatnia to `OK ACP stdio…`. Test resetuje scenariusz w `telemetry.db` do stanu „po wypadku”.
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
python tests/test_smoke.py              # test bez Ollamy i bez IDE, przed każdym commitem
streamlit run src/dashboard.py          # panel na żywo w przeglądarce
```

Bez włączania venv działa to samo z pełną ścieżką: `.venv\Scripts\python.exe tests/test_smoke.py` (Windows) albo `.venv/bin/python tests/test_smoke.py` (macOS/Linux).

`streamlit run` zajmuje terminal, dopóki panel działa (zatrzymanie: `Ctrl+C`). Do kolejnych komend otwórz drugi terminal.

**Panel na hostingu (tryb pokazowy).** Gdy panel jest wystawiony publicznie, ustaw zmienną `BLACKOUT_PILOT_HOSTING=1` (na Streamlit Community Cloud: w Secrets wpis `BLACKOUT_PILOT_HOSTING = "1"`). Wtedy każda otwarta karta przeglądarki ma własny scenariusz w pamięci, startujący od stanu po wypadku masowym. Suwaki jednej osoby nie zmieniają panelu innych, a `runtime/telemetry.db` zostaje nietknięta. Odświeżenie strony wraca do stanu po wypadku. Lokalnie, bez tej zmiennej, panel dalej czyta i zapisuje wspólną bazę, którą widzą agent i symulator.

```powershell
$env:BLACKOUT_PILOT_HOSTING = "1"; streamlit run src/dashboard.py   # Windows
```
```bash
BLACKOUT_PILOT_HOSTING=1 streamlit run src/dashboard.py              # macOS/Linux
```

### 4. Model i IDE

Agent z prawdziwym modelem potrzebuje [Ollamy](https://ollama.com/download) (osobna instalacja, nie pakiet Pythona), a potem `ollama pull qwen3:14b`.

Podłączenie do JetBrains IDE: wpis wypisany przez skrypt wklej do `~/.jetbrains/acp.json` (wzór: `acp.json.example`) i wybierz agenta „Blackout Pilot” w Air. IDE samo uruchamia `agent.py` przez Pythona z `.venv`, więc do tego venv nie trzeba włączać.

## Scenariusz demo

1. `src/simulator.py reset`: stan z `data/stan_bazowy.yaml`, czyli 9. godzina blackoutu, 1300 l paliwa, dostawa za 12–16 h.
2. `src/simulator.py wypadek`: wypadek masowy, 4 pacjentów na OIOM, 14 na SOR, 2 sale operacyjne.
3. W Air: „Wypadek masowy, przyjmujemy 20 osób. Co odcinamy?”. Agent liczy: paliwa na ok. 11,8 h, szansa dotrwania do dostawy bliska zera. Proponuje odciąć 7 obwodów priorytetu 3 (pralnia, klimatyzacja korytarzy, windy, kuchnia, rezonans) z checklistą, a o zabiegi planowe i dializę pyta lekarza. Po całym planie paliwa starcza na ok. 16,6 h, szansa ok. 99%.
4. „Zrobione.” → diff `grid_config.yaml` i okno zgody w IDE → zapis, kopia zapasowa, wpis w czarnej skrzynce. Panel obok zmienia kolory.
5. (opcjonalnie) „Przyjechało 2000 l” → `propose_restore` mówi, co można z powrotem włączyć.

Drugi scenariusz (README, nie na scenie): `src/simulator.py awaria_B`, czyli pada agregat B i trzeba natychmiast zejść z obciążeniem.

## Struktura

| Plik | Co robi |
|---|---|
| `src/agent.py` | Serwer ACP (stdio), pętla model ↔ narzędzia, diff i prośba o zgodę |
| `src/tools.py` | Wszystkie obliczenia i dostęp do danych |
| `src/forecast.py` | Mnożnik obciążenia według godziny doby, z profilu NREL ComStock |
| `src/montecarlo.py` | Szansa dotrwania do dostawy (10 000 losowań) |
| `src/simulator.py` | Scenariusze i upływ czasu zamiast prawdziwych czujników |
| `src/dashboard.py` | Panel na żywo z suwakami „co jeśli” |
| `tests/test_smoke.py` | Test bez Ollamy i IDE |
| `data/grid_config.yaml` | Rejestr obwodów po piętrach, priorytety, agregaty, moc na pacjenta (ze źródłami) |
| `data/stan_bazowy.yaml` | Stan startowy scenariusza: paliwo, godzina, pacjenci, okno dostawy. Wraca do niego `reset` i nowy czat |
| `data/hospital_load_profile.csv` | Profil dobowy obciążenia szpitala (NREL ComStock), czyta go `forecast.py` |
| `scripts/pobierz_profil_szpitala.py` | Pobiera dane NREL i odtwarza `hospital_load_profile.csv` |
| `data/PROCEDURY_SIECIOWE.md` | Procedury z numerami §, cytowane przez agenta |
| `.devcontainer/` | Kontener (GitHub Codespaces, VS Code): instaluje pakiety i sam uruchamia panel na porcie 8501 |
| `runtime/` | Generowane w trakcie pracy, poza gitem: `telemetry.db` (scenariusz), `blackbox.jsonl` (czarna skrzynka), `backups/` (kopie rejestru) |

## Ograniczenia

- Agent tylko doradza. Prąd przełącza człowiek w rozdzielni, a rejestr zmienia się dopiero po jego zgodzie w IDE.
- Agent nie podejmuje decyzji medycznych. Obwody, o których decyduje lekarz, trafiają do niego jako pytanie z liczbami.
- Szpital jest fikcyjny. Liczba urządzeń, powierzchnie, priorytety i liczba badań na pacjenta to założenia zespołu.
- Model liczy średni pobór w kwadransach. Chwilowych szczytów (rozruch silników, skaner TK powyżej 100 kW przez chwilę) nie widzi; zapas daje limit 80% mocy agregatu.
- Profil obciążenia pochodzi z modelu budynków w USA (patrz [Zbiór danych](#zbiór-danych)).
- Agent z prawdziwym modelem wymaga Ollamy; test `test_smoke.py` sprawdza ścieżkę bez modelu.

## Rozwój

- Odczyt na żywo ze sterowników agregatów i analizatorów po Modbus (tylko odczyt).
- Model scikit-learn do prognozy obciążenia i jego błąd w Monte Carlo.
- Optymalizator harmonogramu (`scipy.optimize.milp`): rotacja obwodów w czasie, wyłączenie jednego z agregatów, gdy oba pracują przy niskim obciążeniu.
- Termometry lodówek z lekami: czas do przekroczenia 8°C dla lekarza.
- Osobny, energooszczędny węzeł awaryjny poza główną serwerownią.
