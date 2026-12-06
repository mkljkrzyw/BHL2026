# Skąd się biorą liczby z demo (9,53 h → 12,67 h → 16,19 h; 0% → 20,5% → 92%)

Ten dokument rozpisuje każdą liczbę ze sceny demo („wypadek masowy w 9. godzinie blackoutu”) i pokazuje:
- z jakiego pliku pochodzi dana wejściowa;
- który fragment kodu ją liczy;
- jak to policzyć ręcznie;
- jaką komendą to sprawdzić.

Stan kodu: gałąź `MatiG` po przeniesieniu plików do `src/`, `data/`, `tests/`, `runtime/` (6.12.2026). Numery linii w nawiasach dotyczą tej wersji. Obliczenia w `src/tools.py` są takie same jak przed przeniesieniem; zmieniły się tylko ścieżki do plików.

Jak czytać:
- **sekcja 2** to cała mapa: co uruchamia co, w którym pliku i funkcji, kto czyta i zapisuje które pliki;
- **sekcje 3–8** to rachunki liczba po liczbie;
- **sekcja 9** to niezależne sprawdzenie;
- **sekcja 10** to lista tego, co niepewne.

## 0. Najważniejsze w trzech zdaniach

1. **Model językowy niczego nie liczy.** Dostaje gotowe liczby w JSON-ie od funkcji Pythona z `tools.py` i najwyżej je przepisuje.
2. **Obliczenia w `tools.py` są poprawne.** Przeliczyliśmy je niezależnym kodem (sekcja 9) i wyniki się zgadzają.
3. **Dane wejściowe są przykładowe:** moce obwodów, krzywa spalania, kW na pacjenta i profil dobowy. Liczby demo są więc dobrze policzone, ale opisują szpital przykładowy, nie prawdziwy (sekcja 10).

## 1. Jak uruchomić komendy z tego pliku

Wszystkie komendy uruchamiasz w katalogu `BHL2026` (macOS/Linux). Liczą na **kopii** repo w `/tmp/wyspa-kopia`, więc nie ruszają Twojego `telemetry.db` ani otwartego panelu.

Krok 1: zrób kopię i ustaw scenariusz demo (reset + wypadek):

```bash
rm -rf /tmp/wyspa-kopia && mkdir /tmp/wyspa-kopia && cp -R src data /tmp/wyspa-kopia/ && .venv/bin/python -c "import sys; sys.path.insert(0, '/tmp/wyspa-kopia/src'); import simulator; simulator.reset(); simulator.event('wypadek')" > /dev/null && echo gotowe
```

Kopia bierze `src/` i `data/` z Twojego katalogu, czyli dokładnie to, co masz teraz na dysku, także niezacommitowane zmiany. `runtime/` z bazą powstaje w kopii sam przy pierwszym imporcie `tools`.

Każda następna komenda zaczyna się od `sys.path.insert(0, '/tmp/wyspa-kopia/src')`, czyli importuje `tools.py` z kopii i czyta jej pliki.

## 2. Mapa całości: co uruchamia co (plik → funkcja → linia)

Ta sekcja odpowiada na pytanie „co się dzieje, gdy wpisuję zdanie w Air”. Wszystkie numery linii dotyczą obecnych plików w `src/`.

### 2.1. Pliki i ich role

| Plik | Rola | Kto go używa |
|---|---|---|
| `src/agent.py` | Agent ACP: rozmowa z Air, pętla z modelem, okno zgody na zmianę | uruchamia go Air |
| `src/tools.py` | **Wszystkie obliczenia** i dostęp do plików danych | `agent.py`, `dashboard.py`, `simulator.py`, test |
| `src/forecast.py` | Profil dobowy obciążenia (mnożnik na godzinę) | `tools.runtime_hours` |
| `src/montecarlo.py` | Szansa dotrwania do dostawy (10 000 losowań) | `tools.risk_until_delivery` |
| `src/simulator.py` | Ustawia scenariusz (reset, wypadek, awaria B), opcjonalnie „spala” paliwo w czasie | człowiek z terminala |
| `src/dashboard.py` | Panel Streamlit: suwaki i wykresy; **nie używa modelu** | człowiek w przeglądarce |
| `data/grid_config.yaml` | Rejestr szpitala: agregaty, krzywa spalania, 18 obwodów ze stanem ON/OFF | czyta `tools.load_config` (l. 46), zapisuje `tools.apply_state_change` (l. 317) |
| `data/PROCEDURY_SIECIOWE.md` | Procedury z numerami § | czyta `tools.search_procedures` (l. 286) |
| `runtime/telemetry.db` | SQLite: scenariusz (paliwo, godzina, pacjenci, dostawa) | czyta `tools.read_scenario` (l. 67), zapisuje `tools.write_scenario` (l. 73) |
| `runtime/blackbox.jsonl` | Czarna skrzynka: jedna linia JSON na zdarzenie | dopisuje `tools.log_blackbox` (l. 80), czyta panel (`dashboard.py` l. 65) |
| `runtime/backups/` | Kopia `grid_config.yaml` przed każdą zmianą stanu | `tools.apply_state_change` (l. 318–320) |

Ścieżki do tych plików są zdefiniowane w jednym miejscu: `src/tools.py` l. 22–29 (`CONFIG`, `PROCEDURES`, `DB`, `BLACKBOX`, `BACKUPS`). `runtime/` tworzy się sam przy imporcie `tools` (l. 29).

### 2.2. Start: Air uruchamia agenta

