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

## 2. Skąd model bierze dane

```
Ty w Air ──► agent.py ──► Ollama (qwen3:14b)
                ▲   │  model odpowiada: „wywołaj propose_shedding()”
                │   ▼
                │  tools.py ── czyta: data/grid_config.yaml, runtime/telemetry.db, forecast.py
                │   │
                └───┘  wynik (JSON z liczbami) wraca do modelu jako wiadomość „tool”
```

Model dostaje wyłącznie listę wiadomości `history`: instrukcję systemową, Twoje wiadomości i wyniki narzędzi. Widać to w `agent.py`:

```python
# agent.py (l. 89): jedyne miejsce, gdzie cokolwiek idzie do modelu
resp = await AsyncClient().chat(model=MODEL, messages=messages, tools=OLLAMA_TOOLS, think=False, ...)

# agent.py (l. 159): wywołanie narzędzia = zwykła funkcja Pythona
result = getattr(tools, name)(**args)

# agent.py (l. 145): wynik narzędzia trafia do historii jako JSON
history.append({"role": "tool", "tool_name": call["name"], "content": json.dumps(result, ensure_ascii=False)})
```

Model nie czyta plików, nie ma internetu i nie wywołuje żadnych innych funkcji. Każda liczba, którą pokazuje, powinna być w JSON-ie z narzędzia. To, czy rzeczywiście tylko przepisuje, zależy od modelu, i dlatego proponowane poprawki każą kodowi samemu wypisywać plan.

## 3. Dane wejściowe sceny demo

| Dana | Wartość | Skąd (plik, linia) | Status |
|---|---|---|---|
| Paliwo w zbiorniku | 1300 l | `tools.py` l. 32 `DEFAULT_SCENARIO["paliwo_l"]` → `telemetry.db` | scenariusz demo |
| Godzina na zegarze | 22:00 | `tools.py` l. 31 `"godzina_doby": 22.0` | scenariusz demo |
| Dostawa paliwa | za 12–16 h | `tools.py` l. 37–38 | scenariusz demo (podaje dyżurny) |
| Pacjenci z wypadku | 4 OIOM, 14 SOR, 2 sale | `simulator.py`, funkcja `event("wypadek")` | scenariusz demo (decyzja D2) |
| kW na pacjenta | OIOM 1,2; SOR 0,4; sala 8,0 | `grid_config.yaml` l. 38–40 | **przykładowe**, w pliku „UZUPEŁNIĆ” |
| 18 obwodów: kW, priorytet, waga | razem 523 kW | `grid_config.yaml` l. 42–76 | **przykładowe** |
| Agregaty | 2 × 400 kW | `grid_config.yaml` l. 19–30 | **przykładowe** |
| Krzywa spalania | 25%→34, 50%→58, 75%→82, 100%→108 l/h | `grid_config.yaml` l. 25 i 30 | **orientacyjna**, nie z karty producenta |
| Limit bezpieczny | 80% mocy | `grid_config.yaml` l. 15 | założenie (PROCEDURY §3.1) |
| Minimum agregatu | 30% mocy | `grid_config.yaml` l. 16 | założenie, „sprawdzić w DTR producenta” |
| Profil dobowy obciążenia | 0,83–1,14 | `forecast.py` l. 17 `_FALLBACK` | **wymyślony**: „Przybliżenie do czasu podpięcia danych DOE”; pliku `data/` nie ma |
| Rozrzut spalania w Monte Carlo | ±7% | `montecarlo.py` l. 14 | założenie |

## 4. Krok 1: obciążenie 549,4 kW

**Kod** (`tools.py` l. 87–96):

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

**Kod** (`tools.py` l. 106–110 i 117):

```python
def burn_rate_l_h(gen, load_kw):
    pts = sorted((float(k), float(v)) for k, v in gen["spalanie_l_h"].items())
    pct = 100.0 * load_kw / gen["moc_kw"]
    return float(np.interp(pct, [p for p, _ in pts], [v for _, v in pts]))

share = load_kw / len(gens)  # równy podział obciążenia między pracujące agregaty
```

**Ręcznie:**
- Na agregat: 549,4 / 2 = 274,7 kW, czyli 274,7 / 400 = **68,7%** mocy.
- 68,7% leży między punktami 50% (58 l/h) i 75% (82 l/h) krzywej, więc interpolujemy liniowo: 58 + (68,675 − 50) / 25 × (82 − 58) = 58 + 0,747 × 24 = **75,9 l/h**.
- Oba agregaty razem: **151,9 l/h**.

