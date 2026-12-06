# AGENTS.md

Instrukcje dla każdego asystenta AI w tym repo (Copilot, Claude Code, Junie, Cursor). Odpowiadaj po polsku.

Projekt: „Wyspa Energetyczna”, lokalny agent AI dla dyżurnego elektryka szpitala w blackoucie (BHL 2026). Czterech ludzi pracuje równolegle, a każdy musi rozumieć każdą linijkę, która trafia do repo. Dlatego obowiązuje poniższy protokół.

- Po co projekt istnieje i co ustaliliśmy: [PROJEKT.md](docs/PROJEKT.md) (decyzje D1–D16, pakiety P1–P7).
- Jak kod jest zbudowany, API narzędzi, pułapki: [ARCHITEKTURA.md](docs/ARCHITEKTURA.md). Przeczytaj przed każdą propozycją zmiany w kodzie.

## Protokół: propozycja → analiza → zgoda → zmiana

Pliki w repo zmieniasz dopiero po wyraźnej zgodzie człowieka na konkretną propozycję. Dotyczy to kodu, konfiguracji (`grid_config.yaml`, `requirements.txt`) i dokumentów.

### Krok 1. Rozpoznanie (tylko odczyt)

Czytaj pliki, szukaj użyć (`grep`), uruchamiaj `.venv/bin/python tests/test_smoke.py` (Windows: `.venv\Scripts\python.exe tests/test_smoke.py`) na obecnym stanie. Brak `.venv` → `setup.sh` / `setup.ps1`. Wolno wszystko, co niczego nie zapisuje w repo. Szkice kodu pokazujesz w odpowiedzi, nie w plikach.

`test_smoke.py` resetuje scenariusz w `telemetry.db` do stanu „po wypadku”, dopisuje wpisy do `blackbox.jsonl` i może dodać kopię w `backups/`. Pliki są w `.gitignore`, ale reset zmienia to, co pokazuje otwarty panel. Uprzedź człowieka przed uruchomieniem testu.

Gotowe, gdy znasz każde miejsce, które wywołuje, importuje albo czyta to, co chcesz zmienić.

### Krok 2. Propozycja

Wypisz propozycję w tym formacie. Każda sekcja jest obowiązkowa; „nie dotyczy” wpisujesz z uzasadnieniem.

```
## Propozycja: <nazwa zmiany>

### Po co to dodajemy
Jaki problem rozwiązuje: w demo, w prezentacji albo w kodzie. Który pakiet (P1–P7)
lub decyzję (D1–D16) z PROJEKT.md realizuje. Co się stanie, jeśli tego nie dodamy.
Jaką rolę pełni w całym systemie (jedno zdanie, które człowiek powtórzy jury).

### Co robi
Zachowanie krok po kroku. Sygnatura: nazwa, parametry, typ zwracany.
Przykład: konkretne wejście → konkretne wyjście.

### Interakcje
- Kto to wywołuje (pliki, funkcje).
- Co to wywołuje.
- Jakie pliki i dane czyta, jakie zapisuje (grid_config.yaml, telemetry.db, blackbox.jsonl…).
- Czy pisze na stdout (w agent.py i modułach, które importuje, stdout należy do ACP).

### Pliki do zmiany
Lista plików, przy każdym pakiet-właściciel z PROJEKT.md §8 i rodzaj zmiany.

### Analiza wpływu
- Co sprawdziłeś: wyniki grep, wynik test_smoke.py przed zmianą.
- Co może się zepsuć i dlaczego (sygnatury z ARCHITEKTURA.md §4, format danych, panel, agent).
- Czy zmienią się liczby demo z tabeli w ARCHITEKTURA.md §7.
- Czego nie da się sprawdzić bez Ollamy albo IDE.

### Jak sprawdzimy po zmianie
Komendy i oczekiwany wynik.

### Jak cofnąć
```

Gotowe, gdy człowiek po przeczytaniu propozycji umie wytłumaczyć zmianę komuś z zespołu bez zaglądania w kod.

### Krok 3. Czekasz na zgodę

Kończysz odpowiedź na propozycji i pytaniu „Zatwierdzasz?”. Zgoda to wyraźne „tak”, „zatwierdzam”, „rób”. Pytanie, uwaga albo „może” oznacza poprawioną propozycję i ponowne pytanie.

### Krok 4. Zmiana

Wprowadzasz dokładnie to, co zostało zatwierdzone. Gdy w trakcie okaże się, że potrzebny jest kolejny plik, inna sygnatura albo dodatkowa funkcja, zatrzymujesz się i wracasz do kroku 2 z tą różnicą.

Po zmianie:
1. Uruchom `tests/test_smoke.py` z `.venv` i pokaż wynik.
2. Wypisz, co zmieniłeś w każdym pliku (po jednym zdaniu na plik).
3. Gdy zmiana dotyczy struktury kodu, API narzędzi albo formatu danych, zaproponuj (krok 2) poprawkę w ARCHITEKTURA.md.
4. W jednej linii napisz, czego nie sprawdziłeś.

Commit i push robi człowiek.

## Zasady stałe

- `print()` tylko w `simulator.py` i `dashboard.py`. W pozostałych modułach logi przez `logging` na stderr.
- Obliczenia (moc, paliwo, ryzyko) liczą funkcje w `tools.py`. Model językowy tylko wybiera narzędzia i opisuje wyniki.
- Fakty i liczby w dokumentach mają źródło. Liczbę bez źródła oznaczasz „do potwierdzenia”.

## Commity i pull requesty

Commit message i opis PR mówią wyłącznie o zmianie w kodzie. Autorem jest człowiek, który commituje. Nigdy nie dopisujesz stopek o udziale AI: `Co-Authored-By: <model>`, „Generated with …”, „🤖 …” ani żadnego innego oznaczenia współautorstwa asystenta. Dotyczy to każdego modelu i narzędzia.