1. Air czyta `~/.jetbrains/acp.json` (wzór: `acp.json.example`) i odpala `.venv/bin/python src/agent.py`.
2. `agent.py` l. 208: `asyncio.run(main())` → l. 203 `main()` → l. 204 `acp.run_agent(WyspaAgent())`. Od tej chwili agent rozmawia z Air przez stdin/stdout (protokół ACP). Dlatego w `agent.py` i `tools.py` nie wolno używać `print()`: wszystko na stdout trafiłoby do protokołu.
3. Air wywołuje `WyspaAgent.initialize` (l. 108), potem `new_session` (l. 113). Nowa sesja dostaje historię z jedną wiadomością: instrukcją systemową `SYSTEM_PROMPT` (l. 44).

### 2.3. Jedna tura rozmowy: `WyspaAgent.prompt` (`agent.py` l. 125–148)

```
Ty piszesz w Air
   │
   ▼
prompt()  l.125   dopisuje Twoją wiadomość do history (l.128) i do czarnej skrzynki (l.129)
   │
   └─► pętla do MAX_STEPS = 8 razy (l.131, stała w l.42)
         │
         ├─► llm_chat(history)  l.86–93
         │     AsyncClient().chat(model="qwen3:14b", messages=history, tools=OLLAMA_TOOLS, temperature 0.1)  l.89
         │     model widzi tylko: instrukcję systemową, Twoje wiadomości, wyniki narzędzi
         │     i listę 7 narzędzi z opisami (TOOL_SPECS l.58 → OLLAMA_TOOLS l.76)
         │
         ├─ model NIE chce narzędzia → say() l.140 wysyła jego tekst do Air, wpis do czarnej skrzynki l.141, koniec tury
         │
         └─ model chce narzędzia → dla każdego wywołania:
               run_tool(name, args)  l.150
                 ├─ Air dostaje „tool_call in_progress” (l.152)
                 ├─ name == "commit_switching" → self.commit_switching(...)  l.156–157  (zob. 2.5)
                 ├─ każde inne → getattr(tools, name)(**args)  l.159   ← zwykła funkcja Pythona z tools.py
                 ├─ błąd → wynik {"blad": "..."}  l.161–162
                 ├─ wpis do czarnej skrzynki  l.163
                 └─ Air dostaje wynik jako JSON (l.164–167)
               wynik trafia do history jako wiadomość "tool" (l.145)
               → następny obrót pętli: model czyta wynik i odpowiada albo woła kolejne narzędzie
   │
   └─ po 8 obrotach bez końca: „Przerwano: za dużo kroków narzędzi” (l.147)
```

Tu jest odpowiedź na pytanie „skąd model bierze liczby”: jedyne dane, jakie do niego trafiają, to `history` w l. 89. Liczby pojawiają się w niej wyłącznie jako wyniki funkcji z `tools.py` (l. 145). Model nie czyta plików, nie ma internetu i nie wywołuje niczego poza tymi 7 nazwami.

### 2.4. Co liczy każde narzędzie (`src/tools.py`)

Model może wywołać 7 funkcji. Każda sama czyta `data/grid_config.yaml` i `runtime/telemetry.db`, więc zawsze liczy na aktualnych danych.

**Klocki wspólne** (wołane przez narzędzia, model ich nie widzi):

| Funkcja | Linia | Co robi | Czyta |
|---|---|---|---|
| `load_config()` | 46 | Wczytuje YAML | `data/grid_config.yaml` |
| `all_circuits(cfg)` | 50 | Spłaszcza piętra do listy 18 obwodów, dopisuje piętro i rozdzielnię | — |
| `read_scenario()` | 67 | Scenariusz z bazy nałożony na `DEFAULT_SCENARIO` (l. 31) | `runtime/telemetry.db` |
| `patient_load_kw(cfg, sc)` | 89 | Pacjenci × kW na pacjenta | — |
| `total_load_kw(cfg, sc, off, on)` | 95 | Suma kW obwodów ON (minus `off`, plus `on`) + pacjenci | — |
| `running_generators(cfg, sc)` | 101 | Sprawne agregaty; wyrzuca B, gdy `agregat_B_sprawny = 0` | — |
| `burn_rate_l_h(gen, kW)` | 108 | Spalanie z krzywej, `np.interp` (l. 122); powyżej 100% przedłuża krzywą nachyleniem ostatniego odcinka (l. 119–121) | — |
| `capacity_kw(cfg, sc, pct)` | 125 | Moc pracujących agregatów (domyślnie 100%, z `pct=80` limit bezpieczny) | — |
| `overload_kw(cfg, sc, kW)` | 130 | Ile kW brakuje do 100% mocy pracujących agregatów (0 = brak przeciążenia) | — |
| `load_at_hour(cfg, sc, kW, godzina)` | 135 | Obciążenie „teraz”: obwody × mnożnik dobowy + pacjenci bez mnożnika | `forecast.load_multiplier` |
| `generator_state(cfg, sc, kW)` | 141 | Dzieli obciążenie po równo (l. 145), liczy % i l/h każdego agregatu, `przeciazony` | — |
| `runtime_detail(cfg, sc, kW, fuel)` | 154 | Symulacja co 15 min z mnożnikiem dobowym (l. 174); kończy się, gdy skończy się paliwo albo obciążenie przekroczy moc agregatów (l. 168–169, 175–176). Zwraca czas i `ogranicza` | `load_at_hour` |
| `runtime_hours(cfg, sc, kW, fuel)` | 186 | Sam czas z `runtime_detail` | — |
| `_overload_note(kW)` | 191 | Tekst „PRZECIĄŻENIE: … odciąć co najmniej X kW” albo `None` | — |
| `forecast.load_multiplier(hour)` | `forecast.py` 40 | Mnożnik dla danej godziny | `forecast.hourly_profile` (l. 22) → CSV `data/hospital_load_profile.csv`, a bez niego `_FALLBACK` (l. 17) |
| `montecarlo.chance_fuel_lasts(...)` | `montecarlo.py` 17 | 10 000 losowań dostawy i spalania | — |
| `_checklist(obwody, stan)` | 259 | Zamienia obwody na kroki „rozdzielnia, wyłącznik, WYŁĄCZ…” | — |
| `log_blackbox(zdarzenie, dane)` | 80 | Dopisuje linię do czarnej skrzynki | zapisuje `runtime/blackbox.jsonl` |

