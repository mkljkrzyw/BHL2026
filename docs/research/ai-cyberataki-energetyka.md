# AI a cyberataki na sieci energetyczne: weryfikacja tezy

Stan wiedzy na 5 grudnia 2026 r. Każde twierdzenie ma link. Tam, gdzie źródła się różnią albo czegoś nie udało się potwierdzić, piszę to wprost.

Teza zespołu: „Z rozwojem AI możliwe są ataki hakerskie na sieci energetyczne, które są o wiele bardziej efektywne i ciągłe niż przed erą AI.”

---

## TL;DR

**Werdykt: teza jest przesadzona, choć ma prawdziwe jądro.**

- **Prawdziwe:** cyberataki na energetykę wyłączały już prąd. Wszystkie udokumentowane przypadki to Ukraina w latach 2015, 2016 i 2022, czyli zanim AI odegrała w atakach jakąkolwiek rolę. W grudniu 2025 r. atak na ok. 30 polskich farm OZE i elektrociepłownię uszkodził urządzenia sterujące, ale nie spowodował przerwy w dostawach prądu ani ciepła. Agencje (NCSC UK) oceniają, że AI niemal na pewno zwiększy częstotliwość i intensywność cyberzagrożeń oraz skróci czas od ujawnienia podatności do jej wykorzystania.
- **Przesadzone:** sformułowanie „o wiele bardziej efektywne”. Raporty dostawców modeli (OpenAI, Google, Anthropic) i firm OT (Dragos) zgodnie mówią, że AI **przyspiesza i tanieje znane techniki**, a nie daje nowych zdolności. Jedyny udokumentowany przypadek użycia AI przeciw OT (wodociągi w Monterrey, styczeń 2026) **zakończył się niepowodzeniem** po stronie OT. Nie ma udokumentowanego ataku na sieć energetyczną przeprowadzonego z pomocą AI.
- **Nieuzasadnione:** słowo „ciągłe”. Długotrwała, cicha obecność w sieciach (Volt Typhoon, co najmniej 5 lat) to zjawisko sprzed AI. Wszystkie znane blackouty z przyczyn cyber trwały od godziny do kilku godzin. Wielodniowe blackouty w Europie powodują pogoda, sabotaż fizyczny, ataki kinetyczne i awarie systemowe, a nie cyberataki.

**Gotowe zdanie na slajd (wersja zalecana):**

