# BHL 2026, tor AI: poprzednie edycje, ACP i ocena pomysłu „Strażnik Zasilania”

Stan na 5.12.2026 (dzień startu 12. edycji). Każde twierdzenie ma link. Tam, gdzie czegoś nie udało się ustalić, piszę to wprost.

---

## TL;DR

1. **Zwycięzców BHL nikt nie publikuje w jednym miejscu.** Strona besthackingleague.pl nie ma listy laureatów. Udało się potwierdzić tylko kilka miejsc (tabela w sekcji 1), głównie z newsów uczelni i z README repozytoriów. Zwycięzców toru AI z 11. edycji (2025, sponsor JetBrains) nie znalazłem.
2. **Wzorzec zwycięzców:** wygrywa działający prototyp z mocnym, namacalnym demo i jasną historią „problem → użytkownik → działanie”. Bryohive (HW 2025), Back Buddy (HW 2024) i spersonalizowany phishing-trainer (Cyber 2024) to konkretne systemy z pętlą sensor/dane → decyzja → akcja, a nie czaty. W AI w 2024 wygrał zespół, który połączył model klasyfikacyjny z systemem planowania misji: ML był w nim narzędziem, a nie produktem.
3. **Ocena dwuetapowa:** jury najpierw chodzi po stanowiskach i samo sprawdza działanie, potem do 10 finalistów ma 5 min prezentacji i 3 min pytań. Demo musi działać „z ręki jurora”, bez instrukcji.
4. **Pomysł z agregatami jest ryzykownie generyczny.** Pokrywa się z przykładem „Inteligentny Kwatermistrz” z toru AI. Prawie dosłownie powtarza też przykład z **toru Software** tej samej edycji: „Optymalizator zużycia zasobów w obiekcie autonomicznym… czasu przetrwania… szpitala polowego… energii, wody i paliwa”. Do tego co najmniej jedna drużyna AI ma już publiczne repo pod tematem „BLACKOUT” (Ollama + qwen3:8b + LangGraph). Podobne projekty istnieją też poza BHL (BlackStar na Devpost, demo IBM „Predictive Hospital Campus Resilience”).
5. **ACP daje ponad czat konkretne „widżety”:** plan (checklista), karty wywołań narzędzi ze statusem i lokalizacją w pliku (follow-along), natywny diff (`oldText`/`newText`), `session/request_permission` z opcjami allow/reject once/always, terminal w IDE, slash-komendy, tryby/opcje sesji, formularze (elicitation), subagentów i serwery MCP. To jest pole, na którym da się wyróżnić w kryterium „wyjście poza czat”.
6. **Rekomendacja:** nie porzucać energii, tylko przesunąć punkt ciężkości z „ile paliwa zostało” na **„który pacjent traci zasilanie”**. Roboczo: „Prąd → Pacjent”. Każdy odbiornik to konkretne urządzenie przy konkretnym łóżku, przypisane do grupy pomieszczenia medycznego (HD 60364-7-710) i do klasy czasu przełączenia (0,5 s / 15 s). Do tego wewnętrzne akumulatory urządzeń, tlen z koncentratorów, deterministyczny solver i symulacja na żywo z „wrzutkami” wybieranymi przez jurora. Agent zmienia plik priorytetów sterownika SZR/PLC przez diff, a na każde odłączenie prosi o zgodę.
7. **Najmocniejsza alternatywa z innego obszaru** (gdyby chcieć uciec od energii): „TCCC Scribe”, czyli głos → karta DD 1380 + 9-line MEDEVAC + timery stazy, wszystko jako edycje plików w IDE. Jest wojskowe, niszowe, ma efekt „wow” i nie pokrywa się z żadnym przykładem organizatora.
8. **Na 30% oryginalności** zadziała połączenie trzech rzeczy: (a) LLM nie liczy i nie zgaduje, bo każda liczba pochodzi z narzędzia, a każde zdanie z cytatu `plik:linia`; (b) maksimum natywnych elementów ACP widocznych w IDE; (c) scenariusz na żywo, który juror sam psuje.

---

## 1. Poprzednie edycje BHL

### 1.1 Format i zasady (12. edycja, 2026)