**Narzędzia widoczne dla modelu** i ich drzewo wywołań:

```
get_status()                      l.201   „jak jest teraz”
 ├─ load_config() + read_scenario()
 ├─ total_load_kw()  → all_circuits() + patient_load_kw()          → 549,4 kW pełny pobór (obciazenie_calkowite_kw)
 ├─ load_at_hour(549,4, 22:00)  → × mnożnik dobowy 0,90             → 497,1 kW teraz (obciazenie_teraz_kw)
 ├─ generator_state(497,1)  → running_generators() + burn_rate_l_h() → 2 × 62,1%, 2 × 69,7 l/h (stan teraz)
 ├─ overload_kw(549,4)  → 0 kW przy dwóch agregatach (moc 800 kW); przy awarii B 149,4 kW → uwaga „PRZECIĄŻENIE”
 └─ runtime_detail(549,4)  → load_at_hour() co 15 min               → 9,53 h, ogranicza: paliwo

calc_balance(off_circuits)        l.233   „co jeśli odetniemy te obwody”
 ├─ total_load_kw(off=...) → generator_state() (pełny pobór) → runtime_detail()
 └─ limit 80% z grid_config (l.239), nadwyżka ponad limit, przeciążenie, czy dotrwamy do 12 h i do 16 h

propose_shedding(target_runtime_h)   l.266   „co odciąć”
 ├─ cel = dostawa_max_h = 16 h (l.272), kandydaci = obwody ON z priorytetem > 1 (l.273)
 ├─ kolejność: priorytet 3 przed 2, w nim od najniższej wagi (l.274)
 ├─ pętla (l.284): dla każdego kandydata calc_balance(dotychczasowe + ten)
 │    ├─ agregat spadłby poniżej 30% → pomiń (l.289)
 │    ├─ decyzja_lekarza → także na listę pytań do lekarza (l.291)
 │    └─ stop, gdy obciążenie ≤ 80% i czas ≥ 16 h (ok(), l.279)
 ├─ przeciążenie przed planem → uwaga zaczyna się od „PILNE” (l.297–304)
 └─ wynik: odciac_bez_zgody_lekarza, wymaga_decyzji_lekarza, checklista_rozdzielnia (_checklist), bilans_po_planie

risk_until_delivery(off_circuits) l.349   „jaka szansa”
 ├─ total_load_kw(off=...) → runtime_detail()                       → np. 12,67 h
 └─ montecarlo.chance_fuel_lasts(12,67, 12, 16)                     → 20,5%

propose_restore(fuel_added_l)     l.325   „co załączyć po dostawie”
 └─ obwody OFF od priorytetu 2, od największej wagi; dokłada, dopóki obciążenie ≤ 80% i paliwo starcza na 16 h

search_procedures(query)          l.361   „co mówi procedura”
 └─ szuka słów (pierwsze 5 liter) w linijkach „§x.y.” w data/PROCEDURY_SIECIOWE.md

commit_switching(...)             agent.py l.170   jedyne narzędzie, które coś zapisuje (zob. 2.5)
```

### 2.5. Zapis zmiany: `commit_switching` (`agent.py` l. 170–200)

To jedyna droga, którą agent zmienia plik. Model nie pisze do pliku sam.

```
model woła commit_switching(circuit_ids, state, reason)
 │
 ├─ tools.build_state_change(ids, state)   tools.py l.305
 │    czyta data/grid_config.yaml i podmienia regexem „stan: ON” → „stan: OFF” w wierszach podanych ID;
 │    nieznane ID → ValueError (l.313). Zwraca (ścieżka, stary tekst, nowy tekst). Plik jeszcze NIE jest zmieniony.
 │
 ├─ które z obwodów mają decyzja_lekarza (agent.py l.174–175) → od tego zależą przyciski (l.176–180)
 │
 ├─ conn.request_permission(...)           agent.py l.181
 │    Air pokazuje diff grid_config.yaml i przyciski. Agent czeka na kliknięcie.
 │    bez obwodów lekarskich: „Zatwierdź” / „Odrzuć”
 │    z obwodami lekarskimi:  „Zatwierdź bez obwodów lekarskich” (pierwszy, najbezpieczniejszy)
 │                            / „Lekarz zgodził się na …: zatwierdź wszystko” / „Odrzuć”
 │
 ├─ „Zatwierdź” albo zgoda lekarza → tools.apply_state_change(...)   agent.py l.188–192, tools.py l.317
 │    (przy zgodzie lekarza powód dostaje dopisek „zgoda lekarza: …”, l.190–191)
 │    1. kopia: runtime/backups/grid_config.RRRRMMDD-GGMMSS.yaml  (tools.py l.318–320)
 │    2. zapis nowego tekstu do data/grid_config.yaml            (l.321)
 │    3. wpis „zmiana_stanu_rozdzielni” do czarnej skrzynki      (l.322)
 │
 ├─ „bez obwodów lekarskich” → zapis tylko pozostałych obwodów (l.193–198);
 │    gdy zostały same lekarskie: nic nie zapisuje, wynik {"zapisano": false, "powod": "… czeka na zgodę lekarza"}
 │
 └─ „Odrzuć” → wpis „odrzucono_zmiane” (l.199), wynik {"zapisano": false}
```

