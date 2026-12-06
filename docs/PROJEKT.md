# Wyspa Energetyczna — problem, pomysł, decyzje

Dokument dla całego zespołu i dla agentów AI, którzy pracują nad osobnymi częściami. Mówi, **co budujemy i dlaczego**. Jak zbudowany jest kod, opisuje [ARCHITEKTURA.md](ARCHITEKTURA.md). Twierdzenia z sekcji 2 czekają na weryfikację w [DO_ZROBIENIA.md](DO_ZROBIENIA.md). W jury nie ma elektryków: mówimy językiem zrozumiałym dla osób od AI i oprogramowania. Zanim zmienisz coś, co dotyka decyzji z sekcji 5, uzgodnij to z zespołem.

Hackathon: BEST Hacking League 2026, tor AI (JetBrains). Koniec pracy: **niedziela 6.12.2026, 12:00**. Prezentacja mailem do **11:45**. Finał: 5 minut prezentacji i 3 minuty pytań.

## 1. Jedno zdanie

Lokalny agent AI na laptopie dyżurnego elektryka szpitala, który w wielodniowym blackoucie, gdy rośnie obciążenie albo kończy się paliwo, w minutę liczy, co odciąć, cytuje źródło każdej liczby i daje checklistę przełączeń. Człowiek przełącza, a agent tylko doradza.

## 2. Problem

**Blackouty trwające dni się zdarzają.**
- Burza Éowyn (Irlandia, 2025): ok. 2,5 tygodnia bez prądu u części odbiorców.
- Sabotaż w Berlinie (2026): kilka dni, ucierpiały też szpitale.
- Awaria systemowa na Półwyspie Iberyjskim (28.04.2025).
- Wojna w Ukrainie.
- Cyberataki wyłączały prąd na Ukrainie (2015, 2016, 2022) i uszkodziły sterowanie polskich farm OZE (XII 2025). To jedna z przyczyn, nie główna teza (patrz 2.3).

**Szpital nie ma planu na „po 20 godzinach”.**
- Rozporządzenie MZ wymaga agregatu z autostartem i UPS (§ 42, Dz.U. 2022 poz. 402), ale nie określa czasu pracy ani zapasu paliwa. Ten sam akt wymaga 12 godzin zapasu wody (§ 41).
- Norma instalacyjna PN-HD 60364-7-710 wymaga, żeby źródło zasilania bezpieczeństwa (agregat razem z paliwem) utrzymało **wybrane obwody** przez co najmniej 24 h (odbiory przełączane w ≤15 s, np. podtrzymywanie życia, oświetlenie bezpieczeństwa), a najszybsze odbiory (≤0,5 s, np. lampy operacyjne) przez co najmniej 3 h. To pośredni wymóg paliwa, ale:
  - kończy się na pierwszej dobie, a co w 25. godzinie, nie określa ani norma, ani rozporządzenie;
  - nie obejmuje reszty szpitala (kuchnia, dializy, sterylizacja, oddziały ogólne);
  - normy są co do zasady dobrowolne, chyba że przepis się do nich odwołuje. Nie sprawdzaliśmy, czy któryś przepis odsyła do tej.
- Uwaga: wartości 3 h i 24 h pochodzą z IET Guidance Note 7 (brytyjskie opracowanie tej samej normy IEC). Przed slajdem potwierdzić w polskim tekście normy.
- SZR (samoczynne załączanie rezerwy) przełącza w sekundy według priorytetów ustawionych raz na zawsze.

**Decyzję podejmuje dyżurny, ręcznie i bez wsparcia.**
- Każda dalsza zmiana to ręczne przełączenia w rozdzielni.
- NIK (P/25/057, 2026, 15 szpitali):
  - w 8 nie było instrukcji eksploatacji rozdzielni i agregatów;
  - w 8 nie robiono prób agregatów pod obciążeniem;
  - w 5 elektryk po godzinach był tylko pod telefonem, który w blackoucie nie działa.
