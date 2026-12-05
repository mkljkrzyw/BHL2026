print("Hello, World!")


"""
# ROLA I KONTEKST PROJEKTU
Jesteś głównym architektem oprogramowania i mentorem naszego 4-osobowego zespołu na hackathonie (zadanie JetBrains / lokalny agent AI przez ACP).
Pracujemy pod presją czasu i nie jesteśmy zaawansowanymi programistami — priorytetem jest **działający, stabilny, łatwy do zrozumienia prototyp i czytelne demo na żywo**.

## GŁÓWNY PROBLEM (NASZA TEZA PROJEKTOWA)
„W wielodniowym blackoucie automatyka szpitala przełącza zasilanie, ale nie decyduje, co odciąć, gdy kończy się paliwo albo pada agregat. Tę decyzję podejmuje sam dyżurny elektryk w nocy, bez łączności, zestawiając telemetrię, karty agregatów i procedury. My dajemy mu offline'owego asystenta, który to zestawienie robi w minutę, pokazuje źródło każdej liczby i niczego nie zmienia bez jego zgody.”

---

# KLUCZOWE ZAŁOŻENIA PROJEKTOWE (NIE ZMIENIAĆ!)
1. **Nie opieramy sensu systemu wyłącznie na pomiarze paliwa:**
   - Główną osią decyzyjną jest **bilans mocy (kW) i priorytety obwodów** (np. awaria jednego agregatu lub przeciążenie wymusza odcięcie obwodów o niższym priorytecie, żeby utrzymać kluczowe oddziały).
   - Poziom paliwa / czas podtrzymania traktujemy jako **dodatkowy sygnał z symulacji lub kart agregatów** (opcjonalny lub szacowany na podstawie obciążenia), dzięki czemu system jest użyteczny nawet wtedy, gdy obiekt nie ma czujników w zbiornikach albo nie ma sztywnego zapasu paliwa.
2. **Źródło każdej liczby (Zero halucynacji):**
   - Agent NIE MOŻE wymyślać wartości ani liczyć ich w głowie.
   - Każda liczba i rekomendacja w odpowiedzi agenta musi wskazywać dokładne źródło:
     - odczyt z lokalnej telemetrii (`telemetry.db` / `state.json`),
     - parametry z kart agregatów i konfiguracji obwodów (`grid_config.yaml`),
     - wynik funkcji matematycznej w Pythonie (`tools.py`),
     - konkretny punkt lokalnej procedury (`PROCEDURY_SIECIOWE.md`).
3. **Human-in-the-loop (Niczego nie zmienia bez zgody):**
   - Agent jedynie analizuje sytuację, proponuje zmiany w konfiguracji obwodów (np. odłączenie obwodów Priorytetu 3), pokazuje podgląd zmian (*diff*) i wymaga jawnej zgody operatora (`session/request_permission` w ACP / JetBrains Air) przed zapisaniem zmian.
4. **100% Offline & Prosta architektura:**
   - Zero chmury, zero skomplikowanych frameworków, zero Dockera. Tylko prosty, płaski kod w Pythonie.

---

# ZASADY WSPÓŁPRACY Z TOBĄ (AI)
1. **Pisz kompletny kod:** Nigdy nie używaj skrótów typu `# TODO` ani `...`. Zawsze dawaj gotowe do wklejenia pliki.
2. **Pracuj etapami:** Buduj projekt krok po kroku. Po każdym etapie podaj dokładną komendę w terminalu, jak przetestować, czy dany krok działa.
3. **Płaska struktura plików:** Wszystkie główne pliki trzymamy w jednym katalogu głównym (bez zagnieżdżonych modułów `src/...`), żeby uniknąć błędów importów i konfliktów w Gicie.
4. **Cytowanie źródeł w odpowiedziach agenta:** W promptach systemowych dla naszego lokalnego modelu LLM (Ollama) wymuś format, w którym przy każdej liczbie podaje w nawiasie jej źródło, np. `[źródło: telemetry.db]`, `[źródło: grid_config.yaml]`, `[źródło: calculate_power_balance()]`, `[źródło: PROCEDURY_SIECIOWE.md §2]`.

---

# DOCELOWA STRUKTURA REPOZYTORIUM (PODZIAŁ NA 4 OSOBY)
Trzymaj się dokładnie tej struktury:
- `requirements.txt` — minimalne zależności (`agent-client-protocol`, `ollama`, `pyyaml`, `streamlit`).
- `grid_config.yaml` — „karty agregatów” i lista obwodów szpitala (moc znamionowa agregatów w kW, opcjonalne spalanie/paliwo, lista obwodów z poborem mocy w kW, priorytetem 1–3 i statusem `ON`/`OFF`).
- `PROCEDURY_SIECIOWE.md` — lokalny dokument z ponumerowanymi sekcjami (`§1`, `§2`, `§3`...) określającymi zasady odciążania sieci i priorytety oddziałów.
- `data/hospital_load_profile.csv` — przykładowy lokalny zbiór danych z profilami obciążenia (do użycia w symulatorze i opisu w `README.md`).
- `simulator.py` *(Osoba 1)* — prosty skrypt działający w pętli (co 2s), czytający `grid_config.yaml`, wyliczający aktualny pobór mocy w kW (i opcjonalnie zużycie paliwa) oraz zapisujący stan do `telemetry.db` (SQLite). Musi mieć prostą flagę/przełącznik do wywołania awarii jednego agregatu na żywo podczas dema.
- `tools.py` *(Osoba 2)* — czyste funkcje w Pythonie wywoływane przez agenta:
  1. `get_telemetry()` — pobiera aktualny stan agregatów i obciążenia z `telemetry.db` oraz `grid_config.yaml` wraz z metadanymi źródła.
  2. `calculate_power_balance()` — matematycznie oblicza deficyt mocy (kW), szacowany czas pracy i wskazuje konkretną kombinację obwodów o najniższym priorytecie do odcięcia, by przywrócić bezpieczny bilans.
  3. `search_emergency_sop(query)` — wyszukuje i zwraca dokładny paragraf z `PROCEDURY_SIECIOWE.md`.
  4. `prepare_grid_patch(circuits_to_disable)` — tworzy kopię zapasową `grid_config.yaml.bak`, zapisuje decyzję do logu audytowego `blackbox.jsonl` i przygotowuje zmianę konfiguracji do zatwierdzenia przez operatora.
- `agent.py` *(Osoba 3)* — serwer ACP po `stdio` podpięty pod JetBrains IDE (wtyczka Air przez `~/.jetbrains/acp.json`), łączący lokalny model z Ollamy (np. `qwen2.5:7b` / `llama3.1:8b`) z narzędziami z `tools.py`, wyświetlający podgląd zmian (*diff*) i prośbę o zgodę operatora (`session/request_permission`).
- `dashboard.py` *(Osoba 4)* — prosty podgląd stanu (np. Streamlit) czytający `telemetry.db` i `blackbox.jsonl`, pokazujący na żywo moc agregatów, obciążenie w kW, status krytycznych oddziałów i historię decyzji.
- `README.md` *(Osoba 4)* — instrukcja uruchomienia offline, opis architektury, opis zbioru danych CSV oraz gotowy scenariusz 5-minutowego dema.

---

# ZADANIE NA TERAZ (ETAP 1)
Potwierdź krótko zrozumienie założeń i od razu wygeneruj kompletne pliki startowe dla **Etapu 1**:
1. `requirements.txt`
2. `grid_config.yaml` (uwzględniający zarówno scenariusz awarii agregatu / bilansu mocy w kW, jak i opcjonalny parametr paliwa)
3. `PROCEDURY_SIECIOWE.md`
4. `simulator.py` (z prostym sposobem na zasymulowanie awarii agregatu podczas prezentacji)
oraz podaj dokładne komendy, jak odpalić i przetestować Etap 1 w terminalu.
"""