Po zapisie każde następne `get_status`, `calc_balance` itd. czyta już nowy `grid_config.yaml`, bo każde narzędzie wczytuje plik od nowa (`load_config`, l. 46).

### 2.6. Poza agentem: symulator i panel

Oba importują `tools.py` i liczą tymi samymi funkcjami. Modelu nie używają.

**`src/simulator.py`** (komendy z terminala):
- `reset` (l. 24): czyści tabelę `scenario` i zapisuje `DEFAULT_SCENARIO` (`tools.py` l. 31: 1300 l, 22:00, dostawa 12–16 h, zero dodatkowych pacjentów).
- `wypadek` (l. 30–32): `write_scenario(pacjenci_OIOM=4, pacjenci_SOR=14, sale_blok=2)`.
- `awaria_B` (l. 33–34): `write_scenario(agregat_B_sprawny=0)`.
- `run` (l. 41): co 2 s odejmuje paliwo spalone przez 2 minuty symulacji i przesuwa zegar. Spalanie bierze z `get_status()`, czyli z obciążenia **bez** mnożnika dobowego, a `runtime_hours` liczy **z** mnożnikiem. Symulator zużywa więc paliwo szybciej, niż przewiduje prognoza (zob. sekcja 10, punkt 6).

**`src/dashboard.py`** (`streamlit run src/dashboard.py`):
- l. 16–30: suwaki czytają `read_scenario()`; po zmianie suwaka `write_scenario()` zapisuje do `runtime/telemetry.db` i panel się przeładowuje.
- l. 32–36: `get_status()`, `risk_until_delivery()`, `propose_shedding()` i szansa po planie.
- l. 49–57: kolory obwodów z `load_config()` i `all_circuits()`.
- l. 64–67: ostatnie 20 wpisów z `runtime/blackbox.jsonl`.

Panel i agent dzielą te same pliki. Suwak w panelu zmienia to, co zobaczy agent przy następnym narzędziu, a zatwierdzony diff w Air zmienia kolory w panelu po odświeżeniu.

### 2.7. Przebieg sceny demo, krok po kroku

**Przygotowanie:** `simulator.py reset` i `simulator.py wypadek` → w `runtime/telemetry.db`: 1300 l, 22:00, dostawa 12–16 h, 4 OIOM + 14 SOR + 2 sale.

**Ty:** „Wypadek masowy, 20 osób… Co odcinamy?”
1. `prompt` (l. 125) → `llm_chat` (l. 89). Model odpowiada wywołaniem, typowo `get_status()`.
2. `run_tool` → `tools.get_status()` (l. 152) → 549,4 kW, 2 × 68,7%, 9,53 h (sekcje 4–6). JSON wraca do `history`.
3. Drugi obrót: model woła `propose_shedding()` (l. 205). Pętla dobiera 9 obwodów, wołając `calc_balance` 9 razy (sekcja 7). Wynik: 6 obwodów na checklistę (12,67 h) i 3 pytania do lekarza (razem 16,19 h).
4. Często trzeci obrót: `risk_until_delivery(...)` (l. 276) → Monte Carlo → 0% / 20,5% / 92% (sekcja 8).
5. Model nie woła już narzędzi → `say` (l. 140): tekst planu w Air.

**Ty:** „Zrobione.”
6. Model woła `commit_switching(circuit_ids=[6 obwodów], state="OFF", reason=...)` → `build_state_change` → diff w Air.
7. Klikasz „Zatwierdź” → `apply_state_change` → kopia w `runtime/backups/`, nowy `data/grid_config.yaml`, wpis w czarnej skrzynce.
8. Model dostaje `{"zapisano": true, ...}` i potwierdza. Panel po odświeżeniu pokazuje 6 obwodów OFF.

Każdy z tych kroków zostawia linię w `runtime/blackbox.jsonl`: `wiadomosc_operatora`, `narzedzie` (z argumentami i pełnym wynikiem), `odpowiedz_agenta`, `zmiana_stanu_rozdzielni`. Po demo da się więc odtworzyć, jaką liczbę model dostał i co z nią napisał:

```bash
tail -n 20 runtime/blackbox.jsonl | .venv/bin/python -c "import sys, json; [print(r['czas'], r['zdarzenie'], r.get('nazwa', ''), str(r.get('tekst', r.get('wynik', '')))[:120]) for r in map(json.loads, sys.stdin)]"
```

## 3. Dane wejściowe sceny demo

| Dana | Wartość | Skąd (plik, linia) | Status |
|---|---|---|---|
| Paliwo w zbiorniku | 1300 l | `src/tools.py` l. 34 `DEFAULT_SCENARIO["paliwo_l"]` → `runtime/telemetry.db` | scenariusz demo |
| Godzina na zegarze | 22:00 | `src/tools.py` l. 33 `"godzina_doby": 22.0` | scenariusz demo |
| Dostawa paliwa | za 12–16 h | `src/tools.py` l. 39–40 | scenariusz demo (podaje dyżurny) |
| Pacjenci z wypadku | 4 OIOM, 14 SOR, 2 sale | `src/simulator.py` l. 32, funkcja `event("wypadek")` | scenariusz demo (decyzja D2) |
| kW na pacjenta | OIOM 1,2; SOR 0,4; sala 8,0 | `data/grid_config.yaml` l. 37–40 | **przykładowe**, w pliku „UZUPEŁNIĆ” |
| 18 obwodów: kW, priorytet, waga | razem 523 kW | `data/grid_config.yaml` l. 42–72 | **przykładowe** |
| Agregaty | 2 × 400 kW | `data/grid_config.yaml` l. 18–30 | **przykładowe** |
| Krzywa spalania | 25%→34, 50%→58, 75%→82, 100%→108 l/h | `data/grid_config.yaml` l. 25 i 30 | **orientacyjna**, nie z karty producenta |
| Limit bezpieczny | 80% mocy | `data/grid_config.yaml` l. 15 | założenie (PROCEDURY §3.1) |
| Minimum agregatu | 30% mocy | `data/grid_config.yaml` l. 16 | założenie, „sprawdzić w DTR producenta” |
| Profil dobowy obciążenia | 0,83–1,14 | `src/forecast.py` l. 17 `_FALLBACK` | **wymyślony**: „Przybliżenie do czasu podpięcia danych DOE”; pliku `data/hospital_load_profile.csv` nie ma |
| Rozrzut spalania w Monte Carlo | ±7% | `src/montecarlo.py` l. 14 | założenie |

