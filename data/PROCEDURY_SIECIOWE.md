# Procedury zasilania awaryjnego — Szpital Przykładowy

> Dokument PRZYKŁADOWY, napisany przez zespół na potrzeby prototypu. Opiera się na praktykach opisanych
> w raportach z katalogu `research/` (NIK P/25/057, doświadczenia szpitali w Ukrainie, Gazie i Libanie,
> IET Guidance Note 7 / IEC 60364-7-710). Każdy szpital wpisuje tu własne procedury.

## §1. Zakres i odpowiedzialność

§1.1. Procedura dotyczy pracy szpitala na zasilaniu z agregatów dłużej niż 1 godzinę.
§1.2. Decyzję o odciążeniu obwodów priorytetu 3 podejmuje dyżurny elektryk/technik samodzielnie.
§1.3. Obwody priorytetu 2 (oznaczone `decyzja_lekarza: true`) wolno odciąć wyłącznie po zgodzie lekarza dyżurnego szpitala. Elektryk przekazuje mu pytanie z przewidywanym skutkiem.
§1.4. Obwodów priorytetu 1 nie odcina się. Jeśli bilansu nie da się domknąć bez nich, dyżurny natychmiast informuje lekarza dyżurnego i kierownika zmiany osobiście lub przez gońca.

## §2. Priorytety odbiorów

§2.1. Priorytet 1 — nie odcinać: OIOM, stacja tlenu, SOR, blok operacyjny w trybie pilnym, bank krwi, pompy wody.
§2.2. Priorytet 2 — tylko po decyzji lekarza: dializa, sterylizacja, lodówki z lekami, oddziały ogólne.
§2.3. Priorytet 3 — odcinać najpierw: pralnia, klimatyzacja korytarzy, windy osobowe, kuchnia, zabiegi planowe, rezonans magnetyczny.
§2.4. Wewnątrz poziomu jako pierwsze odcina się obwody o najniższej wadze w rejestrze `grid_config.yaml`.

## §3. Bilans mocy agregatu

§3.1. Docelowe obciążenie pracującego agregatu nie powinno przekraczać 80% mocy znamionowej.
§3.2. Długotrwała praca poniżej ok. 30% obciążenia jest niezalecana (ryzyko „wet stacking”); nie odcinać „na zapas” poniżej tego progu. Wartość potwierdzić w DTR producenta agregatu.
§3.3. Przy nagłym wzroście obciążenia (np. przyjęcie wielu pacjentów) najpierw odciąć obwody priorytetu 3, dopiero potem rozważyć priorytet 2 zgodnie z §1.3.

## §4. Wykonanie przełączeń

§4.1. Przełączeń dokonuje się w rozdzielniach piętrowych w kolejności podanej w checkliście, jeden wyłącznik na raz.
§4.2. Po każdym przełączeniu odczekać ok. 30 s i sprawdzić obciążenie agregatu na sterowniku lub analizatorze.
§4.3. Po wykonaniu wszystkich przełączeń dyżurny potwierdza ich wykonanie; dopiero wtedy aktualizuje się rejestr stanu rozdzielni.
§4.4. Każda decyzja i przełączenie trafia do dziennika (czarna skrzynka) z godziną i uzasadnieniem.

## §5. Paliwo i dostawy

§5.1. Stan paliwa odczytuje się z czujnika poziomu zbiornika; przy braku odczytu — pomiar ręczny miarką co 2 godziny.
§5.2. Czas pracy na paliwie szacuje się z krzywej spalania z karty katalogowej agregatu dla bieżącego obciążenia.
§5.3. Po dostawie paliwa obwody przywraca się w odwrotnej kolejności niż odcinano, zaczynając od priorytetu 2.

## §6. Przyjęcie wielu poszkodowanych podczas blackoutu

§6.1. Po ogłoszeniu zdarzenia masowego dyżurny elektryk otrzymuje od kierownika SOR liczbę przyjmowanych pacjentów według oddziałów.
§6.2. Przyrost obciążenia szacuje się według stawek na pacjenta z rejestru `grid_config.yaml` i natychmiast przelicza bilans (§3).
§6.3. Zabiegi planowe wstrzymuje się w pierwszej kolejności, po decyzji lekarza (§1.3).
