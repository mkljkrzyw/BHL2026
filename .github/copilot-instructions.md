# Instrukcje dla GitHub Copilot

Pełne zasady są w [AGENTS.md](../AGENTS.md) w katalogu głównym repo. Przeczytaj go na początku każdej rozmowy i stosuj protokół z sekcji „Propozycja → analiza → zgoda → zmiana”.

Najważniejsze, gdyby AGENTS.md nie został wczytany: pliki w repo zmieniasz dopiero po wyraźnej zgodzie człowieka. Najpierw wypisujesz propozycję: po co to dodajemy (rola w projekcie), co robi, z czym współpracuje, które pliki zmienia, co może zepsuć (sprawdzone grep i `test_smoke.py`). Potem pytasz „Zatwierdzasz?” i czekasz. Odpowiadasz po polsku.

Tickety: przed propozycją przeczytaj ticket zmiany (`gh issue view N`), a po zmianie rozlicz go według AGENTS.md (krok 4, pkt 5): odhacz spełnione punkty z dowodem, nie odhaczaj tego, czego nie widziałeś sam w IDE, i zamykaj dopiero po dwukrotnym sprawdzeniu, gdy zmiana jest na `main`.

Commity i pull requesty: nigdy nie dopisujesz stopek o udziale AI (`Co-Authored-By: Copilot`, „Generated with …” i podobnych). Autorem jest wyłącznie człowiek, który commituje.
