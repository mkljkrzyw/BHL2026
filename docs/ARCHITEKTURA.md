# Architektura kodu — Blackout Pilot

Opis stanu kodu na 5.12.2026 (szkielet v0.1). Dla ludzi i dla agentów AI, którzy pracują nad osobnymi częściami. Dlaczego projekt istnieje i co ustaliliśmy, opisuje [PROJEKT.md](PROJEKT.md). Ten plik mówi, **jak kod jest zbudowany i jak go zmieniać, żeby niczego nie zepsuć**.

## 1. Mapa w jednym zdaniu

Operator pisze w JetBrains IDE (Air). IDE rozmawia z `agent.py` przez ACP po stdio. `agent.py` pyta lokalny model (Ollama). Model wybiera narzędzia z `tools.py`, a te czytają `grid_config.yaml`, `telemetry.db` i `PROCEDURY_SIECIOWE.md` i liczą wszystko deterministycznie. Zmiany w `grid_config.yaml` przechodzą wyłącznie przez diff i zgodę operatora.

```
JetBrains IDE (Air)
      │  ACP: JSON-RPC po stdin/stdout
      ▼
agent.py ──────────────► Ollama (qwen3:14b, localhost:11434)
  │  wywołuje narzędzia
  ▼
tools.py ──► forecast.py   (mnożnik obciążenia wg godziny doby)
  │     └──► montecarlo.py (szansa dotrwania do dostawy)
  │
  ├── czyta/zapisuje: data/grid_config.yaml      (rejestr obwodów, agregaty)
  ├── czyta/zapisuje: runtime/telemetry.db       (scenariusz: paliwo, pacjenci, czas)
  ├── czyta:          data/PROCEDURY_SIECIOWE.md (paragrafy §)
  └── dopisuje:       runtime/blackbox.jsonl, runtime/backups/

simulator.py ──► telemetry.db   (upływ czasu, zużycie paliwa, zdarzenia)
dashboard.py ──► tools.py + blackbox.jsonl (panel na żywo co 2 s, suwaki „co jeśli”, bez LLM)
```

## 2. Pliki

Katalogi: `src/` to kod (moduły importują się po nazwie, bo Python dodaje katalog uruchamianego skryptu do ścieżki; `acp.json` wskazuje `src/agent.py`), `tests/` to test dymny, `data/` to dane szpitala, które agent czyta i zmienia, `runtime/` to pliki generowane w trakcie pracy (poza gitem), a `docs/` to dokumentacja. Ścieżki są zdefiniowane tylko w `tools.py` (`CONFIG`, `PROCEDURES`, `DB`, `BLACKBOX`, `BACKUPS`); inne moduły biorą je stamtąd.

| Plik | Rola | Kto go importuje |
|---|---|---|
| `src/agent.py` | Serwer ACP, pętla model ↔ narzędzia, diff i prośba o zgodę | uruchamiany przez IDE |
| `src/tools.py` | Wszystkie obliczenia i dostęp do danych | `agent.py`, `simulator.py`, `dashboard.py`, `test_smoke.py` |
| `src/forecast.py` | Profil dobowy obciążenia (mnożnik 0–23 h) | `src/tools.py` |
| `src/montecarlo.py` | Losowania: czas dostawy × spalanie | `src/tools.py` |
| `src/simulator.py` | CLI scenariuszy i pętla czasu | uruchamiany ręcznie |
| `src/dashboard.py` | Panel na żywo (Streamlit): odświeża się co 2 s, suwaki „co jeśli” | `streamlit run` |
| `data/grid_config.yaml` | Dane szpitala: agregaty, paliwo, piętra, obwody | `src/tools.py` |
| `data/PROCEDURY_SIECIOWE.md` | Procedury z numerami §1.1… | `tools.search_procedures` |
| `tests/test_smoke.py` | Test bez Ollamy i bez IDE | uruchamiany ręcznie |
| `acp.json.example` | Wzór `~/.jetbrains/acp.json` | człowiek |
| `requirements.txt` | Zależności Pythona (wersje sprawdzone testem) | `setup.ps1`, `setup.sh` |
| `setup.ps1`, `setup.sh` | Tworzą `.venv`, instalują pakiety, wypisują wpis do `acp.json` | człowiek |
| `pyrightconfig.json` | Wskazuje edytorowi `.venv` | Pylance / Pyright |
| `docs/PROJEKT.md`, `docs/ARCHITEKTURA.md`, `docs/DO_ZROBIENIA.md` | Pomysł i decyzje, budowa kodu, weryfikacja faktów | ludzie i asystenci AI |
| `docs/research/` | Raporty ze źródłami do slajdów i README | ludzie |
| `docs/weryfikacja/` | Wyniki weryfikacji faktów i obliczeń | ludzie |