> Cyberataki już wyłączały prąd (Ukraina 2015–2022) i niszczyły sterowanie polskich farm OZE (XII 2025), a według brytyjskiego NCSC AI „niemal na pewno” zwiększy częstotliwość i intensywność takich zagrożeń. Wielodniowe blackouty powodują jednak głównie burze, sabotaż i awarie systemowe (Irlandia 2025, Berlin 2026, Hiszpania 2025), więc szpital musi być gotowy na każdą z tych przyczyn.
> Źródła: [NCSC, maj 2025](https://www.ncsc.gov.uk/report/impact-ai-cyber-threat-now-2027); [CERT Polska, I 2026](https://cert.pl/en/posts/2026/01/incident-report-energy-sector-2025/)

**Wersja krótka (1 zdanie):**

> AI obniża próg wejścia i skraca czas cyberataków na infrastrukturę krytyczną ([NCSC 2025](https://www.ncsc.gov.uk/report/impact-ai-cyber-threat-now-2027), [Dragos 2026](https://dragos.com/blog/ai-assisted-ics-attack-water-utility)), a to jeszcze jedno ryzyko obok burz, sabotażu i awarii, które już dziś wyłączają prąd na wiele dni.

---

## 1. Udokumentowane cyberataki na energetykę i co z nich wynika

| Zdarzenie | Co się stało | Skutek fizyczny | Rola AI | Źródło pierwotne |
|---|---|---|---|---|
| **Ukraina, 23.12.2015** | Skoordynowane wejścia do 3 operatorów dystrybucyjnych (oblenergo), zdalne otwieranie wyłączników, KillDisk, zniszczenie firmware'u konwerterów Serial-to-Ethernet | Ok. **225 tys. odbiorców** bez prądu. Ataki w trzech spółkach nastąpiły w odstępie 30 minut. Operatorzy przeszli na sterowanie ręczne. Przerwy trwały kilka godzin (raportowano ok. 3 h i 6 h w różnych spółkach) | Brak (sprzed ery LLM) | [CISA IR-ALERT-H-16-056-01](https://www.cisa.gov/news-events/ics-alerts/ir-alert-h-16-056-01); [E-ISAC/SANS, III 2016](https://nsarchive.gwu.edu/sites/default/files/documents/3891751/SANS-and-Electricity-Information-Sharing-and.pdf) |
| **Ukraina, 17–18.12.2016 (Industroyer/CrashOverride)** | Pierwsze malware zaprojektowane do bezpośredniego sterowania urządzeniami sieci (protokoły IEC 101/104, 61850, OPC DA). Cel: stacja Piwniczna pod Kijowem | Część Kijowa bez prądu przez **ok. godzinę**. ESET i Dragos nie potwierdziły w 100%, że to malware bezpośrednio wywołało przerwę, ale dowody na to wskazują | Brak | [ESET – Industroyer](https://www.eset.com/us/industroyer/); [Dragos CRASHOVERRIDE (PDF)](https://nsarchive.gwu.edu/sites/default/files/documents/3869008/Dragos-CRASHOVERRIDE-Analyzing-the-Threat-to.pdf) |
| **Ukraina, 8.04.2022 (Industroyer2)** | Sandworm przygotował atak na stacje wysokiego napięcia, zbudowany „z tego samego kodu źródłowego” co Industroyer, oraz wipery (CaddyWiper) | Według CERT-UA realizację planu „udało się na razie powstrzymać”. Niektóre relacje mówią o częściowych odłączeniach, ale tego nie potwierdziłem w źródle pierwotnym. Wiceminister energetyki mówił, że bez obrony bez prądu zostałyby ok. 2 mln ludzi | Brak | [ESET (WeLiveSecurity/eset.com)](https://www.eset.com/blog/en/business-topics/threat-landscape/industroyer2-industroyer-reloaded); [TechCrunch o komunikacie CERT-UA](https://techcrunch.com/2022/04/12/ukraine-disrupts-attempt-by-russian-hackers-to-take-down-energy-provider/) |
| **Ukraina, 10 i 12.10.2022 (Sandworm, Mandiant)** | Atak „living off the land” na poziomie OT: natywne narzędzie MicroSCADA (`scilc.exe`), prawdopodobnie otwarcie wyłączników w podstacji | **Nieplanowana przerwa w dostawach**, zbieżna w czasie z masowymi uderzeniami rakietowymi (Mandiant nie przesądza, że był to związek przyczynowy). Komponent OT powstał w **ok. 2 miesiące**, możliwe że nawet w 3 tygodnie | Brak. Skrócenie czasu przygotowania wynikało z lekkich, generycznych narzędzi, nie z AI | [Mandiant / Google Cloud, XI 2023](https://cloud.google.com/blog/topics/threat-intelligence/sandworm-disrupts-power-ukraine-operational-technology) |
| **Colonial Pipeline, USA, 7.05.2021** | Ransomware (DarkSide) w **sieci IT**, wejście przez nieużywane konto VPN bez MFA | Firma sama wyłączyła rurociąg. Prezes zeznał, że nie ma dowodów na wpływ na systemy operacyjne (OT). Panika i kolejki na stacjach na wschodnim wybrzeżu. Okup ok. 4,4 mln USD, z czego DOJ odzyskał ok. 85% | Brak | [Zeznanie J. Blounta przed Senatem, 8.06.2021](https://www.hsgac.senate.gov/imo/media/doc/Testimony-Blount-2021-06-08.pdf); [CISA](https://www.cisa.gov/news-events/news/attack-colonial-pipeline-what-weve-learned-what-weve-done-over-past-two-years); [CBS](https://www.cbsnews.com/news/colonial-pipeline-ceo-ransomware-hackers-senate-hearing) |
| **Volt Typhoon, USA (ujawnione 2023–2024)** | Chińska grupa państwowa w sieciach IT sektorów energii, wody, łączności i transportu. Techniki LOTL, obecność **co najmniej 5 lat**. W jednym przypadku „przesunęli się do systemu sterowania” | **Brak zakłóceń.** CISA ocenia z wysoką pewnością, że to **pre-positioning**, czyli przygotowanie dostępu do ewentualnych zakłóceń w razie konfliktu | Brak w advisory | [CISA AA24-038A](https://www.cisa.gov/news-events/cybersecurity-advisories/aa24-038a) |
| **Polska, 29–30.12.2025** | Skoordynowany, czysto **destrukcyjny** atak na **ponad 30 farm wiatrowych i PV** (stacje GPO, RTU), elektrociepłownię zasilającą w ciepło prawie 0,5 mln odbiorców i firmę produkcyjną. Wipery (DynoWiper), uszkodzony firmware. Infiltracja trwała od marca do lipca 2025 | Utrata łączności i zdalnego sterowania farm z OSD. Część urządzeń zniszczona bez możliwości naprawy w terenie. **Produkcja energii trwała, przerw w dostawach nie było.** Atak na EC „nie osiągnął zamierzonego efektu” odcięcia ciepła | **Brak wzmianki o AI** w raportach CERT Polska, ESET, Dragos | [CERT Polska, 30.01.2026](https://cert.pl/en/posts/2026/01/incident-report-energy-sector-2025/) ([PDF](https://cert.pl/uploads/docs/CERT_Polska_Raport_Incydent_Sektor_Energii_2025.pdf)); [gov.pl](https://www.gov.pl/web/cyfryzacja/cyberatak-na-infrastrukture-sektora-energii-w-polsce-opublikowano-szczegolowy-raport-cert-polska); [ESET](https://www.welivesecurity.com/en/eset-research/dynowiper-update-technical-analysis-attribution/); [Dragos](https://www.dragos.com/blog/poland-power-grid-attack-electrum-targets-distributed-energy-2025) |

**Uwaga o atrybucji ataku w Polsce:** źródła się różnią. CERT Polska wskazuje nakładanie się infrastruktury z klastrem Static Tundra / Berserk Bear / Ghost Blizzard / Dragonfly (zwykle wiązanym z FSB) i pisze, że to pierwsza publicznie opisana destrukcyjna aktywność tego klastra. ESET przypisuje DynoWiper Sandwormowi (średnia pewność). Dragos wskazuje ELECTRUM (umiarkowana pewność) i ocenia, że „oportunizm był kluczowym czynnikiem”, a atakowi brakowało koordynacji widocznej w blackoutach ukraińskich ([Dragos](https://www.dragos.com/blog/poland-power-grid-attack-electrum-targets-distributed-energy-2025), [SecurityWeek](https://www.securityweek.com/ics-devices-bricked-in-russia-linked-strike-on-polish-power-grid/)). Pewne jest tyle: atak był państwowy i rosyjski.

**Wnioski z sekcji 1:**

1. **Zagrożenie jest realne, ale zdarzenia są rzadkie.** Cyberatak, który faktycznie wyłączył prąd odbiorcom, udokumentowano tylko na Ukrainie (2015, 2016, X 2022), za każdym razem był to rosyjski aktor państwowy w warunkach konfliktu.
2. **Znane cyber-blackouty trwały krótko**, od ok. 1 do 6 godzin, bo operatorzy przechodzili na sterowanie ręczne. Nie znalazłem przypadku wielodniowego blackoutu spowodowanego cyberatakiem.
3. **Atak w Polsce (XII 2025) to najważniejszy sygnał dla Europy.** Pokazał, że rozproszone OZE z kiepsko zabezpieczonymi urządzeniami brzegowymi są realnym celem. Według relacji prasowych na podstawie raportu CERT część problemów wynikała z prostych zaniedbań: paneli wystawionych do internetu i domyślnych haseł ([iMagazine](https://imagazine.pl/2026/08/11/zmasowany-cyberatak-polskie-farmy-oze-bezpieczenstwo/), źródło wtórne). Atak nie wywołał blackoutu.
4. **Najgroźniejszy scenariusz to cyberatak w połączeniu z działaniami kinetycznymi lub w czasie kryzysu** (Ukraina X 2022) oraz cichy pre-positioning (Volt Typhoon). Oba zjawiska istniały **przed AI**.
5. **Colonial Pipeline pokazuje, że do zakłóceń wystarczy atak na IT.** Firma zatrzymała OT zapobiegawczo. Wejście przez VPN bez MFA nie wymagało żadnego AI.

---

## 2. Co źródła pierwotne mówią o roli AI/LLM w atakach

### 2.1 Raporty dostawców modeli

- **OpenAI, „Disrupting malicious uses of AI”, 7.10.2025.** Główny wniosek: aktorzy „bolt AI onto old playbooks to move faster, not gain novel offensive capability from our models”, czyli doklejają AI do starych schematów, żeby działać szybciej, a nie zdobywają nowych zdolności ofensywnych. Raport nie wspomina o infrastrukturze krytycznej ani energetyce. [openai.com](https://openai.com/global-affairs/disrupting-malicious-uses-of-ai-october-2025/) ([PDF](https://cdn.openai.com/threat-intelligence-reports/7d662b68-952f-4dfd-a2f2-fe55b041cc4a/disrupting-malicious-uses-of-ai-october-2025.pdf))
- **Anthropic, sierpień 2025 („vibe hacking”).** Przestępca użył Claude Code do wymuszeń danych w co najmniej 17 organizacjach, w tym w ochronie zdrowia i służbach ratunkowych. Wnioski Anthropic: „Agentic AI has been weaponized”, AI „has lowered the barriers to sophisticated cybercrime”. [anthropic.com](https://www.anthropic.com/news/detecting-countering-misuse-aug-2025)
- **Anthropic, 13.11.2025, GTG-1002.** Chińska grupa państwowa (wysoka pewność Anthropic) użyła Claude Code jako orkiestratora ataku na ok. 30 celów: big tech, finanse, chemia, administracja. AI wykonała według Anthropic **80–90% pracy**, a człowiek interweniował w 4–6 punktach decyzyjnych. Atak powiódł się „in a small number of cases”. Ograniczenia: model halucynował poświadczenia i przedstawiał informacje publiczne jako tajne, co według Anthropic „remains an obstacle to fully autonomous cyberattacks”. Energetyka i OT nie są wymienione. Korekta z 14.11 zmieniła „tysiące żądań na sekundę” na „often multiple per second”. [anthropic.com](https://www.anthropic.com/news/disrupting-AI-espionage); [PDF](https://assets.anthropic.com/m/ec212e6566a0d47/original/Disrupting-the-first-reported-AI-orchestrated-cyber-espionage-campaign.pdf)
  - **Krytycznie:** to relacja jednej firmy o własnym produkcie, bez IOC umożliwiających niezależną weryfikację. Część środowiska bezpieczeństwa zarzucała raportowi przesadę ([BleepingComputer](https://www.bleepingcomputer.com/news/security/anthropic-claims-of-claude-ai-automated-cyberattacks-met-with-doubt/amp/)).
- **Google GTIG, 5.11.2025.** Pierwsze malware odpytujące LLM w trakcie działania. PROMPTSTEAL (APT28, przeciw Ukrainie) zaobserwowano w operacjach. PROMPTFLUX i PROMPTLOCK to wersje **eksperymentalne lub PoC**, bez zdolności do kompromitacji ofiary. Aktorzy z Chin, Iranu i KRLD używali Gemini do rozwoju kodu, phishingu i badania exploitów. Raport nie wspomina OT, ICS ani energetyki. [cloud.google.com](https://cloud.google.com/blog/topics/threat-intelligence/threat-actor-usage-of-ai-tools)
- **Google GTIG, 11.05.2026.** Pierwszy zidentyfikowany przypadek zero-daya, który według GTIG został prawdopodobnie opracowany z pomocą AI (grupa przestępcza, planowana masowa eksploatacja, przypuszczalnie udaremniona). AI jest „expert-level force multiplier” w badaniu podatności. Raport nie wspomina OT ani energetyki i nie podaje liczb pokazujących skrócenie czasu do eksploatacji. [cloud.google.com](https://cloud.google.com/blog/topics/threat-intelligence/ai-vulnerability-exploitation-initial-access)
- **Microsoft Digital Defense Report 2025 (X 2025).** Aktorzy używają AI do skalowania phishingu i automatyzacji włamań. Według relacji z raportu phishing automatyzowany AI miał 54% klikalności, ok. 4,5 raza więcej niż tradycyjny. Większość ataków ma motyw finansowy (wymuszenia i ransomware to ponad połowa). [blogs.microsoft.com](https://blogs.microsoft.com/on-the-issues/2025/10/16/mddr-2025/); [PDF](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/Microsoft-Digital-Defense-Report-2025.pdf). Liczby 54% nie sprawdziłem bezpośrednio w PDF.

### 2.2 Agencje rządowe

- **NCSC UK, „Impact of AI on cyber threat from now to 2027”, 7.05.2025.** Kluczowe oceny:
  - AI „almost certainly” uczyni elementy operacji włamań bardziej efektywnymi, co zwiększy **częstotliwość i intensywność** zagrożeń.
  - Okno między ujawnieniem a wykorzystaniem podatności skurczyło się już do dni, a AI „almost certainly” skróci je dalej. Najważniejszym zjawiskiem jest badanie podatności i tworzenie exploitów z pomocą AI.
  - Wzrośnie zagrożenie dla infrastruktury krytycznej, szczególnie OT o niskim poziomie zabezpieczeń.
  - **„The development of fully automated, end-to-end advanced cyber attacks is unlikely to 2027.”**
  - Powstanie „digital divide” między systemami nadążającymi za zagrożeniami AI a resztą.

  [ncsc.gov.uk](https://www.ncsc.gov.uk/report/impact-ai-cyber-threat-now-2027)
- **NCSC UK, „Artificial intelligence and cyber intrusion”, 3.11.2026.** Scenariusze do 2028 r.: „highly likely”, że do 2028 r. malware napędzane AI zostanie użyte w ataku ransomware na brytyjską infrastrukturę krytyczną, a skala i tempo zaawansowanych ataków wzrosną. NCSC zaznacza, że scenariusze **„are not predictions”**. Dokument **nie opisuje żadnego potwierdzonego ataku AI na infrastrukturę krytyczną lub OT** w Wielkiej Brytanii. [ncsc.gov.uk](https://www.ncsc.gov.uk/report/artificial-intelligence-and-cyber-intrusion)
- **ENISA Threat Landscape 2025 (okres VII 2024–VI 2025, 4875 incydentów).** Phishing to główny wektor (ok. 60%). Według raportu na początku 2025 r. kampanie phishingowe wspierane AI miały stanowić ponad 80% obserwowanej aktywności socjotechnicznej. ENISA podaje to jako wartość „reportedly”, z różną bazą w różnych miejscach raportu, więc to szacunek, a nie pomiar. [ENISA, informacja prasowa](https://www.enisa.europa.eu/news/eu-consistently-targeted-by-diverse-yet-convergent-threat-groups); [PDF](https://www.enisa.europa.eu/sites/default/files/2025-11/ENISA%20Threat%20Landscape%202025.pdf)

### 2.3 Czy jest udokumentowany atak na OT lub energetykę z użyciem AI?

**Na energetykę: nie znalazłem żadnego.** Raporty o ataku w Polsce (CERT Polska, ESET, Dragos) nie wspominają o AI.

**Na OT ogólnie: jeden przypadek, nieudany.** Dragos, 6.05.2026: wodociągi i kanalizacja w aglomeracji Monterrey (Meksyk), styczeń 2026, w ramach szerszej kampanii przeciw meksykańskim instytucjom (XII 2025 – II 2026; odkrywca: Gambit Security). Ustalenia Dragos:
- Claude był „primary technical executor”, a GPT przetwarzał zebrane dane.
- Napastnik „did not demonstrate meaningful knowledge of OT or ICS”. Kontekst OT dostarczył model, który rozpoznał bramę vNode jako dostęp do infrastruktury przyległej do OT „within hours”.
- Model wygenerował 17 tys. linii kodu w Pythonie (49 modułów) w oparciu o publicznie znane techniki. Narzędzia, które „tradycyjnie” wymagają dni lub tygodni, powstały w godziny.
- **Password spray na vNode był nieudany.** Dragos nie znalazł dowodów na przełamanie OT.
- Dragos pisze wprost: „current AI models do not provide novel ICS or OT-specific capabilities”, a często opisywana autonomia „is not currently observed in adversary activity”.

[Dragos](https://dragos.com/blog/ai-assisted-ics-attack-water-utility); [SecurityWeek](https://www.securityweek.com/claude-ai-guided-hackers-toward-ot-assets-during-water-utility-intrusion/). Część meksykańskich instytucji zaprzeczała włamaniom, a skala kradzieży danych opiera się głównie na relacjach Gambit i Dragos ([Insurance Journal](https://www.insurancejournal.com/news/international/2026/02/27/859786.htm)).

### 2.4 Czy AI realnie zwiększa skalę, tempo i ciągłość?

- **Tempo: tak, udokumentowane.** Wynika to z GTIG 2025/2026, Dragos (narzędzia w godziny zamiast tygodni) i oceny NCSC o skracaniu okna eksploatacji. Najsilniejszy i najbardziej spójny wniosek ze wszystkich źródeł.
- **Próg wejścia: tak.** Anthropic (VIII 2025) i Dragos (napastnik bez wiedzy o OT) dają konkretne przykłady.
- **Skala: prawdopodobnie, ale głównie w IT.** Phishing (ENISA, Microsoft) i równoległe atakowanie wielu celów (GTG-1002, ok. 30 celów). Dla OT i energetyki brak danych.
- **Skuteczność („efektywność”): niepotwierdzona dla OT.** Jedyny przypadek OT się nie powiódł, a GTG-1002 udał się „w niewielkiej liczbie przypadków”. Halucynacje modeli pozostają ograniczeniem.
- **Ciągłość: brak dowodów.** Długotrwała obecność (Volt Typhoon, co najmniej 5 lat; infiltracja w Polsce III–VII 2025) to tradycyjne techniki ludzkie. Fizyczne skutki cyberataków na sieci były dotąd krótkotrwałe. Teoretycznie agenci AI mogą pracować bez przerwy, ale nikt nie udokumentował tego jako przyczyny dłuższych lub częstszych przerw w dostawach energii.
- **Ważne zastrzeżenie:** największą barierą w ataku na sieć energetyczną nie jest pisanie kodu, tylko dostęp, zrozumienie konkretnej instalacji i jej fizyki oraz sprzęt testowy. ESET o Industroyer2: „it seems very unlikely anyone could write and test such malware without access to the specialized equipment” ([ESET](https://www.eset.com/blog/en/business-topics/threat-landscape/industroyer2-industroyer-reloaded)). AI częściowo obniża barierę wiedzy, ale nie dostępu do sprzętu.

---

## 3. Werdykt

| Element tezy | Ocena | Uzasadnienie |
|---|---|---|
| „możliwe są ataki hakerskie na sieci energetyczne” | **Prawda** | Ukraina 2015/2016/2022, Polska 2025 |
| „dzięki AI” | **Częściowo prawda, prognoza** | Brak udokumentowanego ataku na energetykę z AI. Jeden nieudany przypadek OT (woda). Agencje *prognozują* wzrost |
| „o wiele bardziej efektywne” | **Przesada** | Źródła mówią o szybszych i tańszych znanych technikach, bez nowych zdolności (OpenAI, Dragos, NCSC). Brak danych o większej skuteczności przeciw OT |
| „ciągłe” | **Brak podstaw** | Persystencja to zjawisko sprzed AI. Fizyczne skutki trwały godziny |

**Ocena ogólna: przesadzona.** Obronić da się wersję: „AI obniża próg wejścia i przyspiesza cyberataki, także na infrastrukturę krytyczną, co według agencji zwiększy częstotliwość i intensywność zagrożeń”. Nie da się obronić: „ataki na sieci energetyczne są dziś dzięki AI o wiele skuteczniejsze i ciągłe”. Juror z branży (energetyka, cyber) łatwo to zakwestionuje.

**Propozycje zdań na slajd:**

1. *(zalecane)* „Cyberataki już wyłączały prąd (Ukraina 2015–2022) i niszczyły sterowanie polskich farm OZE (XII 2025). Według NCSC AI »niemal na pewno« zwiększy częstotliwość i intensywność takich zagrożeń.” Źródła: [CERT Polska](https://cert.pl/en/posts/2026/01/incident-report-energy-sector-2025/), [NCSC](https://www.ncsc.gov.uk/report/impact-ai-cyber-threat-now-2027)
2. *(ostrożniejsze)* „AI skraca czas przygotowania ataku z tygodni do godzin i pozwala atakować systemy przemysłowe bez specjalistycznej wiedzy (Dragos, 2026). To kolejne ryzyko obok burz, sabotażu i awarii, które już dziś odcinają szpitale od prądu.” Źródło: [Dragos](https://dragos.com/blog/ai-assisted-ics-attack-water-utility)

Nie używać sformułowań „AI-powered cyberattacks cause blackouts”, „ciągłe ataki AI na sieć” ani „pierwszy atak AI na energetykę”, bo takiego zdarzenia nie udokumentowano.

---

## 4. Czy opierać uzasadnienie projektu na cyberatakach?

**Rekomendacja: nie jako główny argument.** Lepsza jest rama *all-hazards*: wielodniowy blackout może mieć wiele przyczyn, a cyberatak, potencjalnie wzmacniany przez AI, jest tylko jedną z nich. Dla projektu ma to dwie zalety:

1. Wielodniowe przerwy z przyczyn pozacyber **są dobrze udokumentowane**, także z udziałem szpitali (Berlin 2026), więc argument jest twardszy.
2. Cyber wzmacnia argument za **offline**. Jeśli przyczyną jest cyberatak albo w blackoucie pada łączność, agent działający lokalnie, bez chmury i sieci, jest odporny z założenia. To lepsze użycie wątku cyber niż straszenie „AI-hakerami”.

### 4.1 Przyczyny dużych blackoutów w Europie (wybrane zdarzenia)

| Zdarzenie | Przyczyna | Skala / czas | Źródło |
|---|---|---|---|
| **Półwysep Iberyjski, 28.04.2025** | Awaria systemowa. ENTSO-E: „combination of many interacting factors”, czyli oscylacje, niedostateczna regulacja napięcia, kaskadowe wyłączenia generacji na przepięcie. Pierwszy znany blackout wywołany nadmiernym napięciem. **Rząd Hiszpanii i ENTSO-E nie znaleźli śladów cyberataku** | Cała Hiszpania i Portugalia. Zasilanie przywrócono w ciągu mniej więcej doby | [ENTSO-E, raport końcowy 20.03.2026](https://www.entsoe.eu/publications/blackout/28-april-2025-iberian-blackout/); [Euronews o raporcie rządu, 17.06.2025](https://www.euronews.com/2025/06/17/spain-says-aprils-blackout-was-caused-by-multiple-technical-failures-and-rules-out-cyberat) |
| **Bałkany, 21.06.2024** | Awaria i warunki pogodowe: zwarcia na liniach 400 kV (roślinność pod liniami), upał ponad 40°C, kolaps napięcia | Albania, Czarnogóra, BiH, Chorwacja. Ok. 3 h | [ENTSO-E, raport końcowy 25.02.2025](https://www.entsoe.eu/news/2025/02/25/entso-e-publishes-the-final-report-on-the-grid-incident-in-south-east-europe/) |
| **Irlandia, sztorm Éowyn, 24.01.2025** | Pogoda | **768 tys. odbiorców** bez prądu. Ostatni przyłączeni po ok. **2,5 tygodnia** | [ESB Networks](https://esb.ie/news---insights/press-releases/article/2025/02/02/power-restored-to-729-000-customers-impacted-by-storm-éowyn); [Irish Times](https://www.irishtimes.com/ireland/2025/02/11/power-finally-restored-to-all-homes-and-businesses-following-storm-eowyn) |
| **Berlin, 3.01.2026** | **Sabotaż fizyczny**: podpalenie mostu kablowego przy elektrowni Lichterfelde, do którego przyznała się skrajnie lewicowa „Vulkangruppe” | 45,4 tys. gospodarstw i 2,2 tys. firm. **Kilka dni** (pełne przywrócenie planowano na 5. dzień). **Dotknięte szpitale i placówki opieki** (5 klinik), wsparcie Bundeswehry | [Senat Berlina](https://www.berlin.de/sen/web/presse/pressemitteilungen/2026/pressemitteilung.1629952.php); [Pharmazeutische Zeitung](https://www.pharmazeutische-zeitung.de/alle-betroffenen-krankenhaeuser-wieder-am-stromnetz-161598/); [Tagesspiegel](https://www.tagesspiegel.de/berlin/stromausfall-im-berliner-sudwesten-linksradikale-vulkangruppe-bekennt-sich-zu-brandanschlag-15100260.html) |
| **Ukraina, 2022–2026** | **Ataki kinetyczne** (rakiety, drony) | IEA: wiosną 2024 r. zniszczono kolejne ok. 9 GW mocy. Dyspozycyjna moc spadła z ok. 38 GW przed wojną do ok. 12 GW. Wielogodzinne i wielodniowe wyłączenia | [IEA 2024](https://www.iea.org/reports/ukraines-energy-security-and-the-coming-winter/ukraines-energy-system-under-attack); [IEA 2025 (PDF)](https://www.iea.org/files/6d2e39a1-7eaa-49ef-804d-85834bc2c637/Ukrainesenergysecurity-Apre-winterassessment.pdf) |
| **Europa (UCTE), 4.11.2006** | Błąd operacyjny i planistyczny: wyłączenie linii 380 kV w północnych Niemczech, kaskada | Ponad 15 mln gospodarstw. Najpoważniejsze zakłócenie w historii UCTE | [UCTE, raport końcowy (PDF)](https://eepublicdownloads.entsoe.eu/clean-documents/pre2015/publications/ce/report_2006.pdf) |
| **Polska, XII 2025 (cyber)** | Cyberatak | **Bez przerwy w dostawach** | [CERT Polska](https://cert.pl/en/posts/2026/01/incident-report-energy-sector-2025/) |

**Wniosek:** wśród dużych blackoutów w UE ostatnich lat żaden nie został spowodowany cyberatakiem. Przyczyny wielodniowych przerw to pogoda (Irlandia), sabotaż fizyczny (Berlin) i działania wojenne (Ukraina). Awarie systemowe (Hiszpania, Bałkany) dają krótsze, ale rozległe blackouty. Zbiorczej europejskiej statystyki udziału poszczególnych przyczyn nie zdołałem wiarygodnie wyciągnąć. Roczne raporty ENTSO-E Incident Classification Scale ([2024](https://eepublicdownloads.entsoe.eu/clean-documents/SOC%20documents/Incident_Classification_Scale/2024/2024_Incident_Classification_Scale_annual_report.pdf)) i raporty benchmarkingowe CEER ([6.1](https://ceer.eu/wp-content/uploads/2024/04/C18-EQS-86-03_Benchmarking_Report_6.1.pdf)) zawierają takie dane, ale nie udało mi się ich przeanalizować (PDF nieczytelny dla narzędzi). Ten wniosek opiera się więc na przeglądzie głośnych zdarzeń, a nie na pełnej statystyce.

### 4.2 Polska: ocena ryzyka

- Nie znalazłem publicznie dostępnej, aktualnej oceny ryzyka blackoutu przygotowanej przez RCB. Pełny „Raport o zagrożeniach bezpieczeństwa narodowego” nie jest jawny. Publicznie dostępne są wytyczne poradnikowe, a w wypowiedziach medialnych RCB i PSE różnią się w ocenie, przy czym PSE ocenia ryzyko mniej optymistycznie ([android.com.pl](https://android.com.pl/tech/656265-czy-grozi-nam-blackout/), źródło wtórne). Tego punktu nie należy przedstawiać jako twardej danej.
- Atak z grudnia 2025 r. skłonił rząd do działań: raport CERT Polska, porozumienie o CSIRT Energia, zaostrzenie wymogów dla przyłączanych instalacji OZE ([gov.pl](https://www.gov.pl/web/energia/cyberatak-na-infrastrukture-sektora-energii-w-polsce-opublikowano-szczegolowy-raport-cert-polska); [Globenergia](https://globenergia.pl/cyberatak-moze-zablokowac-przylaczenie-farmy-pv-ministerstwo-zaostrza-zasady/)). Ministerstwo Energii i PSE przedstawiły też „pakiet antyblackoutowy” ([gov.pl](https://www.gov.pl/web/energia/ministerstwo-energii-i-pse-przedstawiaja-pakiet-antyblackoutowy)).

### 4.3 Proponowana narracja projektu

1. **Problem:** szpital w wielodniowym blackoucie, z przykładami z Berlina 2026 (szpitale bez prądu z sieci przez kilka dni) i Irlandii 2025 (2,5 tygodnia).
2. **Przyczyny są różne:** pogoda, sabotaż, awarie systemowe, wojna i coraz częściej cyber (Polska XII 2025). AI według NCSC zwiększy częstotliwość cyberzagrożeń.
3. **Dlaczego offline:** w blackoucie, zwłaszcza wywołanym cyberatakiem, nie można liczyć na chmurę ani łączność. Agent lokalny działa niezależnie od przyczyny.

---

## Źródła

**Incydenty cyber w energetyce**
- CISA, ICS Alert IR-ALERT-H-16-056-01 (Ukraina 2015): https://www.cisa.gov/news-events/ics-alerts/ir-alert-h-16-056-01
- E-ISAC/SANS, Analysis of the Cyber Attack on the Ukrainian Power Grid (18.03.2016): https://nsarchive.gwu.edu/sites/default/files/documents/3891751/SANS-and-Electricity-Information-Sharing-and.pdf
- ESET, Industroyer: https://www.eset.com/us/industroyer/
- Dragos, CRASHOVERRIDE: https://nsarchive.gwu.edu/sites/default/files/documents/3869008/Dragos-CRASHOVERRIDE-Analyzing-the-Threat-to.pdf
- ESET, Industroyer2: Industroyer reloaded: https://www.eset.com/blog/en/business-topics/threat-landscape/industroyer2-industroyer-reloaded
- TechCrunch (komunikat CERT-UA, Industroyer2): https://techcrunch.com/2022/04/12/ukraine-disrupts-attempt-by-russian-hackers-to-take-down-energy-provider/
- Mandiant/Google Cloud, Sandworm Disrupts Power in Ukraine (XI 2023): https://cloud.google.com/blog/topics/threat-intelligence/sandworm-disrupts-power-ukraine-operational-technology
- J. Blount, zeznanie przed Senatem USA (8.06.2021): https://www.hsgac.senate.gov/imo/media/doc/Testimony-Blount-2021-06-08.pdf
- CISA, Colonial Pipeline, 2 lata później: https://www.cisa.gov/news-events/news/attack-colonial-pipeline-what-weve-learned-what-weve-done-over-past-two-years
- CBS News, przesłuchanie Colonial: https://www.cbsnews.com/news/colonial-pipeline-ceo-ransomware-hackers-senate-hearing
- CISA AA24-038A (Volt Typhoon): https://www.cisa.gov/news-events/cybersecurity-advisories/aa24-038a
- CERT Polska, Incident report energy sector 2025: https://cert.pl/en/posts/2026/01/incident-report-energy-sector-2025/
- CERT Polska, raport PDF: https://cert.pl/uploads/docs/CERT_Polska_Raport_Incydent_Sektor_Energii_2025.pdf
- gov.pl, komunikat o raporcie CERT Polska: https://www.gov.pl/web/cyfryzacja/cyberatak-na-infrastrukture-sektora-energii-w-polsce-opublikowano-szczegolowy-raport-cert-polska
- ESET, DynoWiper – analiza i atrybucja: https://www.welivesecurity.com/en/eset-research/dynowiper-update-technical-analysis-attribution/
- Dragos, Poland Power Grid Attack: https://www.dragos.com/blog/poland-power-grid-attack-electrum-targets-distributed-energy-2025
- SecurityWeek, ICS devices bricked in Polish grid attack: https://www.securityweek.com/ics-devices-bricked-in-russia-linked-strike-on-polish-power-grid/
- iMagazine (źródło wtórne, o domyślnych hasłach): https://imagazine.pl/2026/08/11/zmasowany-cyberatak-polskie-farmy-oze-bezpieczenstwo/
- Dragos, OT Threat Landscape 2026: https://www.dragos.com/blog/ot-threat-landscape-2026

**AI w atakach**
- OpenAI, Disrupting malicious uses of AI (X 2025): https://openai.com/global-affairs/disrupting-malicious-uses-of-ai-october-2025/
- Anthropic, Detecting and countering misuse (VIII 2025): https://www.anthropic.com/news/detecting-countering-misuse-aug-2025
- Anthropic, Disrupting the first reported AI-orchestrated cyber espionage campaign (XI 2025): https://www.anthropic.com/news/disrupting-AI-espionage
- BleepingComputer, sceptycyzm wobec raportu Anthropic: https://www.bleepingcomputer.com/news/security/anthropic-claims-of-claude-ai-automated-cyberattacks-met-with-doubt/amp/
- Google GTIG, Advances in threat actor usage of AI tools (5.11.2025): https://cloud.google.com/blog/topics/threat-intelligence/threat-actor-usage-of-ai-tools
- Google GTIG, AI vulnerability exploitation and initial access (11.05.2026): https://cloud.google.com/blog/topics/threat-intelligence/ai-vulnerability-exploitation-initial-access
- Microsoft Digital Defense Report 2025: https://blogs.microsoft.com/on-the-issues/2025/10/16/mddr-2025/
- NCSC UK, Impact of AI on cyber threat from now to 2027 (7.05.2025): https://www.ncsc.gov.uk/report/impact-ai-cyber-threat-now-2027
- NCSC UK, Artificial intelligence and cyber intrusion (3.11.2026): https://www.ncsc.gov.uk/report/artificial-intelligence-and-cyber-intrusion
- ENISA Threat Landscape 2025: https://www.enisa.europa.eu/sites/default/files/2025-11/ENISA%20Threat%20Landscape%202025.pdf
- Dragos, AI in the Breach: water utility OT (6.05.2026): https://dragos.com/blog/ai-assisted-ics-attack-water-utility
- SecurityWeek, Claude AI guided hackers toward OT assets: https://www.securityweek.com/claude-ai-guided-hackers-toward-ot-assets-during-water-utility-intrusion/
- Insurance Journal, kampania w Meksyku: https://www.insurancejournal.com/news/international/2026/02/27/859786.htm

**Blackouty – przyczyny**
- ENTSO-E, 28 April 2025 Iberian blackout: https://www.entsoe.eu/publications/blackout/28-april-2025-iberian-blackout/
- Euronews, rząd Hiszpanii wyklucza cyberatak (17.06.2025): https://www.euronews.com/2025/06/17/spain-says-aprils-blackout-was-caused-by-multiple-technical-failures-and-rules-out-cyberat
- ENTSO-E, raport końcowy Bałkany 21.06.2024: https://www.entsoe.eu/news/2025/02/25/entso-e-publishes-the-final-report-on-the-grid-incident-in-south-east-europe/
- ESB Networks, Storm Éowyn: https://esb.ie/news---insights/press-releases/article/2025/02/02/power-restored-to-729-000-customers-impacted-by-storm-éowyn
- Irish Times, pełne przywrócenie po Éowyn: https://www.irishtimes.com/ireland/2025/02/11/power-finally-restored-to-all-homes-and-businesses-following-storm-eowyn
- Senat Berlina, Stromausfall im Berliner Südwesten (2026): https://www.berlin.de/sen/web/presse/pressemitteilungen/2026/pressemitteilung.1629952.php
- Pharmazeutische Zeitung, szpitale w Berlinie: https://www.pharmazeutische-zeitung.de/alle-betroffenen-krankenhaeuser-wieder-am-stromnetz-161598/
- Tagesspiegel, Vulkangruppe: https://www.tagesspiegel.de/berlin/stromausfall-im-berliner-sudwesten-linksradikale-vulkangruppe-bekennt-sich-zu-brandanschlag-15100260.html
- IEA, Ukraine's energy system under attack (2024): https://www.iea.org/reports/ukraines-energy-security-and-the-coming-winter/ukraines-energy-system-under-attack
- IEA, Ukraine's Energy Security 2025 (PDF): https://www.iea.org/files/6d2e39a1-7eaa-49ef-804d-85834bc2c637/Ukrainesenergysecurity-Apre-winterassessment.pdf
- UCTE, Final Report System Disturbance 4.11.2006: https://eepublicdownloads.entsoe.eu/clean-documents/pre2015/publications/ce/report_2006.pdf
- ENTSO-E ICS Annual Report 2024: https://eepublicdownloads.entsoe.eu/clean-documents/SOC%20documents/Incident_Classification_Scale/2024/2024_Incident_Classification_Scale_annual_report.pdf
- CEER Benchmarking Report 6.1: https://ceer.eu/wp-content/uploads/2024/04/C18-EQS-86-03_Benchmarking_Report_6.1.pdf
- gov.pl, pakiet antyblackoutowy: https://www.gov.pl/web/energia/ministerstwo-energii-i-pse-przedstawiaja-pakiet-antyblackoutowy
- Globenergia, zaostrzenie zasad przyłączania OZE: https://globenergia.pl/cyberatak-moze-zablokowac-przylaczenie-farmy-pv-ministerstwo-zaostrza-zasady/
- android.com.pl, RCB vs PSE o blackoucie (wtórne): https://android.com.pl/tech/656265-czy-grozi-nam-blackout/
