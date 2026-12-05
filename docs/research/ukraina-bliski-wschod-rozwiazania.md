# Szpitale w wielodniowym blackoucie: Ukraina i Bliski Wschód (2021–2026)

Research dla agenta AI dyżurnego elektryka szpitala. Stan na 5.12.2026. Każde twierdzenie ma link. Gdzie źródło znam tylko ze streszczenia wyszukiwarki (strona zwróciła 403/502), piszę to przy nim. Kolejność odciążania z sekcji 4 to nasza synteza, nie oficjalny standard.

---

## TL;DR

- **Ukraina ma wymóg paliwowy, Polska nie.** W grudniu 2022 minister zdrowia Liaszko zapowiedział co najmniej 5-dniowy zapas paliwa dla alternatywnych źródeł zasilania szpitali. Za zapas odpowiadają obwodowe sztaby operacyjne i dyrekcje szpitali ([espreso.tv, 9.12.2022](https://espreso.tv/moz-dlya-likaren-ukraini-sformuvali-pyatidenniy-zapas-palnogo-na-vipadok-trivalikh-vidklyuchen-elektroenergii)). Szpital z oddziałami stacjonarnymi musi mieć co najmniej jeden agregat, bo bez niego nie dostanie kontraktu z NSZU ([MOZ, 26.12.2024](https://moz.gov.ua/en/strengthening-ukrainian-hospitals-with-power-equipment-for-uninterrupted-operation-summary-and-key-results)).
- **Ukraina postawiła na sprzęt, procedur nie opublikowano.** Szpitale mają ok. 11 820 agregatów ([MOZ, 20.02.2025](https://moz.gov.ua/en/medical-facilities-have-about-12-000-generators-for-uninterrupted-operation)), do tego PV z magazynami („Promień Nadziei”: >100 placówek, >9 MW, ok. 10 MWh) ([KMU, 14.09.2026](https://www.kmu.gov.ua/en/news/ponad-100-zakladiv-okhorony-zdorovia-vzhe-vyrobliaiut-elektroenerhiiu-u-mezhakh-proiektu-promin-nadii)) i ponad 1200 Tesla Powerwall 2 od Direct Relief ([Direct Relief, 19.12.2024](https://www.directrelief.org/2024/12/keeping-ukraines-healthcare-system-running-as-winter-energy-crunch-looms/)). Publicznej, ujednoliconej procedury „co odciąć w jakiej kolejności” nie znalazłem. MOZ podaje tylko priorytety (OIOM, bloki operacyjne, stacje tlenowe, sprzęt krytyczny), a resztę zostawia dyrekcji szpitala.
- **Agregaty zawodzą.** Ocena WHO i MOZ z lipca 2024 wykazała, że w ok. 33% placówek mających agregaty nie były one zainstalowane albo nie działały ([Health Policy Watch, 13.09.2024](https://healthpolicy-watch.news/ukraines-health-system-braces-for-toughest-winter-yet-amid-russian-attacks-on-critical-infrastructure/)). W styczniu 2026 r. agregat 400 kW w Kijowskim Miejskim Szpitalu Ratunkowym nie odpalił ([UNN, 30.09.2026](https://unn.ua/en/news/generators-wells-and-mobile-boiler-houses-how-kyivs-hospitals-are-preparing-for-winter)).
- **W Gazie, Libanie, Syrii i Jemenie odciąża się ręcznie i doraźnie.** Al-Shifa w lipcu 2025 wyłączyła dializy, żeby starczyło prądu dla OIOM-u i bloku operacyjnego ([Al Jazeera, 10.07.2025](https://www.aljazeera.com/news/2025/7/10/more-than-100-premature-babies-at-risk-in-gaza-as-hospitals-run-out-of-fuel)). Nasser wprowadził rotacyjne wyłączenia między budynkami ([streszczenie wyszukiwarki, SCMP](https://www.scmp.com/news/world/middle-east/article/3367095/lives-serious-risk-gazas-hospitals-homes-battle-fuel-shortages)). Szpital im. Rafika Haririego w Bejrucie w 2021 r. uruchamiał 2 z 7 agregatów i wyłączył większość klimatyzacji ([Al Jazeera, 16.08.2021](https://www.aljazeera.com/news/2021/8/16/fuel-shortages-leave-lebanese-hospitals-in-critical)).
- **Izrael:** MZ poleciło szpitalom zgromadzić olej napędowy i leki oraz przygotować scenariusze „Alta” (długi blackout) i „samotna wyspa”. Publicznej liczby dni zapasu paliwa nie znalazłem.
- **Narzędzia cyfrowe (WHO Hospital Safety Index, HOMER, SEforALL/Energizing Health, audyty UNDP) służą do oceny i projektowania przed kryzysem.** Żadne ze znalezionych nie liczy offline, na bieżąco, planu odciążeń po piętrach na podstawie stanu paliwa i niepewnych dostaw. Agent zespołu wypełniałby tę lukę.

---

## 1. Ukraina 2022–2026

### 1.1 Ramy regulacyjne i kto decyduje

| Element | Co wiadomo | Źródło |
|---|---|---|
| Zapas paliwa | Minimum 5 dni dla alternatywnych źródeł zasilania („як мінімум, 5-денний запас пального”). Plany pojawiły się we wrześniu 2022, w grudniu 2022 minister uznał je za zrealizowane. Za zapas odpowiadają sztaby operacyjne przy obwodowych departamentach zdrowia, dostawy paliwa koordynuje Ministerstwo Gospodarki. | [espreso.tv, 9.12.2022](https://espreso.tv/moz-dlya-likaren-ukraini-sformuvali-pyatidenniy-zapas-palnogo-na-vipadok-trivalikh-vidklyuchen-elektroenergii); [MOZ: 600 agregatów](https://moz.gov.ua/en/more-than-600-generators-will-be-installed-in-ukrainian-hospitals) |
| Wcześniejsza deklaracja | Listopad 2022: według ministra szpitale mają paliwo na 7 dni, a agregaty są „projektowane na 3–4 godziny” pracy, podczas gdy wyłączenia trwały do 3 dni. | [NBC News, 2022](https://www.nbcnews.com/news/world/russia-bombing-ukraine-power-grid-surgeons-doctors-operated-dark-rcna58905) |
| Odpowiedzialność szpitala | „The management of the medical institution should take care of the fuel reserve for generators and check their performance.” | [MOZ, 26.12.2024](https://moz.gov.ua/en/strengthening-ukrainian-hospitals-with-power-equipment-for-uninterrupted-operation-summary-and-key-results) |
| Warunek kontraktu NSZU | Szpital z oddziałami stacjonarnymi musi mieć co najmniej 1 agregat („щонайменше одного генератора є умовою для контрактування із НСЗУ”). | [MOZ, 30.01.2024](https://moz.gov.ua/uk/plan-na-vipadok-blekautiv-jak-ukrainski-likarni-mozhut-pracjuvati-v-umovah-vidkljuchen-svitla) |
| Priorytety zasilania (oficjalnie) | „operating rooms, intensive care units, oxygen stations and other critical equipment” | [MOZ, 20.02.2025](https://moz.gov.ua/en/medical-facilities-have-about-12-000-generators-for-uninterrupted-operation); [MOZ, 8.12.2023](https://moz.gov.ua/uk/a-jakscho-blekaut-jak-ukrainski-likarni-pracjuvatimut-v-umovah-vidkljuchen-svitla) |
| Plany kryzysowe | MZ sprawdza w Kijowie autonomię placówek (prąd, ciepło, woda) i gotowość do długich wyłączeń „w ramach planów kryzysowych”. Państwo kieruje rezerwy agregatów i paliwa tam, gdzie potrzeba jest największa. Z 21 placówek kijowskiej sieci 14 (67%) jest w pełni autonomicznych. | [MOZ, 31.01.2026](https://moz.gov.ua/en/minister-of-health-inspects-how-kyiv-medical-facilities-operate-amid-power-outages) |

**Czego nie znalazłem:** publicznego dokumentu MOZ z kolejnością odcinania oddziałów, normy zużycia paliwa ani metodyki racjonowania. Komunikaty MOZ wymieniają priorytety i wskazują dyrekcję jako odpowiedzialną, procedury nie podają. W praktyce decyzja należy do dyrektora i służb technicznych szpitala, a zapasami i alokacją rezerw zarządza obwód.

### 1.2 Harmonogramy wyłączeń (grafiki) i status szpitala u operatora sieci

- Dwa typy wyłączeń: **GAV (awaryjne)** na polecenie dyspozytora Ukrenergo, z wolumenem w MW, wykonywane w ciągu 15 minut, bez uprzedzenia; **GPV (godzinowe, stabilizacyjne)**, wprowadzone 25.03.2024, przy których zasilanie infrastruktury krytycznej ma być nieprzerwane ([Ministerstwo Energetyki](https://www.mev.gov.ua/en/storinka/why-are-electricity-outage-schedules-introduced-and-what-types-outages-exist)).
- Przy GPV obiekty infrastruktury krytycznej („water utilities, heat supply facilities, hospitals, defense enterprises”) nie są odłączane. Listę zatwierdzają obwodowe administracje wojskowe. GAV może jednak zostać zastosowane „regardless of the previously prepared GPV” ([Ministerstwo Energetyki, 13.11.2025](https://www.mev.gov.ua/en/news/clarification-reasons-power-outages-and-distribution-electricity-between-regions)). Dla agenta oznacza to, że status „szpital chroniony” obowiązuje przy wyłączeniach planowych, a przy awaryjnych gwarancji nie ma.
- Ukrenergo nie układa grafików dla odbiorców. Robią to operatorzy dystrybucyjni (OSD) dla 6 kolejek (12 podkolejek) ([Ministerstwo Energetyki, 13.11.2025](https://www.mev.gov.ua/en/news/clarification-reasons-power-outages-and-distribution-electricity-between-regions)).
- **Aplikacje:** Yasno (DTEK) publikuje wieczorem grafik faktyczny na następny dzień i grafik prawdopodobny na tydzień, a 30 minut przed wyłączeniem i po powrocie zasilania wysyła push ([112.ua](https://112.ua/en/grafiki-vidklucen-yasno-ak-zrozumiti-koli-svitlo-tocno-bude-120794); [112.ua](https://112.ua/en/ukrainciv-pocnut-poperedzati-pro-vidklucenna-svitla-cerez-smartfoni-detali-38523)). Aplikacja „Svitlo” z 2022 r. pobierała dane z Yasno ([mezha.ua, 26.11.2022](https://mezha.ua/2022/11/26/svitlo/)). Nie ustaliłem, czy działa nadal. Nie znalazłem też aplikacji grafikowej przeznaczonej dla szpitali; Yasno i Svitlo są skierowane do gospodarstw domowych.
- Skala: Yasno ostrzegało, że w części regionów wyłączenia mogą trwać ponad 16 godzin na dobę ([Kyiv Post](https://www.kyivpost.com/post/68344); daty artykułu nie zweryfikowałem).

### 1.3 Sprzęt: agregaty, baterie, PV, ciepło, woda

**Agregaty**
- Ok. 11 820 agregatów w placówkach. MZ koordynowało dostawę 3 650 nowych; darczyńcy to m.in. UNITED24 (652), WHO (254), UNOPS (250), program z ZEA (601) ([MOZ, 26.12.2024](https://moz.gov.ua/en/strengthening-ukrainian-hospitals-with-power-equipment-for-uninterrupted-operation-summary-and-key-results)). Na początku 2024 r. były to głównie urządzenia „małej i średniej mocy” ([MOZ, 8.12.2023](https://moz.gov.ua/uk/a-jakscho-blekaut-jak-ukrainski-likarni-pracjuvatimut-v-umovah-vidkljuchen-svitla)).
- **Niezawodność:** w lipcu 2024 w ok. 33% placówek mających agregaty nie były one zainstalowane albo nie działały, a ok. 16% wszystkich agregatów było offline ([Health Policy Watch, 13.09.2024](https://healthpolicy-watch.news/ukraines-health-system-braces-for-toughest-winter-yet-amid-russian-attacks-on-critical-infrastructure/)).
- **Incydent ze stycznia 2026:** w Kijowskim Miejskim Szpitalu Ratunkowym agregat 400 kW nie odpalił. Personel pracował przy latarkach, potem podłączono małe agregaty mobilne do głównych węzłów, a Państwowa Służba Ratunkowa przywiozła dodatkowy agregat, którym uruchomiono główny. Wniosek władz: placówki przyjmujące politraumę dostają dodatkowe agregaty rezerwowe ([UNN, 30.09.2026](https://unn.ua/en/news/generators-wells-and-mobile-boiler-houses-how-kyivs-hospitals-are-preparing-for-winter)).

**Magazyny energii**
- Direct Relief i rząd Polski przekazały 2 519 Tesla Powerwall 2 (13,5 kWh, 160 kg), z czego 1 231 trafiło do ochrony zdrowia. Przełączenie następuje z opóźnieniem „a fraction of a second”, podczas gdy agregat potrzebuje ok. 5 minut do pełnej mocy ([Direct Relief, 19.12.2024](https://www.directrelief.org/2024/12/keeping-ukraines-healthcare-system-running-as-winter-energy-crunch-looms/)).
- **Przykład listy odbiorów krytycznych:** w Narodowym Instytucie Raka w Kijowie 10 Powerwalli zasila oświetlenie awaryjne 8 z 17 sal operacyjnych, monitorowanie anestezjologiczne, oddział przetoczeń krwi, laboratorium pilne, zamrażarkę próbek (−74°C) i 3 sale OIOM dla 13 pacjentów ([Direct Relief, 19.12.2024](https://www.directrelief.org/2024/12/keeping-ukraines-healthcare-system-running-as-winter-energy-crunch-looms/)).
- Rozproszone dostawy stacji EcoFlow: 37 sztuk dla Ochmatdytu ([Ochmatdyt](https://ohmatdyt.com.ua/?p=25917)) oraz 300 systemów bateryjnych dla placówek w 20 obwodach ([MOZ](https://moz.gov.ua/en/backup-power-during-power-outages-healthcare-facilities-in-20-regions-of-ukraine-received-300-battery-systems)).

**PV + magazyn**
- **„Promień Nadziei” (Komisja Europejska, Min. Energetyki, MOZ; Ukraine Energy Support Fund, koordynacja Sekretariatu Wspólnoty Energetycznej):** >100 placówek w 23 obwodach, >9 MW PV, ok. 10 MWh magazynów, ok. 285 projektów w realizacji, 687 placówek priorytetowych. Systemy zasilają respiratory, inkubatory, oświetlenie sal operacyjnych i przechowywanie leków oraz krwi ([KMU/MOZ, 14.09.2026](https://www.kmu.gov.ua/en/news/ponad-100-zakladiv-okhorony-zdorovia-vzhe-vyrobliaiut-elektroenerhiiu-u-mezhakh-proiektu-promin-nadii)).
- **Bank Światowy, projekt HEAL:** 130 instalacji (PV, inwertery, baterie) w przychodniach. Między lutym a październikiem 2025 pobór z sieci spadł średnio o 48%; przychodnia w Myrotskem ma 36 h autonomii ([World Bank, 24.11.2025](https://www.worldbank.org/en/news/feature/2025/11/21/ukraines-health-clinics-use-solar-power-to-overcome-electrical-outages)).
- **UNICEF + MOZ:** PV z bateriami w 98 placówkach, 13,4 mln USD ([MOZ](https://moz.gov.ua/en/98-healthcare-facilities-to-receive-solar-power-systems-to-ensure-uninterrupted-operations-this-winter-thanks-to-the-efforts-of-the-ministry-of-health-and-unicef)).
- **UNDP:** hybrydowe elektrownie PV w szpitalu nr 8 w Charkowie (Norwegia) ([UNDP](https://undp.org/node/515346)). Audyty energetyczne 26 placówek z UE we wrześniu i październiku 2023 objęły analizę zużycia, ankiety personelu i inspekcje budynków; szacowany spadek zużycia dzięki PV to ok. 25% ([EEAS/UE, 15.12.2023](https://www.eeas.europa.eu/delegations/ukraine/eu-and-undp-spearhead-energy-resilience-ukraines-hospitals_en)). W październiku 2025 UNDP i Ministerstwo Rozwoju podpisały umowę na 16,5 mln EUR (EBI) na PV, pompy ciepła i baterie w szkołach i szpitalach ([Ukraińska Prawda, 14.10.2025](https://www.pravda.com.ua/eng/news/2025/10/14/8002706)).
- Ograniczenie zimowe: w opisanym przez Reutersa szpitalu kijowskim PV na dachu daje zimą ok. 10% mocy ([Reuters przez The Star, 30.11.2026](https://www.thestar.com.my/news/world/2026/11/30/kyiv-hospital-races-to-keep-lights-on-as-russia-strikes-worsen)).

**Kogeneracja i gazowe mini-elektrownie**
- USAID zamówił 91 jednostek kogeneracyjnych dla 32 miast. Do lipca 2024 podłączono 18, a jako barierę wskazywano finansowanie ([Interfax, 9.07.2024](https://interfax.com/newsroom/top-stories/104144/); [Ukraińska Prawda, 15.02.2024](https://pravda.com.ua/eng/news/2024/02/15/7442036/index.amp)). Jednostki trafiały głównie do miejskich kotłowni.
- UE/UNDP (Norwegia, Szwecja): 6 jednostek gazowo-tłokowych dla Charkowa, które mają poprawić zasilanie ok. 47 szpitali w mieście ([UNDP](https://www.undp.org/ukraine/press-releases/ukraine-receives-gas-piston-cogeneration-units-support-kharkivs-critical-energy-needs), wg streszczenia wyszukiwarki).
- **Nie znalazłem** potwierdzonej kogeneracji zainstalowanej w konkretnym szpitalu. Szpitale opierają się na agregatach diesla i PV z bateriami, a kogeneracja zasila sieć miejską i ciepłownictwo.

**Ciepło i woda (blackout to więcej niż prąd)**
- W 2024 r. 278 szpitali miało kotłownie na paliwo stałe, 127 własne studnie, 134 Starlinka. 65 szpitali było w pełni autonomicznych pod względem ciepła, wody i łączności ([MOZ, 30.01.2024](https://moz.gov.ua/uk/plan-na-vipadok-blekautiv-jak-ukrainski-likarni-mozhut-pracjuvati-v-umovah-vidkljuchen-svitla)).
- Kijów ma 69 mobilnych kotłowni na diesel. Dyrektor kijowskiego departamentu zdrowia: studnia to nie tylko woda pitna, ale też praca bloków operacyjnych i sterylizacji ([streszczenie wyszukiwarki, UNN](https://unn.ua/en/news/so-that-no-hospital-has-to-stop-operating-the-kyiv-city-state-administration-explained-how-preparations-for-winter-at-medical-facilities-are-progressing)).
- Szpital na 700 łóżek (dyr. Serhij Dubrow) ma 3 agregaty, każdy na inną sekcję; studnię 140 m o wydajności 6–8 m³/h, która zasilała cały szpital przez ok. 2 doby; kuchnię na agregacie (po tym, jak blackouty sparaliżowały catering zewnętrzny); kotłownię na pellet (Bank Światowy/WHO). Po dużych atakach najpierw przywraca się zasilanie bloków operacyjnych i OIOM-u. Przy laparoskopii chirurdzy czekają na przełączenie zasilania ([Reuters przez The Star, 30.11.2026](https://www.thestar.com.my/news/world/2026/11/30/kyiv-hospital-races-to-keep-lights-on-as-russia-strikes-worsen)).

**„Punkty Niezłomności” (Пункти незламності)**
- Od listopada 2022: ogrzewane punkty z agregatem, wodą i internetem (Starlink/xPON). Ponad 13 000 przygotowanych pod koniec 2022 r. ([Interfax-Ukraina](https://ua.interfax.com.ua/news/general/941845-amp.html); [Wikipedia](https://en.wikipedia.org/wiki/Points_of_Invincibility)). Służą ludności, nie szpitalom. Dla agenta są istotne o tyle, że pokazują model „minimalnego pakietu odbiorów” (ciepło, ładowanie, łączność) i mogą być miejscem, do którego wypisuje się lżej chorych pacjentów.

### 1.4 Jak szpitale faktycznie decydują, co zasilać

- **Lwów:** inkubatory i OIOM przełączane na agregat „w ciągu sekund”. Operacje trwają dalej, planowe są wstrzymywane; zdarzało się planowanie zabiegów na godziny, gdy jest prąd ([streszczenie wyszukiwarki, BBC przez Yahoo](https://uk.news.yahoo.com/lights-ukraine-doctors-face-darkest-143435542.html)).
- **Obwodowe centrum perinatalne w Kijowie:** priorytet mają OIOM noworodków, sale operacyjne i porodowe ([streszczenie wyszukiwarki, UNICEF](https://www.unicef.org/ukraine/en/stories/unicef-generators-power-hospitals)).
- **Chersoń, 2022:** „The breathing machines don't work, the X-ray machines don't work” ([NBC News](https://www.nbcnews.com/news/world/russia-bombing-ukraine-power-grid-surgeons-doctors-operated-dark-rcna58905)).
- **MSF:** przy ograniczonym paliwie agregaty uruchamiano tylko w najbardziej krytycznych sytuacjach ([streszczenie wyszukiwarki, msfsouthasia.org](https://msfsouthasia.org/?p=23817)).
- **Narzędzi cyfrowych** do planowania odciążeń w ukraińskich szpitalach nie znalazłem. W publicznych źródłach widać sprzęt, priorytety i odpowiedzialność dyrekcji, ale nie oprogramowanie.

---

## 2. Bliski Wschód

### 2.1 Izrael

- **Polecenie MZ:** szpitale w całym kraju mają zapewnić „adequate supplies of medications and diesel fuel for generators” na wypadek załamania sieci i zgromadzić zapasy na co najmniej 3 miesiące. Szpital Rabin deklaruje, że może działać jako „samotna wyspa” na agregatach przez 3 miesiące. Zabiegi nienaglące mogą być przełożone, a każdy oddział ma rozkaz przenosin do strefy chronionej ([Ynet, ok. sierpnia 2024](https://www.ynetnews.com/health_science/article/rjwhcyrcr)). Dyrektor Galilee Medical Center mówił w tym samym tekście, że specjalnych instrukcji z MZ ani Dowództwa Frontu Wewnętrznego nie dostał. **Wymogu w dniach paliwa** w źródłach publicznych nie znalazłem.
- **Dwa scenariusze planistyczne:** „עלטה” (Alta, długi blackout) i „אי בודד” (samotna wyspa: szpital odcięty od dróg dojazdowych) ([Ynet, hebr.](https://www.ynet.co.il/health/article/hky9f2v2a)).
- **Raport MZ (luty 2024):** wojna z Hezbollahem może oznaczać częste wyłączenia w 60% kraju (każde ok. 2 h, kilka razy na dobę). MZ planuje centra energii i tlenu, każde dla 50 respiratorów ładowanych rotacyjnie, żeby odciążyć szpitale ([Times of Israel, 20.02.2024](https://www.timesofisrael.com/liveblog_entry/war-with-hezbollah-could-cause-frequent-extended-power-outages-across-most-of-israel-health-ministry-report-warns/)). Inne relacje mówiły o wyłączeniach ok. 48 h ([streszczenie wyszukiwarki, JPost](https://www.jpost.com/israel-news/defense-news/article-788019)).
- **Pacjenci wentylowani w domu:** ok. 2 400 dostało osobiste agregaty na ok. 72 h z możliwością dolewania paliwa ([streszczenie wyszukiwarki, Ynet](https://www.ynetnews.com/health_science/article/h83x67pfm)).
- **UPS:** utrzymuje komputery godzinami, ale ciężki sprzęt tylko ok. 20 minut (wypowiedź przedstawiciela szpitala; [streszczenie wyszukiwarki, Times of Israel](https://www.timesofisrael.com/on-high-alert-since-october-7-hospitals-were-already-prepared-to-deal-with-iran-attack/)).
- **Kwiecień 2024:** przetarg MZ na ok. 200 000 świetlików chemicznych na oświetlenie awaryjne i ok. 200 rozgałęźników tlenowych do butli 40 l (6–8 pacjentów na jedną butlę). Szpitale ćwiczą scenariusze blackoutu (Ziv, Carmel, Rambam, Hillel Yaffe i in.) ([Mako, 25.04.2024](https://www.mako.co.il/health-news/Article-35406c2d3141f81027.htm)).
- **Rambam (Hajfa):** trzypoziomowy parking podziemny (ok. 1 400 aut) zamienia się w szpital na 2 000 łóżek. Instalacje tlenu, próżni, gazów medycznych, danych i elektryczne są wbudowane w ściany. Samowystarczalność według źródeł od „3 dni” do „kilku dni”, czas konwersji od 12 do 72 h, zależnie od źródła ([Times of Israel](https://www.timesofisrael.com/worlds-most-advanced-underground-hospital-opens-in-haifa/); [Al-Monitor, 2023](https://al-monitor.com/originals/2023/10/carpark-worlds-largest-underground-hospital-30-hours); [NPR, 8.11.2023](https://www.npr.org/2023/11/08/1210712449/north-israel-hospitalsgo-underground-lebanon-hezbollah)). Parametrów agregatów nie znalazłem.
- **Decentralizacja:** Ministerstwo Energii planuje „wyspy energetyczne”, czyli mikrosieci PV z bateriami na wypadek wojny ([Times of Israel](https://www.timesofisrael.com/groundbreaking-energy-islands-aim-to-keep-israel-wired-if-war-overwhelms-power-grid/amp/)). ABB i GenCell dostarczyły izraelskiemu centrum medycznemu wodorowy agregat rezerwowy ([EnergyTech](https://www.energytech.com/microgrids/article/21242824/abb-gencell-deliver-hydrogenbased-generator-system-for-israeli-medical-center)).

### 2.2 Gaza

- **12.10.2023, WHO:** szpitale miały prąd tylko kilka godzin dziennie, a agregaty działały wyłącznie dla najważniejszych funkcji ([WHO EMRO, „Hospitals in the Gaza Strip at a breaking point”](https://www.emro.who.int/media/news/hospitals-in-the-gaza-strip-at-a-breaking-point-warns-who.html); strona zwróciła 502, treść znam ze streszczenia wyszukiwarki). Według sitrepu WHO z listopada 2023 paliwo racjonowano tak, by działały sale operacyjne, OIOM i inkubatory ([WHO oPt Sitrep 12](https://www.emro.who.int/images/stories/WHO_oPt_Sitrep_12.pdf); również tylko ze streszczenia).
- **Al-Shifa, listopad 2023:** po skończeniu się paliwa przestały działać inkubatory. Wcześniaki zmarły; ONZ podaje 5 zgonów przed ewakuacją 19.11 ([Al Jazeera, 11.11.2023](https://www.aljazeera.com/news/2023/11/11/37-babies-at-risk-of-dying-in-gaza-hospital-israel-says-to-aid-evacuation); [HRW, 1.12.2023](https://www.hrw.org/news/2023/12/01/birth-and-death-intertwined-gaza-strip)). Okoliczności dostawy paliwa są sporne między stronami.
- **Al-Shifa, styczeń 2024:** WHO z OCHA, UNDSS i MSF dowiozły 19 000 l paliwa. Główna stacja tlenu była zniszczona, szpital korzystał z mniejszej ([WHO, 24.01.2024](https://www.who.int/news/item/24-01-2024-who-and-partners-bring-fuel-to-al-shifa--as-remaining-hospitals-in-gaza-face-growing-threats)).
- **Nasser, styczeń 2025 (MSF):** resztę paliwa skierowano do „najpilniejszych oddziałów”, co miało wystarczyć na 36–48 h. Na OIOM-ie noworodków 7 dzieci było na respiratorach, a 15 w inkubatorach, wszystkie zależne od agregatów. Jednym z głównych odbiorców paliwa była produkcja tlenu ([MSF, 8.01.2025](https://www.msf.org/newborns-risk-nasser-hospital-gaza-palestine-runs-out-fuel)).
- **Lipiec 2025:** Al-Shifa wyłączyła oddział dializ, żeby zachować prąd dla OIOM-u i bloku. Nasser potrzebował 4 500 l/dobę, a miał 3 000 l (ok. 24 h) ([Al Jazeera, 10.07.2025](https://www.aljazeera.com/news/2025/7/10/more-than-100-premature-babies-at-risk-in-gaza-as-hospitals-run-out-of-fuel)). OCHA podaje dla Nassera 5 500 l/dobę przy dostawach 15 000 l co 3 dni ([ReliefWeb/OCHA](https://reliefweb.int/report/occupied-palestinian-territory/fuel-shortages-risking-patient-lives-including-children-and-newborns-nasser-hospital), tylko ze streszczenia). Wspólne oświadczenie agend ONZ z 12.07.2025 dotyczyło krytycznego braku paliwa ([WHO, 12.07.2025](https://www.who.int/news/item/12-07-2025-joint-statement-by-ocha--undp--unfpa--unops--unrwa--wfp-and-who-on-fuel-shortage-in-gaza)).
- **Inne praktyki (MSF, wg streszczenia wyszukiwarki):** w szpitalu położniczym Al-Helou wyłączano windy, żeby oszczędzać paliwo. Nasser przyjął „plan oszczędnościowy” z rotacyjnymi wyłączeniami między budynkami. Agregaty psuły się z braku oleju silnikowego i części zamiennych ([MSF](https://www.doctorswithoutborders.org/latest/gaza-hundreds-patients-including-newborns-risk-multiple-hospitals-run-low-fuel); [MSF](https://www.msf.org/israeli-authorities-are-suffocating-gaza-deliberate-shortages)).
- **Al-Awda, grudzień 2025:** normalne zużycie to 1 000–1 200 l diesla na dobę, a szpital miał 800 l ([Dawn](https://www.dawn.com/news/amp/1963510), wg streszczenia).

### 2.3 Liban (kryzys od 2021)

- **7.08.2021, WHO:** bez dostaw paliwa „60% of all hospitals in Lebanon […] will simply cease to function” ([UN News](https://news.un.org/en/node/1097962)).
- **AUBMC:** ostrzeżenie, że w ciągu 48 h trzeba będzie wyłączyć respiratory i inny sprzęt podtrzymujący życie ([Bloomberg](https://www.bloomberg.com/news/newsletters/2021-08-15/middle-east-newsletter-lebanon-plunges-into-darkness)). Ryzyko dotyczyło ok. 150 pacjentów na respiratorach i dializach; potem szpital zdobył paliwo na tydzień ([Al Jazeera, 16.08.2021](https://www.aljazeera.com/news/2021/8/16/fuel-shortages-leave-lebanese-hospitals-in-critical)).
- **Szpital im. Rafika Haririego:** pracowały 2 z 7 agregatów, większość klimatyzacji wyłączono, ale „at least we did not close down any wards”. Szpital Geitaoui dostawał z sieci maksymalnie 4 h prądu na dobę. Syndykat szpitali: „taking things day by day, or in some cases hour by hour” ([Al Jazeera, 16.08.2021](https://www.aljazeera.com/news/2021/8/16/fuel-shortages-leave-lebanese-hospitals-in-critical)).
- **PV jako odpowiedź:** UNDP „Solar for Health” w 15 instytucjach (LED, solarne podgrzewanie wody) ([UNDP](https://www.undp.org/lebanon/projects/solar-health-s4h)); UNDP „Sustainable Energy Strategy for the Health Care Sector” dla szpitali publicznych ([UNDP](https://www.undp.org/lebanon/publications/sustainable-energy-strategy-health-care-sector-lebanon-edition-1-focus-public-hospitals)); UNOPS z finansowaniem Japonii, PV pokrywające do 30% potrzeb wybranych szpitali ([UNOPS](https://www.unops.org/improving-health-services-for-vulnerable-people-in-lebanon)); UNICEF z MZ: PV w ponad 150 podstawowych ośrodkach zdrowia ([UNICEF, 2023](https://www.unicef.org/lebanon/press-releases/ministry-public-health-and-unicef-partnerships-german-and-us-governments-will)); UNHCR: PV ograniczyło koszty paliwa szpitali na północy o 70% ([UNHCR](https://www.unhcr.org/lb/news/unhcr-installed-solar-panels-save-70-cent-fuel-expenses-north-hospitals), wg tytułu).

### 2.4 Syria, Jemen, Irak

- **Syria:** według MSF wiele placówek w prowincjach Hama i Idlib zamknięto albo mocno ograniczyło działalność z braku paliwa do agregatów. Paliwo jest potrzebne także do pomp wody, inkubatorów i karetek ([MSF](https://www.msf-me.org/node/978), strona zwróciła 403, treść ze streszczenia). W 2025 r. sieć dawała 2–3 h prądu na dobę w większości regionów ([Enab Baladi, 04.2025](https://english.enabbaladi.net/archives/2025/04/power-outages-paralyze-al-shuhail-hospital)).
- **Jemen:** WHO dostarczyło ok. 610 000 l paliwa do 59 placówek na północy w 2025 r. z funduszu CFE, m.in. dla sal operacyjnych i laboratoriów ([UN Yemen/WHO, 24.03.2026](https://yemen.un.org/en/node/313059)). Kuwait Fund finansuje PV z bateriami: UNDP w 4 szpitalach ([UNDP](https://www.undp.org/kuwait/blog/solar-power-brings-renewable-energy-hospitals-yemen)) i WHO w 6 placówkach ([UN Yemen](https://yemen.un.org/en/node/305209), wg streszczenia).
- **Irak:** we wrześniu 2026 r. większość szpitali w prowincji Dhi Qar wstrzymała działalność z powodu braku paliwa do agregatów ([Shafaq News](https://shafaq.com/en/society/Dhi-Qar-fuel-shortage-halts-hospital-operations), wg streszczenia). Upały powyżej 50°C podnoszą zużycie na chłodzenie, a w szpitalu klimatyzacja części pomieszczeń jest krytyczna.

### 2.5 Co się powtarza w konkretnych praktykach racjonowania

| Praktyka | Gdzie | Źródło |
|---|---|---|
| Agregat tylko dla funkcji krytycznych, reszta szpitala ciemna | Gaza 2023, Ukraina (MSF) | WHO EMRO 12.10.2023; MSF |
| Wyłączenie dializ, by ratować OIOM i blok | Al-Shifa 07.2025 | Al Jazeera |
| Rotacyjne wyłączenia między budynkami | Nasser 2025 | SCMP (streszczenie) |
| Wyłączenie wind | Al-Helou (Gaza) | MSF (streszczenie) |
| Mniej agregatów naraz, wyłączona klimatyzacja | Bejrut 2021 | Al Jazeera |
| Wstrzymanie zabiegów planowych | Lwów, Izrael (Rabin) | BBC/Yahoo; Ynet |
| Paliwo na produkcję tlenu jako osobna pozycja | Nasser 2025 | MSF |
| Kuchnia na agregacie zamiast cateringu | Kijów 2026 | Reuters |
| Konsolidacja zasilania krytycznych odbiorów na bateriach (lista) | NCI Kijów | Direct Relief |

---

## 3. Narzędzia cyfrowe do planowania energii szpitala w kryzysie

| Narzędzie | Do czego służy | Czego brakuje z perspektywy agenta |
|---|---|---|
| **WHO Hospital Safety Index** (wyd. 2, 2017; pierwotnie PAHO 2008) | Lista kontrolna Safe Hospitals: ocena bezpieczeństwa konstrukcyjnego i niekonstrukcyjnego (w tym instalacji, m.in. elektrycznej) oraz zarządzania kryzysowego. Daje wynik i wskazuje tanie usprawnienia ([WHO](https://www.who.int/publications/i/item/9789241548984)). | Statyczna ocena „przed”, robiona ręcznie przez ewaluatorów. Nie liczy paliwa ani planu odciążeń. Brzmienia punktu o zapasie paliwa nie zweryfikowałem, bo PDF nie dał się sparsować. |
| **WHO/World Bank/SEforALL/IRENA „Energizing Health”** (2023) | Raport z rozdziałem o ocenie potrzeb energetycznych placówek i przeglądem toolkitów ([WHO](https://www.who.int/publications/i/item/9789240066984)); metodyka rynkowa SEforALL Powering Healthcare ([SEforALL](https://www.seforall.org/seforall-powering-healthcare)). | Elektryfikacja placówek w krajach rozwijających się (dostęp do prądu w ogóle), a nie zarządzanie kryzysem w dużym szpitalu. |
| **HOMER Powering Health Tool** (USAID/ESMAP) | Darmowy model online do wstępnego doboru systemu zasilania placówki, z domyślnymi profilami obciążeń sprzętu ([HOMER PH](https://poweringhealth.homerenergy.com); [instrukcja 2020](https://poweringhealth.homerenergy.com/docs/HOMER%20Powering%20Health%20Tool%20User%20Guide%202020-05-29.pdf)); przykłady bilansu obciążeń USAID ([USAID](https://uatweb.usaid.gov/sites/default/files/2022-05/Powering-Health_Load-Calculation-Examples.pdf)). | Wymiarowanie inwestycji (PV, bateria), głównie dla małych klinik. Online. Bez trybu operacyjnego. |
| **HOMER Grid / Pro (healthcare)** | Symulacja wyłączeń 72 h, 7 i 14 dni; podział obciążeń na life-safety, critical i equipment branch; deklarowana zgodność z NFPA 110 i Joint Commission ([HOMER](https://homerenergy.com/solutions/healthcare)). Badanie szpitala na Lombok porównało agregat z PV i baterią przy 3-dniowej awarii ([Energies 2023](https://www.mdpi.com/1996-1073/16/4/1918/html)). | Narzędzie projektowe (wymiarowanie, NPC). Strona producenta nie mówi nic o modelowaniu dostaw paliwa ani o dyspozycji w czasie rzeczywistym. Ekspert używa go przy biurku, nie dyżurny w rozdzielni. |
| **Audyty UNDP/UE** (Ukraina 2023) | Analiza zużycia, ankiety personelu, inspekcje, rekomendacje PV ([EEAS](https://www.eeas.europa.eu/delegations/ukraine/eu-and-undp-spearhead-energy-resilience-ukraines-hospitals_en)). | Jednorazowy raport konsultingowy, nie narzędzie. |
| **WHO Continuity of Essential Health Services – facility assessment** | Ocena ciągłości usług, w Ukrainie 2022–23 z MOZ i NSZU ([WHO factsheet](https://www.who.int/docs/librariesprovider2/default-document-library/factsheet_ukraine_final_2-oct-2023.pdf)). | Ankieta o usługach, nie o energii. |
| **USA: LA County Emergency Power Resilience Playbook + Appendix B** | Według streszczenia wyszukiwarki: benchmark 96 h pracy zasilania awaryjnego bez tankowania, a przy <40 h zalecenie działań; arkusz oceny podatności ([LA County](https://file.lacounty.gov/SDSInter/dhs/1213789_LACEMSHealthcareFacilityEmergencyPowerResiliencePlaybookFINALVERSION9-20-2311am.pdf); [Appendix B](https://file.lacounty.gov/SDSInter/dhs/1213778_AppendixBEmergencyPowerVulnerabilityAssessmentforHospitals_3_.pdf)). Pensylwania udostępnia arkusz Excel do popytu na paliwo i listy dostawców ([PA DEP](https://files.dep.state.pa.us/Energy/Office%20of%20Energy%20and%20Technology/OETDPortalFiles/EnergyAssurance/21-PADEP-EAP_Guide_v7.pdf)). Joint Commission: 96 h to wymóg planistyczny, nie paliwo fizycznie na miejscu ([Joint Commission FAQ](https://jointcommission.org/standards/standard-faqs/home-care/environment-of-care-ec/000001246)). | Statyczne arkusze, bez optymalizacji i bez planu po piętrach. Treści PDF nie otworzyłem. |
| **ABB / ETAP (z wcześniejszego researchu)** | Automatyczne zrzucanie obciążeń w sekundach. | Brak horyzontu wielodniowego i wiedzy o paliwie. |

**Wspólne braki:**
1. **Brak trybu operacyjnego.** Narzędzia służą do oceny lub projektowania przed kryzysem. Żadne nie odpowiada na pytanie: „mam X litrów, dostawa niepewna za 36–72 h, który oddział odciąć teraz, a który o 22:00”.
2. **Brak offline.** HOMER Powering Health działa online. W Gazie, w Ukrainie po ataku czy w Izraelu w scenariuszu „samotna wyspa” łączność też pada (dlatego 134 ukraińskie szpitale mają Starlinka).
3. **Paliwo nie jest zmienną planistyczną.** Nigdzie nie znalazłem modelu: stan zbiornika → zużycie przy obciążeniu (krzywa agregatu) → horyzont → wariant odciążeń.
4. **Brak scenariusza „agregat padł”.** W Ukrainie 33% agregatów nie działało, a w Kijowie w 2026 r. agregat nie odpalił. Narzędzia zakładają sprawny sprzęt.
5. **Brak przełożenia na rozdzielnię.** Nie ma checklist „który wyłącznik, w jakiej kolejności, co sprawdzić”, a w Ukrainie i Gazie decyzje podejmowano ad hoc.
6. **Brak integracji z grafikami wyłączeń** (Yasno itp.): nikt nie planuje ładowania baterii i zadań energochłonnych (sterylizacja, pralnia) na okna z prądem z sieci.

---

## 4. Wnioski dla zespołu: co wbudować w agenta

### 4.1 Proponowana kolejność odciążania (synteza, nie standard)

Na podstawie: priorytetów MOZ (OIOM, blok, stacje tlenowe, sprzęt krytyczny), listy z NCI Kijów, praktyk z Gazy, Libanu i Izraela.

**Poziom A, nie odcinać (odbiory podtrzymujące życie i bezpieczeństwo):**
- OIOM/intensywna terapia, respiratory
- Neonatologia: OIOM noworodków, inkubatory (Al-Shifa 2023 pokazała, co się dzieje, gdy zabraknie prądu)
- Blok operacyjny w zakresie zabiegów pilnych + monitorowanie anestezjologiczne
- Stacja/koncentrator tlenu, próżnia, sprężone powietrze medyczne (w Gazie produkcja tlenu była główną pozycją zużycia paliwa)
- SOR/izba przyjęć, sala porodowa
- Bank krwi / oddział przetoczeń, laboratorium pilne
- Oświetlenie ewakuacyjne, sygnalizacja pożarowa, łączność alarmowa, minimum IT (system dokumentacji, Starlink)
- Pompy wody (studnia/hydrofor), bo bez wody nie działa blok ani sterylizacja

**Poziom B, ograniczać i przenosić w czasie (wsadowo, w okna z prądem):**
- Dializa. W Al-Shifa wyłączono ją jako pierwszą, ale to terapia podtrzymująca życie, więc agent powinien proponować **przesunięcie sesji w okno**, a nie wyłączenie bezterminowe
- Sterylizacja centralna (autoklawy: duża moc, cykle wsadowe)
- Kuchnia (Kijów: kuchnia na agregacie, ale da się zgrupować gotowanie)
- Lodówki z lekami i szczepionkami: konsolidacja do mniejszej liczby urządzeń, kontrola temperatury (WHO ostrzegało przed utratą szczepionek)
- Ogrzewanie: pompy obiegowe i kotłownia; zimą odbiór krytyczny, zwłaszcza dla noworodków
- Diagnostyka obrazowa: zostawić 1 RTG/CT dla SOR, resztę wyłączyć

**Poziom C, odciąć jako pierwsze:**
- Zabiegi planowe i poradnie (Lwów, Rabin)
- Rezonans i nieurgentna diagnostyka (bardzo duże obciążenia)
- Pralnia
- Klimatyzacja i wentylacja w strefach niekrytycznych (Bejrut 2021). **Wyjątek:** sale operacyjne, izolatki, OIOM, a w upał (Irak >50°C) także sale chorych
- Windy poza jedną windą szpitalną (Al-Helou)
- Administracja, oświetlenie korytarzy poza ewakuacyjnym, oddziały niezabiegowe po konsolidacji

### 4.2 Strategie (poza samą listą), które agent powinien proponować

1. **Konsolidacja pacjentów:** zebrać chorych na mniejszej liczbie pięter lub skrzydeł, a resztę odciąć w całości. Daje to więcej niż wyłączanie pojedynczych gniazd.
2. **Rotacja między budynkami lub sekcjami** (model Nassera), gdy paliwa nie starcza na wszystko naraz. Agent układa harmonogram.
3. **Okna energetyczne:** gdy wiadomo, kiedy wróci sieć (grafik GPV/Yasno) albo kiedy świeci PV, przesuwać na ten czas zadania wsadowe (sterylizacja, pranie, dializy) i ładowanie baterii.
4. **Zasada horyzontu:** porównać `paliwo / zużycie godzinowe przy danym wariancie` z `czasem do pewnej dostawy + bufor`. Ukraiński próg to 5 dni zapasu, LA County przyjmuje 96 h jako ideał i <40 h jako sygnał alarmowy.
5. **Założenie, że agregat może nie odpalić lub padnie:** plan B (bateria, mobilny agregat, przełączenie sekcji), checklista testu rozruchu i kontrola oleju, filtrów i części (Gaza: awarie z braku oleju).
6. **Czasy przełączenia:** bateria działa w ułamku sekundy, agregat dochodzi do pełnej mocy w ok. 5 minut, UPS utrzymuje ciężki sprzęt ok. 20 minut. Agent musi wiedzieć, co przetrwa lukę przy przełączeniu, a co nie (laparoskopia: chirurdzy czekają).
7. **Rozróżnienie GPV i GAV:** status „infrastruktura krytyczna” chroni przed wyłączeniami planowymi, ale nie przed awaryjnymi (wg źródeł ukraińskich). W Polsce analogicznie: nie zakładać, że OSD nie wyłączy szpitala.
8. **Ciepło i woda w tym samym planie:** blackout w Ukrainie i Gazie dotyczył też pomp wody, kotłowni i odsalarek. Agent liczy je jako odbiory.
9. **Ślad decyzji:** kto zdecydował, o której, na podstawie jakich danych. W Ukrainie odpowiedzialność ponosi dyrekcja, więc log wspiera też rozliczalność.

### 4.3 Gotowe zdania na slajd „to nie teoria”

1. „W lipcu 2024 r. ocena WHO i ukraińskiego MZ wykazała, że w co trzecim szpitalu mającym agregaty nie były one zainstalowane albo nie działały. W styczniu 2026 r. agregat 400 kW w kijowskim szpitalu ratunkowym nie odpalił i personel pracował przy latarkach.” ([Health Policy Watch](https://healthpolicy-watch.news/ukraines-health-system-braces-for-toughest-winter-yet-amid-russian-attacks-on-critical-infrastructure/); [UNN](https://unn.ua/en/news/generators-wells-and-mobile-boiler-houses-how-kyivs-hospitals-are-preparing-for-winter))
2. „W lipcu 2025 r. szpital Al-Shifa w Gazie wyłączył dializy, żeby starczyło prądu dla OIOM-u i bloku operacyjnego. Ktoś musiał zdecydować, kogo odciąć, bez narzędzia i bez planu.” ([Al Jazeera](https://www.aljazeera.com/news/2025/7/10/more-than-100-premature-babies-at-risk-in-gaza-as-hospitals-run-out-of-fuel))
3. „Ukraina od 2022 r. wymaga od szpitali co najmniej 5-dniowego zapasu paliwa. Polska nie wymaga żadnego, a odciążanie w obu krajach robi się ręcznie.” ([espreso.tv](https://espreso.tv/moz-dlya-likaren-ukraini-sformuvali-pyatidenniy-zapas-palnogo-na-vipadok-trivalikh-vidklyuchen-elektroenergii); polska część z wcześniejszego researchu: `szpitale-blackout-stan-obecny.md`)

### 4.4 Luki i zastrzeżenia

- Nie znalazłem publicznej ukraińskiej ani izraelskiej procedury z kolejnością odcinania oddziałów. Kolejność w 4.1 to synteza z praktyk i priorytetów.
- Brzmienia punktów WHO Hospital Safety Index o zasilaniu awaryjnym i paliwie nie zweryfikowałem, bo PDF się nie sparsował.
- Liczby podawane przez agencje (MOZ, UNDP, Direct Relief) są deklaracjami, nie były niezależnie audytowane. Liczby agregatów MOZ różnią się w zależności od daty (4 tys., 10 tys., 11,8 tys.).
- Status programów USAID po 2025 r. (kogeneracja, Powering Health) nie był weryfikowany.
- Kilka stron (WHO EMRO, ReliefWeb, MSF-ME, UNDP node, Devex) zwróciło 403/502. Takie twierdzenia oznaczyłem „wg streszczenia wyszukiwarki”.

---

## Źródła

**Ukraina: rząd**
- MOZ, 26.12.2024: https://moz.gov.ua/en/strengthening-ukrainian-hospitals-with-power-equipment-for-uninterrupted-operation-summary-and-key-results
- MOZ, 20.02.2025: https://moz.gov.ua/en/medical-facilities-have-about-12-000-generators-for-uninterrupted-operation
- MOZ, 31.01.2026: https://moz.gov.ua/en/minister-of-health-inspects-how-kyiv-medical-facilities-operate-amid-power-outages
- MOZ, 30.01.2024: https://moz.gov.ua/uk/plan-na-vipadok-blekautiv-jak-ukrainski-likarni-mozhut-pracjuvati-v-umovah-vidkljuchen-svitla
- MOZ, 8.12.2023: https://moz.gov.ua/uk/a-jakscho-blekaut-jak-ukrainski-likarni-pracjuvatimut-v-umovah-vidkljuchen-svitla
- MOZ, 600 agregatów / 5 dni: https://moz.gov.ua/en/more-than-600-generators-will-be-installed-in-ukrainian-hospitals
- MOZ, 300 systemów bateryjnych: https://moz.gov.ua/en/backup-power-during-power-outages-healthcare-facilities-in-20-regions-of-ukraine-received-300-battery-systems
- MOZ/UNICEF, 98 placówek PV: https://moz.gov.ua/en/98-healthcare-facilities-to-receive-solar-power-systems-to-ensure-uninterrupted-operations-this-winter-thanks-to-the-efforts-of-the-ministry-of-health-and-unicef
- KMU/MOZ, Promień Nadziei, 14.09.2026: https://www.kmu.gov.ua/en/news/ponad-100-zakladiv-okhorony-zdorovia-vzhe-vyrobliaiut-elektroenerhiiu-u-mezhakh-proiektu-promin-nadii
- Ministerstwo Energetyki, typy wyłączeń: https://www.mev.gov.ua/en/storinka/why-are-electricity-outage-schedules-introduced-and-what-types-outages-exist
- Ministerstwo Energetyki, 13.11.2025: https://www.mev.gov.ua/en/news/clarification-reasons-power-outages-and-distribution-electricity-between-regions
- espreso.tv, 9.12.2022 (Liaszko, 5 dni): https://espreso.tv/moz-dlya-likaren-ukraini-sformuvali-pyatidenniy-zapas-palnogo-na-vipadok-trivalikh-vidklyuchen-elektroenergii

**Ukraina: organizacje międzynarodowe i media**
- Health Policy Watch, 13.09.2024: https://healthpolicy-watch.news/ukraines-health-system-braces-for-toughest-winter-yet-amid-russian-attacks-on-critical-infrastructure/
- WHO, 12.09.2024: https://www.who.int/ukraine/news/item/12-09-2024-statement---renewed-focus-on-health-critical-as-ukraine-approaches-third-winter-amid-full-scale-war
- Direct Relief, 19.12.2024: https://www.directrelief.org/2024/12/keeping-ukraines-healthcare-system-running-as-winter-energy-crunch-looms/
- World Bank, 24.11.2025: https://www.worldbank.org/en/news/feature/2025/11/21/ukraines-health-clinics-use-solar-power-to-overcome-electrical-outages
- EEAS/UE–UNDP, 15.12.2023: https://www.eeas.europa.eu/delegations/ukraine/eu-and-undp-spearhead-energy-resilience-ukraines-hospitals_en
- UNDP Charków: https://undp.org/node/515346 ; kogeneracja Charków: https://www.undp.org/ukraine/press-releases/ukraine-receives-gas-piston-cogeneration-units-support-kharkivs-critical-energy-needs
- Interfax (kogeneracja USAID), 9.07.2024: https://interfax.com/newsroom/top-stories/104144/
- Ukraińska Prawda, 15.02.2024: https://pravda.com.ua/eng/news/2024/02/15/7442036/index.amp ; 14.10.2025: https://www.pravda.com.ua/eng/news/2025/10/14/8002706
- UNN, 30.09.2026: https://unn.ua/en/news/generators-wells-and-mobile-boiler-houses-how-kyivs-hospitals-are-preparing-for-winter
- Reuters (The Star), 30.11.2026: https://www.thestar.com.my/news/world/2026/11/30/kyiv-hospital-races-to-keep-lights-on-as-russia-strikes-worsen
- NBC News, 2022: https://www.nbcnews.com/news/world/russia-bombing-ukraine-power-grid-surgeons-doctors-operated-dark-rcna58905
- BBC (Yahoo): https://uk.news.yahoo.com/lights-ukraine-doctors-face-darkest-143435542.html
- UNICEF Ukraina: https://www.unicef.org/ukraine/en/stories/unicef-generators-power-hospitals
- Ochmatdyt (EcoFlow): https://ohmatdyt.com.ua/?p=25917
- Punkty Niezłomności: https://en.wikipedia.org/wiki/Points_of_Invincibility ; https://ua.interfax.com.ua/news/general/941845-amp.html
- Yasno/Svitlo: https://112.ua/en/grafiki-vidklucen-yasno-ak-zrozumiti-koli-svitlo-tocno-bude-120794 ; https://mezha.ua/2022/11/26/svitlo/ ; https://www.kyivpost.com/post/68344

**Izrael**
- Ynet (zapasy na 3 miesiące): https://www.ynetnews.com/health_science/article/rjwhcyrcr
- Ynet hebr. (Alta / samotna wyspa): https://www.ynet.co.il/health/article/hky9f2v2a
- Times of Israel, 20.02.2024: https://www.timesofisrael.com/liveblog_entry/war-with-hezbollah-could-cause-frequent-extended-power-outages-across-most-of-israel-health-ministry-report-warns/
- Times of Israel (Iran, UPS): https://www.timesofisrael.com/on-high-alert-since-october-7-hospitals-were-already-prepared-to-deal-with-iran-attack/
- Ynet (agregaty dla wentylowanych): https://www.ynetnews.com/health_science/article/h83x67pfm
- Mako, 25.04.2024: https://www.mako.co.il/health-news/Article-35406c2d3141f81027.htm
- Rambam: https://www.timesofisrael.com/worlds-most-advanced-underground-hospital-opens-in-haifa/ ; https://al-monitor.com/originals/2023/10/carpark-worlds-largest-underground-hospital-30-hours ; https://www.npr.org/2023/11/08/1210712449/north-israel-hospitalsgo-underground-lebanon-hezbollah
- Wyspy energetyczne: https://www.timesofisrael.com/groundbreaking-energy-islands-aim-to-keep-israel-wired-if-war-overwhelms-power-grid/amp/
- ABB/GenCell: https://www.energytech.com/microgrids/article/21242824/abb-gencell-deliver-hydrogenbased-generator-system-for-israeli-medical-center
- JPost: https://www.jpost.com/israel-news/defense-news/article-788019

**Gaza**
- WHO EMRO, 12.10.2023: https://www.emro.who.int/media/news/hospitals-in-the-gaza-strip-at-a-breaking-point-warns-who.html
- WHO oPt Sitrep 12: https://www.emro.who.int/images/stories/WHO_oPt_Sitrep_12.pdf
- WHO, 24.01.2024: https://www.who.int/news/item/24-01-2024-who-and-partners-bring-fuel-to-al-shifa--as-remaining-hospitals-in-gaza-face-growing-threats
- WHO, 12.07.2025: https://www.who.int/news/item/12-07-2025-joint-statement-by-ocha--undp--unfpa--unops--unrwa--wfp-and-who-on-fuel-shortage-in-gaza
- UN News, 18.11.2023: https://news.un.org/en/story/2023/11/1143747
- MSF, 8.01.2025: https://www.msf.org/newborns-risk-nasser-hospital-gaza-palestine-runs-out-fuel
- MSF: https://www.doctorswithoutborders.org/latest/gaza-hundreds-patients-including-newborns-risk-multiple-hospitals-run-low-fuel ; https://www.msf.org/israeli-authorities-are-suffocating-gaza-deliberate-shortages
- Al Jazeera, 10.07.2025: https://www.aljazeera.com/news/2025/7/10/more-than-100-premature-babies-at-risk-in-gaza-as-hospitals-run-out-of-fuel
- Al Jazeera, 11.11.2023: https://www.aljazeera.com/news/2023/11/11/37-babies-at-risk-of-dying-in-gaza-hospital-israel-says-to-aid-evacuation
- HRW, 1.12.2023: https://www.hrw.org/news/2023/12/01/birth-and-death-intertwined-gaza-strip
- OCHA/ReliefWeb (Nasser): https://reliefweb.int/report/occupied-palestinian-territory/fuel-shortages-risking-patient-lives-including-children-and-newborns-nasser-hospital
- SCMP: https://www.scmp.com/news/world/middle-east/article/3367095/lives-serious-risk-gazas-hospitals-homes-battle-fuel-shortages
- Dawn: https://www.dawn.com/news/amp/1963510

**Liban, Syria, Jemen, Irak**
- UN News (WHO, 2021): https://news.un.org/en/node/1097962
- Al Jazeera, 16.08.2021: https://www.aljazeera.com/news/2021/8/16/fuel-shortages-leave-lebanese-hospitals-in-critical
- Bloomberg, 15.08.2021: https://www.bloomberg.com/news/newsletters/2021-08-15/middle-east-newsletter-lebanon-plunges-into-darkness
- UNDP S4H: https://www.undp.org/lebanon/projects/solar-health-s4h ; strategia: https://www.undp.org/lebanon/publications/sustainable-energy-strategy-health-care-sector-lebanon-edition-1-focus-public-hospitals
- UNOPS: https://www.unops.org/improving-health-services-for-vulnerable-people-in-lebanon
- UNICEF Liban: https://www.unicef.org/lebanon/press-releases/ministry-public-health-and-unicef-partnerships-german-and-us-governments-will
- UNHCR Liban: https://www.unhcr.org/lb/news/unhcr-installed-solar-panels-save-70-cent-fuel-expenses-north-hospitals
- MSF Syria: https://www.msf-me.org/node/978
- Enab Baladi, 2025: https://english.enabbaladi.net/archives/2025/04/power-outages-paralyze-al-shuhail-hospital
- UN Yemen/WHO, 24.03.2026: https://yemen.un.org/en/node/313059 ; https://yemen.un.org/en/node/305209
- UNDP Jemen: https://www.undp.org/kuwait/blog/solar-power-brings-renewable-energy-hospitals-yemen
- Shafaq News (Dhi Qar): https://shafaq.com/en/society/Dhi-Qar-fuel-shortage-halts-hospital-operations

**Narzędzia**
- WHO Hospital Safety Index (2017): https://www.who.int/publications/i/item/9789241548984
- Energizing Health (2023): https://www.who.int/publications/i/item/9789240066984
- SEforALL Powering Healthcare: https://www.seforall.org/seforall-powering-healthcare
- HOMER Powering Health: https://poweringhealth.homerenergy.com ; instrukcja: https://poweringhealth.homerenergy.com/docs/HOMER%20Powering%20Health%20Tool%20User%20Guide%202020-05-29.pdf
- USAID Powering Health – przykłady obciążeń: https://uatweb.usaid.gov/sites/default/files/2022-05/Powering-Health_Load-Calculation-Examples.pdf
- HOMER healthcare: https://homerenergy.com/solutions/healthcare
- Energies 2023 (Lombok): https://www.mdpi.com/1996-1073/16/4/1918/html
- WHO CEHS Ukraina: https://www.who.int/docs/librariesprovider2/default-document-library/factsheet_ukraine_final_2-oct-2023.pdf
- LA County Playbook: https://file.lacounty.gov/SDSInter/dhs/1213789_LACEMSHealthcareFacilityEmergencyPowerResiliencePlaybookFINALVERSION9-20-2311am.pdf ; Appendix B: https://file.lacounty.gov/SDSInter/dhs/1213778_AppendixBEmergencyPowerVulnerabilityAssessmentforHospitals_3_.pdf
- PA DEP Energy Assurance Guide: https://files.dep.state.pa.us/Energy/Office%20of%20Energy%20and%20Technology/OETDPortalFiles/EnergyAssurance/21-PADEP-EAP_Guide_v7.pdf
- Joint Commission FAQ (96 h): https://jointcommission.org/standards/standard-faqs/home-care/environment-of-care-ec/000001246