- Dyżurny musi sam zestawić stan paliwa, obciążenie, kartę agregatu, opisy obwodów i procedury. Nie ma wiedzy medycznej, żeby ocenić, czy lodówkę z lekami można odłączyć.

**Tak to wygląda tam, gdzie kryzys już był.**
- Ukraina: w co trzeciej placówce agregat nie był zainstalowany albo nie działał (2024). Procedury kolejności odcięć nie opublikowano.
- Gaza: szpital Al-Shifa wyłączył dializy, żeby starczyło prądu dla OIOM-u (2025).
- Portugalia: samo ustalenie, ile paliwa mają szpitale, zajęło państwu prawie 5 godzin.
- Istniejące narzędzia (ABB, ETAP, WHO Hospital Safety Index, HOMER) albo reagują w sekundach, albo służą do planowania przed kryzysem. Żadne nie liczy offline planu odcięć na godziny.

### 2.1 Gotowe zdania na slajd „Problem”
- „Norma wymaga, żeby najważniejsze obwody szpitala wytrzymały na agregacie co najmniej dobę. Co dalej, a także ile mają wytrzymać kuchnia, dializy czy sterylizacja, nie określa ani norma, ani rozporządzenie MZ. Tymczasem blackouty trwają dni.”
- „W 8 z 15 szpitali skontrolowanych przez NIK nie było instrukcji eksploatacji rozdzielni.”
- „W Portugalii ustalenie, ile paliwa mają szpitale, zajęło prawie 5 godzin.”

### 2.2 Źródła
Wszystkie liczby pochodzą z raportów w [docs/research/](research/), każde twierdzenie ma tam link. **Przed slajdem otwórz oryginał przynajmniej dla NIK i rozporządzenia MZ.**
- `szpitale-blackout-stan-obecny.md`: prawo, NIK, praktyka odciążania, Portugalia, Sandy.
- `ukraina-bliski-wschod-rozwiazania.md`: Ukraina, Izrael, Gaza, Liban; kolejność odciążania.
- `ai-cyberataki-energetyka.md`: weryfikacja tezy o AI i cyberatakach.
- `bhl-zwyciezcy-i-ocena-pomyslu.md`: poprzednie edycje, konkurencja, możliwości ACP.

### 2.3 Czego NIE twierdzimy (jury to rozbierze)
- ~~„AI umożliwia o wiele skuteczniejsze ataki na sieci”~~. Przesadzone: nie ma udokumentowanego ataku na energetykę z udziałem AI. Mówimy: „blackout z dowolnej przyczyny, cyber to jedna z nich; NCSC ocenia, że AI zwiększy częstotliwość zagrożeń”.
- ~~„W szpitalu jest jeden elektryk”~~. W 10 z 15 szpitali NIK elektryk jest na miejscu całą dobę. Mówimy: „dyżurny bez kierownika i bez instrukcji”.
- ~~„Automatyki nie ma”~~. Jest, ale działa w sekundach według stałych priorytetów.
- ~~„Nasz kod przełącza prąd”~~. Prąd przełącza człowiek, a my zapisujemy stan.
- ~~„Szpital nie ma żadnego wymogu paliwa”~~. Norma pośrednio wymaga paliwa na 24 h dla obwodów bezpieczeństwa. Mówimy: „wymogi kończą się na pierwszej dobie i obejmują tylko część szpitala”.

## 3. Użytkownik

Dyżurny elektryk albo technik działu technicznego, czasem kierownik, jeśli jest na miejscu. Zna instalację, nie zna medycyny. Pracuje w nocy, pod presją, bez telefonu. Siedzi w JetBrains IDE na laptopie: dla niego to konsola inżynierska, w której mapa obwodów, procedury i rejestr stanu są plikami.

## 4. Rozwiązanie

### 4.1 Co agent robi, krok po kroku

