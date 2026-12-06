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
3. W Air: „Wypadek masowy, przyjmujemy 20 osób. Co odcinamy?”. Agent liczy: paliwa na ok. 9,5 h, szansa dotrwania do dostawy bliska zera. Proponuje odciąć obwody priorytetu 3 (pralnia, klimatyzacja, windy, kuchnia, rezonans) z checklistą, a o zabiegi planowe i sterylizację pyta lekarza.
4. „Zrobione.” → diff `grid_config.yaml` i okno zgody w IDE → zapis, kopia zapasowa, wpis w czarnej skrzynce. Panel obok zmienia kolory.
5. (opcjonalnie) „Przyjechało 2000 l” → `propose_restore` mówi, co można z powrotem włączyć.

Drugi scenariusz (README, nie na scenie): `src/simulator.py awaria_B`, czyli pada agregat B i trzeba natychmiast zejść z obciążeniem.

## Zbiór danych

Dane są syntetyczne, zbudowane z publicznych źródeł:

- **Profil obciążenia szpitala:** DOE „Commercial and Residential Hourly Load Profiles for all TMY3 Locations” (typ budynku Hospital), [data.gov](https://catalog.data.gov/dataset/commercial-and-residential-hourly-load-profiles-for-all-tmy3-locations-in-the-united-state-bbc75). Zbiór jest oznaczony jako zastąpiony przez „End-Use Load Profiles for the U.S. Building Stock” i ma znane błędy opisane w dokumentacji. Używamy go tylko do kształtu dobowej zmienności obciążenia (`forecast.py`, plik `data/hospital_load_profile.csv`: kolumny `hour`, `load_kw`). DO UZUPEŁNIENIA: wyciąg pliku i wersja.
- **Spalanie agregatu:** karta katalogowa producenta (spalanie przy 25/50/75/100% obciążenia). DO UZUPEŁNIENIA: model i link; obecne wartości w `grid_config.yaml` są orientacyjne.
- **Moce urządzeń i obwodów:** specyfikacje producentów, wartości przykładowe.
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
| `data/PROCEDURY_SIECIOWE.md` | Procedury z numerami §, cytowane przez agenta |
| `runtime/` | Generowane w trakcie pracy, poza gitem: `telemetry.db` (scenariusz), `blackbox.jsonl` (czarna skrzynka), `backups/` (kopie rejestru) |
| `docs/` | Pomysł i decyzje (`PROJEKT.md`), budowa kodu (`ARCHITEKTURA.md`), weryfikacja (`DO_ZROBIENIA.md`, `weryfikacja/`), źródła (`research/`) |

## Rozwój

- Odczyt na żywo ze sterowników agregatów i analizatorów po Modbus (tylko odczyt).
- Model scikit-learn do prognozy obciążenia i jego błąd w Monte Carlo.
- Optymalizator harmonogramu (`scipy.optimize.milp`): rotacja obwodów w czasie, wyłączenie jednego z agregatów, gdy oba pracują przy niskim obciążeniu.
- Termometry lodówek z lekami: czas do przekroczenia 8°C dla lekarza.
- Osobny, energooszczędny węzeł awaryjny poza główną serwerownią.