## 4. Krok 1: obciążenie 549,4 kW

**Kod** (`src/tools.py` l. 89–98):

```python
def patient_load_kw(cfg, sc):
    rate = cfg["obciazenie_na_pacjenta_kw"]
    return (sc["pacjenci_OIOM"] * rate["OIOM"] + sc["pacjenci_SOR"] * rate["SOR"]
            + sc["sale_blok"] * rate["blok_operacyjny_sala"])

def total_load_kw(cfg, sc, off=frozenset(), on=frozenset()):
    base = sum(c["kw"] for c in all_circuits(cfg)
               if (c["stan"] == "ON" or c["id"] in on) and c["id"] not in off)
    return base + patient_load_kw(cfg, sc)
```

**Ręcznie:**
- Obwody (wszystkie 18 są ON): 45+30+40+35+25 + 30+15+6+28 + 40+32+38+26 + 24+5+45+35+24 = **523 kW**.
- Pacjenci: 4×1,2 + 14×0,4 + 2×8,0 = 4,8 + 5,6 + 16 = **26,4 kW**.
- Razem **549,4 kW**.

**Sprawdź:**

```bash
.venv/bin/python -c "import sys; sys.path.insert(0, '/tmp/wyspa-kopia/src'); import tools; c=tools.load_config(); s=tools.read_scenario(); print('obwody ON:', sum(x['kw'] for x in tools.all_circuits(c) if x['stan']=='ON'), 'kW | pacjenci:', round(tools.patient_load_kw(c,s),1), 'kW | razem:', tools.get_status()['obciazenie_calkowite_kw'], 'kW')"
```

Oczekiwane: `obwody ON: 523 kW | pacjenci: 26.4 kW | razem: 549.4 kW`.

## 5. Krok 2: spalanie 75,9 l/h na agregat

**Kod** (`src/tools.py` l. 108–122 i 145):

```python
def burn_rate_l_h(gen, load_kw):
    pts = sorted((float(k), float(v)) for k, v in gen["spalanie_l_h"].items())
    xs, ys = [p for p, _ in pts], [v for _, v in pts]
    pct = 100.0 * load_kw / gen["moc_kw"]
    if pct > xs[-1] and len(xs) > 1:                      # powyżej 100%: przedłużamy ostatni odcinek
        slope = (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
        return ys[-1] + slope * (pct - xs[-1])
    return float(np.interp(pct, xs, ys))

share = load_kw / len(gens)  # równy podział obciążenia między pracujące agregaty
```

**Ręcznie:**
- Na agregat: 549,4 / 2 = 274,7 kW, czyli 274,7 / 400 = **68,7%** mocy.
- 68,7% leży między punktami 50% (58 l/h) i 75% (82 l/h) krzywej, więc interpolujemy liniowo: 58 + (68,675 − 50) / 25 × (82 − 58) = 58 + 0,747 × 24 = **75,9 l/h**.
- Oba agregaty razem: **151,9 l/h**.

Poniżej 25% liczymy jak dla 25% (ostrożnie). Powyżej 100% krzywa jest przedłużana nachyleniem ostatniego odcinka (+26 l/h na 25%), a nie ucinana na 108 l/h jak przy samym `np.interp`. Ucięta krzywa zaniżała spalanie przeciążonego agregatu (awaria B przy wypadku daje 137%). Sama praca powyżej 100% i tak nie jest możliwa: `runtime_detail` kończy wtedy czas pracy (sekcja 6).

Te 68,7% to obciążenie przy **pełnym** poborze obwodów (`calc_balance`). `get_status()` pokazuje agregaty w stanie **teraz**, z profilem dobowym: o 22:00 to 497,1 kW, czyli 62,1% i 69,7 l/h na agregat. Tak samo liczy się spalanie w `runtime_detail` i w `simulator.py run`.

**Sprawdź:**

```bash
.venv/bin/python -c "import sys; sys.path.insert(0, '/tmp/wyspa-kopia/src'); import tools; print(tools.calc_balance()['agregaty']); print('ręcznie:', round(58 + (68.675-50)/25*24, 1), 'l/h')"
```

Oczekiwane: dwa agregaty po `obciazenie_pct: 68.7, spalanie_l_h: 75.9` i `ręcznie: 75.9 l/h`.

## 6. Krok 3: czas pracy 9,53 h (a nie 8,56 h)

„Na płasko” wychodzi 1300 l / 151,9 l/h = **8,56 h**. Narzędzie podaje jednak **9,53 h**, bo symuluje kolejne kwadranse i mnoży obciążenie obwodów przez profil dobowy. W nocy szpital bierze mniej prądu, więc agregaty palą mniej.

**Kod** (`src/tools.py` l. 135–138, 154–183 i `src/forecast.py` l. 17 i 40):

