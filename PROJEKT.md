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
Wszystkie liczby pochodzą z raportów w [docs/research/](docs/research/), każde twierdzenie ma tam link. **Przed slajdem otwórz oryginał przynajmniej dla NIK i rozporządzenia MZ.**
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

### 4.1 Co agent robi
1. Odczytuje stan: paliwo, obciążenie agregatów (kW i %), pacjentów, obwody na piętrach.
2. Liczy narzędziami:
   - bilans mocy;
   - czas pracy na paliwie z krzywej spalania z karty agregatu i z prognozy obciążenia w ciągu doby;
   - szansę dotrwania do dostawy metodą Monte Carlo.
3. Proponuje plan odciążenia według priorytetów zatwierdzonych przez szpital i podaje checklistę przełączeń: rozdzielnia, wyłącznik, kolejność.
4. Obwodów wymagających wiedzy medycznej nie odcina. Niczego nie wysyła (mail i telefony w blackoucie nie działają). Daje dyżurnemu na ekranie gotowe pytanie z liczbami, np. „Czy można wstrzymać zabiegi planowe na 6 h? Odzyskamy 32 kW i ok. 1 h paliwa”. Dyżurny zanosi je lekarzowi osobiście, przez gońca albo przez radiotelefon wewnętrzny ([PROCEDURY_SIECIOWE.md §1.3–1.4](PROCEDURY_SIECIOWE.md)). Odpowiedź („lekarz zgodził się na kuchnię, na sterylizację nie”) wpisuje w Air, a agent przelicza plan.
5. Cytuje źródło każdej liczby i zalecenia: `[źródło: calc_balance()]`, `[PROCEDURY_SIECIOWE.md §3.3]`.
6. Gdy dyżurny napisze „zrobione”, proponuje zmianę rejestru stanu: diff w IDE, okno zgody, kopia zapasowa, wpis w czarnej skrzynce.
7. Po dostawie paliwa mówi, co można z powrotem włączyć.

### 4.2 Czego agent nie robi
- Nie przełącza prądu. Niczym nie steruje.
- Nie podejmuje decyzji medycznych.
- Nie podaje liczb z „głowy” modelu.
- Nie potrzebuje internetu ani chmury.

### 4.3 Trzy rodzaje AI (odpowiedź na „to tylko LLM ze skryptami”)
- **LLM (qwen3:14b):** rozumie chaotyczny komunikat, wybiera narzędzia, tłumaczy plan i cytuje źródła.
- **Prognoza obciążenia:** profil dobowy szpitala, docelowo model scikit-learn uczony na danych DOE.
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
| 1:15–1:30 | `simulator.py wypadek` | Panel: 9,5 h paliwa, szansa dotrwania ok. 0% |
| 1:30–2:45 | W Air: „Wypadek masowy, przyjmujemy 20 osób. Co odcinamy?” | Karty narzędzi po kolei, plan z cytatami, checklista, pytanie do lekarza o zabiegi planowe, kuchnię i sterylizację |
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
| **P1 Agent w Air** | `agent.py`, `acp.json.example` | Ollama i qwen3:14b, podpięcie do Air, sprawdzenie diffu i okna zgody, strojenie `SYSTEM_PROMPT` i opisów narzędzi | Pełna ścieżka demo działa w Air 3 razy z rzędu | — |
| **P2 Dane realne** | `grid_config.yaml`, `README.md` (sekcja danych) | Prawdziwa karta katalogowa agregatu (spalanie 25/50/75/100%), moce urządzeń OIOM i sali operacyjnej, źródła | Brak „DO UZUPEŁNIENIA” w README | — |
| **P3 Prognoza ML** | `forecast.py`, `data/` | Wyciąg profilu szpitala z DOE do `data/hospital_load_profile.csv`, model scikit-learn, błąd prognozy | `load_multiplier()` zwraca prognozę z modelu; błąd zapisany dla Monte Carlo | — |
| **P4 Monte Carlo + ML** | `montecarlo.py` | Dodanie błędu prognozy jako trzeciej niepewności | Test przechodzi, wynik w panelu | P3 |
| **P5 Panel** | `dashboard.py` | Czytelny widok na rzutnik: duże liczby, schemat pięter, histogram Monte Carlo | Wygląda dobrze na 1920×1080 obok Air | — |
| **P6 Procedury** | `PROCEDURY_SIECIOWE.md` | Dopracowanie procedur (np. zatrucie CO przy agregacie, tankowanie) w formacie `§x.y.` | Agent cytuje właściwe § w demo | — |
| **P7 Prezentacja** | slajdy, nagranie | 5 slajdów: problem, rozwiązanie, demo, architektura, rozwój; nagranie zapasowe | Wysłane do 11:45 | P1 |

Kolejność, gdy brakuje czasu: P1 → P2 → P5 → P3 → P4 → P6. Jeśli o 6:00 P1 nie działa w Air, porzucamy P3, P4 i P6 i robimy tylko solidne demo.

## 9. Rozwój (slajd „co dalej”)

- **Osobny węzeł awaryjny:** mały komputer na własnym UPS, w odseparowanej sieci, poza główną serwerownią. Agent figuruje w rejestrze jako odbiornik „nie odcinać, 0,05 kW”.
- **Odczyt ze sterowników agregatów i analizatorów po Modbus**, tylko do odczytu.
- **Optymalizator harmonogramu** (`scipy.optimize.milp`): rotacja obwodów w czasie. Przykład z naszych liczb: po odcięciach dwa agregaty pracują na 32% i palą razem ok. 82 l/h, a jeden na ok. 64% paliłby ok. 72 l/h (wartości orientacyjne z obecnej krzywej spalania).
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