Poniżej 25% liczymy jak dla 25% (ostrożnie). Powyżej 100% krzywa jest przedłużana nachyleniem ostatniego odcinka (+26 l/h na 25%). Do 6.12.2026 była ucięta na 108 l/h, przez co awaria agregatu B *wydłużała* czas pracy (12,04 h zamiast 9,53 h). Teraz takie przeciążenie jest wykrywane osobno (sekcja 10, punkt 7).

Te 68,7% to obciążenie przy **pełnym** poborze obwodów (`calc_balance`). `get_status()` pokazuje agregaty w stanie **teraz**, z profilem dobowym: o 22:00 to 497,1 kW, czyli 62,1% i 69,7 l/h na agregat.

**Sprawdź:**

```bash
.venv/bin/python -c "import sys; sys.path.insert(0, '/tmp/wyspa-kopia/src'); import tools; print(tools.calc_balance()['agregaty']); print('ręcznie:', round(58 + (68.675-50)/25*24, 1), 'l/h')"
```

Oczekiwane: dwa agregaty po `obciazenie_pct: 68.7, spalanie_l_h: 75.9` i `ręcznie: 75.9 l/h`.

## 6. Krok 3: czas pracy 9,53 h (a nie 8,56 h)

„Na płasko” wychodzi 1300 l / 151,9 l/h = **8,56 h**. Narzędzie podaje jednak **9,53 h**, bo symuluje kolejne kwadranse i mnoży obciążenie obwodów przez profil dobowy. W nocy szpital bierze mniej prądu, więc agregaty palą mniej.

**Kod** (`tools.py` l. 125–144 i `forecast.py` l. 17 i 40):

```python
t, step, hour = 0.0, 0.25, sc["godzina_doby"]          # start 22:00, krok 15 min
while fuel > 0 and t < 24 * 14:
    load = base * forecast.load_multiplier(hour) + patients   # pacjenci BEZ mnożnika
    burn = sum(g["spalanie_l_h"] for g in generator_state(cfg, sc, load)) * step
    if burn >= fuel:
        return round(t + step * fuel / burn, 2)        # ostatni, niepełny kwadrans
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

**Uwaga:** `get_status()` podaje oba obciążenia: `obciazenie_calkowite_kw` = 549,4 kW (pełny pobór, na nim liczymy limity) i `obciazenie_teraz_kw` = 497,1 kW (z mnożnikiem o 22:00, na nim liczy się spalanie). Panel pokazuje „Obciążenie teraz”, a pełny pobór jest w podpowiedzi.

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

**Kod** (`tools.py` l. 200–230, w skrócie):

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

**Kod** (`montecarlo.py` l. 17–22):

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
6. ~~Niespójność obciążenia~~ **naprawione 6.12.2026:** `get_status()` i panel pokazują obciążenie „teraz” (497,1 kW), a pełny pobór (549,4 kW) jest osobnym polem. `simulator.py run` odejmuje paliwo według spalania „teraz”, tak samo jak prognoza.
7. ~~Krzywa ucięta na 100%~~ **naprawione 6.12.2026:** krzywa jest przedłużana powyżej 100%. Obciążenie ponad moc pracujących agregatów daje `przeciazenie_kw` > 0, czas 0 h, szansę 0% i `uwaga` „PRZECIĄŻENIE”. Wypadek + awaria B: dawniej 12,04 h i 9,6%, teraz 0 h, 0% i plan „PILNE”.
8. **`P2-PLANOWE`** ma priorytet 3 i jednocześnie wymaga lekarza, co jest sprzeczne z opisem priorytetów.
9. **Jeden agregat zamiast dwóch przy małym obciążeniu:** przy 256,4 kW jeden agregat (64%) pali 71,5 l/h, a dwa (po 32%) 81,5 l/h. Model zawsze dzieli obciążenie na wszystkie sprawne agregaty. Wyłączenie jednego ma sens tylko do ok. 80% mocy pozostałego (320 kW) i kosztem rezerwy. To nowa funkcja, nie błąd.
10. **Prądy rozruchowe i moc bierna (kVA)** nie są liczone; model zna tylko moc czynną w stanie ustalonym. Rozruch rezonansu, wind czy sprężarek przy obciążeniu blisko 80% może chwilowo przeciążyć agregat.

## 11. Sprzątanie

```bash
rm -rf /tmp/wyspa-kopia
```