```python
def load_at_hour(cfg, sc, load_kw, hour):                # obwody × mnożnik, pacjenci BEZ mnożnika
    patients = patient_load_kw(cfg, sc)
    return (load_kw - patients) * forecast.load_multiplier(hour) + patients

cap = capacity_kw(cfg, sc)                              # łączna moc pracujących agregatów
if load_kw > cap: return {"czas_h": 0.0, "ogranicza": "przeciazenie"}   # przeciążenie od razu (#16)
t, step, hour = 0.0, 0.25, sc["godzina_doby"]          # start 22:00, krok 15 min
while t < 24 * 14:
    load = load_at_hour(cfg, sc, load_kw, hour)
    if load > cap: return {"czas_h": round(t, 2), "ogranicza": "przeciazenie"}  # rano obciążenie rośnie
    burn = sum(g["spalanie_l_h"] for g in generator_state(cfg, sc, load)) * step
    if burn >= fuel:
        return {"czas_h": round(t + step * fuel / burn, 2), "ogranicza": "paliwo"}  # ostatni kwadrans
    fuel -= burn; t += step; hour = (hour + step) % 24

_FALLBACK = [0.86, 0.84, 0.83, 0.83, 0.84, 0.88, 0.95, 1.04, 1.10, ...]   # godz. 0, 1, 2, ...
def load_multiplier(hour): return hourly_profile()[int(hour) % 24]
```

**Przebieg symulacji** (co godzinę; 523 kW obwodów × mnożnik + 26,4 kW pacjentów):

| Upłynęło | Zegar | Mnożnik | Obciążenie | Spalanie (2 agregaty) | Paliwo na początku godziny |
|---|---|---|---|---|---|
| 0 h | 22:00 | 0,90 | 497,1 kW | 139,4 l/h | 1300,0 l |
| 1 h | 23:00 | 0,88 | 486,6 kW | 136,8 l/h | 1160,6 l |
| 2 h | 0:00 | 0,86 | 476,2 kW | 134,2 l/h | 1023,8 l |
| 3 h | 1:00 | 0,84 | 465,7 kW | 131,8 l/h | 889,6 l |
| 4 h | 2:00 | 0,83 | 460,5 kW | 130,6 l/h | 757,8 l |
| 5 h | 3:00 | 0,83 | 460,5 kW | 130,6 l/h | 627,2 l |
| 6 h | 4:00 | 0,84 | 465,7 kW | 131,8 l/h | 496,6 l |
| 7 h | 5:00 | 0,88 | 486,6 kW | 136,8 l/h | 364,8 l |
| 8 h | 6:00 | 0,95 | 523,2 kW | 145,6 l/h | 228,0 l |
| 9 h | 7:00 | 1,04 | 570,3 kW | 156,8 l/h | 82,4 l |

O 7:00 zostaje 82,4 l, a spalanie wynosi 156,8 l/h. Paliwo kończy się po 9 h + ok. 0,53 h, czyli **9,53 h**.

**Uwaga:** `get_status()` podaje oba obciążenia: `obciazenie_calkowite_kw` = 549,4 kW (pełny pobór, na nim liczymy limity i przeciążenie) i `obciazenie_teraz_kw` = 497,1 kW (z mnożnikiem o 22:00, na nim liczy się spalanie). `agregaty[]` w `get_status()` są w stanie „teraz”, więc zgadzają się z pierwszym wierszem tabeli. Panel pokazuje w karcie paliwa „teraz 497 kW z 800 kW mocy agregatów”.

**Sprawdź** (wypisuje tabelę powyżej):

```bash
.venv/bin/python -c "
import sys; sys.path.insert(0, '/tmp/wyspa-kopia/src'); import tools, forecast
c, s = tools.load_config(), tools.read_scenario(); fuel, t, h = 1300.0, 0.0, 22.0
while True:
    m = forecast.load_multiplier(h); load = 523*m + 26.4
    b = sum(g['spalanie_l_h'] for g in tools.generator_state(c, s, load))
    if t % 1 == 0: print(f'{t:4.0f} h | {h:5.2f} | x{m:.2f} | {load:6.1f} kW | {b:6.1f} l/h | {fuel:7.1f} l')
    if b*0.25 >= fuel: print('koniec po', round(t + 0.25*fuel/(b*0.25), 2), 'h'); break
    fuel -= b*0.25; t += 0.25; h = (h + 0.25) % 24
print('tools.get_status():', tools.get_status()['czas_do_konca_paliwa_h'], 'h | na płasko:', round(1300/151.9, 2), 'h')
"
```

Oczekiwane na końcu: `koniec po 9.53 h` i `tools.get_status(): 9.53 h | na płasko: 8.56 h`.

## 7. Krok 4: plan odcięć, czyli 12,67 h i 16,19 h

**Kod** (`src/tools.py` l. 205–236, w skrócie):

```python
target = sc["dostawa_max_h"]                                          # cel: 16 h (górna granica dostawy)
on = [c for c in all_circuits(cfg) if c["stan"] == "ON" and c["priorytet"] > 1]   # priorytetu 1 nie ruszamy
order = sorted(on, key=lambda c: (-c["priorytet"], c["waga"]))        # najpierw priorytet 3, w nim od najniższej wagi
for c in order:
    if done: break                                                     # stop, gdy obciążenie <= 80% i czas >= 16 h
    if min(% obciążenia agregatów po odcięciu) < 30: continue          # §3.2: nie schodzimy poniżej 30%
    if c["decyzja_lekarza"]: doctor.append(c)                          # nie do checklisty, tylko pytanie do lekarza
    chosen.append(c)
```

**Kolejność i bilans po każdym kolejnym obwodzie** (każdy wiersz to `calc_balance()` z obwodami od góry do tego wiersza):