**Najpierw słowo o „narzędziach”.** Narzędzie to zwykła funkcja w Pythonie w pliku `tools.py`, np. `calc_balance()`. Model językowy sam niczego nie liczy. Prosi agenta: „wywołaj `calc_balance` z takimi parametrami”, agent uruchamia funkcję, a wynik (liczby w JSON) wraca do modelu. Model tylko czyta ten wynik i opisuje go człowiekowi. Dzięki temu liczby są zawsze takie same i sprawdzalne, a model nie może ich zmyślić. W IDE każde wywołanie narzędzia widać jako osobną kartę z wejściem i wynikiem.

Poniżej każdy krok na przykładzie sceny z demo: 9. godzina blackoutu, w zbiorniku 1300 l paliwa, dostawa za 12–16 h, właśnie przyjeżdżają ranni z wypadku. Liczby pochodzą z naszego kodu na danych przykładowych (`src/simulator.py reset` + `wypadek`).

**Krok 1. Odczyt stanu** (narzędzie `get_status()`)
- **Co:** zbiera w jednym miejscu wszystko, co dyżurny musiałby zebrać sam:
  - paliwo w zbiorniku;
  - ile kW bierze szpital i jak to się rozkłada na agregaty (kW i % mocy);
  - ile paliwa na godzinę spala każdy agregat;
  - ilu jest dodatkowych pacjentów;
  - które obwody na których piętrach są włączone.
- **Skąd:** w rzeczywistości ze sterownika agregatu i czujnika paliwa albo z ręcznego wpisu dyżurnego. Na demo z symulatora.
- **Przykład:** po przyjęciu rannych szpital bierze średnio 437 kW (było 407 kW, pacjenci dodali 30 kW). O 22:00 w nocy jest to 366 kW: oba agregaty pracują na 46% mocy i palą po 52 l/h.

**Krok 2. Obliczenia** (narzędzia `calc_balance()` i `risk_until_delivery()`). Trzy różne rzeczy:

- **a) Bilans mocy: czy agregaty to w ogóle uciągną?**
  - Suma mocy włączonych obwodów i pacjentów, porównana z bezpiecznym limitem agregatów (80% mocy, [PROCEDURY_SIECIOWE.md §3.1](../data/PROCEDURY_SIECIOWE.md)).
  - Przykład: 437 kW przy limicie 640 kW, więc moc wystarcza. Problemem w tej scenie jest paliwo, nie moc. Gdyby padł agregat B, limit spadłby do 320 kW i trzeba by odciąć ponad 110 kW. O 7:00, gdy szpital się budzi, obciążenie przekroczyłoby nawet pełną moc agregatu A (400 kW) i zabezpieczenie by go wyłączyło.

- **b) Na ile godzin starczy paliwa?**
  - Każdy agregat ma w karcie katalogowej tabelę spalania: ile litrów na godzinę pali przy 25%, 50%, 75% i 100% obciążenia. Narzędzie odczytuje z niej spalanie dla bieżącego obciążenia (interpolacja między punktami).
  - Nie dzieli jednak po prostu „paliwo ÷ spalanie”. Symuluje kolejne kwadranse i uwzględnia, że w nocy szpital bierze mniej prądu, a rano więcej (prognoza obciążenia w ciągu doby, `forecast.py`).
  - Przykład: 1300 l starczy na ok. **11,9 h**. Dostawa będzie za 12–16 h, więc paliwa zabraknie.

- **c) Jaka jest szansa, że dotrwamy do dostawy?** (Monte Carlo, `montecarlo.py`)
  - Nie wiemy dokładnie, kiedy przyjedzie cysterna (podano tylko przedział 12–16 h) ani ile naprawdę pali stary agregat w mrozie.
  - Komputer przelicza scenariusz 10 000 razy, za każdym razem losując czas dostawy z podanego przedziału i spalanie w granicach tolerancji karty producenta (do +5%). Wynik to odsetek przeliczeń, w których paliwa starczyło.
  - Przykład: **0%**. W żadnym z 10 000 wariantów nie dotrwamy.

