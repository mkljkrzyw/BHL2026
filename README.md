# Wyspa Energetyczna

Lokalny agent AI, który podczas wielodniowego blackoutu pomaga dyżurnemu elektrykowi szpitala zdecydować, co odciąć, gdy rośnie obciążenie albo kończy się paliwo. Działa w pełni offline: model językowy z Ollamy, rozmowa w JetBrains IDE przez ACP (wtyczka Air).

BEST Hacking League 2026, tor AI (JetBrains).

**Dokumentacja dla zespołu i agentów:**
- [PROJEKT.md](PROJEKT.md): problem, pomysł, decyzje, scenariusz demo, pakiety pracy.
- [ARCHITEKTURA.md](ARCHITEKTURA.md): struktura kodu, formaty danych, API narzędzi, jak dodawać zmiany.
- [DO_ZROBIENIA.md](DO_ZROBIENIA.md): weryfikacja faktów, norm i danych o agregatach przed slajdami.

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

Wymagania: Python 3.12, zalecany [uv](https://docs.astral.sh/uv/) (bez niego skrypt użyje `venv` i `pip`). Skrypt tworzy `.venv`, instaluje `requirements.txt`, sprawdza importy i wypisuje gotowy wpis do `acp.json` z Twoimi ścieżkami.

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1 -Test   # -Test uruchamia też test_smoke.py
.venv\Scripts\python.exe simulator.py reset
.venv\Scripts\streamlit.exe run dashboard.py
```

**macOS / Linux:**
```bash
bash setup.sh --test
.venv/bin/python simulator.py reset
.venv/bin/streamlit run dashboard.py
```

`test_smoke.py` działa bez Ollamy i bez IDE. Agent z prawdziwym modelem potrzebuje [Ollamy](https://ollama.com/download) (osobna instalacja) i `ollama pull qwen3:14b`.

Podłączenie do JetBrains IDE: wpis wypisany przez skrypt wklej do `~/.jetbrains/acp.json` (wzór: `acp.json.example`) i wybierz agenta „Wyspa Energetyczna” w Air. Na Windows `command` wskazuje `.venv\Scripts\python.exe`.

Edytor: PyCharm i VS Code same wykrywają `.venv` w katalogu repo. `pyrightconfig.json` wskazuje go też Pylance/Pyright.

## Scenariusz demo

1. `simulator.py reset`: 9. godzina blackoutu, 1300 l paliwa, dostawa za 12–16 h.
2. `simulator.py wypadek`: wypadek masowy, 4 pacjentów na OIOM, 14 na SOR, 2 sale operacyjne.
3. W Air: „Wypadek masowy, przyjmujemy 20 osób. Co odcinamy?”. Agent liczy: paliwa na ok. 9,5 h, szansa dotrwania do dostawy bliska zera. Proponuje odciąć obwody priorytetu 3 (pralnia, klimatyzacja, windy, rezonans) z checklistą, a o zabiegi planowe, kuchnię i sterylizację pyta lekarza.
4. „Zrobione.” → diff `grid_config.yaml` i okno zgody w IDE → zapis, kopia zapasowa, wpis w czarnej skrzynce. Panel obok zmienia kolory.
5. (opcjonalnie) „Przyjechało 2000 l” → `propose_restore` mówi, co można z powrotem włączyć.

Drugi scenariusz (README, nie na scenie): `simulator.py awaria_B`, czyli pada agregat B i trzeba natychmiast zejść z obciążeniem.

## Zbiór danych

Dane są syntetyczne, zbudowane z publicznych źródeł:

- **Profil obciążenia szpitala:** DOE „Commercial and Residential Hourly Load Profiles for all TMY3 Locations” (typ budynku Hospital), [data.gov](https://catalog.data.gov/dataset/commercial-and-residential-hourly-load-profiles-for-all-tmy3-locations-in-the-united-state-bbc75). Zbiór jest oznaczony jako zastąpiony przez „End-Use Load Profiles for the U.S. Building Stock” i ma znane błędy opisane w dokumentacji. Używamy go tylko do kształtu dobowej zmienności obciążenia (`forecast.py`, plik `data/hospital_load_profile.csv`: kolumny `hour`, `load_kw`). DO UZUPEŁNIENIA: wyciąg pliku i wersja.
- **Spalanie agregatu:** karta katalogowa producenta (spalanie przy 25/50/75/100% obciążenia). DO UZUPEŁNIENIA: model i link; obecne wartości w `grid_config.yaml` są orientacyjne.
- **Moce urządzeń i obwodów:** specyfikacje producentów, wartości przykładowe.
- **Priorytety i procedury:** przykładowa konfiguracja zespołu, oparta na praktykach z Ukrainy, Gazy i Libanu oraz raporcie NIK P/25/057. Każdy szpital wpisuje własne.

## Struktura

| Plik | Co robi |
|---|---|
| `agent.py` | Serwer ACP (stdio), pętla model ↔ narzędzia, diff i prośba o zgodę |
| `tools.py` | Wszystkie obliczenia i dostęp do danych |
| `forecast.py` | Mnożnik obciążenia według godziny doby (do zamiany na model scikit-learn) |
| `montecarlo.py` | Szansa dotrwania do dostawy (10 000 losowań) |
| `simulator.py` | Scenariusze i upływ czasu zamiast prawdziwych czujników |
| `dashboard.py` | Panel z suwakami „co jeśli” |
| `grid_config.yaml` | Rejestr obwodów po piętrach, priorytety, agregaty |
| `PROCEDURY_SIECIOWE.md` | Procedury z numerami §, cytowane przez agenta |
| `test_smoke.py` | Test bez Ollamy i IDE |

## Rozwój

- Odczyt na żywo ze sterowników agregatów i analizatorów po Modbus (tylko odczyt).
- Model scikit-learn do prognozy obciążenia i jego błąd w Monte Carlo.
- Optymalizator harmonogramu (`scipy.optimize.milp`): rotacja obwodów w czasie, wyłączenie jednego z agregatów, gdy oba pracują przy niskim obciążeniu.
- Termometry lodówek z lekami: czas do przekroczenia 8°C dla lekarza.
- Osobny, energooszczędny węzeł awaryjny poza główną serwerownią.