| Dodany obwód | Priorytet / waga | Lekarz? | Obciążenie | % agregatu | Czas pracy |
|---|---|---|---|---|---|
| P0-PRALNIA (35 kW) | 3 / 1 | nie | 514,4 kW | 64,3% | 10,00 h |
| P1-KLIMA (28 kW) | 3 / 2 | nie | 486,4 kW | 60,8% | 10,41 h |
| P2-KLIMA (26 kW) | 3 / 2 | nie | 460,4 kW | 57,5% | 10,82 h |
| P3-KLIMA (24 kW) | 3 / 2 | nie | 436,4 kW | 54,5% | 11,23 h |
| P0-WINDY (25 kW) | 3 / 3 | nie | 411,4 kW | 51,4% | 11,70 h |
| P3-REZON (45 kW) | 3 / 4 | nie | 366,4 kW | 45,8% | **12,67 h** ← koniec checklisty |
| P2-PLANOWE (32 kW) | 3 / 5 | **tak** | 334,4 kW | 41,8% | 13,49 h |
| P0-KUCHNIA (40 kW) | 2 / 4 | **tak** | 294,4 kW | 36,8% | 14,73 h |
| P2-STERYL (38 kW) | 2 / 5 | **tak** | 256,4 kW | 32,0% | **16,19 h** ≥ 16 h, stop |

Skąd się biorą te liczby:
- **12,67 h** to 6 obwodów bez zgody lekarza (183 kW), czyli lista `checklista_rozdzielnia`.
- **16,19 h** to 6 obwodów i 3 pytania do lekarza (razem 293 kW). Dopiero tyle domyka cel 16 h.

Agregat zostaje na 32,0% mocy, więc powyżej minimum 30%.

**Niespójność w danych:** `P2-PLANOWE` ma priorytet 3, a jednocześnie `decyzja_lekarza: true`. Nagłówek `grid_config.yaml` mówi, że decyzja lekarza to priorytet 2. Dlatego zabiegi planowe są w kolejce przed kuchnią.

**Sprawdź:**

```bash
.venv/bin/python -c "
import sys; sys.path.insert(0, '/tmp/wyspa-kopia/src'); import tools
c = tools.load_config(); order = sorted([x for x in tools.all_circuits(c) if x['priorytet'] > 1], key=lambda x: (-x['priorytet'], x['waga'])); acc = []
for x in order[:9]:
    acc.append(x['id']); b = tools.calc_balance(acc)
    print(f\"+{x['id']:11s} lekarz={x['decyzja_lekarza']!s:5s} {b['obciazenie_kw']:6.1f} kW {b['agregaty'][0]['obciazenie_pct']:5.1f}% {b['czas_do_konca_paliwa_h']:6.2f} h\")
p = tools.propose_shedding(); print('checklista:', [x['id'] for x in p['odciac_bez_zgody_lekarza']]); print('lekarz:', [x['id'] for x in p['wymaga_decyzji_lekarza']])
"
```

Oczekiwane: tabela jak wyżej, `checklista` z 6 obwodami i `lekarz: ['P2-PLANOWE', 'P0-KUCHNIA', 'P2-STERYL']`.

## 8. Krok 5: szansa dotrwania do dostawy (0% → 20,5% → 92%)

**Kod** (`src/montecarlo.py` l. 17–22):

```python
delivery = rng.uniform(delivery_min_h, delivery_max_h, N)            # kiedy przyjedzie cysterna: losowo 12–16 h
burn_factor = np.clip(rng.normal(1.0, BURN_SPREAD, N), 0.7, 1.3)     # agregat pali ±7% inaczej niż w karcie
runtime = runtime_h / burn_factor                                    # pali więcej → starczy na krócej
ok = runtime >= delivery                                             # dotrwaliśmy?
```

N = 10 000 losowań, ziarno 42, więc wynik jest za każdym razem ten sam. Szansa to odsetek losowań, w których paliwa starczyło do przyjazdu cysterny.

**Intuicja, czyli dlaczego akurat tyle:**
- **9,53 h → 0%.** Cysterna przyjeżdża najwcześniej po 12 h. Żeby 9,53 h zamieniło się w 12 h, agregat musiałby palić o ponad 20% mniej niż w karcie, a przy rozrzucie ±7% zdarza się to w ok. 0,16% losowań. Po zaokrągleniu wychodzi 0%.
- **12,67 h → 20,5%.** Bez rozrzutu spalania szansa to (12,67 − 12) / 4 = 16,8%, bo cysterna musi przyjechać w pierwszych 0,67 h przedziału 12–16 h. Rozrzut spalania podnosi to do 20,5%: czasem agregat pali mniej i starcza dłużej.
- **16,19 h → 92%.** Bez rozrzutu byłoby 100%, bo 16,19 ≥ 16. Rozrzut obniża to do 92%: w ok. 8% losowań agregat pali na tyle więcej, że paliwa nie starcza do późnej dostawy.

**Sprawdź** (wersja narzędzia oraz wersja bez rozrzutu spalania):

```bash
.venv/bin/python -c "
import sys; sys.path.insert(0, '/tmp/wyspa-kopia/src'); import tools
A = ['P0-PRALNIA','P1-KLIMA','P2-KLIMA','P3-KLIMA','P0-WINDY','P3-REZON']; D = ['P2-PLANOWE','P0-KUCHNIA','P2-STERYL']
for name, off in [('po wypadku', []), ('po checkliście', A), ('plus lekarz', A + D)]:
    r = tools.risk_until_delivery(off); rt = r['czas_nominalny_h']
    print(f\"{name:15s} czas {rt:5.2f} h | szansa {r['szansa_dotrwania_pct']:5.1f}% | bez rozrzutu {100*min(1, max(0, (rt-12)/4)):5.1f}%\")
"
```