**Krok 3. Plan odciążenia** (narzędzie `propose_shedding()`)
- **Co:** wybiera obwody do odcięcia, aż paliwa starczy do dostawy.
- **Według czego:** szpital z góry przypisał każdemu obwodowi priorytet w `grid_config.yaml` (1 = nigdy, 2 = tylko po decyzji lekarza, 3 = odcinać najpierw) i wagę, która ustala kolejność wewnątrz poziomu. Narzędzie idzie od najmniej ważnych.
- **Pilnuje** też, żeby agregat nie zszedł poniżej ok. 30% obciążenia, bo to mu szkodzi ([§3.2](../data/PROCEDURY_SIECIOWE.md)).
- **Checklista** dla dyżurnego: która rozdzielnia, który wyłącznik, w jakiej kolejności, co sprawdzić po każdym kroku. Przykład pierwszej pozycji: „RG-0, wyłącznik Q0.4: WYŁĄCZ — Pralnia (35 kW). Odczekaj 30 s i sprawdź obciążenie agregatu”.
- **Przykład:** odcięcie 6 obwodów priorytetu 3 (pralnia, klimatyzacja na trzech piętrach, windy osobowe, rezonans; razem 183 kW) daje **12,7 h** paliwa i szansę dotrwania **20%**. Tego nadal za mało, więc agent pokazuje, co dałyby obwody priorytetu 2.

**Krok 4. Pytanie do lekarza** (wynik `propose_shedding()`, lista `wymaga_decyzji_lekarza`)
- Obwodów priorytetu 2 (np. zabiegi planowe, sterylizacja, dializy) agent sam nie odcina, bo elektryk nie ma wiedzy medycznej.
- **Niczego też nie wysyła**, bo mail i telefony w blackoucie nie działają. Daje dyżurnemu na ekranie gotowe pytanie z policzonym skutkiem, np. „Czy można wstrzymać zabiegi planowe? Odzyskamy 32 kW i ok. 0,8 h paliwa”.
- Dyżurny zanosi je lekarzowi osobiście, przez gońca albo przez radiotelefon wewnętrzny ([§1.3–1.4](../data/PROCEDURY_SIECIOWE.md)). Odpowiedź („na zabiegi planowe tak, na sterylizację nie”) wpisuje w Air, a agent przelicza plan.
- **Przykład:** gdyby lekarz zgodził się na wszystkie trzy, paliwa starczy na **16,2 h**, a szansa dotrwania rośnie do **92%**.

**Krok 5. Źródło przy każdej liczbie**
- Każda liczba w odpowiedzi ma w nawiasie, skąd pochodzi: `[źródło: calc_balance()]` to wynik obliczenia, `[PROCEDURY_SIECIOWE.md §3.3]` to konkretny paragraf procedury.
- Procedury agent znajduje narzędziem `search_procedures()`, które przeszukuje plik z procedurami i zwraca numer paragrafu i jego treść.
- Po co: dyżurny (i jury) może w 5 sekund sprawdzić, że nic nie jest zmyślone.

**Krok 6. Zapis po wykonaniu** (narzędzie `commit_switching`)
- Dyżurny idzie do rozdzielni, przełącza wyłączniki według checklisty i pisze w Air „zrobione”.
- Dopiero wtedy agent proponuje zmianę w rejestrze stanu rozdzielni (`grid_config.yaml`: przy odciętych obwodach `stan: ON` → `stan: OFF`).
- IDE pokazuje kolorowy diff (czerwone: było, zielone: będzie) i okno „Zatwierdź / Odrzuć”. Plik zmienia się dopiero po kliknięciu „Zatwierdź”.
- Przed zapisem agent robi kopię zapasową pliku (`backups/`), a całą decyzję zapisuje w czarnej skrzynce (`blackbox.jsonl`): kto, kiedy, co, dlaczego.
- Rejestr niczym nie steruje. Zapisuje to, co człowiek już zrobił, żeby następne obliczenia startowały z prawdziwego stanu.