Pliki generowane (w `.gitignore`): `runtime/` (`telemetry.db`, `blackbox.jsonl`, `backups/`; katalog tworzy `tools.py` przy imporcie) oraz `.venv/`.

## 3. Dane

### 3.1 `grid_config.yaml`

Struktura:

```yaml
szpital:
  bezpieczne_obciazenie_agregatu_pct: 80   # limit używany w calc_balance
  minimalne_obciazenie_agregatu_pct: 30    # propose_shedding nie schodzi niżej
agregaty:                                  # lista; obciążenie dzielone RÓWNO między sprawne
  - {id: A, moc_kw: 400, sprawny: true, spalanie_l_h: {25: 33.4, 50: 55.3, 75: 77.9, 100: 103.7}}
paliwo: {zbiornik_l: 4000}
obciazenie_na_pacjenta_kw: {OIOM: 1.2, SOR: 0.4, blok_operacyjny_sala: 8.0}
pietra:
  - pietro: 0
    rozdzielnia: RG-0
    obwody:
      - {id: P0-PRALNIA, nazwa: "...", oddzial: pralnia, kw: 35, priorytet: 3, waga: 1,
         decyzja_lekarza: false, wylacznik: Q0.4, stan: ON}
```

Pola obwodu:

| Pole | Znaczenie |
|---|---|
| `id` | Unikalny, format `P<piętro>-<NAZWA>`. Model używa go w argumentach narzędzi |
| `kw` | Stały pobór mocy obwodu |
| `priorytet` | 1 = nie odcinać, 2 = tylko po decyzji lekarza, 3 = odcinać najpierw |
| `waga` | Kolejność wewnątrz poziomu: niższa = odcinany wcześniej, przywracany później |
| `decyzja_lekarza` | `true` → agent nie odcina sam, tylko pyta lekarza |
| `wylacznik` | Oznaczenie w rozdzielni, trafia do checklisty |
| `stan` | `ON` / `OFF`. **Jedyne pole, które agent zmienia** |

Stan bazowy: 18 obwodów, 407,3 kW średniego poboru, 2 agregaty po 400 kW. `kw` to średni pobór w pracy; chwilowe obciążenie to `kw` × profil dobowy (0,79–1,48, szczyt o 11:00).

**Trzy pułapki:**
1. YAML czyta `ON`/`OFF` jako `True`/`False`. `tools.all_circuits()` normalizuje to do tekstu. Nie czytaj `c["stan"]` z surowego YAML-a, zawsze używaj `all_circuits()`.
2. `tools.build_state_change()` zmienia `stan` wyrażeniem regularnym na tekście pliku, żeby diff był czysty (jedna linia na obwód). **Każdy obwód musi zostać w jednej linii w formacie `{id: X, ..., stan: ON}`**, a `stan` musi być ostatnim polem. Inaczej zapis zgłosi błąd „Nie znaleziono obwodu”.
3. Spalanie pochodzi z karty Caterpillar C15 500 kVA, moce obwodów z kart producentów i wskaźników NREL ComStock. Źródło każdej wartości jest w komentarzu w YAML i w README (sekcja „Zbiór danych”).