Oczekiwane: `9.53 h | 0.0% | 0.0%`, `12.67 h | 20.5% | 16.8%`, `16.19 h | 92.0% | 100.0%`.

## 9. Niezależne przeliczenie (bez kodu z `tools.py`)

Poniższy skrypt liczy wszystko od nowa. Ma własną interpolację, własną pętlę kwadransów i własne Monte Carlo z innym ziarnem i 200 000 losowań. Z `tools.py` bierze tylko wyniki do porównania. Dane wejściowe czyta prosto z `grid_config.yaml` i `forecast.py` w kopii.

```bash
.venv/bin/python -c "
import sys, yaml, random, re; K = '/tmp/wyspa-kopia'; sys.path.insert(0, K + '/src')
cfg = yaml.safe_load(open(K + '/data/grid_config.yaml')); circ = [c for f in cfg['pietra'] for c in f['obwody']]
r = cfg['obciazenie_na_pacjenta_kw']; pat = 4*r['OIOM'] + 14*r['SOR'] + 2*r['blok_operacyjny_sala']
pts = sorted((float(k), float(v)) for k, v in cfg['agregaty'][0]['spalanie_l_h'].items())
prof = eval(re.search(r'_FALLBACK = (\[.*?\])', open(K + '/src/forecast.py').read(), re.S).group(1))
def burn(p):
    p = min(max(p, pts[0][0]), pts[-1][0])
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= p <= x1: return y0 + (y1 - y0) * (p - x0) / (x1 - x0)
def czas(off, fuel=1300.0, h=22.0, t=0.0):
    base = sum(c['kw'] for c in circ if c['id'] not in off)
    while True:
        b = 2 * burn(100 * (base * prof[int(h) % 24] + pat) / 800) * 0.25
        if b >= fuel: return t + 0.25 * fuel / b
        fuel -= b; t += 0.25; h = (h + 0.25) % 24
rnd = random.Random(7)
def szansa(rt, n=200000): return 100 * sum(rt / min(1.3, max(0.7, rnd.gauss(1, 0.07))) >= rnd.uniform(12, 16) for _ in range(n)) / n
import tools
A = ['P0-PRALNIA','P1-KLIMA','P2-KLIMA','P3-KLIMA','P0-WINDY','P3-REZON']; D = ['P2-PLANOWE','P0-KUCHNIA','P2-STERYL']
for name, off in [('po wypadku', []), ('po checkliście', A), ('plus lekarz', A + D)]:
    rt = czas(off); print(f\"{name:15s} czas: mój {rt:5.2f} h, tools {tools.calc_balance(off)['czas_do_konca_paliwa_h']:5.2f} h | szansa: moja {szansa(rt):5.1f}%, tools {tools.risk_until_delivery(off)['szansa_dotrwania_pct']:5.1f}%\")
"
```

Wynik z 6.12.2026:

```
po wypadku      czas: mój  9.53 h, tools  9.53 h | szansa: moja   0.0%, tools   0.0%
po checkliście  czas: mój 12.67 h, tools 12.67 h | szansa: moja  20.3%, tools  20.5%
plus lekarz     czas: mój 16.19 h, tools 16.19 h | szansa: moja  91.8%, tools  92.0%
```

Czasy zgadzają się co do setnej. Szansa różni się o 0,2 punktu procentowego, czyli o szum losowania (10 000 kontra 200 000 losowań, inne ziarno).

## 10. Co jest pewne, a co nie

**Pewne:**
- `tools.py` liczy to, co twierdzi: suma mocy, interpolacja krzywej, symulacja kwadransów, dobór zachłanny i Monte Carlo. Sprawdzone niezależnym kodem.
- Model nie ma skąd wziąć innych liczb niż z wyników narzędzi.

**Niepewne** (jury może o to zapytać):
1. **Profil dobowy jest wymyślony** (`forecast.py`, `_FALLBACK`). To on daje +0,97 h (9,53 zamiast 8,56). Mówcie „profil dobowy (przykładowy)”, nie „prognoza ML”, dopóki nie ma danych DOE.
2. **Krzywa spalania jest orientacyjna**, nie z karty producenta (DO_ZROBIENIA.md, A3). Ona decyduje o wszystkich godzinach.
3. **Moce obwodów i kW na pacjenta są przykładowe** (A7).
4. **Rozrzut ±7% to założenie,** a od niego zależą 20,5% i 92%.
5. **Limity 80% i 30% to założenia** z przykładowych procedur.
6. **Niespójność obciążenia:** panel pokazuje 549,4 kW bez mnożnika, a obliczenia czasu pracy używają 497,1 kW o 22:00. `simulator.py run` też spala paliwo według 549,4 kW, więc paliwo w symulacji ubywa szybciej, niż przewiduje `runtime_hours`.
7. **Przeciążenie powyżej 100% było liczone źle (naprawione, #16).** Krzywa spalania jest „ucięta” na 108 l/h, więc jeden agregat na 137% „palił” mniej niż dwa na 69%. Wypadek + awaria B dawały 12,04 h i 9,6% szansy, czyli więcej niż przed awarią (9,53 h, 0%). Teraz `runtime_hours` kończy czas pracy, gdy obciążenie przekroczy łączną moc agregatów: wypadek + awaria B daje 0 h i 0%. Plan odcięć po awarii się nie zmienił (6 obwodów + 2 pytania do lekarza, po planie 16,35 h przy 294,4 kW). Liczby demo bez awarii też się nie zmieniły.
8. **`P2-PLANOWE`** ma priorytet 3 i jednocześnie wymaga lekarza, co jest sprzeczne z opisem priorytetów.

## 11. Sprzątanie

```bash
rm -rf /tmp/wyspa-kopia
```