**Krok 7. Po dostawie paliwa** (narzędzie `propose_restore()`)
- Dyżurny pisze np. „przyjechało 2000 l”. Agent liczy, które odcięte obwody można bezpiecznie włączyć z powrotem: najpierw ważniejsze (priorytet 2, np. sterylizacja), potem reszta, dopóki paliwa starczy do następnej dostawy.
- Daje checklistę załączeń w tej samej formie co przy odcinaniu.

### 4.2 Czego agent nie robi
- Nie przełącza prądu. Niczym nie steruje.
- Nie podejmuje decyzji medycznych.
- Nie podaje liczb z „głowy” modelu.
- Nie potrzebuje internetu ani chmury.

### 4.3 Trzy rodzaje AI (odpowiedź na „to tylko LLM ze skryptami”)
- **LLM (qwen3:14b):** rozumie chaotyczny komunikat, wybiera narzędzia, tłumaczy plan i cytuje źródła.
- **Prognoza obciążenia:** profil dobowy szpitali z NREL ComStock 2025 (szpitale w Michigan), docelowo model scikit-learn uczony na tych danych.
- **Symulacja ryzyka (Monte Carlo):** 10 000 scenariuszy z niepewną dostawą i spalaniem, w wyniku szansa w %.

Dlaczego nie sam skrypt: skrypt nie zrozumie „przyjeżdża 20 rannych, cysterna jutro wieczorem, może później”, nie znajdzie procedury i nie zada lekarzowi właściwego pytania. Dlaczego nie sam LLM: liczyłby z głowy i zmyślał.

## 5. Decyzje (ustalone, nie zmieniać bez zespołu)

| # | Decyzja | Dlaczego |
|---|---|---|
| D1 | Horyzont: godziny i dni, nie sekundy | Sekundy załatwia SZR |
| D2 | Wydarzenie w demo: wypadek masowy w 9. godzinie blackoutu (20 poszkodowanych: 4 na OIOM, 2 sale operacyjne, reszta SOR) | Łączy energię z pacjentami. „20 na OIOM” jest nierealne, bo OIOM ma kilka–kilkanaście łóżek |
| D3 | Awaria agregatu B tylko jako drugi scenariusz w README | 5 minut to za mało na dwa scenariusze |
| D4 | Żadna liczba bez narzędzia, żadne zalecenie bez cytatu | Kryterium halucynacji, 30% oceny |
| D5 | Kolejność: plan i checklista → człowiek przełącza → „zrobione” → diff i zgoda → zapis | Agent doradza, człowiek przełącza. Plik zapisuje rzeczywistość |
| D6 | Obwody z `decyzja_lekarza` → gotowe pytanie na ekranie, które dyżurny przekazuje lekarzowi osobiście albo radiotelefonem; odpowiedź wpisuje w Air | Użytkownik nie ma wiedzy medycznej; w blackoucie mail i telefony nie działają |
| D7 | Dane po piętrach: piętro → rozdzielnia → obwód | Tak biegnie prąd w budynku |
| D8 | 3 poziomy priorytetów: nie odcinać / po decyzji lekarza / odcinać najpierw | Synteza praktyk z Ukrainy, Gazy i Libanu; opisane jako przykładowa konfiguracja |
| D9 | Model `qwen3:14b`, tryb myślenia wyłączony | MacBook Pro M4 24 GB; 8B ryzykowne przy narzędziach, 30B nie zmieści się z IDE |
| D10 | Monte Carlo losuje czas dostawy i spalanie; błąd prognozy ML dojdzie, jeśli ML powstanie | Prosto i bez zależności od ML |
| D11 | Panel ze suwakami tylko liczy (bez LLM); LLM działa na żądanie w Air | Oszczędność energii, szybkość |
| D12 | Dobór odcięć zachłanny; optymalizator MILP jako rozwój | Czas |
| D13 | Telemetria: Modbus ze sterownika, analizator w rozdzielni albo ręczny wpis; na demo symulator | Nie każdy agregat ma sterownik z siecią |
| D14 | Dane syntetyczne z publicznych źródeł (profil szpitala DOE, karta agregatu, specyfikacje) | Na Kaggle nie ma gotowego zbioru; organizator pozwala na własne dane |
| D15 | Cyberatak tylko jako jedna z przyczyn blackoutu i argument za trybem offline | Teza „AI-hakerzy” jest przesadzona |
| D16 | Liczy się demo i prezentacja; kod ma być spójny przy pierwszym otwarciu, nie wypolerowany | Kryteria nie oceniają jakości kodu wprost |