- 24 h, kategorie Software / AI / Hardware, zespoły 2–4 osoby w AI ([besthackingleague.pl](https://besthackingleague.pl/)). Sponsor kategorii: JetBrains (logo w sekcji „Sponsorzy Kategorii”, [besthackingleague.pl](https://besthackingleague.pl/)).
- Ocena dwuetapowa. Etap I: jurorzy „odwiedzają stanowiska wszystkich Drużyn, weryfikują działanie ich rozwiązania i przeprowadzają krótkie rozmowy techniczne”. Etap II: finaliści mają maks. 5 min prezentacji ([Regulamin 12. BHL, §5](https://besthackingleague.pl/files/Regulamin%2012.%20BEST%20Hacking%20League.pdf)).
- Repo trzeba zgłosić w ciągu 2 h od startu. Jury ocenia stan repo dokładnie na koniec 24 h. Narzędzia GenAI (Copilot, Claude itd.) są dozwolone, ale zespół musi umieć obronić rozwiązanie ([Regulamin 12. BHL, §3](https://besthackingleague.pl/files/Regulamin%2012.%20BEST%20Hacking%20League.pdf)).
- W AI wolno używać publicznych modeli i API. Zakazane są nieupublicznione przed startem modele i zbiory danych przygotowane pod projekt ([Regulamin 12. BHL, §4 ust. 4](https://besthackingleague.pl/files/Regulamin%2012.%20BEST%20Hacking%20League.pdf)).
- Harmonogram z publicznej treści zadania toru Software (prawdopodobnie analogiczny w AI): koniec pracy w niedzielę o 12:00, preeliminacje 12:00–13:00 („na podstawie prezentacji i kodu jurorzy wybiorą do 10 drużyn finałowych”), finały o 13:30 (5 min + 3 min Q&A). Prezentację trzeba wysłać do 11:45 (ZADANIE.md wrzucone publicznie przez jedną z drużyn: [github.com/AntekIwa/bhl](https://github.com/AntekIwa/bhl/blob/main/ZADANIE.md)).

### 1.2 Edycje, motywy, zadania, potwierdzone wyniki

| Edycja | Termin | Motyw / zadania | Potwierdzone wyniki (źródło) |
|---|---|---|---|
| 6. | IV 2021 (online) | „Smart House, Smart You!”. SW: optymalizacja poboru energii przez dom; HW: zabezpieczenie dóbr (min. 2 sensory); AI: klasyfikator wykonywanej czynności ([archiwum zadania 2021](https://web.archive.org/web/20210616132848/http://besthackingleague.pl/zadania/); [archiwum FAQ 2022](https://web.archive.org/web/20220404130344/https://besthackingleague.pl/)) | Zespół GHOST (Politechnika Poznańska) – 1. miejsce w AI ([repo](https://github.com/Zuzanna-Trafas/bhl-ai-hackathon); [poznan.pl](https://www.poznan.pl/mim/smartcity/news/studenci-politechniki-poznanskiej-zwyciezcami-best-hacking-league,162841.html)). 216 osób, 59 drużyn, sponsor Schneider Electric. |
| 7. | 8–9 IV 2022 | Motywu nie udało się ustalić. Sponsorzy: Devapo, Schneider Electric, P&G ([archiwum](https://web.archive.org/web/20220420103939/http://besthackingleague.pl/?p=1391)) | Zwycięzców nie znalazłem. Przykładowe projekty: dozownik leków dla seniora ([repo](https://github.com/mich-j/BHL2022)), wycena działek ML ([repo](https://github.com/knmlprz/BHL2022)). |
| 8. | 15–16 IV 2023 | Prawdopodobnie magazyn/logistyka (wnioskuję z repozytoriów, nie z oficjalnego źródła) | 3. miejsce: „Ale to Ty Dzwonisz?!” – Magazyn 4.0, FastAPI + React Native + dashboard ([repo](https://github.com/Percival33/BHL2023)). W tej samej edycji „Warehouse Buddy”, głosowy asystent magazyniera ([repo](https://github.com/tupatka/BHL_SyntacticSugar)). |
| 9. | 20–21 IV 2024 | „Innowacyjna Firma”, 4 kategorie (z Cybersecurity) ([scrumdo.pl](https://www.scrumdo.pl/9-edycja-best-hacking-league-w-warszawie/); [archiwum](https://web.archive.org/web/20240422034233/https://besthackingleague.pl/)) | Cyber 1. miejsce: spersonalizowany trening antyphishingowy ([repo](https://github.com/KwiatkowskiML/BHL_2024_cybersecurity_plomyk)). HW 1. miejsce: Back Buddy, krzesło monitorujące postawę + aplikacja z grywalizacją ([repo](https://github.com/muxonn/best-hacking-league-2024)). AI: niezweryfikowany wpis na LinkedIn wskazuje „Ej Aj Team”, oficjalnego potwierdzenia nie znalazłem. |
| 10. | 7–8 XII 2024, 42 Warsaw | „Kosmos” ([Regulamin 10. BHL §4](https://besthackingleague.pl/files/regulamin.pdf)). AI: model na dostarczonych danych tabelarycznych ([archiwum](https://web.archive.org/web/20241203021423/https://besthackingleague.pl/)). Sponsor główny P&G. | **AI 1. miejsce:** Koziński, Woźniak, Marek, Wójtowicz. System planowania misji wydobycia surowców z asteroid + klasyfikator typów asteroid (bogactwo metali) ([ICM UW](https://studia.icm.edu.pl/aktualnosci/sukcesy-naszych-studentow-w-best-hacking-league-10/)). HW 2. miejsce: PowerGlove, rękawica astronauty z sensorami i alarmem ([repo](https://github.com/HardCounter/BHL2024)). |
| 11. | 29–30 XI 2025, 42 Warsaw | „Hack for The Planet”, eko-innowacje ([gram.pl](https://www.gram.pl/news/best-hacking-league-wraca-w-2025-roku-studenci-znow-zmierza-sie-w-24-godzinnym-hackathonie)). **Sponsor główny: JetBrains**, partner m.in. Veolia ([besthackingleague.pl, sekcja partnerów 11. ed.](https://besthackingleague.pl/)) | **HW 1. miejsce:** Bryohive (HardCounter), fasada biofiltracyjna z mchu, solar tracking, IoT, tryb przeciwpożarowy ([pw.edu.pl](https://pw.edu.pl/aktualnosci/sukcesy-zespolu-hardcounter-w-hackatonach); [repo](https://github.com/HardCounter/BHL2025)). **Zwycięzców AI nie znalazłem.** Projekty AI z tej edycji: router modeli LLM pod CO₂ ([EcoMind](https://github.com/ipetrom/bhl-hackathon-beszketnyky)), wtyczka PyCharm „Code Green” z integracją Junie ([MoAI-PL](https://github.com/MoAI-PL/BHL25)), eko-random-search z CodeCarbon ([robaczki](https://github.com/FSalinski/robaczki_BHL)), GreenOps (OZE + XGBoost/LSTM) ([AiShark](https://github.com/Barteq112/AiShark_BHL2025)), CycleFlow na Ollamie ([MLovers](https://github.com/kubaprze/BHL_AI_MLovers)). |
| 12. | 5–6 XII 2026, The Tides | Software: „Cyfrowa Tarcza: Systemy Odporne na Kryzys” ([ZADANIE.md](https://github.com/AntekIwa/bhl/blob/main/ZADANIE.md)). AI: „Lokalni agenci: Modele Odporne na Kryzys” (treść od zespołu, publicznie jej nie znalazłem) | trwa |

Kryteria z 2021 (HW, jedyne publicznie zarchiwizowane): innowacyjność 25, funkcjonalność i wygoda 20, stopień realizacji 20, potencjał biznesowy 20, sposób realizacji 15 ([archiwum](https://web.archive.org/web/20210616132848/http://besthackingleague.pl/zadania/)). Proporcje są podobne do tegorocznych.

### 1.3 Wzorce (wnioski, częściowo interpretacja)

- **Wygrywa pętla „dane → decyzja → akcja w świecie”, nie czat.** Zwycięzca AI 2024 nie poprzestał na klasyfikatorze, tylko zbudował wokół niego planowanie misji ([ICM UW](https://studia.icm.edu.pl/aktualnosci/sukcesy-naszych-studentow-w-best-hacking-league-10/)). Zwycięzcy HW pokazują urządzenie, które samo reaguje (tryb przeciwpożarowy, wibracja w podłokietniku).
- **Konkretny użytkownik i jego ból.** Phishing-trainer celuje w działy bezpieczeństwa, Back Buddy w pracownika biurowego. Nikt nie wygrywa „platformą dla wszystkich”.
- **Dopracowanie i dokumentacja.** Zwycięskie repo mają README z problemem, funkcjami, zdjęciami lub wideo i planem rozwoju (np. [Back Buddy](https://github.com/muxonn/best-hacking-league-2024), [Bryohive](https://github.com/HardCounter/BHL2025)).
- **Sponsor się liczy.** W 2025 JetBrains był sponsorem głównym, a co najmniej jedna drużyna AI zrobiła wtyczkę do PyCharm z integracją Junie ([MoAI-PL/BHL25](https://github.com/MoAI-PL/BHL25)). Wyniku tej drużyny nie znam. W 2026 wymóg ACP + JetBrains IDE wprost premiuje projekty „żyjące w IDE”.
- **Motywy co roku się zmieniają, a zadania AI ewoluowały** od czystego ML na danych tabelarycznych (2021, 2024) do agentów (2025–2026).

### 1.4 Konkurencja w tej edycji (publiczne repo założone 5.12.2026)

Dla kontekstu: w publicznych repo widać, że co najmniej jedna drużyna AI pracuje pod hasłem **„BLACKOUT (BEST Hacking League 2026, kategoria AI)”** ze stosem Ollama + qwen3:8b + LangGraph + Streamlit ([Michal228/BHL-Hackathon, CLAUDE.md](https://github.com/Michal228/BHL-Hackathon)). Inna drużyna buduje ewakuację przy pożarze z symulacją dymu ([OKKJ/FF0000](https://github.com/OKKJ-BEST-Hackathon-2026/FF0000)), kolejna ma szkielet `medic/{rag,tools,logic}` ([xKacper13x/BHL-AI-h8ers](https://github.com/xKacper13x/BHL-AI-h8ers)), jeszcze inna „BHL Crisis Agent” ([KacperWarych/bhl-tool](https://github.com/KacperWarych/bhl-tool)). To pierwsze godziny, więc tematy mogą się zmienić, ale „blackout” i „medyczny RAG” są już zajęte przez innych.

---

## 2. ACP: co daje ponad czat

Źródło pierwotne: specyfikacja [agentclientprotocol.com](https://agentclientprotocol.com/protocol/overview) i repo [agentclientprotocol/agent-client-protocol](https://github.com/agentclientprotocol/agent-client-protocol) (dawne zed-industries/agent-client-protocol, przekierowuje). Ostatnie wydanie v1.22.0 / schema v1.35.0, 23.11.2026.

| Funkcja ACP | Co widzi użytkownik w IDE | Jak to wykorzystać w projekcie |
|---|---|---|
| `session/update` → `plan` (wpisy `content`, `priority` high/medium/low, `status` pending/in_progress/completed) ([Agent Plan](https://agentclientprotocol.com/protocol/agent-plan)) | Checklista kroków agenta, aktualizowana na żywo | „Plan reakcji na awarię”: 1) oszacuj autonomię, 2) wyznacz odłączenia, 3) poproś o zgodę, 4) zapisz konfigurację, 5) wpis do czarnej skrzynki |
| `tool_call` / `tool_call_update`: `kind` (read, edit, delete, move, search, execute, think, fetch…), `status` (pending/in_progress/completed/failed), `locations` (ścieżka + linia), `rawInput`/`rawOutput` ([Tool Calls](https://agentclientprotocol.com/protocol/tool-calls)) | Karty wywołań narzędzi z postępem. „Follow-along” do pliku i linii | Każde obliczenie (solver, czas pracy) jako osobna karta. Każdy cytat procedury jako `locations` z numerem linii, więc klik prowadzi do źródła |
| Treść typu `diff` (`path`, `oldText`, `newText`) ([Tool Calls](https://agentclientprotocol.com/protocol/tool-calls)) | Natywny podgląd zmian w pliku | Zmiana pliku priorytetów SZR/PLC (YAML/ST) pokazana jako diff przed zapisem |
| `session/request_permission` z opcjami `allow_once`, `allow_always`, `reject_once`, `reject_always`; wynik `selected` lub `cancelled` ([Tool Calls](https://agentclientprotocol.com/protocol/tool-calls)) | Okno zgody na konkretną operację | „Odłączyć rezonans i sterylizatornię (−42 kW, +3 h 10 min autonomii)?” Człowiek decyduje, agent nie działa sam |
| `fs/read_text_file`, `fs/write_text_file`, w tym niezapisany stan edytora ([File System](https://agentclientprotocol.com/protocol/file-system)) | Agent czyta i pisze pliki projektu przez IDE | Konfiguracja obiektu i procedury trzymane jako pliki w repo („procedures as code”) |
| `terminal/create`, `output`, `wait_for_exit`, `kill`, treść `terminal` w tool call ([Terminals](https://agentclientprotocol.com/protocol/terminals)) | Uruchomiony proces z wyjściem w IDE | Symulator awarii (zegar, wykres tekstowy) działa w terminalu IDE obok czatu |
| `available_commands_update`, czyli slash-komendy ([Slash Commands](https://agentclientprotocol.com/protocol/slash-commands)) | Lista komend pod `/` | `/awaria`, `/autonomia`, `/plan-odlaczen`, `/raport`, `/czarna-skrzynka` – szybkie pod presją |
| Tryby sesji i (nowsze) Session Config Options (np. „Ask” / „Code”) ([Session Modes](https://agentclientprotocol.com/protocol/session-modes), [Config Options](https://agentclientprotocol.com/protocol/session-config-options)) | Przełącznik trybu/modelu w UI | Tryby „Doradca” (tylko zalecenia) i „Operator” (zmiany konfiguracji za zgodą), wybór modelu 4B/8B |
| `elicitation/create`: formularz z ograniczonym JSON Schema ([Elicitation](https://agentclientprotocol.com/protocol/elicitation)) | Formularz zamiast wolnego tekstu (o ile klient to obsługuje) | Karta „zgłoszenie awarii” lub karta pacjenta. **Nie wiem, czy Air już wspiera elicitation, trzeba sprawdzić w `clientCapabilities`** |
| Subagenci jako sesje potomne ([Subagents](https://agentclientprotocol.com/protocol/subagents)) | Osobne wątki subagentów | Wieloagentowość widoczna w IDE (np. „Energetyk” i „Lekarz dyżurny”), tylko gdy klient ogłasza `subagents` |
| `mcpServers` w `session/new` ([Session Setup](https://agentclientprotocol.com/protocol/session-setup)) | — | Narzędzia jako serwer MCP (solver, baza urządzeń) |

**JetBrains / Air:** własny agent rejestruje się w `~/.jetbrains/acp.json` w obiekcie `agent_servers` (`command` jako ścieżka absolutna, `args`, `use_idea_mcp`, `use_custom_mcp`). Po zmianie trzeba zrestartować IDE. Nie jest wymagana subskrypcja JetBrains AI ([JetBrains Air in IDEs – Manage agents](https://www.jetbrains.com/help/air-ides/air-manage-agents.html)). Błędny wpis po prostu się nie pokazuje, bez komunikatu o błędzie (wynik wyszukiwania z dokumentacji [AI Assistant – ACP](https://www.jetbrains.com/help/ai-assistant/acp.html)), więc warto mieć gotowy plik i sprawdzić go od razu. JetBrains pisał o ACP i Koog (Kotlin SDK, przykładowy agent kodujący) ([blog: Koog × ACP](https://blog.jetbrains.com/ai/2026/02/koog-x-acp-connect-an-agent-to-your-ide-and-more/)), o rejestrze agentów ([blog: ACP Agent Registry](https://blog.jetbrains.com/ai/2026/01/acp-agent-registry/)) i o „bring your own agent” ([blog](https://blog.jetbrains.com/ai/2025/12/bring-your-own-ai-agent-to-jetbrains-ides/)). Blog JetBrains blokował automatyczne pobranie, więc treść znam tylko z opisów w wynikach wyszukiwania. Wpisu JetBrains o BHL nie znalazłem.

**Przydatne do kryterium 10% (kompletność ACP):** oficjalny [python-sdk](https://github.com/agentclientprotocol/python-sdk) oraz **[acp-tck](https://github.com/agentclientprotocol/acp-tck)**, czyli Test Compatibility Kit. Uruchamia agenta po stdio, przeprowadza initialize, cykl sesji, prompty, anulowanie i obsługę błędów, a na końcu raportuje, które wymagania przechodzą. Zrzut z TCK w README to prosty dowód zgodności z ACP.

---

## 3. Ocena generyczności pomysłu „Strażnik Zasilania”

### 3.1 Nakładanie się z tym, co zobaczy każda drużyna i każdy juror

| Źródło | Treść | Stopień nakładania |
|---|---|---|
| Tor AI, przykład „Inteligentny kwatermistrz” (z opisu zadania) | magazyn paliwa, żywności, leków + prognozy zużycia | **wysoki**: paliwo + prognoza czasu = rdzeń kwatermistrza |
| **Tor Software tej samej edycji**, „Optymalizator zużycia zasobów w obiekcie autonomicznym” | „monitorowanie i symulacja czasu przetrwania… szpitala polowego… na bazie kurczących się zapasów energii, wody i paliwa” ([ZADANIE.md](https://github.com/AntekIwa/bhl/blob/main/ZADANIE.md)) | **bardzo wysoki**: niemal dosłownie ten sam use-case. Jeśli jurorzy lub mentorzy przenikają się między torami, zobaczą to kilka razy |
| Tor Software, „Lokalna koordynacja… agregatów prądotwórczych” ([ZADANIE.md](https://github.com/AntekIwa/bhl/blob/main/ZADANIE.md)) | mapa agregatów, leków, schronów | średni |
| Konkurencyjna drużyna AI „BLACKOUT” ([repo](https://github.com/Michal228/BHL-Hackathon)) | ten sam motyw, ten sam model (qwen3:8b) | wysoki (zależy od tego, co faktycznie zbudują) |

### 3.2 Istniejące podobne projekty poza BHL

- **BlackStar (Devpost)** według opisu w wynikach wyszukiwania modeluje sieć elektryczną szpitala, symuluje kaskadowe awarie, szacuje, jak długo wytrzyma opieka krytyczna, deterministycznie zrzuca obciążenia niekrytyczne i generuje raport. Jest wieloagentowy ([devpost.com/software/blackstar](https://devpost.com/software/blackstar), strona blokowała pobranie, więc opis jest z wyszukiwarki).
- **IBM „Predictive Hospital Campus Resilience”**: prognozy obciążenia (Granite TS), plan zrzutu 215 kW obciążeń niekliniczych „przy 0 kW wpływu klinicznego”, chroniona podłoga 1080 kW, zatwierdzenie przez operatora ([IBM demo](https://ibm.github.io/dsce-sample-apps/demos/predictive-hospital-campus-resilience/)). Czyli „human-in-the-loop load shedding w szpitalu” już istnieje jako demo korporacyjne.
- **VoltSync (Devpost)**: zrzut obciążeń z priorytetem dla wrażliwych stref i usług krytycznych ([devpost.com/software/gridshadow](https://devpost.com/software/gridshadow)).
- Badania: Grid-Agent, czyli LLM-planer + numeryczne solvery rozpływu mocy, m.in. „load curtailment” ([arXiv 2508.05702](https://arxiv.org/abs/2508.05702)); agentowy HEMS do harmonogramowania odbiorników ([arXiv 2510.26603](https://arxiv.org/abs/2510.26603)).

### 3.3 Werdykt

W wersji „agent liczy czas pracy agregatu i proponuje listę odłączeń” pomysł jest **generyczny, ok. 7/10 w skali generyczności**. Oryginalność nie bierze się tu z tematu, tylko z wykonania. Dobra wiadomość: wybrana domena (szpital, OIOM) daje dużo konkretu, którego inni nie dodadzą, np. normowe klasy przełączenia, urządzenia z własnymi akumulatorami i powiązanie odbiornika z pacjentem. Ten konkret przenosi projekt z „kwatermistrza paliwa” do „systemu bezpieczeństwa pacjenta”.

Twarde fakty normowe do wykorzystania (IET Guidance Note 7, rozdz. 9, oparty na IEC/HD 60364-7-710) ([IET GN7 ch. 9](https://electrical.theiet.org/media/1026/gn7-5th-edition-ch09_reprintv2.pdf)):
- Grupa 2 to pomieszczenie, w którym przerwa w zasilaniu „może spowodować zagrożenie życia”, np. zabiegi wewnątrzsercowe, operacje. Sala intensywnej terapii i sala wcześniaków są w tabeli 9.1 w grupie 2.
- Klasa ≤0,5 s: źródło musi zasilać co najmniej 3 h lampy operacyjne, urządzenia ME z istotnym źródłem światła i **urządzenia podtrzymujące życie**. Czas może spaść do 1 h, jeśli jest źródło klasy ≤15 s.
- Klasa ≤15 s: urządzenia przełączane w 15 s na źródło zdolne zasilać przez **minimum 24 h**.
- Pozostałe usługi szpitala (sterylizacja, HVAC, chłodnictwo, kuchnia…) mogą być przełączane ręcznie lub automatycznie, również na źródło na min. 24 h.
- Uwaga: polska norma PN-HD 60364-7-710 odpowiada HD 60364-7-710:2012, a w 2025 wyszła nowa wersja HD i poprawka A11:2025 ([iTeh: HD 60364-7-710:2025/A11:2025](https://standards.iteh.ai/catalog/standards/clc/8b65bad4-63d3-40f0-8500-27659750985a/hd-60364-7-710-2025-a11-2025)). Polskie opracowanie SEP podaje dla jednej z kategorii dopuszczalną przerwę do 60 s ([SEP Kraków, Wiatr](https://sep.krakow.pl/uploads/editor/25-Wiatr-J-ZASILACZE-UPS-W-UKLADACH-ZASILANIA-URZADZEN-ELEKTROMEDYCZNYCH-66ab74e5d33bf.pdf)). W prezentacji powołujcie się na IET GN7 / IEC 60364-7-710 i zaznaczcie wersję.

Procedury szpitalne na awarię mediów mają gotową strukturę czasową: faza natychmiastowa 0–2 h, pośrednia 2–12 h, przedłużona >12 h, z decyzją „shelter-in-place czy ewakuacja” i ograniczeniem usług nieistotnych ([HICS Utility Failure IRG, EMSA](https://emsa.ca.gov/wp-content/uploads/sites/71/2017/07/Utility-Failure-IRG.pdf); [indeks IRG](https://emsa.ca.gov/hospital-incident-command-system-incident-response-guides-2014/)).

---

## 4. Alternatywy i wzmocnienia

Warunki brzegowe: 2 osoby, 24 h, laptop, mały model (qwen3 8B / 4B), offline, ACP po stdio, demo 5 min.

### 4.1 Tabela

| # | Kierunek | Wyróżnik (czego nie zrobi ~20 innych drużyn) | Dane / źródła | Efekt „wow” na demo | Główne ryzyko | Nakładanie z przykładami organizatora |
|---|---|---|---|---|---|---|
| **A** | **„Prąd → Pacjent”** (podkręcony Strażnik Zasilania) | Odbiornik to urządzenie przy łóżku z klasą 0,5 s / 15 s i własną baterią. Plan odłączeń pokazuje skutki dla pacjentów, nie listę kW. Deterministyczny solver (MILP) + LLM jako orkiestrator i tłumacz. Diff pliku priorytetów SZR/PLC | IET GN7 / IEC 60364-7-710 (tabela 9.1, klasy czasu) ([IET](https://electrical.theiet.org/media/1026/gn7-5th-edition-ch09_reprintv2.pdf)); HICS Utility Failure IRG ([EMSA](https://emsa.ca.gov/wp-content/uploads/sites/71/2017/07/Utility-Failure-IRG.pdf)); karty katalogowe agregatów (zużycie przy 25/50/75/100% obciążenia, wpisane ręcznie z PDF producenta) | Juror wybiera awarię („agregat 2 nie wstał”). W IDE pojawia się plan, karty obliczeń, okno zgody, diff konfiguracji. Licznik „minuty do wyczerpania baterii respiratora łóżko 4” | Za szeroki zakres; trzeba wyciąć do 1 oddziału i ok. 15 odbiorników | średnie (energia), ale ramka pacjenta jest unikalna |
| **B** | **„Tlen i Prąd”**: strażnik tlenu medycznego w blackoucie | W blackoucie padają koncentratory tlenu. Agent przełącza pacjentów na butle, liczy czas pracy każdej butli przy danym przepływie, proponuje kolejność wymiany i miareczkowanie przepływu wg docelowej SpO₂. Prawie nikt nie myśli o tlenie | WHO „Oxygen sources and distribution…” (zapotrzebowanie, przepływy) ([WHO](https://www.who.int/publications-detail/oxygen-sources-and-distribution-for-covid-19-treatment-centres)); specyfikacje WHO-UNICEF urządzeń tlenowych ([PDF](https://nhsrcindia.org/sites/default/files/2021-05/WHO-UNICEF-TECHNICAL-SPECIFICATIONS-AND-GUIDANCE-FOR-OXYGEN-THERAPY-DEVICES.pdf)); kalkulator czasu butli (źródło wtórne) ([OpenCriticalCare](https://opencriticalcare.org/encyclopedia/oxygen-quantification-forecasting/)) | Odliczanie butli na pacjenta. Agent prosi o zgodę na zmianę przepływu i pokazuje diff pliku „karta tlenowa oddziału” | Ryzyko porady klinicznej. Trzeba podkreślić „decision support, decyzja należy do lekarza” i twarde reguły zamiast LLM | niskie (kwatermistrz mówi o „lekach”, nie o tlenie) |
| **C** | **„TCCC Scribe”**: pisarz polowy medyka | Medyk mówi (whisper.cpp offline), a agent wypełnia kartę **DD 1380 TCCC** jako plik. Pilnuje czasu stazy i formułuje **9-line MEDEVAC** + MIST. Każde pole ma źródło w transkrypcji (cytat z czasem) | Instrukcja DD 1380 (JTS, VII 2025) ([PDF](https://jts.health.mil/assets/docs/forms/DD_form_1380_TCCC_Card_Instructions.pdf)); formularz DD 1380 ([DoD](https://www.esd.whs.mil/Directives/forms/dd1000_1499/DD1380)); 9-line + MIST z materiałów kursowych ([PDF](https://indico.un.org/event/1003005/attachments/2107/6975/13%209line.pdf)); dokumentacja TCCC po ukraińsku i angielsku ([tccc.org.ua](https://tccc.org.ua/en/guide/documentation-requirements-for-combat-casualty-care-cpg)) | Nagranie głosu „staza udo lewe 14:32, GCS 13…”. Plik karty wypełnia się diffami, po 2 h agent sam przypomina o rewizji stazy | Jakość STT po polsku na laptopie; mniejszy związek z „infrastrukturą” | brak (nie ma tego w przykładach) |
| **D** | **„Ćwiczenie sztabowe”**: kontroler ćwiczeń kryzysowych szpitala | Agent prowadzi ćwiczenie typu tabletop: co kilka minut wrzuca zdarzenie (inject), ocenia reakcję zespołu względem planu szpitala i normy, a na końcu pisze raport po działaniu (AAR) z cytatami | HICS Guidebook ([EMSA PDF](https://emsa.ca.gov/wp-content/uploads/sites/71/2017/09/HICS_Guidebook_2014_11.pdf)); IRG Utility Failure; ASPR TRACIE Utility Failures toolkit ([PDF](https://files.asprtracie.hhs.gov/documents/utility-failures-in-health-care-toolkit-summary.pdf)); Poradnik bezpieczeństwa ([gov.pl](https://gov.pl/web/poradnikbezpieczenstwa)) | Jury gra sztab przez 2 minuty, a agent ich ocenia. Mocna interakcja | Trudniej zmierzyć „szybkość na słabym sprzęcie”; ryzyko „to tylko czat” bez dobrych narzędzi | brak |
| **E** | **„Zimny łańcuch”**: leki, szczepionki i krew w blackoucie | Fizyka zamiast zgadywania: model nagrzewania lodówki (Newton, `scipy`) z czasu awarii, liczby otwarć i wypełnienia. Decyzja „trzymaj zamknięte / przenieś do lodówki na agregacie / utylizuj” wg SOP. Diff „rejestru wyjątków temperaturowych” | CDC: emergency storage, nie otwierać lodówki w czasie awarii ([CDC](https://cdc.gov/vaccines/hcp/storage-handling/emergency-transport.html)); CDC Storage & Handling Toolkit SOP ([PDF](https://cdc.gov/vaccines/hcp/downloads/storage-handling-toolkit-SOP.pdf)); progi stanowe 30 min / 1 h / 2 h różnią się między sobą ([Indiana](https://www.in.gov/health/immunization/files/Policy-10-2024.pdf)) | Wykres przewidywanej temperatury każdej lodówki i agent, który „ratuje insulinę” | Nakłada się na „leki” z kwatermistrza; mniejsze „wow” | średnie |
| **F** | **„Audytor planu ciągłości”**: linter procedur jako kodu | Plan kryzysowy szpitala leży w repo (Markdown/YAML). Agent sprawdza go względem normy i IRG („sala OIOM bez źródła ≤0,5 s”, „brak procedury przy >12 h”) i proponuje poprawki jako diffy z cytatem | IET GN7 tabela 9.1; HICS IRG; Poradnik bezpieczeństwa; [Ustawa o ochronie ludności i obronie cywilnej, Dz.U. 2024 poz. 1907](https://eli.gov.pl/api/acts/DU/2024/1907/text/U/D20241907Lj.pdf) | Najbardziej „IDE-natywny” pomysł, wygląda jak code review dla procedur | Mało dramatyczne demo; lepszy jako moduł niż osobny produkt | niskie |

### 4.2 Opis i rekomendacja

**Rekomendacja: A jako rdzeń, z elementami B i D.** Zachowujecie przygotowania (numpy/scipy, agregaty, request_permission, diff), ale zmieniacie historię:

1. **Model danych „łóżko-centryczny”.** `ward.yaml`: łóżko → pacjent (anonimowy, np. „Łóżko 4, wentylowany”) → urządzenia (respirator, pompy infuzyjne, koncentrator O₂, monitor) z mocą, klasą przełączenia (0,5 s / 15 s / reszta) i **wewnętrzną baterią w minutach** (wartości ręcznie przepisane z kart katalogowych lub wprost oznaczone jako założenia). Do tego `power.yaml`: agregaty (zużycie paliwa z karty katalogowej przy 25/50/75/100%), UPS, zbiornik.
2. **Matematyka poza LLM.** `scipy.optimize.milp` / `linprog` wybiera zestaw odłączeń maksymalizujący autonomię przy zachowaniu wszystkich odbiorników klasy ≤0,5 s. Interpolacja krzywej zużycia paliwa w `numpy`. LLM tylko wybiera narzędzie, interpretuje wynik i pisze uzasadnienie z cytatami. To bezpośrednio odpowiada na kryterium „ograniczanie halucynacji”.
3. **Symulacja na żywo z „wrzutkami” (z D).** Terminal ACP odpala zegar symulacji. Juror wybiera awarię z listy slash-komend: `/awaria agregat-2`, `/awaria zbiornik-wyciek`, `/przyjecie łóżko-7`. Agent przelicza, aktualizuje `plan` i pyta o zgodę.
4. **Tlen jako sprzężenie (z B).** Odłączenie koncentratora uruchamia konsumpcję butli. W UI widać to jako konsekwencję, której zwykły „kwatermistrz paliwa” nie zauważy. To jest moment „wow”.
5. **Akcja w świecie przez diff.** Zapis `szr_priorities.yaml` albo pliku Structured Text (IEC 61131-3) sterownika SZR. Diff w IDE, `request_permission` z opisem skutku dla pacjentów („Łóżko 4: bez zmian; sterylizatornia: OFF; +3 h 10 min”).
6. **Czarna skrzynka.** Append-only `blackbox.jsonl` z hashem poprzedniego wpisu (łańcuch). Każda decyzja: kto zatwierdził, wejścia, wynik solvera, cytowane źródła. `/czarna-skrzynka` odtwarza przebieg.
7. **Cytowania jako `locations`.** Każde zalecenie ma kartę tool call z `locations` → `procedury/awaria_zasilania.md:42`. Klik otwiera linię. Procedury piszecie sami na podstawie IRG i normy, z przypisami do źródeł.

Czego **nie** robić w 24 h: wieloagentowości „dla ozdoby”, map, Streamlit obok IDE (rozprasza od ACP), fine-tuningu.

**Kiedy wybrać C zamiast A:** jeśli w pierwszych 2–3 h okaże się, że rdzeń energetyczny z ACP się sypie albo że w sali są 3+ zespoły od blackoutu. C jest najbardziej oryginalne i wojskowe, ale całe ryzyko leży w STT. Wersję awaryjną da się zrobić z tekstem zamiast głosu.

**Wątki ryzyka wspólne dla wszystkich:**
- qwen3 8B na CPU bywa wolny. Mierzcie tokeny/s i miejcie przełącznik 4B (Session Config Option „Model”).
- Tool calling w małych modelach się psuje. Przyda się walidacja JSON i ograniczona lista narzędzi (5–7), a przy błędzie powtórka z komunikatem błędu.
- Treści medyczne: w README i UI wyraźnie „wsparcie decyzji, nie urządzenie medyczne”. Zero dawkowania leków.

### 4.3 Dane gotowe do użycia (publiczne)

- Norma i klasy przełączenia: [IET GN7 rozdz. 9](https://electrical.theiet.org/media/1026/gn7-5th-edition-ch09_reprintv2.pdf).
- Procedury awarii mediów: [EMSA Utility Failure IRG](https://emsa.ca.gov/wp-content/uploads/sites/71/2017/07/Utility-Failure-IRG.pdf), [ASPR TRACIE Utility Failures](https://asprtracie.hhs.gov/technical-resources/35/utility-failures), [FEMA: Healthcare facilities and power outages](https://FEMA.Gov/sites/default/files/2020-07/healthcare-facilities-and-power-outages.pdf).
- Polska segregacja w zdarzeniach masowych: START (>8 lat), JumpSTART (<8 lat), SIEVE przy CBRNE; segregacja pierwotna i wtórna ([gov.pl, załącznik „Zdarzenia masowe – zasady segregacji poszkodowanych”](https://www.gov.pl/attachment/f4c280a1-540a-43e6-9021-151e82f10ab1)); [mp.pl: zdarzenie masowe oczami pierwszego ZRM](https://www.mp.pl/ratownictwo/algorytmy/140004,zdarzenie-masowe-oczami-pierwszego-zrm).
- Obrona cywilna: [Poradnik bezpieczeństwa](https://gov.pl/web/poradnikbezpieczenstwa), [gov.pl/obrona-cywilna](https://www.gov.pl/web/obrona-cywilna), [Ustawa o ochronie ludności i obronie cywilnej](https://eli.gov.pl/api/acts/DU/2024/1907/text/U/D20241907Lj.pdf).
- TCCC: [instrukcja DD 1380](https://jts.health.mil/assets/docs/forms/DD_form_1380_TCCC_Card_Instructions.pdf), [DHA-PI 6040.01](https://health.mil/Reference-Center/DHA-Publications/2017/01/20/DHA-PI-6040-01).
- Uwaga: triage START z lokalnym LLM to już popularny temat na Devpost (np. [ResQ-Node](https://devpost.com/software/resq-node), [SOS MedField](https://devpost.com/software/sos-medfield), [TerraGuard](https://devpost.com/software/terraguard-mjyaed)). Sam triage jest więc też generyczny, chyba że dołączycie go do energii lub tlenu.

---

## 5. Strategia na kryterium 30% (pomysłowość i innowacyjność) przy ~20 drużynach

1. **Unikajcie kształtu, który zrobi połowa sali: „RAG po procedurach + czat”.** Przykłady organizatora wprost to podsuwają. Wyróżnikiem jest akcja z konsekwencją (diff konfiguracji, zgoda, symulacja), nie lepsza odpowiedź w czacie.
2. **Jedno zdanie, którego nikt inny nie powie.** Na przykład: „Nie pytamy, ile zostało paliwa, tylko który pacjent pierwszy straci zasilanie i ile ma minut na baterii.” Taka rama zostaje jurorowi w głowie po 20 prezentacjach.
3. **Polityka zero halucynacji, pokazana, a nie zadeklarowana:**
   - każda liczba pochodzi z wywołania narzędzia (widać kartę tool call z `rawInput`/`rawOutput`);
   - każde zdanie normatywne ma `locations` do pliku i linii;
   - brak źródła oznacza odmowę („Nie mam procedury dla tej sytuacji, eskaluję do kierownika technicznego”). Zróbcie z tego moment demo: juror zadaje pytanie spoza bazy, a agent odmawia z uzasadnieniem.
4. **Użyjcie ACP szerzej niż reszta.** Większość drużyn pokaże czat + może diff. Wy pokażcie naraz: plan, karty narzędzi ze statusami, follow-along do cytatu, request_permission z czterema opcjami, diff, terminal z symulacją, slash-komendy i dwa tryby (Doradca/Operator). Dorzućcie do README wynik [acp-tck](https://github.com/agentclientprotocol/acp-tck): kosztuje to mało czasu, a dowodzi kompletności (10%).
5. **Niech juror sam zepsuje świat.** Na etapie przy stanowisku jury testuje samo, więc trzy gotowe przyciski lub komendy (`/awaria agregat-2`, `/awaria wyciek`, `/przyjecie`) dają wrażenie żywego systemu zamiast nagranego skryptu.
6. **„Szybkość na słabym sprzęcie” jako liczba na ekranie.** Pokazujcie czas odpowiedzi i tokeny/s dla qwen3 8B i 4B na tym samym laptopie. Agent działa przy odłączonym Wi-Fi (wyłączcie je demonstracyjnie na scenie).
7. **Związek z inżynierią odpornościową (20%) nazwany po imieniu:** graceful degradation (odłączenia według klas), human-in-the-loop, audytowalność (czarna skrzynka z łańcuchem hashy), praca offline, deterministyczny rdzeń z LLM tylko jako warstwą interfejsu.
8. **Prezentacja 5 min:** 30 s problem (konkretna noc, konkretny OIOM), 3 min demo na żywo z jedną awarią wybraną przez jurora, 1 min architektura (LLM orkiestruje, solver liczy, IDE zatwierdza), 30 s „co dalej” (integracja z prawdziwym SZR, test TCK). Zapasowe nagranie wideo miejcie na wypadek awarii.
9. **Dyscyplina zakresu dla 2 osób:** jeden oddział, ok. 15 urządzeń, 2 agregaty, 5–7 narzędzi, 3 scenariusze. Rdzeń end-to-end gotowy do ok. 8. godziny, potem tylko polerka i dodatki (czarna skrzynka, tlen, TCK).

---

## Źródła

**BHL – oficjalne i archiwalne**
- https://besthackingleague.pl/
- https://besthackingleague.pl/files/Regulamin%2012.%20BEST%20Hacking%20League.pdf
- https://besthackingleague.pl/files/regulamin.pdf (Regulamin 10. edycji, motyw „Kosmos”)
- https://web.archive.org/web/20210616132848/http://besthackingleague.pl/zadania/
- https://web.archive.org/web/20220404130344/https://besthackingleague.pl/
- https://web.archive.org/web/20220420103939/http://besthackingleague.pl/?p=1391
- https://web.archive.org/web/20230531100935/https://besthackingleague.pl/
- https://web.archive.org/web/20240422034233/https://besthackingleague.pl/
- https://web.archive.org/web/20241203021423/https://besthackingleague.pl/
- https://web.archive.org/web/20260119043951/https://besthackingleague.pl/
- https://github.com/AntekIwa/bhl/blob/main/ZADANIE.md (treść zadania Software 2026, opublikowana przez uczestników)

**BHL – wyniki i projekty**
- https://studia.icm.edu.pl/aktualnosci/sukcesy-naszych-studentow-w-best-hacking-league-10/
- https://pw.edu.pl/aktualnosci/sukcesy-zespolu-hardcounter-w-hackatonach
- https://www.poznan.pl/mim/smartcity/news/studenci-politechniki-poznanskiej-zwyciezcami-best-hacking-league,162841.html
- https://www.gram.pl/news/best-hacking-league-wraca-w-2025-roku-studenci-znow-zmierza-sie-w-24-godzinnym-hackathonie
- https://www.scrumdo.pl/9-edycja-best-hacking-league-w-warszawie/
- https://github.com/Zuzanna-Trafas/bhl-ai-hackathon
- https://github.com/Percival33/BHL2023 · https://github.com/Percival33/BHL2024
- https://github.com/tupatka/BHL_SyntacticSugar
- https://github.com/KwiatkowskiML/BHL_2024_cybersecurity_plomyk
- https://github.com/muxonn/best-hacking-league-2024
- https://github.com/HardCounter/BHL2024 · https://github.com/HardCounter/BHL2025
- https://github.com/ipetrom/bhl-hackathon-beszketnyky · https://github.com/MoAI-PL/BHL25 · https://github.com/FSalinski/robaczki_BHL · https://github.com/Barteq112/AiShark_BHL2025 · https://github.com/kubaprze/BHL_AI_MLovers
- https://github.com/mich-j/BHL2022 · https://github.com/knmlprz/BHL2022
- https://github.com/Michal228/BHL-Hackathon · https://github.com/OKKJ-BEST-Hackathon-2026/FF0000 · https://github.com/xKacper13x/BHL-AI-h8ers · https://github.com/KacperWarych/bhl-tool

**ACP / JetBrains**
- https://agentclientprotocol.com/protocol/overview
- https://agentclientprotocol.com/protocol/tool-calls
- https://agentclientprotocol.com/protocol/agent-plan
- https://agentclientprotocol.com/protocol/file-system
- https://agentclientprotocol.com/protocol/terminals
- https://agentclientprotocol.com/protocol/slash-commands
- https://agentclientprotocol.com/protocol/session-modes
- https://agentclientprotocol.com/protocol/session-config-options
- https://agentclientprotocol.com/protocol/elicitation
- https://agentclientprotocol.com/protocol/subagents
- https://agentclientprotocol.com/protocol/session-setup
- https://github.com/agentclientprotocol/agent-client-protocol
- https://github.com/agentclientprotocol/python-sdk
- https://github.com/agentclientprotocol/acp-tck
- https://www.jetbrains.com/help/air-ides/air-manage-agents.html
- https://www.jetbrains.com/help/ai-assistant/acp.html
- https://blog.jetbrains.com/ai/2026/02/koog-x-acp-connect-an-agent-to-your-ide-and-more/
- https://blog.jetbrains.com/ai/2026/01/acp-agent-registry/
- https://blog.jetbrains.com/ai/2025/12/bring-your-own-ai-agent-to-jetbrains-ides/

**Podobne projekty i badania**
- https://devpost.com/software/blackstar
- https://ibm.github.io/dsce-sample-apps/demos/predictive-hospital-campus-resilience/
- https://devpost.com/software/gridshadow
- https://arxiv.org/abs/2508.05702
- https://arxiv.org/abs/2510.26603
- https://devpost.com/software/resq-node · https://devpost.com/software/sos-medfield · https://devpost.com/software/terraguard-mjyaed

**Dane domenowe**
- https://electrical.theiet.org/media/1026/gn7-5th-edition-ch09_reprintv2.pdf
- https://standards.iteh.ai/catalog/standards/clc/8b65bad4-63d3-40f0-8500-27659750985a/hd-60364-7-710-2025-a11-2025
- https://sep.krakow.pl/uploads/editor/25-Wiatr-J-ZASILACZE-UPS-W-UKLADACH-ZASILANIA-URZADZEN-ELEKTROMEDYCZNYCH-66ab74e5d33bf.pdf
- https://emsa.ca.gov/wp-content/uploads/sites/71/2017/07/Utility-Failure-IRG.pdf
- https://emsa.ca.gov/hospital-incident-command-system-incident-response-guides-2014/
- https://emsa.ca.gov/wp-content/uploads/sites/71/2017/09/HICS_Guidebook_2014_11.pdf
- https://files.asprtracie.hhs.gov/documents/utility-failures-in-health-care-toolkit-summary.pdf
- https://asprtracie.hhs.gov/technical-resources/35/utility-failures
- https://FEMA.Gov/sites/default/files/2020-07/healthcare-facilities-and-power-outages.pdf
- https://www.who.int/publications-detail/oxygen-sources-and-distribution-for-covid-19-treatment-centres
- https://nhsrcindia.org/sites/default/files/2021-05/WHO-UNICEF-TECHNICAL-SPECIFICATIONS-AND-GUIDANCE-FOR-OXYGEN-THERAPY-DEVICES.pdf
- https://opencriticalcare.org/encyclopedia/oxygen-quantification-forecasting/
- https://cdc.gov/vaccines/hcp/storage-handling/emergency-transport.html
- https://cdc.gov/vaccines/hcp/downloads/storage-handling-toolkit-SOP.pdf
- https://www.in.gov/health/immunization/files/Policy-10-2024.pdf
- https://jts.health.mil/assets/docs/forms/DD_form_1380_TCCC_Card_Instructions.pdf
- https://www.esd.whs.mil/Directives/forms/dd1000_1499/DD1380
- https://health.mil/Reference-Center/DHA-Publications/2017/01/20/DHA-PI-6040-01
- https://indico.un.org/event/1003005/attachments/2107/6975/13%209line.pdf
- https://tccc.org.ua/en/guide/documentation-requirements-for-combat-casualty-care-cpg
- https://www.gov.pl/attachment/f4c280a1-540a-43e6-9021-151e82f10ab1
- https://www.mp.pl/ratownictwo/algorytmy/140004,zdarzenie-masowe-oczami-pierwszego-zrm
- https://gov.pl/web/poradnikbezpieczenstwa
- https://www.gov.pl/web/obrona-cywilna
- https://eli.gov.pl/api/acts/DU/2024/1907/text/U/D20241907Lj.pdf