### 3.2 `telemetry.db` (SQLite)

| Tabela | Kolumny | Zawartość |
|---|---|---|
| `scenario` | `key TEXT PK, value REAL` | Bieżący stan świata (patrz niżej) |
| `telemetry` | `ts REAL, data TEXT` | Historia: JSON z `get_status()` co tick symulatora |

Klucze `scenario` (domyślne w `tools.DEFAULT_SCENARIO`):

| Klucz | Domyślnie | Znaczenie |
|---|---|---|
| `godzina_blackoutu` | 9.0 | Ile godzin trwa blackout |
| `godzina_doby` | 22.0 | Zegar, używany przez prognozę obciążenia |
| `paliwo_l` | 1300 | Paliwo w zbiorniku (czujnik / ręczny wpis) |
| `pacjenci_OIOM`, `pacjenci_SOR`, `sale_blok` | 0 | Dodatkowe obciążenie ponad bazowe |
| `agregat_B_sprawny` | 1 | 0 = agregat B nie pracuje |
| `dostawa_min_h`, `dostawa_max_h` | 12, 16 | Przedział dostawy paliwa od dyżurnego |

Odczyt: `tools.read_scenario()`, zapis: `tools.write_scenario(klucz=wartość)`. Wartości są typu float.

### 3.3 `PROCEDURY_SIECIOWE.md`

Paragrafy muszą mieć format `§<rozdział>.<punkt>. Treść` na początku linii, np. `§3.1. Docelowe obciążenie…`. Tylko takie linie widzi `search_procedures`. Nowa procedura = nowa linia w tym formacie.

### 3.4 `blackbox.jsonl`

Jedna linia JSON na zdarzenie, tylko dopisywanie. Pola: `czas`, `zdarzenie` i dane zdarzenia. Typy zdarzeń: `wiadomosc_operatora`, `narzedzie`, `odpowiedz_agenta`, `zmiana_stanu_rozdzielni`, `odrzucono_zmiane`, `zdarzenie_symulatora`. Zapis tylko przez `tools.log_blackbox()`.

## 4. `tools.py` — API narzędzi

Każde narzędzie zwraca `dict` z polem `zrodlo`, żeby model mógł zacytować źródło liczby. Narzędzia nie wołają modelu i nie piszą na stdout.

| Funkcja | Wejście | Zwraca (najważniejsze pola) |
|---|---|---|
| `get_status()` | — | `paliwo_l`, `obciazenie_calkowite_kw` (pełny pobór), `obciazenie_teraz_kw` (× profil dobowy), `moc_agregatow_kw`, `przeciazenie_kw`, `agregaty[]` (stan **teraz**: kW, %, l/h, `przeciazony`), `czas_do_konca_paliwa_h`, `czas_ogranicza`, `dostawa_paliwa_h`, `pietra{}`, `uwaga` |
| `calc_balance(off_circuits)` | lista ID do odcięcia (wariant) | `obciazenie_kw` (pełny pobór), `limit_bezpieczny_kw`, `nadwyzka_ponad_limit_kw`, `moc_agregatow_kw`, `przeciazenie_kw`, `agregaty[]`, `czas_do_konca_paliwa_h`, `czas_ogranicza`, `dotrwamy_do_dostawy_min/max`, `uwaga` |
| `propose_shedding(target_runtime_h)` | cel w h (domyślnie `dostawa_max_h`) | `odciac_bez_zgody_lekarza[]`, `wymaga_decyzji_lekarza[]` z pytaniem, `checklista_rozdzielnia[]`, `bilans_po_planie`, `cel_osiagniety`, `przeciazenie_przed_planem_kw`, `uwaga` (przy przeciążeniu zaczyna się od „PILNE”) |
| `propose_restore(fuel_added_l)` | litry z dostawy | `mozna_zalaczyc[]`, `checklista_rozdzielnia[]`, `czas_do_konca_paliwa_po_h` |
| `risk_until_delivery(off_circuits)` | wariant | `szansa_dotrwania_pct`, `czas_pracy_p10_p50_p90_h`, `czas_nominalny_h`, `czas_ogranicza`, `przeciazenie_kw`, `uwaga` |
| `search_procedures(query)` | tekst | `wyniki[]`: `paragraf`, `tresc`, `cytat` |
| `build_state_change(ids, state)` | ID, `ON`/`OFF` | `(ścieżka, stary_tekst, nowy_tekst)`, bez zapisu |
| `apply_state_change(new_text, reason, ids, state)` | — | kopia do `backups/`, zapis pliku, wpis w czarnej skrzynce |