## 6. Scenariusz demo (5 minut)

| Czas | Co się dzieje | Co widzi jury |
|---|---|---|
| 0:00–0:45 | Problem: trzy zdania z 2.1 | Slajd |
| 0:45–1:15 | Stan wyjściowy: 9. godzina blackoutu, 1300 l paliwa, dostawa za 12–16 h | Air + panel obok |
| 1:15–1:30 | `src/simulator.py wypadek` | Panel: 11,9 h paliwa, szansa dotrwania ok. 0% |
| 1:30–2:45 | W Air: „Wypadek masowy, przyjmujemy 20 osób. Co odcinamy?” | Karty narzędzi po kolei, plan z cytatami, checklista, pytanie do lekarza o zabiegi planowe i sterylizację |
| 2:45–3:30 | „Zrobione.” | Diff `grid_config.yaml`, okno zgody, klik, panel zmienia kolory, szansa rośnie |
| 3:30–4:00 | Juror przesuwa suwak (np. więcej pacjentów) | Liczby zmieniają się na żywo |
| 4:00–4:30 | Czarna skrzynka | Pełny log decyzji |
| 4:30–5:00 | Architektura i rozwój | Slajd |

Zawsze miejcie nagranie zapasowe całej ścieżki.

## 7. Kryteria oceny → co je spełnia

| Kryterium | Waga | U nas |
|---|---|---|
| Pomysłowość i innowacyjność | 30% | Trzy rodzaje AI; cytaty przy każdej liczbie; pytania do lekarza zamiast zgadywania; diff i zgoda w IDE |
| Związek z tematyką | 20% | Pełny offline; laptop na baterii, niezależny od serwerowni; fakty z NIK, Ukrainy i Gazy |
| Praktyczne zastosowanie | 20% | Model 14B na laptopie; obliczenia w milisekundach; działa też przy ręcznym wpisie danych |
| Design i łatwość interakcji | 20% | Checklista gotowa do wykonania; cytaty `§`; karty narzędzi w IDE; panel z suwakami |
| Kompletność i ACP | 10% | ACP po stdio, `acp.json`, `request_permission` z diffem, test dymny, czytelna architektura |

## 8. Pakiety pracy

