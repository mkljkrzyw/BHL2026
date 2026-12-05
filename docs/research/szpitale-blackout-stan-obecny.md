# Szpitale w wielodniowym blackoucie: stan obecny (Polska + przypadki zagraniczne)

Research do slajdu „problem”. Stan wiedzy na 5.12.2026. Każde twierdzenie ma link. Tam, gdzie czegoś nie udało się ustalić, jest to napisane wprost.

---

## TL;DR

1. **Polskie prawo nie określa, jak długo agregat szpitalny ma pracować ani ile paliwa trzymać.** § 42 rozporządzenia MZ wymaga tylko agregatu z autostartem o mocy ≥30% mocy szczytowej oraz UPS. Paragraf wcześniej (§ 41) wymaga 12-godzinnego zapasu **wody**, a o paliwie nie ma nic ([Dz.U. 2022 poz. 402](https://api.sejm.gov.pl/eli/acts/DU/2022/402/text.html)).
2. **Najnowsza kontrola NIK (P/25/057, luty 2026, 15 szpitali) w ogóle nie badała zapasów paliwa.** W tekście raportu słowo „paliwo” nie pada ani razu. Ustalenia: moc agregatów to 48–162% mocy szczytowej, tylko 7 z 15 szpitali ma agregat ≥100% potrzeb, w 8 z 15 nie robiono prób pod obciążeniem zgodnie z DTR, a w 5 z 15 po godzinach jest tylko elektryk „pod telefonem” ([NIK](https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf)).
3. **MZ nie ma ogólnopolskich danych.** W odpowiedzi na interpelację nr 17242 (11.06.2026) ministerstwo nie podało żadnych liczb, a odpowiedzialność przypisało kierownikowi podmiotu i podmiotowi tworzącemu. Pytanie o scenariusze przerw powyżej 24–48 h zostało bez odpowiedzi ([interpelacja](https://api.sejm.gov.pl/sejm/term10/interpellations/17242/body), [odpowiedź MZ](https://api.sejm.gov.pl/sejm/term10/interpellations/attachment/ATTDV3HTT/i17242-o1.pdf)).
4. **Norma PN-HD 60364-7-710 (IEC 60364-7-710) dotyczy przełączenia i podtrzymania, a nie zarządzania paliwem.** Odbiory klasy ≤0,5 s mają mieć źródło na ≥3 h, odbiory ≤15 s i >15 s na ≥24 h ([IET GN7, rozdz. 9, odwzorowanie sekcji 710](https://electrical.theiet.org/media/1026/gn7-5th-edition-ch09_reprintv2.pdf)). Co robić po 24 h, norma nie mówi.
5. **Za granicą problem dotyczył decyzji i informacji, a nie tylko sprzętu.** W Portugalii 28.04.2025 ustalenie stanu paliwa w szpitalach zajęło Ochronie Ludności „prawie pięć godzin”, a jedna duża porodówka miała ok. 1 h pracy agregatu ([Frontiers in Public Health 2025](https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2025.1630933/full)). Po huraganie Sandy 89% szpitali miało „krytyczne wyzwania”, a połowa z tych, które straciły zasilanie, miała problemy z agregatami ([CBS za HHS OIG](https://www.cbsnews.com/amp/newyork/news/report-nearly-90-percent-of-tri-state-area-hospitals-faced-critical-challenges-during-sandy)).
6. **Ukraina pokazuje, jak wygląda racjonowanie w praktyce.** W 2022 minister zdrowia mówił, że agregaty projektowano na 3–4 h pracy, a przerwy trwają do 3 dni ([NBC/AP](https://www.nbcnews.com/news/world/russia-bombing-ukraine-power-grid-surgeons-doctors-operated-dark-rcna58905)). W 2026 MSF opisuje, że paliwo jest tak ograniczone, że agregatów używa się „tylko w najbardziej krytycznych sytuacjach” ([MSF](https://msfsouthasia.org/ukraine-powering-care-through-the-energy-crisis/)).
7. **Programowalne odciążanie istnieje, ale nie rozwiązuje tego problemu.** Rozwiązania typu ABB Emax 2 / Ekip Power Controller, ETAP iLS czy paralelowe rozdzielnice w szpitalach USA reagują w sekundach na częstotliwość i moc według priorytetów ustawionych przy uruchomieniu. Żadne ze znalezionych rozwiązań nie planuje w horyzoncie godzin i dni pod kątem paliwa i dostaw. Części (ABB Ability EDCS) potrzebują chmury. Nie znaleziono publicznych danych, ile polskich szpitali ma automatyczny zrzut obciążeń. Z dostępnych źródeł wynika, że typowy układ to sztywny podział na sekcję rezerwowaną (z agregatu) i nierezerwowaną, a każda dalsza zmiana to ręczne łączenia w rozdzielni.

### Gotowe zdania na slajd „problem”

- „Polskie przepisy wymagają od szpitala 12 godzin zapasu wody, ale nie określają ani godziny zapasu paliwa do agregatu” (§ 41 i § 42 rozporządzenia MZ, Dz.U. 2022 poz. 402).
- „W 5 z 15 szpitali skontrolowanych przez NIK w nocy i w weekendy nie ma elektryka na miejscu, jest tylko dyżur telefoniczny. W jednym nie było nawet wiadomo, kto go pełni” (NIK P/25/057, 2026).
- „Podczas blackoutu na Półwyspie Iberyjskim ustalenie, ile paliwa mają szpitale, zajęło państwu prawie 5 godzin” (Frontiers in Public Health, 2025).

---

## 1. Wymagania prawne w Polsce

### 1.1 Rozporządzenie MZ (wymagania dla pomieszczeń i urządzeń)

Rozporządzenie Ministra Zdrowia z 26 marca 2019 r. w sprawie szczegółowych wymagań, jakim powinny odpowiadać pomieszczenia i urządzenia podmiotu wykonującego działalność leczniczą, tekst jednolity [Dz.U. 2022 poz. 402](https://api.sejm.gov.pl/eli/acts/DU/2022/402/text.html):

- **§ 42**, w całości: „Rezerwowym źródłem zaopatrzenia szpitala w energię elektryczną jest agregat prądotwórczy wyposażony w funkcję autostartu, zapewniający co najmniej 30% potrzeb mocy szczytowej, a także urządzenie zapewniające odpowiedni poziom bezprzerwowego podtrzymania zasilania.” Przepis **nie określa** czasu pracy, zapasu paliwa, priorytetów odbiorów ani procedury odciążania.
- **§ 41**: „Rezerwowe źródło zaopatrzenia szpitala w wodę zapewnia co najmniej jej 12-godzinny zapas.” Dla wody prawodawca podał horyzont czasowy, dla prądu nie.
- W tekście rozporządzenia nie ma słowa „paliwo” (sprawdzone przeszukaniem pełnego tekstu z linku powyżej).
- Rezerwowe zasilanie z autostartem pojawia się też przy kamerach obserwacji (oddział dziecięcy, izolatki, stacja dializ), ale bez parametrów czasu.

Odpowiedź MZ na interpelację 17242 potwierdza, że to jedyny przepis MZ o zasilaniu rezerwowym, a kontrolę jego spełnienia prowadzi wojewoda jako organ rejestrowy (art. 111 ust. 1 ustawy o działalności leczniczej) ([odpowiedź MZ](https://api.sejm.gov.pl/sejm/term10/interpellations/attachment/ATTDV3HTT/i17242-o1.pdf)).

### 1.2 Warunki techniczne budynków

Rozporządzenie Ministra Infrastruktury z 12 kwietnia 2002 r. w sprawie warunków technicznych, jakim powinny odpowiadać budynki i ich usytuowanie, tekst jednolity [Dz.U. 2022 poz. 1225](https://api.sejm.gov.pl/eli/acts/DU/2022/1225/text.html) (NIK w 2026 powołuje to samo rozporządzenie „ze zm.”):

- **§ 26 ust. 4**: na działkach szpitali „niezależnie od zasilania z sieci, należy zapewnić dodatkowo własne ujęcie wody oraz własne źródło energii elektrycznej i cieplnej”.
- **§ 181 ust. 1**: budynek, w którym zanik napięcia może spowodować zagrożenie życia lub zdrowia, „należy zasilać co najmniej z dwóch niezależnych, samoczynnie załączających się źródeł energii elektrycznej” oraz wyposażyć w samoczynnie załączające się oświetlenie awaryjne.
- **§ 180**: instalacje mają spełniać wymagania Polskich Norm. Przez to odesłanie obowiązuje m.in. PN-HD 60364-7-710.
- Brak wymogu dotyczącego czasu pracy ani paliwa.

NIK dodaje, że od 2005 r. zasilanie z dwóch niezależnych linii nie jest obligatoryjne, choć wszystkie 15 skontrolowanych szpitali je miało ([NIK, s. 24](https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf)).

### 1.3 PN-HD 60364-7-710 (IEC 60364-7-710), pomieszczenia medyczne

Pełny tekst normy jest płatny (PKN). Liczby poniżej pochodzą z IET Guidance Note 7, rozdz. 9, który omawia sekcję 710 BS 7671, zharmonizowaną z HD 60364-7-710 ([IET GN7 ch. 9](https://electrical.theiet.org/media/1026/gn7-5th-edition-ch09_reprintv2.pdf)). Przed cytowaniem na slajdzie warto je sprawdzić w polskim wydaniu normy. Uwaga: wydanie HD z 2025 r. oparte na IEC 60364-7-710:2021 zastępuje HD 60364-7-710:2012, a termin wdrożenia krajowego to 31.10.2026 ([iTeh, HD 60364-7-710](https://standards.iteh.ai/catalog/standards/clc/2e5b52d8-2139-4410-86bc-4a9ad6b2fbe2/hd-60364-7-710-2012); [IEC 60364-7-710:2021](https://webstore.iec.ch/publication/29393)).

- **Grupy pomieszczeń**: 0 (brak aparatury ME z częścią aplikacyjną), 1 (części aplikacyjne zewnętrznie lub inwazyjnie, poza sercem; przerwa zasilania nie zagraża życiu), 2 (zabiegi przy sercu, OIT, sale operacyjne; przerwa zagraża życiu; w grupie 2 zasilanie nie może zaniknąć przy pierwszym doziemieniu, stąd medyczny układ IT) ([Bender](https://www.bender.de/en/solutions/healthcare/power-supply-for-medical-locations-in-accordance-with-iec-60364-7-710/); definicje grup w GN7 rozdz. 9).
- **Klasy czasu przełączenia** (tab. 9.3 GN7, za 560.4.1): bez przerwy (0 s), ≤0,15 s, ≤0,5 s, ≤15 s, >15 s.
- **Zasilanie bezpieczeństwa przejmuje**, gdy napięcie w rozdzielnicy głównej spadnie o >10% na >0,5 s.
- **Źródło ≤0,5 s**: ≥3 h dla lamp operacyjnych, aparatury ME ze źródłem światła (np. endoskopy) i aparatury podtrzymującej życie. Dla dwóch ostatnich czas można skrócić do 1 h, jeśli jest źródło ≤15 s.
- **Źródło ≤15 s**: zasilanie odbiorów „przez minimum 24 h” (oświetlenie ewakuacyjne, wybrane dźwigi, systemy gazów medycznych, sygnalizacja pożaru, aparatura ME w grupie 2 dla zabiegów ratujących życie).
- **Źródło >15 s**: pozostałe odbiory potrzebne do utrzymania szpitala (sterylizacja, HVAC, chłodnictwo, kuchnia, ładowarki akumulatorów), **przyłączane automatycznie lub ręcznie**, też „minimum 24 h”.
- Źródła bezpieczeństwa muszą mieć **monitorowaną i sygnalizowaną gotowość**. Monitorowania poziomu paliwa ani planowania dostaw norma nie przewiduje (w omówieniu GN7 nic takiego nie ma).

**Wniosek dla zespołu:** norma rozstrzyga, co ma się załączyć i w jakim czasie oraz przez ile godzin źródło ma wytrzymać (24 h). Co robić, gdy agregat ma pracować 72 h i więcej, paliwo się kończy albo jeden z kilku agregatów pada, w normie nie ma. To jest luka, którą celuje produkt.

### 1.4 Inne obowiązki pośrednio związane

- **Kwalifikacje**: obsługa agregatów >50 kW wymaga świadectwa kwalifikacyjnego (art. 54 Prawa energetycznego; grupa 1 wg rozporządzenia MKiŚ z 1.07.2022) ([NIK, s. 21 i 51–52](https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf)).
- **Instrukcja eksploatacji urządzeń energetycznych**: obowiązek z rozporządzenia Ministra Energii z 28.08.2019 w sprawie bhp przy urządzeniach energetycznych (Dz.U. 2021 poz. 1210), § 4 ust. 1 pkt 4 i 6 ([NIK, s. 52](https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf)).
- **Akredytacja**: standardy JZ10 (plan na zdarzenia nadzwyczajne) i JZ12 (system zasilania awaryjnego) od 2024 r. dotyczą tylko szpitali akredytowanych ([NIK, s. 53](https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf)).
- **NPOIK (RCB)**: załącznik 2 „Standardy…” z 2013 r. zaleca dla obiektów infrastruktury krytycznej generatory o mocy „wystarczającej do zasilania wszystkich urządzeń wymagających rezerwowania” i zbiorniki oleju napędowego o pojemności uwzględniającej „minimalne wymagania pozwalające na podtrzymanie lub bezpieczne wygaszenie procesów”. Bez liczby godzin, a sam dokument ma charakter rekomendacji ([NPOIK zał. 2, s. 39](https://archiwum.rcb.gov.pl/wp-content/uploads/NPOIK-za%C5%82%C4%85cznik-2.pdf)).

### 1.5 Dla porównania: inne kraje

- **USA (CMS, 42 CFR 482.15)**: szpital z własnym zapasem paliwa musi mieć **plan utrzymania zasilania awaryjnego przez czas trwania sytuacji albo do ewakuacji**. Liczby godzin przepis nie podaje, dopuszcza ją prawo stanowe ([eCFR 482.15](https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-G/part-482/subpart-B/section-482.15)). Przykładowo Michigan wymaga ≥24 h, a według standardów projektowych z 2007 r. 72 h paliwa na miejscu ([Michigan, Emergency Fuel and Water Supply for Hospitals](https://www.michigan.gov/documents/mdch/Emergency_Fuel_and_Water_Supply_for_Hospitals_199271_7.pdf)).
- **Estonia**: szpitale regionalne i centralne mają działać autonomicznie 72 h, ogólne 16 h. Według Terviseamet nie wszystkie to spełniają ([ERR](https://www.err.ee/1608694837/ainult-suured-haiglad-on-valmis-ulatuslikeks-elektrikatkestusteks); daty artykułu nie ustalono).
- **Ukraina**: posiadanie co najmniej jednego generatora przez szpital z oddziałami stacjonarnymi jest warunkiem umowy z NSZU, a za rezerwę paliwa odpowiada kierownictwo placówki ([MOZ Ukrainy, 26.12.2024](https://moz.gov.ua/en/strengthening-ukrainian-hospitals-with-power-equipment-for-uninterrupted-operation-summary-and-key-results)).

---

## 2. Kontrole i raporty o gotowości polskich szpitali

### 2.1 NIK P/25/057 (informacja o wynikach: luty 2026; okres 2023–2024)

„Zapewnienie ciągłości świadczenia usług medycznych w placówkach ochrony zdrowia na wypadek braku zasilania w energię elektryczną ze źródeł zewnętrznych”, Delegatura NIK w Katowicach, 15 szpitali w 5 województwach ([pełny tekst PDF](https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf); [omówienie Bankier/PAP, 26.03.2026](https://www.bankier.pl/wiadomosc/Szpitale-maja-agregaty-ale-czy-maja-procedury-NIK-wytyka-bledy-9104642.html)).

Ustalenia (numery stron według PDF):

| Obszar | Ustalenie |
|---|---|
| Moc agregatów | 48,0–162,2% mocy szczytowej. 7 z 15 powyżej 100% potrzeb (s. 23) |
| Autostart | 2 szpitale w budynkach poza główną lokalizacją miały agregaty z 1984 i 1989 r. bez autostartu. W Krośnie (ul. Grodzka) od zaniku do zasilenia rozdzielnicy mijało **≥5,5 min**, bo pracownik musiał przejść do budynku technicznego i ręcznie uruchomić agregat (s. 23–24) |
| UPS | 2 z 15 bez UPS na blokach i OIT. W Pyrzycach 37 urządzeń bez własnych baterii; NIK zawiadomiła o „bezpośrednim niebezpieczeństwie dla życia lub zdrowia pacjentów”. W Jaworznie przez 224 dni po pożarze UPS blok operacyjny nie miał podtrzymania (s. 24–26) |
| Próby agregatów | Najczęstsza nieprawidłowość: w **8 z 15** brak prób pod obciążeniem lub rzadziej niż wymaga DTR, w 5 z 15 także prób bez obciążenia. Przykład: Jaworzno 2023–2024 tylko bieg jałowy ok. 6 min, zero prób pod obciążeniem, bo próba „wymagała odłączenia zasilania sieciowego” (s. 31–33) |
| Dokumentacja | W 9 z 15 nierzetelne wpisy w książkach agregatu (np. tylko „test”, „brak uwag”) (s. 30) |
| Instrukcje eksploatacji | 8 szpitali nie miało instrukcji eksploatacji agregatów, UPS i rozdzielni, 2 kolejne niekompletne. Najczęstsza przyczyna: brak wiedzy o obowiązku (s. 14–15) |
| Procedury | 1 szpital bez procedur. W 3 brak wskazania osób kierujących akcją, zadań i sposobu komunikacji. W 3 nieaktualne; w Krośnie nieaktualne numery telefonów do m.in. zastępcy dyrektora ds. lecznictwa (s. 18–20) |
| Obsada | Od 1 do 17 osób obsługujących instalacje elektryczne na szpital. W 10 praca zmianowa (elektryk całą dobę), w **5 dyżury telefoniczne po godzinach**, w 1 (Jaworzno) nieformalne „dyżury na telefon” po 15:00. W Chorzowie ok. 6 miesięcy bez nikogo z uprawnieniami >1 kV (s. 20–22) |
| Paliwo | **Nie badano.** W tekście informacji nie ma słowa „paliwo” ani „zapas” (sprawdzone przeszukaniem pełnego tekstu) |
| Odciążanie / priorytety odbiorów | **Nie badano.** Brak w raporcie |
| Łączność | Tylko w kontekście procedur (sposób powiadamiania, aktualność numerów telefonów). Łączności zapasowej (radio, satelita) nie badano |

Wnioski NIK do dyrektorów: próby agregatów zgodne z DTR (albo uzgodniona z producentem modyfikacja), instrukcje eksploatacji, UPS dla bloków i OIT, planowanie przeglądów aparatury (s. 17). Żaden wniosek nie dotyczy paliwa ani długich przerw.

Uwaga: NIK pisze w części ogólnej, że agregat jest przystosowany do pracy „od kilku godzin do kilku dni” (s. 5), ale tego, ile godzin realnie wytrzymają skontrolowane szpitale, nie ustalała.

### 2.2 Ministerstwo Zdrowia

- Interpelacja nr 17242 (M. Sroka, 19.05.2026) pytała o ogólnopolskie dane o agregatach i UPS, audyt krajowy, standardy czasu przełączenia oraz scenariusze przerw >24–48 h ([treść](https://api.sejm.gov.pl/sejm/term10/interpellations/17242/body)).
- Odpowiedź MZ (11.06.2026, podsekretarz K. Kacperczyk) ([PDF](https://api.sejm.gov.pl/sejm/term10/interpellations/attachment/ATTDV3HTT/i17242-o1.pdf)):
  - odpowiedzialność ponosi „kierownik podmiotu”, „również w przypadku zagrożeń typu blackout”, a wykonanie wymagań należy do podmiotu tworzącego;
  - jedynym przepisem jest § 42; kontrolę prowadzi wojewoda;
  - **nie podano żadnych danych ogólnopolskich**, nie zapowiedziano audytu ani standardów i nie odniesiono się do scenariuszy >24–48 h;
  - finansowanie: brak dedykowanego programu na zasilanie awaryjne. Jednostki MZ i uczelni mogą wnioskować o dotacje celowe z części 46 (nabory POPI bez określonego tematu); pozostałe szpitale tylko w ramach ogłaszanych programów, „jeżeli wpisują się w ich kryteria”.

### 2.3 RCB / NPOIK, programy po 2022, ćwiczenia

- NPOIK: zob. 1.4. Rekomendacje bez liczb, z 2013 r. ([NPOIK zał. 2](https://archiwum.rcb.gov.pl/wp-content/uploads/NPOIK-za%C5%82%C4%85cznik-2.pdf); [strona programu](https://www.gov.pl/web/rcb-en/national-critical-infrastructure-protection-program)).
- **Nie znaleziono** ogólnopolskiego programu finansowania agregatów dla szpitali po 2022 r. (z RARS, FPC-19 ani MZ). Znalezione dofinansowania wojewodów dotyczyły m.in. małych agregatów dla stacji pogotowia (Podkarpacie, 2023: 22 agregaty 4–7,5 kW) ([mp.pl](https://www.mp.pl/ratownictwo/aktualnosci/316045,podkarpackie-ambulanse-i-sprzet-dla-pogotowia)). „Program inwestycyjny modernizacji podmiotów leczniczych” na lata 2022–2029 (ok. 5,1 mld zł) finansuje modernizacje ogólnie; nie potwierdzono, czy obejmuje agregaty.
- **Nie znaleziono** publicznych raportów z ćwiczeń blackoutowych w polskich szpitalach ani wyników kontroli wojewodów w zakresie § 42.

---

## 3. Odciążanie w praktyce: jak, kto, kiedy

### 3.1 Jak to jest technicznie zbudowane

- **Typowy polski układ**: rozdzielnia główna z zasilaniem podstawowym i rezerwowym, SZR, agregat i UPS ([wystąpienie NIK, Krosno](https://www.nik.gov.pl/kontrole/wyniki-kontroli-nik/pobierz,lka~p_25_057_202505230831131747981873~id0~01,typ,kj.pdf)). Agregat zasila tzw. **sekcje agregatowe / odbiory rezerwowane**, a sekcje nierezerwowane po zaniku sieci po prostu tracą napięcie. To jest „odciążanie przez projekt”: priorytet ustala projektant, okablowanie go utrwala. Przykład z dokumentu PSE: agregat „musi zapewniać przyjęcie skokowego pełnego obciążenia sekcji agregatowych (I kategorii)” ([PSE](https://www.pse.pl/documents/20182/95765255/Optymalizacja_p_w_AC_i_DC_zatwierdzony_01012019/0ef9d029-f720-43cc-97c8-5fe65ddd15af)). Podobnie ABB: jeśli agregat jest dobrany „tylko do odbiorów priorytetowych”, SZR projektuje się tak, by fizycznie oddzielić odbiory nie-priorytetowe ([ABB, white paper Load Shedding Emax 2](https://library.e.abb.com/public/3c706a61df7649ffada6172f194ec02e/1SDC007119G0201_WP%20Load%20Shedding_rev02-2017..pdf)).
- **Norma wprost dopuszcza ręczne łączenia** dla odbiorów klasy >15 s (sterylizacja, HVAC, kuchnia, chłodnictwo): „automatically or manually” ([IET GN7](https://electrical.theiet.org/media/1026/gn7-5th-edition-ch09_reprintv2.pdf)).
- **Automatyczne (programowalne) zrzucanie obciążeń** istnieje w trzech wariantach:
  1. wbudowane w wyłącznik główny/generatorowy (ABB Emax 2: „Neither PLC neither external relays are needed”, wyzwalanie po spadku częstotliwości i jej szybkości zmian, rozłączane są grupy „not priority loads”) ([ABB WP](https://library.e.abb.com/public/3c706a61df7649ffada6172f194ec02e/1SDC007119G0201_WP%20Load%20Shedding_rev02-2017..pdf));
  2. paralelowe rozdzielnice wieloagregatowe (standard w dużych szpitalach USA), które przy awarii jednego agregatu zrzucają SZR według priorytetów przekaźnikami load-add/load-shed ([HFM Magazine](https://hfmmagazine.com/node/697973); [Cat, NFPA 110](https://www.cat.com/en_US/by-industry/electric-power/Articles/ep-news/ep-news-nfpa-110-2016-design-considerations.html); [CSE](https://www.csemag.com/diagnosing-resolving-ats-timing-issues/));
  3. systemy nadrzędne (ETAP iLS, BMS/EPMS) z tabelami priorytetów (zob. sekcja 6).
- **Ile polskich szpitali ma programowalne odciążanie? Nie da się tego ustalić z publicznych źródeł.** Nie znaleziono statystyki, raportu NIK/MZ ani przeglądu branżowego. NIK w P/25/057 tego nie badała. Znalezione polskie materiały (NIK, przetargi, artykuły) opisują SZR + agregat + UPS, a nie logikę zrzutu. ABB w 2021–2022 przedstawiał Szpital Bielański jako „jedną z nielicznych placówek medycznych w Polsce” z zaawansowanym BMS ([ABB](https://new.abb.com/news/pl/detail/84521/technologie-abb-w-szpitalu-bielanskim-przywrocenie-zasilania-w-milisekundy); strona nie odpowiadała przy próbie pobrania, cytat za wynikiem wyszukiwania). Ostrożny wniosek: w typowym polskim szpitalu powiatowym czy wojewódzkim priorytety są „zaszyte” w podziale sekcji rozdzielni, a każda zmiana w trakcie blackoutu (np. przy awarii jednego z agregatów albo oszczędzaniu paliwa) to **ręczne operacje łącznikami** przez dyżurnego elektryka.
- **Dodatkowa przeszkoda**: w 8 z 15 szpitali brak instrukcji eksploatacji rozdzielni i agregatów ([NIK](https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf)), więc dyżurny nie ma dokumentu, który mówi, którym wyłącznikiem odciąć który oddział.

### 3.2 Kto decyduje

- **Formalnie kierownik podmiotu leczniczego** (dyrektor/zarząd): MZ pisze, że kierownik „odpowiedzialny jest za zapewnienie organizacji pracy gwarantującej bezpieczeństwo, również w przypadku zagrożeń typu blackout” ([odpowiedź MZ](https://api.sejm.gov.pl/sejm/term10/interpellations/attachment/ATTDV3HTT/i17242-o1.pdf)).
- **Operacyjnie**: zależy od procedury wewnętrznej (akredytacja, ISO 9001/14001 albo zarządzenie dyrektora). NIK wskazała, że w 3 z 15 szpitali procedury nie wskazywały osób kierujących akcją, zadań ani sposobu komunikacji. W Toruniu dokument „Systemy Zasilania Awaryjnego” zawierał „wyłącznie opis źródeł zasilania” ([NIK, s. 19](https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf)).
- **Nie znaleziono** polskiego wzorca, który przypisuje decyzję „co odciąć” konkretnej roli (np. szefowi zmiany technicznej vs. dyrektorowi ds. lecznictwa). W praktyce decyzja wymaga połączenia wiedzy technicznej (co jest na której sekcji) i klinicznej (co można przerwać), a te kompetencje mają różne osoby. To wniosek z analizy, a nie twierdzenie ze źródła.

### 3.3 Obsada w nocy i w weekend

- NIK: od 1 (Pyrzyce, gdzie elektryka zastępuje konserwator z uprawnieniami) do 17 (Toruń) pracowników obsługi instalacji elektrycznych na szpital. W 10 z 15 elektryk z uprawnieniami jest na miejscu całą dobę, w 5 z 15 po godzinach i w dni wolne są dyżury według grafików, a w Jaworznie „dyżury na telefon” po 15:00, „w żaden sposób” niesformalizowane ([NIK, s. 20–21](https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf)).
- Rekrutacja jest trudna: w Chorzowie po odejściu jedynego pracownika z uprawnieniami >1 kV szukano następcy ok. 6 miesięcy z powodu „niekonkurencyjnego wynagrodzenia” ([NIK, s. 22](https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf)).
- Uprawnienia: w Wałbrzychu 3 elektryków bez uprawnień na agregaty >50 kW obsługiwało agregat, a w Krośnie kierownik sekcji elektrycznej miał świadectwo tylko do 1 kV ([NIK, s. 22](https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf)).

**Implikacja:** teza „w nocy na miejscu jest jeden dyżurny, a kierownik jest pod telefonem” ma oparcie w danych NIK. Przy blackoucie z padniętą siecią komórkową „pod telefonem” znaczy „nieosiągalny”.

---

## 4. Ukraina 2022–2026

- **Skala**: WHO udokumentowała co najmniej 2881 ataków na ochronę zdrowia od 2022 r. ([WHO, 23.02.2026](https://www.who.int/news/item/23-02-2026-attacks-on-ukraine-s-health-care-increased-by-20-in-2025)). W listopadzie 2022 WHO oceniała, że ok. połowa infrastruktury energetycznej jest uszkodzona ([Al Jazeera](https://www.aljazeera.com/news/2022/11/21/ukrainians-face-life-threatening-winter-as-temperatures-dip-who)).
- **Agregaty projektowane na godziny, przerwy trwające dni**: minister Laszko (XI 2022) mówił, że agregaty projektowano na 3–4 h pracy, a przerwy trwają do 3 dni. Według niego szpitale miały paliwo na 7 dni ([NBC/AP](https://www.nbcnews.com/news/world/russia-bombing-ukraine-power-grid-surgeons-doctors-operated-dark-rcna58905)). We Lwowie po ataku 15.11.2022 chirurg operował przy czołówce ok. 3 minuty, zanim ruszył agregat (tamże).
- **Stan sprzętu**: ocena WHO i MOZ z lipca 2024: 13% szpitali już miało znaczące przerwy, w 33% placówek z dostępnymi generatorami generator nie był zainstalowany lub nie działał, a 16% wszystkich generatorów było wyłączonych ([Health Policy Watch, 13.09.2024](https://healthpolicy-watch.news/ukraines-health-system-braces-for-toughest-winter-yet-amid-russian-attacks-on-critical-infrastructure/)).
- **Liczba generatorów**: 10 413 (I 2024) ([MOZ](https://moz.gov.ua/uk/plan-na-vipadok-blekautiv-jak-ukrainski-likarni-mozhut-pracjuvati-v-umovah-vidkljuchen-svitla)), 11 820 (XII 2024) ([MOZ](https://moz.gov.ua/en/strengthening-ukrainian-hospitals-with-power-equipment-for-uninterrupted-operation-summary-and-key-results)).
- **Priorytetyzacja**: MOZ: z zasilania autonomicznego bez przerwy mają działać „intensive care units, operating rooms and critical equipment”. Paliwo jest na głowie kierownictwa placówki ([MOZ, XII 2024](https://moz.gov.ua/en/strengthening-ukrainian-hospitals-with-power-equipment-for-uninterrupted-operation-summary-and-key-results)). W Kijowie (Reuters, 30.11.2026) szpital na 700 łóżek ma 3 generatory, każdy zasila inną część budynku, priorytetem są sale operacyjne i OIT. Zdarzyło się, że generator nie wystartował i operację kończono przy latarce ze smartfona ([The Star/Reuters](https://www.thestar.com.my/news/world/2026/11/30/kyiv-hospital-races-to-keep-lights-on-as-russia-strikes-worsen)).
- **Racjonowanie paliwa**: MSF (V 2026): placówki mają generatory od władz, ale „fuel supplies are very limited”, więc używa się ich tylko w najbardziej krytycznych sytuacjach. MSF dostarcza baterie i inwertery, żeby zasilać wybrane części placówki, gdy generatora nie można użyć. Priorytety w praktyce: OIT, sale operacyjne, oświetlenie korytarzy do transportu pacjentów ([MSF](https://msfsouthasia.org/ukraine-powering-care-through-the-energy-crisis/)).
- **Logistyka paliwa**: we Lwowie w 2022 region miał umowy ze stacjami paliw na dostawy i był przygotowany na 7–10 dni bez prądu (relacja za wynikiem wyszukiwania; źródło pierwotne nieustalone). Państwo „kieruje rezerwy generatorów i paliwa tam, gdzie potrzeba największa” ([MOZ, 31.01.2026](https://moz.gov.ua/en/minister-of-health-inspects-how-kyiv-medical-facilities-operate-amid-power-outages)).
- **Łączność**: 134 szpitale z Starlinkiem i autonomicznym ogrzewaniem, 65 w pełni autonomicznych (ogrzewanie, woda, łączność) według stanu z I 2024 ([MOZ](https://moz.gov.ua/uk/plan-na-vipadok-blekautiv-jak-ukrainski-likarni-mozhut-pracjuvati-v-umovah-vidkljuchen-svitla)).
- **Czego nie znaleziono**: dokumentu MOZ/WHO z metodyką decyzji „co odciąć” albo listą kontrolną dla inżyniera szpitala. Znalezione źródła opisują sprzęt i priorytety ogólne (OIT, blok), bez procedury decyzyjnej.

---

## 5. Inne przypadki: co zawiodło w decyzjach i informacji

### 5.1 Hiszpania i Portugalia, 28.04.2025 (ok. 10 h i dłużej)

- **Portugalia** (Goiana-da-Silva i in., *Frontiers in Public Health* 13:1630933, 9.07.2025; autorzy opierają się częściowo na doniesieniach prasowych) ([link](https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2025.1630933/full)):
  - ograniczona moc agregatów zmusiła szpitale do triage’u sprzętu;
  - Maternidade Alfredo da Costa miała ok. **1 h** pracy agregatu;
  - o 16:30 duże szpitale zgłaszały „dangerously low fuel levels”;
  - Ochronie Ludności zebranie pełnego obrazu poziomu paliwa i autonomii agregatów zajęło „nearly five hours”. Nie istniał krajowy monitoring w czasie rzeczywistym;
  - tymczasowa siedziba zarządu SNS nie miała agregatu, więc prezes przeniósł się do INEM po łączność; „lack of coordination across hospitals”; EHR niedostępne „within minutes”; w części szpitali nie działało wewnętrzne przywoływanie;
  - rekomendacje: testowane standardy zasilania, monitoring agregatów, uzgodnione z góry protokoły dostaw paliwa.
- **Hiszpania** (Castro-Delgado i in., *Prehospital and Disaster Medicine* 40(6), 12.12.2025) ([link](https://www.cambridge.org/core/product/1182A90851E5F153DBBD4F366A41C776/core-reader)):
  - „many hospitals and ambulance bases were not prepared with stable generators and adequate fuel access”;
  - większość stacji paliw nie działała bez prądu, więc dostęp do paliwa był krytyczny;
  - brak telefonów satelitarnych i radia analogowego; tam, gdzie było VHF, personel słabo znał obsługę; 112 zakłócone;
  - żaden system ratownictwa medycznego w Hiszpanii nie miał planu na blackout.
- **Przykład liczbowy (Hiszpania)**: Hospital Río Hortega (Valladolid) miał 18 000 l paliwa, czyli **31 h autonomii**. Podczas blackoutu zużył 2500 l, a cysterna tego samego dnia dowiozła 5000 l ([Sacyl](https://www.saludcastillayleon.es/HRHortega/en/actualidad/rio-hortega-cuenta-dos-generadores-capacidad-llegar-doblar)). Szpitale w Hiszpanii odwoływały zabiegi nieplanowe i priorytetyzowały opiekę podstawową ([Vanguardia/EFE](https://www.vanguardia.com/mundo/2025/04/28/hospitales-en-espana-suspenden-actividad-no-urgente-tras-apagon-para-priorizar-asistencia-esencial/)).

### 5.2 Huragan Sandy, 2012 (NYU Langone, Bellevue)

- HHS OIG (OEI-06-13-00260, IX 2014), 172 szpitale: **89%** miało „critical challenges” (awarie zasilania i łączności, braki paliwa i łóżek); prawie połowa miała problemy elektryczne, a połowa z tych, które straciły zasilanie, miała problemy z agregatami; 12 ewakuowało pacjentów; **47 szpitali przed burzą dostało zastrzeżenia dot. mediów**, m.in. rzadkie lub błędne testy agregatów; większość miała wcześniej uwagi dotyczące przygotowania kryzysowego, „często w tych samych kwestiach”, które potem zawiodły ([CBS](https://www.cbsnews.com/amp/newyork/news/report-nearly-90-percent-of-tri-state-area-hospitals-faced-critical-challenges-during-sandy); [OIG](https://oig.hhs.gov/reports/all/2014/hospital-emergency-preparedness-and-response-during-superstorm-sandy/)).
- **NYU Langone**: ewakuacja 215 pacjentów, bo oba systemy zapasowe zawiodły; część infrastruktury agregatu stała w zalanej piwnicy; personel ręcznie wentylował pacjentów. Członek zarządu przyznał, że zarząd wiedział o przestarzałych agregatach ([ProPublica, 31.10.2012](https://www.propublica.org/article/why-do-hospitals-generators-keep-failing)).
- **Bellevue**: zalane pompy paliwa w piwnicy, które podawały olej do agregatów na 13. piętrze, mimo uszczelnionych komór; ewakuacja setek pacjentów ([CBS News](https://www.cbsnews.com/news/what-caused-generators-to-fail-at-nyc-hospitals)).
- **Błąd informacyjny**: szpitale zapewniały burmistrza, że systemy zapasowe są gotowe. Według Kellermanna (RAND) dyrekcje szczerze w to wierzyły ([ProPublica](https://www.propublica.org/article/why-do-hospitals-generators-keep-failing)). Decydenci nie mieli prawdziwego obrazu stanu instalacji.

### 5.3 Huragan Maria, Portoryko 2017

- Szpital San Jorge (San Juan) przez kilka godzin nie miał prądu, bo skończył się diesel, i wypisał 40 pacjentów. Dostawy paliwa były doraźne (4000 galonów od wojska „do soboty”) ([NPR via NHPR, 27.09.2017](https://www.nhpr.org/2017-09-27/puerto-rico-hospitals-are-struggling-to-provide-care-after-hurricane-maria)).
- AP: tylko nieliczne z 63 szpitali miały agregaty na pełnej mocy, a część agregatów szybko zawiodła ([WJLA/AP](https://wjla.com/news/nation-world/hurricane-stresses-puerto-ricos-already-weak-health-system)). Liczby z różnych źródeł się różnią, więc należy je traktować jako przybliżone.
- Nie znaleziono raportu GAO ani OIG skupionego na decyzjach energetycznych w szpitalach Portoryko.

### 5.4 Teksas, burza Uri (II 2021)

- Szpitale były zwykle priorytetowe w sieci, więc głównym problemem okazała się **utrata ciśnienia wody**, potrzebnej m.in. do ogrzewania i chłodzenia. Część placówek przeszła na agregaty, wolnostojący SOR w Magnolii najpierw stracił prąd, potem wodę i został zamknięty ([Texas Tribune](https://www.texastribune.org/2021/02/17/austin-texas-hospitals-power-outage-water); [ASPR TRACIE, HCA Tomball](https://files.asprtracie.hhs.gov/documents/no-notice-health-care-facility-water-loss-hca-houston-healthcare-tomball-experience.pdf); [ASPR TRACIE, „Managing the Storm After the Storm”](https://files.asprtracie.hhs.gov/documents/managing-the-storm-after-the-storm-healthcare-in-tx-recovers-from-severe-winter-weather.pdf)).
- Lekcja dla produktu: decyzja o odciążeniu musi uwzględniać zależności między mediami (prąd → pompy wody → kotłownia/chłodnictwo), a nie tylko kilowaty.

### 5.5 Wspólny wzorzec

W każdym z przypadków powtarza się co najmniej jedno z poniższych: (a) nikt nie wiedział na bieżąco, ile paliwa i godzin zostało (Portugalia, Sandy); (b) dostawy paliwa okazały się zawodne, bo bez prądu nie działają stacje, a drogi są nieprzejezdne (Hiszpania, Maria, Sandy); (c) łączność padła razem z siecią (Hiszpania, Portugalia); (d) zawiodła infrastruktura pomocnicza, której nie było w planie (pompy paliwa w piwnicy, woda w Teksasie); (e) decyzje o triage’u sprzętu podejmowano ad hoc.

---

## 6. Narzędzia komercyjne i czego im brakuje

| Narzędzie | Co robi | Ograniczenia w scenariuszu „wiele dni, bez łączności, bez eksperta” |
|---|---|---|
| **ABB Emax 2 + Ekip Power Controller** | Zrzut odbiorów nie-priorytetowych wbudowany w wyłącznik, bez PLC, wyzwalany częstotliwością i jej szybkością zmian albo progiem mocy; priorytety definiuje użytkownik ([ABB WP](https://library.e.abb.com/public/3c706a61df7649ffada6172f194ec02e/1SDC007119G0201_WP%20Load%20Shedding_rev02-2017..pdf)) | Reaguje w sekundach na stan elektryczny. Nie wie nic o paliwie, dostawach ani o tym, które zabiegi trwają. Priorytety ustawia się przy uruchomieniu |
| **ABB Ability EDCS** | Monitoring i Power Controller z chmury; Ekip Com Hub „connects the EDCS to the cloud”; alerty SMS/e-mail ([ABB EDCS](https://new.abb.com/low-voltage/launches/us-abb-ability-edcs/us-pages/what-is-it); [komunikat](https://new.abb.com/news/detail/54913/abb-ability-electrical-distribution-control-system-us-launch-for-cloud-based-energy-management)) | Funkcje zdalne zależą od internetu i SMS, czyli od tego, co pada przy blackoucie. Dokumentacja nie mówi, co działa offline (nie ustalono) |
| **Schneider EcoStruxure Power Monitoring Expert – Healthcare Edition** | Oprogramowanie on-premise do monitoringu zasilania szpitala, raporty pod akredytację (JCAHO), śledzenie testów ([Schneider](https://www.se.com/au/en/product-range/61328-ecostruxure-power-monitoring-expert-healthcare-edition)) | Nastawione na monitoring i raportowanie zgodności. Nie znaleziono opisu funkcji planowania zrzutu w horyzoncie paliwa |
| **ETAP iLS (Intelligent Load Shedding)** | Model sieci + „Dynamic Load Priority tables”, liczy minimalny zrzut MW dla zakłócenia; operator przełącza „load schedules”; stosowany m.in. w szpitalach ([ETAP](https://etap.com/solutions/load-shedding-system)) | Rozwiązanie inżynierskie (głównie przemysł, oil & gas), drogie, wymaga modelu sieci i specjalisty do konfiguracji. Celem jest stabilność częstotliwości, a nie paliwo |
| **Paralelowe rozdzielnice agregatów (USA, NFPA 99/110)** | Przy awarii jednego agregatu zrzucają SZR według priorytetów; dołączają odbiory, gdy przybywa mocy ([HFM](https://hfmmagazine.com/node/697973); [Cat](https://www.cat.com/en_US/by-industry/electric-power/Articles/ep-news/ep-news-nfpa-110-2016-design-considerations.html)) | Priorytety sztywne, na poziomie całego SZR (zgrubne). Rzadkie w polskich szpitalach powiatowych (nie ustalono skali). Nie biorą pod uwagę czasu ani paliwa |
| **BMS (Desigo, WAGO, Asseco itp.)** | Wizualizacja SZR/UPS/rozdzielnic, sterowanie HVAC ([przykład OPZ](https://www.bip.wzp.pl/sites/bip.wzp.pl/files/articles/1adzalaczniknr4doopznapfubms.pdf); [Asseco](https://WWW.ASSECO.PL/files/public/uploads/SwissMed.pdf)) | BMS sam potrzebuje zasilania i sieci. Logika jest pisana przez integratora. Nie znaleziono polskiego wdrożenia z automatycznym zrzutem pod kątem paliwa |

**Czego brakuje we wszystkich znalezionych rozwiązaniach** (synteza; to wniosek z analizy, nie cytat):
1. **Horyzont czasowy**: logika działa w milisekundach i sekundach (stabilność), a problem z tezy rozgrywa się w godzinach i dniach (budżet paliwa).
2. **Wiedza spoza elektryki**: żadne z nich nie uwzględnia stanu dostaw paliwa, trwających zabiegów, obłożenia OIT ani zależności woda–ciepło.
3. **Sztywne priorytety**: ustawiane przy uruchomieniu przez integratora, a zmiana wymaga eksperta.
4. **Zależność od sieci i chmury**: funkcje zdalne (alerty SMS, dashboard w chmurze) padają razem z telekomunikacją.
5. **Brak „instrukcji dla człowieka”**: systemy wykonują łączenia, ale nie tłumaczą dyżurnemu, co ręcznie przełączyć, gdy automatyki brak, a w typowym polskim szpitalu jej nie ma.

---

## Co to znaczy dla tezy problemu

**Teza się broni**, ale wymaga trzech poprawek.

1. **„SZR przełącza w sekundach, ale nie decyduje w horyzoncie godzin/dni”**: potwierdzone. Prawo (§ 42), norma (24 h) i komercyjne systemy kończą się na przełączeniu i stabilności. Żadne źródło nie reguluje gospodarowania paliwem w szpitalu. **Doprecyzować**: w części szpitali agregat ma <100% mocy szczytowej (NIK: od 48%), więc odciążanie jest potrzebne od pierwszej minuty, nie dopiero gdy kończy się paliwo. Zwykle robi je sztywny podział sekcji, a dalsze kroki są ręczne.
2. **„Bez łączności nie da się zadzwonić do kierownika”**: potwierdzone pośrednio. W 5 z 15 szpitali po godzinach jest dyżur telefoniczny, a w 1 niesformalizowany (NIK). W Hiszpanii i Portugalii padła łączność komórkowa i 112. **Poprawić**: nie twierdzić, że „typowo w szpitalu jest jeden elektryk”. NIK pokazuje, że w 10 z 15 elektryk jest na miejscu całą dobę. Lepiej: „w nocy decyzję podejmuje dyżurny bez dostępu do kierownika i bez instrukcji. W 8 z 15 szpitali instrukcji eksploatacji rozdzielni po prostu nie ma”.
3. **Nie przesadzać z „brakiem automatyki”**: programowalny zrzut istnieje (ABB, ETAP, paralelowe rozdzielnice). Mocniejsza i prawdziwa wersja: „automatyka chroni agregat przed przeciążeniem w sekundach, ale nikt nie planuje, jak rozłożyć 18 000 litrów na 72 godziny”. Danych o odsetku polskich szpitali z programowalnym zrzutem nie ma, więc na slajdzie nie podawać liczby.
4. **Dodać wątek informacyjny**: najmocniejszy dowód z zagranicy to nie awarie sprzętu, tylko to, że nikt nie wiedział, ile paliwa zostało (Portugalia: 5 h na zebranie danych), a decyzje o triage’u sprzętu zapadały ad hoc. Agent offline, który zna topologię rozdzielni, stan paliwa i priorytety kliniczne, odpowiada dokładnie na to.
5. **Uwaga na wodę i ciepło**: Teksas i Ukraina pokazują, że odciążanie musi uwzględniać pompy, kotłownię i chłodnictwo, nie tylko oddziały.

---

## Źródła

**Akty prawne i dokumenty państwowe (PL)**
- Rozporządzenie MZ, Dz.U. 2022 poz. 402 (§ 41, § 42): https://api.sejm.gov.pl/eli/acts/DU/2022/402/text.html
- Warunki techniczne, Dz.U. 2022 poz. 1225 (§ 26 ust. 4, § 180, § 181): https://api.sejm.gov.pl/eli/acts/DU/2022/1225/text.html
- NIK P/25/057, Informacja o wynikach kontroli (luty 2026): https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf
- Wystąpienie pokontrolne NIK (Krosno): https://www.nik.gov.pl/kontrole/wyniki-kontroli-nik/pobierz,lka~p_25_057_202505230831131747981873~id0~01,typ,kj.pdf
- Bankier/PAP o raporcie NIK (26.03.2026): https://www.bankier.pl/wiadomosc/Szpitale-maja-agregaty-ale-czy-maja-procedury-NIK-wytyka-bledy-9104642.html
- Interpelacja 17242: https://api.sejm.gov.pl/sejm/term10/interpellations/17242/body
- Odpowiedź MZ na interpelację 17242 (11.06.2026): https://api.sejm.gov.pl/sejm/term10/interpellations/attachment/ATTDV3HTT/i17242-o1.pdf
- NPOIK, zał. 2 „Standardy…” (RCB, 2013): https://archiwum.rcb.gov.pl/wp-content/uploads/NPOIK-za%C5%82%C4%85cznik-2.pdf
- NPOIK, strona programu: https://www.gov.pl/web/rcb-en/national-critical-infrastructure-protection-program
- PSE, wymagania dla sekcji agregatowych: https://www.pse.pl/documents/20182/95765255/Optymalizacja_p_w_AC_i_DC_zatwierdzony_01012019/0ef9d029-f720-43cc-97c8-5fe65ddd15af
- mp.pl, agregaty dla pogotowia (Podkarpacie): https://www.mp.pl/ratownictwo/aktualnosci/316045,podkarpackie-ambulanse-i-sprzet-dla-pogotowia

**Normy i literatura techniczna**
- IET Guidance Note 7, rozdz. 9 (sekcja 710): https://electrical.theiet.org/media/1026/gn7-5th-edition-ch09_reprintv2.pdf
- IEC 60364-7-710:2021: https://webstore.iec.ch/publication/29393
- HD 60364-7-710 (status wydań): https://standards.iteh.ai/catalog/standards/clc/2e5b52d8-2139-4410-86bc-4a9ad6b2fbe2/hd-60364-7-710-2012
- Bender, IEC 60364-7-710: https://www.bender.de/en/solutions/healthcare/power-supply-for-medical-locations-in-accordance-with-iec-60364-7-710/
- Inżynier Budownictwa, „Systemy zasilania rezerwowego – cz. II” (2017): https://inzynierbudownictwa.pl/systemy-zasilania-rezerwowego-cz-ii/
- HFM Magazine, paralleling sequences: https://hfmmagazine.com/node/697973
- Cat, NFPA 110 design considerations: https://www.cat.com/en_US/by-industry/electric-power/Articles/ep-news/ep-news-nfpa-110-2016-design-considerations.html
- CSE, ATS timing: https://www.csemag.com/diagnosing-resolving-ats-timing-issues/

**Regulacje zagraniczne**
- eCFR 42 CFR 482.15: https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-G/part-482/subpart-B/section-482.15
- Michigan, Emergency Fuel and Water Supply for Hospitals: https://www.michigan.gov/documents/mdch/Emergency_Fuel_and_Water_Supply_for_Hospitals_199271_7.pdf
- ERR (Estonia): https://www.err.ee/1608694837/ainult-suured-haiglad-on-valmis-ulatuslikeks-elektrikatkestusteks

**Ukraina**
- WHO, 23.02.2026: https://www.who.int/news/item/23-02-2026-attacks-on-ukraine-s-health-care-increased-by-20-in-2025
- Health Policy Watch, 13.09.2024: https://healthpolicy-watch.news/ukraines-health-system-braces-for-toughest-winter-yet-amid-russian-attacks-on-critical-infrastructure/
- NBC/AP, XI 2022: https://www.nbcnews.com/news/world/russia-bombing-ukraine-power-grid-surgeons-doctors-operated-dark-rcna58905
- Al Jazeera, 21.11.2022: https://www.aljazeera.com/news/2022/11/21/ukrainians-face-life-threatening-winter-as-temperatures-dip-who
- MOZ Ukrainy, plan na blackout (30.01.2024): https://moz.gov.ua/uk/plan-na-vipadok-blekautiv-jak-ukrainski-likarni-mozhut-pracjuvati-v-umovah-vidkljuchen-svitla
- MOZ Ukrainy, podsumowanie (26.12.2024): https://moz.gov.ua/en/strengthening-ukrainian-hospitals-with-power-equipment-for-uninterrupted-operation-summary-and-key-results
- MOZ Ukrainy, Kijów (31.01.2026): https://moz.gov.ua/en/minister-of-health-inspects-how-kyiv-medical-facilities-operate-amid-power-outages
- MSF, V 2026: https://msfsouthasia.org/ukraine-powering-care-through-the-energy-crisis/
- Reuters via The Star, 30.11.2026: https://www.thestar.com.my/news/world/2026/11/30/kyiv-hospital-races-to-keep-lights-on-as-russia-strikes-worsen

**Półwysep Iberyjski 2025**
- Frontiers in Public Health 13:1630933: https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2025.1630933/full
- Prehospital and Disaster Medicine 40(6): https://www.cambridge.org/core/product/1182A90851E5F153DBBD4F366A41C776/core-reader
- Hospital Río Hortega (Sacyl): https://www.saludcastillayleon.es/HRHortega/en/actualidad/rio-hortega-cuenta-dos-generadores-capacidad-llegar-doblar
- Vanguardia/EFE: https://www.vanguardia.com/mundo/2025/04/28/hospitales-en-espana-suspenden-actividad-no-urgente-tras-apagon-para-priorizar-asistencia-esencial/

**USA (Sandy, Maria, Uri)**
- HHS OIG OEI-06-13-00260: https://oig.hhs.gov/reports/all/2014/hospital-emergency-preparedness-and-response-during-superstorm-sandy/
- CBS o raporcie OIG: https://www.cbsnews.com/amp/newyork/news/report-nearly-90-percent-of-tri-state-area-hospitals-faced-critical-challenges-during-sandy
- CBS, przyczyny awarii agregatów: https://www.cbsnews.com/news/what-caused-generators-to-fail-at-nyc-hospitals
- ProPublica, 31.10.2012: https://www.propublica.org/article/why-do-hospitals-generators-keep-failing
- NPR via NHPR, 27.09.2017: https://www.nhpr.org/2017-09-27/puerto-rico-hospitals-are-struggling-to-provide-care-after-hurricane-maria
- WJLA/AP: https://wjla.com/news/nation-world/hurricane-stresses-puerto-ricos-already-weak-health-system
- Texas Tribune, 17.02.2021: https://www.texastribune.org/2021/02/17/austin-texas-hospitals-power-outage-water
- ASPR TRACIE, HCA Tomball: https://files.asprtracie.hhs.gov/documents/no-notice-health-care-facility-water-loss-hca-houston-healthcare-tomball-experience.pdf
- ASPR TRACIE, Managing the Storm After the Storm: https://files.asprtracie.hhs.gov/documents/managing-the-storm-after-the-storm-healthcare-in-tx-recovers-from-severe-winter-weather.pdf

**Producenci**
- ABB, White Paper Load Shedding Emax 2: https://library.e.abb.com/public/3c706a61df7649ffada6172f194ec02e/1SDC007119G0201_WP%20Load%20Shedding_rev02-2017..pdf
- ABB Ability EDCS: https://new.abb.com/low-voltage/launches/us-abb-ability-edcs/us-pages/what-is-it
- ABB EDCS, komunikat: https://new.abb.com/news/detail/54913/abb-ability-electrical-distribution-control-system-us-launch-for-cloud-based-energy-management
- ABB, Szpital Bielański: https://new.abb.com/news/pl/detail/84521/technologie-abb-w-szpitalu-bielanskim-przywrocenie-zasilania-w-milisekundy
- Schneider PME Healthcare Edition: https://www.se.com/au/en/product-range/61328-ecostruxure-power-monitoring-expert-healthcare-edition
- ETAP iLS: https://etap.com/solutions/load-shedding-system
- Przykład OPZ BMS (SZR/UPS): https://www.bip.wzp.pl/sites/bip.wzp.pl/files/articles/1adzalaczniknr4doopznapfubms.pdf
- Asseco, SwissMed BMS: https://WWW.ASSECO.PL/files/public/uploads/SwissMed.pdf

**Czego nie udało się ustalić**
- Odsetka polskich szpitali z programowalnym (automatycznym) zrzutem obciążeń.
- Typowych zapasów paliwa w polskich szpitalach (w godzinach). Brak danych publicznych; NIK tego nie badała, MZ danych nie podał.
- Ogólnopolskiego programu finansowania agregatów dla szpitali po 2022 r.
- Raportów z ćwiczeń blackoutowych w polskich szpitalach i wyników kontroli wojewodów z § 42.
- Dosłownego brzmienia polskiego wydania PN-HD 60364-7-710 (liczby w tym pliku pochodzą z IET GN7, które odwzorowuje sekcję 710).
- Zachowania ABB EDCS i podobnych systemów chmurowych przy braku internetu.