`uwaga` jest `null`, gdy wszystko w porządku. Przy przeciążeniu teraz zawiera „PRZECIĄŻENIE: …” z liczbą kW do natychmiastowego odcięcia, a gdy przeciążenie nadejdzie przed końcem paliwa: „PRZECIĄŻENIE ZA X h (ok. HH:MM): …” z liczbą kW do odcięcia przed tą godziną. `przeciazenie_kw` to brak mocy teraz (0, jeśli agregaty jeszcze dają radę).

Funkcja pomocnicza `overload_now_and_peak(cfg, sc, kW)` zwraca `{"teraz_kw", "szczyt_kw"}`: brak mocy teraz i w szczycie najbliższej doby.

Funkcje pomocnicze (nie są narzędziami modelu): `load_config`, `all_circuits`, `read_scenario`, `write_scenario`, `log_blackbox`, `patient_load_kw`, `total_load_kw`, `running_generators`, `burn_rate_l_h`, `capacity_kw`, `overload_kw`, `overload_now_and_peak`, `load_at_hour`, `generator_state`, `runtime_detail`, `runtime_hours`.

**Model obliczeń:**
- Obciążenie średnie (`obciazenie_calkowite_kw`, `obciazenie_kw`) = suma `kw` obwodów `ON` + pacjenci × stawki z `obciazenie_na_pacjenta_kw`. Na nim liczymy limit 80% i warianty w `calc_balance`.
- Obciążenie teraz (`load_at_hour`) = obwody × `forecast.load_multiplier(godzina)` + pacjenci bez mnożnika. Na nim liczymy spalanie i stan agregatów w `get_status` (i ubytek paliwa w `simulator.py run`), więc panel, symulator i prognoza czasu pracy mówią o tym samym obciążeniu.
- Obciążenie dzielone równo między pracujące agregaty.
- Spalanie agregatu = interpolacja liniowa krzywej `spalanie_l_h` po % obciążenia. Poniżej 25% przyjmujemy wartość dla 25% (ostrożnie). Powyżej 100% krzywa jest przedłużana nachyleniem ostatniego odcinka, a nie ucinana na ostatnim punkcie.
- **Przeciążenie (#16):** agregat nie da więcej niż 100% `moc_kw`. Sprawdzamy to na obciążeniu **chwilowym** (z profilem dobowym), bo `kw` to średnia. `overload_now_and_peak` zwraca brakujące kW teraz i w szczycie najbliższej doby.
  - Przeciążenie teraz: `przeciazenie_kw` > 0, czas pracy 0 h, szansa 0%, `uwaga` „PRZECIĄŻENIE: … odciąć co najmniej X kW”, plan zaczyna się od „PILNE: agregaty są przeciążone”.
  - Przeciążenie za kilka godzin (rano obciążenie rośnie): `przeciazenie_kw` = 0, ale `czas_ogranicza` = `przeciazenie`, czas pracy kończy się o tej godzinie, `uwaga` „PRZECIĄŻENIE ZA X h (ok. HH:MM) … odciąć co najmniej Y kW przed tą godziną”, plan zaczyna się od „PILNE: za X h …”.
  - `obciazenie_pct` powyżej 100 nadal jest zwracane jako zapotrzebowanie, którego agregaty nie pokryją.
- `runtime_detail` symuluje krokami po 15 min i zwraca `czas_h` oraz `ogranicza`: `paliwo`, `przeciazenie`, `brak_agregatow`, `horyzont_14_dni`. `runtime_hours` zwraca sam czas.
- Przykład: wypadek + awaria B o 22:00 → 437,1 kW średnio na jeden agregat 400 kW. Teraz 365,6 kW (91%), więc agregat jeszcze daje radę, ale o 7:00 profil dobowy podnosi obciążenie ponad 400 kW: czas 9 h, szansa 0%. O 11:00 (szczyt) brakowałoby 231 kW od razu.
- `propose_shedding` to dobór zachłanny: obwody `ON` z priorytetem 2–3, posortowane po `(-priorytet, waga)`. Dodaje kolejne, aż obciążenie ≤ limit i czas ≥ cel. Pomija obwody, po których odcięciu agregat spadłby poniżej minimum. Obwody z `decyzja_lekarza` trafiają do osobnej listy i **nie** do checklisty.

## 5. `agent.py` — ACP i pętla modelu

- Biblioteka: `agent-client-protocol` 1.1 (import `acp`), `acp.run_agent(BlackoutPilotAgent())`.
- Zaimplementowane metody ACP: `initialize`, `new_session`, `prompt`, `cancel`. Brak `load_session` i trybów.
- `prompt()`: dokleja wiadomość do historii sesji (w pamięci, `self.sessions[sid]`), potem do `MAX_STEPS = 8` razy: `llm_chat(history)` → jeśli są `tool_calls`, uruchamia narzędzia i dokleja wyniki jako `role: tool`. Jeśli ich nie ma, wysyła tekst do IDE i kończy.
- Każde narzędzie w IDE to `ToolCallStart` (`in_progress`), a potem `ToolCallProgress` (`completed`/`failed`) z wynikiem JSON w treści.
- `commit_switching`: buduje diff przez `tools.build_state_change`, wysyła `request_permission` z `FileEditToolCallContent` (ścieżka, stary i nowy tekst) i opcjami Zatwierdź/Odrzuć. Zapisuje tylko po `approve`.
- Model: zmienna środowiskowa `BLACKOUT_PILOT_MODEL`, domyślnie `qwen3:14b`. `think=False`, `temperature=0.1`.
- Prompt systemowy: `SYSTEM_PROMPT`. Zasady cytowania, kolejność narzędzi, zakaz odcinania obwodów lekarskich, zapis stanu dopiero po „zrobione”.

**Bezwzględne:** stdout należy do protokołu ACP. Żadnego `print()` w `agent.py` ani w modułach, które importuje (`tools`, `forecast`, `montecarlo`). Logi przez `logging` na stderr.

### Jak dodać nowe narzędzie

1. Napisz funkcję w `tools.py`. Zwraca `dict` z polem `zrodlo`, nie pisze na stdout.
2. Dopisz krotkę do `TOOL_SPECS` w `agent.py`: `(nazwa, opis_dla_modelu, właściwości_parametrów)`. Opis pisz po polsku, krótko, tak żeby model wiedział, kiedy go użyć.
3. Jeśli parametr jest wymagany, dopisz nazwę narzędzia do warunku `required` w `OLLAMA_TOOLS`.
4. Opcjonalnie dodaj ikonę w `TOOL_KIND` (`read`, `search`, `edit`, `think`…).
5. Jeśli narzędzie zmienia pliki, musi iść przez `request_permission` jak `commit_switching`.
6. Dopisz krok do `SCRIPT` w `test_smoke.py` i uruchom test.

## 6. `simulator.py`, `dashboard.py`, `forecast.py`, `montecarlo.py`

- **simulator.py:** `reset` (domyślny scenariusz), `wypadek` (+4 OIOM, +14 SOR, 2 sale), `awaria_B`, `run` (co 2 s: −paliwo według spalania „teraz” z `get_status`, +2 min czasu symulacji, zapis do `telemetry`, ostrzeżenie przy przeciążeniu). Logi na stderr.
- **dashboard.py:** panel na żywo dla jury, ustawiany obok Air. Nie woła LLM (D11).
  - Odświeżanie: funkcja `panel_na_zywo()` z `@st.fragment(run_every=2)` co 2 s czyta dane przez `tools` (`load_config`, `get_status`, `risk_until_delivery` dwa razy: teraz i po planie, `propose_shedding`, `calc_balance(plan_ids)` do zapasu mocy po planie) oraz `blackbox.jsonl`. Suwaki są w pasku bocznym po lewej (domyślnie otwarty, stoi w miejscu przy przewijaniu). Pasek jest poza fragmentem i przelicza się tylko po ruchu suwaka albo odświeżeniu strony.
  - Zapis: jedyny zapis to `tools.write_scenario()` w `zapisz_suwak()`. Woła ją `on_change`, czyli tylko wtedy, gdy człowiek ruszy suwak, i zapisuje tylko ruszony klucz. Panel nigdy nie zapisuje `grid_config.yaml` ani `blackbox.jsonl`.
  - Kolory: kolor klocka obwodu wynika z danych (`kategoria_obwodu()`): `decyzja_lekarza` → żółty, `priorytet: 3` → niebieski, `oddzial: technika` → zielony, reszta → pomarańczowy. OFF to przerywana ramka, czerwony numer na klocku to krok planu. Liczby i paski są czerwone, żółte albo zielone względem okna dostawy i `bezpieczne_obciazenie_agregatu_pct`; czerwony pasek alarmu pojawia się przy awarii albo przeciążeniu agregatu.
  - Rysowanie: sekcje to HTML przez `st.html()`, style w stałej `CSS`. `st.html` wycina SVG, więc grafiki (zbiornik, kółko szansy, paski) robimy w CSS. Ikony to emoji i `:material/…:` ze Streamlita: panel działa bez internetu.
  - Odporność: błąd odczytu (np. plik w trakcie zapisu) daje szary napis i ponowną próbę za 2 s. Uszkodzone linijki czarnej skrzynki są pomijane. Pola, które mogą dojść (`get_status()["alarm"]`, `get_status()["uwaga"]`, `get_status()["czas_ogranicza"]`, dodatkowe pola `propose_shedding()`), panel czyta przez `.get()` i pokazuje, gdy są: `alarm` i `uwaga` w czerwonym pasku alarmu, `czas_ogranicza` w podpisie karty zbiornika (np. „agregaty wytrzymają … · ogranicza: przeciążenie, nie paliwo”).
  - Czarna skrzynka: słownik `OPISY_NARZEDZI` zamienia wynik narzędzia na zdanie. Nowe narzędzie w `agent.py` to jedna nowa linijka w tym słowniku, bez niej panel pokaże samą nazwę.
  - Przeciążenie: paski agregatów pokazują obciążenie „teraz” z `get_status()["agregaty"]` (z profilem dobowym). Karta zbiornika ma pod godzinami linijkę „teraz X kW z Y kW mocy agregatów” (`obciazenie_teraz_kw`, `moc_agregatow_kw`). Uwaga planu zaczynająca się od „PILNE” jest czerwona.
- **forecast.py:** `load_multiplier(godzina)`. Jeśli istnieje `data/hospital_load_profile.csv` (kolumny `hour`, `load_kw`), liczy średnią z pliku, w przeciwnym razie używa wbudowanego profilu `_FALLBACK`. Zamiana na model scikit-learn nie może zmienić sygnatury `load_multiplier(hour) -> float` (średnia ≈ 1.0).
- **montecarlo.py:** `chance_fuel_lasts(runtime_h, dmin, dmax)`. 10 000 losowań: dostawa ~ U(dmin, dmax), spalanie ~ U(1, 1,05) (tolerancja +5% z karty producenta), stałe ziarno 42. Błąd prognozy ML dojdzie tutaj jako trzecie źródło niepewności.

## 7. Uruchamianie i testy

```bash
bash setup.sh                     # Windows: powershell -ExecutionPolicy Bypass -File setup.ps1
.venv/bin/python src/simulator.py reset && .venv/bin/python src/simulator.py wypadek
.venv/bin/python tests/test_smoke.py
.venv/bin/streamlit run src/dashboard.py
ollama pull qwen3:14b
```

Na Windows zamiast `.venv/bin/python` jest `.venv\Scripts\python.exe` (i `.venv\Scripts\streamlit.exe`).

Pliki czytamy i zapisujemy zawsze z `encoding="utf-8"`. Bez tego Windows używa cp1250 i polskie znaki w `grid_config.yaml` psują odczyt.

`test_smoke.py` sprawdza:
- narzędzia na scenariuszu wypadku;
- przeciążenie (`test_overload`): krzywa spalania powyżej 100%, agregaty w `get_status` przy obciążeniu „teraz”; awaria B o 22:00 → przeciążenie rano, szansa 0%, uwaga „PRZECIĄŻENIE ZA”, plan „PILNE” bez przeciążenia; awaria B o 11:00 → przeciążenie od razu, czas 0 h (potem przywraca B i 22:00);
- zgodę lekarza klikaną w IDE (`test_doctor_consent`);
- pełny przebieg agenta ze skryptowanym „modelem”, w tym diff i prośbę o zgodę (na kopii `grid_config.yaml`, przywracanej po teście);
- odpowiedź na `initialize` po stdio.

Uruchom go przed każdym commitem.

Oczekiwane liczby dla `reset` + `wypadek` (zmiana danych je zmieni):

| Stan | Czas do końca paliwa | Szansa dotrwania (dostawa 12–16 h) |
|---|---|---|
| Po wypadku (445,8 kW średnio, 373,7 kW o 22:00) | ok. 11,8 h | ok. 0% |
| Po odcięciu priorytetu 3 bez lekarza (7 obwodów, 301,1 kW) | ok. 14,6 h | ok. 58% |
| Plus zgoda lekarza na zabiegi planowe (261,2 kW) | ok. 15,9 h | ok. 87% |
| Plan `propose_shedding`: plus zgoda lekarza na dializę (242,8 kW) | ok. 16,6 h | ok. 99% |

Oczekiwane liczby dla `reset` + `wypadek` + `awaria_B` (jeden agregat 400 kW, godzina 22:00):

| Stan | Czas | Szansa dotrwania |
|---|---|---|
| Po awarii B (agregat A teraz 93%) | 9 h, potem przeciążenie o 7:00 | 0% |
| Po odcięciu priorytetu 3 (7 obwodów, 301,1 kW, agregat A 75%) | 12 h, potem przeciążenie o 10:00 | ok. 0% |
| Plan `propose_shedding` (+ planowe za zgodą lekarza, 261,2 kW, agregat A 65%) | ok. 18,1 h (paliwo) | ok. 100% |

## 8. Czego nie zostało sprawdzone

- Agent z prawdziwym modelem (Ollama nie była zainstalowana przy tworzeniu szkieletu).
- Wyświetlanie diffu i okna zgody w Air. ACP przewiduje to w protokole, ale trzeba to zobaczyć w IDE.
- Czy `qwen3:14b` wywołuje narzędzia w dobrej kolejności. Jeśli nie, trzeba poprawić `SYSTEM_PROMPT` i opisy w `TOOL_SPECS`.

## 9. Zasady pracy równoległej

- Jeden plik ma jednego właściciela w danym czasie (patrz pakiety w [PROJEKT.md](PROJEKT.md#8-pakiety-pracy)).
- Nie zmieniaj sygnatur funkcji z tabeli w sekcji 4 bez uzgodnienia, bo używa ich agent i panel.
- Nowe pola w `grid_config.yaml` dodawaj tak, żeby stare działały: domyślna wartość w kodzie przez `.get()`.
- Przed commitem: `test_smoke.py` musi przejść.