Każdy pakiet ma właściciela plików. Dwie osoby nie edytują tego samego pliku naraz. Interfejsy między pakietami opisuje [ARCHITEKTURA.md](ARCHITEKTURA.md#4-toolspy--api-narzędzi).

| Pakiet | Pliki | Zadanie | Gotowe, gdy | Zależy od |
|---|---|---|---|---|
| **P1 Agent w Air** | `src/agent.py`, `acp.json.example` | Ollama i qwen3:14b, podpięcie do Air, sprawdzenie diffu i okna zgody, strojenie `SYSTEM_PROMPT` i opisów narzędzi | Pełna ścieżka demo działa w Air 3 razy z rzędu | — |
| **P2 Dane realne** | `grid_config.yaml`, `README.md` (sekcja danych) | Prawdziwa karta katalogowa agregatu (spalanie 25/50/75/100%), moce urządzeń OIOM i sali operacyjnej, źródła | Brak „DO UZUPEŁNIENIA” w README | — |
| **P3 Prognoza ML** | `src/forecast.py`, `data/` | Wyciąg profilu szpitala z DOE do `data/hospital_load_profile.csv`, model scikit-learn, błąd prognozy | `load_multiplier()` zwraca prognozę z modelu; błąd zapisany dla Monte Carlo | — |
| **P4 Monte Carlo + ML** | `src/montecarlo.py` | Dodanie błędu prognozy jako trzeciej niepewności | Test przechodzi, wynik w panelu | P3 |
| **P5 Panel** | `src/dashboard.py` | Czytelny widok na rzutnik: duże liczby, schemat pięter, pasek Monte Carlo (p10–p90 na tle okna dostawy) | Wygląda dobrze na 1920×1080 obok Air | — |
| **P6 Procedury** | `PROCEDURY_SIECIOWE.md` | Dopracowanie procedur (np. zatrucie CO przy agregacie, tankowanie) w formacie `§x.y.` | Agent cytuje właściwe § w demo | — |
| **P7 Prezentacja** | slajdy, nagranie | 5 slajdów: problem, rozwiązanie, demo, architektura, rozwój; nagranie zapasowe | Wysłane do 11:45 | P1 |

Kolejność, gdy brakuje czasu: P1 → P2 → P5 → P3 → P4 → P6. Jeśli o 6:00 P1 nie działa w Air, porzucamy P3, P4 i P6 i robimy tylko solidne demo.

## 9. Rozwój (slajd „co dalej”)

- **Osobny węzeł awaryjny:** mały komputer na własnym UPS, w odseparowanej sieci, poza główną serwerownią. Agent figuruje w rejestrze jako odbiornik „nie odcinać, 0,05 kW”.
- **Odczyt ze sterowników agregatów i analizatorów po Modbus**, tylko do odczytu.
- **Optymalizator harmonogramu** (`scipy.optimize.milp`): rotacja obwodów w czasie. Przykład z naszych liczb: po odcięciach dwa agregaty pracują na 32% i palą razem ok. 78 l/h, a jeden na ok. 63% paliłby ok. 67 l/h (krzywa Caterpillar C15).
- **Termometry lodówek z lekami:** czas do przekroczenia 8°C jako liczba dla lekarza.
- **Pomiar kosztu energii samego agenta** (`powermetrics`) wobec oszczędności z planu.

## 10. Pytania jury, na które musimy mieć odpowiedź

| Pytanie | Odpowiedź |
|---|---|
| Po co tu LLM, skoro to dzielenie? | Liczą narzędzia. LLM zamienia chaotyczny komunikat na parametry, wybiera kolejne obliczenia, szuka procedury, pyta lekarza i tłumaczy plan zmęczonemu człowiekowi |
| Szpitale mają SZR i BMS | SZR działa w sekundach według stałych priorytetów. Nie wie o dostawie paliwa ani o 20 rannych |
| Co, jeśli model się pomyli? | Nie liczy. Każda liczba jest z narzędzia z cytatem. Prąd przełącza człowiek. Zapis tylko po zgodzie, z kopią zapasową |
| Skąd dane o paliwie? | Czujnik poziomu przez sterownik agregatu, a gdy go nie ma, ręczny wpis. Spalanie z karty producenta |
| Ile prądu zużywa sam agent? | Kilka–kilkanaście sekund pracy GPU na zapytanie, ułamek Wh. Suwaki i obliczenia bez LLM. (Zmierzyć przed finałem) |
| Dlaczego IDE? | Wymóg zadania. Dla technika to konsola: mapa obwodów, procedury i rejestr to pliki, a Air daje gotowy diff, zgodę i widoczne kroki |
| Czy to działa na laptopie? | qwen3:14b na MacBooku Pro M4 24 GB, offline. Docelowo także na osobnym węźle w szpitalu |
