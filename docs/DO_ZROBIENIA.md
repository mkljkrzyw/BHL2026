# Do zrobienia: weryfikacja faktów i dopasowanie problemu

Lista zadań badawczych. Każde zadanie da się zrobić osobno: przez człowieka albo przez agenta AI. Kontekst projektu: [PROJEKT.md](PROJEKT.md). Dotychczasowe raporty: [docs/research/](research/).

**Po co:** cały punkt 2 w PROJEKT.md (problem), liczby w `grid_config.yaml` i powołania na normy muszą być prawdziwe i sprawdzone w źródle pierwotnym, zanim trafią na slajd. Część z nich to dziś wnioski albo dane z drugiej ręki.

**Ważne o jury:** w jury nie ma elektryków. Weryfikujemy fakty, bo kłamstwo i tak by wyszło przy pytaniach, ale język slajdów i odpowiedzi ma być zrozumiały dla osób od AI i oprogramowania (zadanie D1).

## Zasady dla wykonawcy (człowieka albo agenta)

1. Bierz jedno zadanie, zmień jego status na `[~] w toku (imię)`.
2. Szukaj **źródła pierwotnego**: akt prawny (isap.sejm.gov.pl, api.sejm.gov.pl), tekst normy lub jej oficjalne opracowanie, raport instytucji (NIK, WHO, ENTSO-E), karta katalogowa producenta, dokumentacja przetargowa. Artykuł prasowy tylko wtedy, gdy nie ma nic lepszego, i wtedy zaznacz to wprost.
3. Wynik zapisz w osobnym pliku `docs/weryfikacja/<ID>.md` (np. `docs/weryfikacja/B2.md`), żeby nie było konfliktów w Gicie. Format wyniku jest na końcu tego pliku.
4. **Nie zmieniaj PROJEKT.md, README ani `grid_config.yaml`** w ramach weryfikacji. Zmiany wprowadza zadanie E1 na podstawie wszystkich wyników.
5. Jeśli czegoś nie da się ustalić, napisz to wprost. „Nie znaleziono” to też wynik.
6. Na koniec zmień status na `[x]` i dopisz jednozdaniowy werdykt.

Statusy: `[ ]` do zrobienia, `[~]` w toku, `[x]` zrobione, `[!]` twierdzenie fałszywe, wymaga zmiany problemu.

---

## A. Agregaty w polskich szpitalach

Cel: dane w `grid_config.yaml` i opowieść na slajdzie mają odpowiadać temu, co naprawdę stoi przy polskich szpitalach.

### A1. Jakie agregaty stoją w polskich szpitalach `[ ]`
- **Pytanie:** jakie agregaty mają typowe polskie szpitale (powiatowy, wojewódzki, kliniczny)? Paliwo (olej napędowy, gaz?), moc (kVA/kW), liczba agregatów, wykonanie (kontener, maszynownia), producenci silników i agregatów.
- **Gdzie szukać:**
  - przetargi na agregaty dla szpitali (BZP: ezamowienia.gov.pl, TED);
  - komunikaty szpitali i urzędów marszałkowskich o zakupie agregatów;
  - raport NIK P/25/057 (szczegóły skontrolowanych szpitali);
  - referencje producentów i dystrybutorów w Polsce.
- **Gotowe, gdy:** tabela 5–10 realnych przykładów: szpital, rok, moc, paliwo, zbiornik (l), źródło.
- **Wpływa na:** `grid_config.yaml` (moc agregatów), slajd „problem”, decyzja D14.

### A2. Ile paliwa szpitale realnie trzymają `[ ]`
- **Pytanie:** jakie zbiorniki (dzienne przy agregacie, główne) i na ile godzin pracy wystarczają w praktyce? Czy przetargi lub plany kryzysowe podają wymagany czas pracy (np. „na 24 h”, „na 72 h”)?
- **Gdzie szukać:** jak w A1, plus plany zarządzania kryzysowego województw i powiatów, wytyczne wojewodów.
- **Gotowe, gdy:** kilka przykładów „zbiornik X l = Y h pracy” ze źródłami.
- **Wpływa na:** główną tezę problemu. Jeśli szpitale mają zwykle zapas na 3+ doby, punkt ciężkości przesuwa się z „kończy się paliwo” na „pada agregat / rośnie obciążenie / dostawa się spóźnia” (patrz E1).

### A3. Prawdziwa karta katalogowa jednego agregatu ok. 500 kVA `[x]` (Caterpillar C15 500 kVA, DM8491-03; patrz README „Zbiór danych”)
- **Pytanie:** spalanie [l/h] przy 25/50/75/100% obciążenia, moc standby i prime, typ sterownika.
- **Gdzie szukać:** karty katalogowe (PDF) producentów, którzy sprzedają w Polsce (np. modele z A1).
- **Gotowe, gdy:** model, link do PDF, cztery wartości spalania, moc standby/prime w kVA i kW.
- **Wpływa na:** `grid_config.yaml` → `spalanie_l_h`, `moc_kw`; README (sekcja danych). To samo co pakiet P2.

### A4. Moc znamionowa: standby, prime, ciągła (ISO 8528-1) `[ ]`
- **Pytanie:** co oznaczają moce ESP (standby), PRP (prime) i COP (ciągła) według ISO 8528-1? Czy agregat szpitalny w wielodniowym blackoucie powinien być liczony na standby czy prime? Skąd nasz limit 80%?
- **Gdzie szukać:** ISO 8528-1 (opis zakresu), noty techniczne producentów (Cummins, Caterpillar, Kohler, Volvo Penta) o ratingach.
- **Gotowe, gdy:** definicje 3 ratingów + źródło dla limitu obciążenia przy pracy wielodniowej.
- **Wpływa na:** `bezpieczne_obciazenie_agregatu_pct: 80`, PROCEDURY §3.1.

### A5. Minimalne obciążenie i „wet stacking” `[ ]`
- **Pytanie:** czy długa praca diesla poniżej ok. 30% obciążenia naprawdę szkodzi? Jaki próg podają producenci?
- **Gdzie szukać:** instrukcje i noty techniczne producentów.
- **Gotowe, gdy:** próg z co najmniej jednego źródła producenta.
- **Wpływa na:** `minimalne_obciazenie_agregatu_pct: 30`, PROCEDURY §3.2.

### A6. Sterowniki i odczyt danych z agregatu `[ ]`
- **Pytanie:** czy typowe agregaty szpitalne w Polsce mają sterownik z odczytem mocy, % obciążenia i poziomu paliwa? Czy wysyłają te dane po Modbus/sieci (DSE, ComAp, PowerCommand, Cat EMCP)?
- **Gdzie szukać:** specyfikacje z przetargów (A1), dokumentacja sterowników.
- **Gotowe, gdy:** 2–3 przykłady z przetargów lub kart.
- **Wpływa na:** decyzję D13 i odpowiedź jury „skąd dane o paliwie?”.

### A7. Pobór mocy pacjenta OIOM i sali operacyjnej `[ ]`
- **Pytanie:** ile kW bierze stanowisko OIOM (respirator, monitor, pompy infuzyjne, ssak, łóżko) i sala operacyjna (lampa, stół, aparat do znieczulenia, diatermia, klimatyzacja sali)?
- **Gdzie szukać:** karty techniczne urządzeń, wytyczne projektowe szpitali, publikacje o zużyciu energii na OIOM.
- **Gotowe, gdy:** wartości w kW ze źródłami (lub przedział).
- **Wpływa na:** `obciazenie_na_pacjenta_kw` w `grid_config.yaml`.

### A8. Trwałość i dostawy oleju napędowego `[ ]` (niski priorytet)
- **Pytanie:** jak długo można przechowywać olej napędowy w zbiorniku szpitala? Czy w Polsce są umowy na priorytetowe dostawy paliwa dla szpitali w kryzysie (np. z Rządową Agencją Rezerw Strategicznych)?
- **Wpływa na:** slajd „rozwój”, odpowiedzi jury.

---

## B. Normy i przepisy (wszystko, na co powołujemy się w plikach)

### B1. Rozporządzenie MZ, Dz.U. 2022 poz. 402, § 41 i § 42 `[ ]`
- **Twierdzenie (PROJEKT.md §2, README):** § 42 wymaga agregatu z autostartem (≥30% mocy szczytowej) i UPS, bez czasu pracy i zapasu paliwa; § 41 wymaga 12 h zapasu wody.
- **Sprawdź:** dosłowne brzmienie obu paragrafów; czy to aktualny tekst (tekst jednolity, nowelizacje 2023–2026); czy inne paragrafy tego aktu mówią o paliwie lub czasie pracy.
- **Źródło:** https://api.sejm.gov.pl/eli/acts/DU/2022/402/text.html i ISAP.
- **Gotowe, gdy:** dosłowne cytaty § 41 i § 42 + informacja o aktualności.

### B2. PN-HD 60364-7-710 (pomieszczenia medyczne) `[ ]`
- **Twierdzenia:**
  - podział pomieszczeń na grupy 0/1/2 (OIOM i sale operacyjne = grupa 2);
  - klasy czasu przełączenia (≤0,5 s, ≤15 s, >15 s);
  - źródło bezpieczeństwa: odbiory ≤0,5 s przez min. 3 h, odbiory ≤15 s przez min. 24 h.
- **Sprawdź:** czy te wartości są w polskim wydaniu normy (PN-HD 60364-7-710:2012); czy 24 h można skrócić i pod jakim warunkiem; co zmienia nowelizacja HD 60364-7-710:2025 / A11:2025; czy norma mówi cokolwiek o zapasie paliwa wprost.
- **Gdzie szukać:** katalog PKN (sklep.pkn.pl, opis zakresu), polskie opracowania SEP, artykuły w „Elektro.info” i „Instalatorze Polskim”, IET Guidance Note 7 rozdz. 9 (już w docs/research).
- **Gotowe, gdy:** każda z wartości potwierdzona albo poprawiona, ze źródłem i numerem punktu normy.

### B3. Czy PN-HD 60364-7-710 jest obowiązkowa `[ ]`
- **Pytanie:** czy jakiś przepis odsyła do tej normy (np. rozporządzenie w sprawie warunków technicznych budynków, wykaz Polskich Norm przywołanych)? Jeśli nie, czy jest stosowana jako „zasady wiedzy technicznej” (Prawo budowlane)?
- **Gdzie szukać:** ISAP (warunki techniczne budynków, aktualne wydanie), Prawo budowlane art. 5.
- **Gotowe, gdy:** jednoznaczna odpowiedź: obowiązkowa / dobrowolna / pośrednio obowiązkowa, ze źródłem.

### B4. IET Guidance Note 7 jako źródło `[ ]`
- **Sprawdź:** czy liczby 3 h / 24 h i klasy przełączenia w naszym raporcie zgadzają się z PDF IET GN7 rozdz. 9 (link w `docs/research/szpitale-blackout-stan-obecny.md`).
- **Gotowe, gdy:** cytat z numerem tabeli/strony.

### B5. Inne przepisy o zasilaniu awaryjnym i paliwie dla szpitali w Polsce `[ ]`
- **Pytanie:** czy coś poza B1–B3 reguluje zapas paliwa lub zasilanie szpitala w kryzysie? Kandydaci:
  - ustawa o zarządzaniu kryzysowym i plany zarządzania kryzysowego;
  - infrastruktura krytyczna (NPOIK, wymogi dla operatorów);
  - ustawa o ochronie ludności i obronie cywilnej (2024);
  - ustawa o działalności leczniczej;
  - wytyczne MZ lub wojewodów wydane po 2022 roku.
- **Gotowe, gdy:** lista aktów z odpowiedzią „reguluje paliwo/czas pracy: tak/nie”, z cytatem, jeśli tak.
- **Wpływa na:** zdanie „wymogi kończą się na pierwszej dobie”. Jeśli któryś akt wymaga np. 72 h, trzeba je zmienić.

### B6. Ukraina: 5-dniowy zapas paliwa `[ ]`
- **Twierdzenie (docs/research):** od XII 2022 szpitale w Ukrainie mają mieć min. 5 dni zapasu paliwa.
- **Sprawdź:** czy to przepis (nakaz MOZ, uchwała rządu), czy zapowiedź ministra relacjonowana w mediach.
- **Gotowe, gdy:** dokument źródłowy albo informacja „tylko zapowiedź”.

---

## C. Punkt 2 PROJEKT.md: pozostałe twierdzenia

Twierdzenia o normach i agregatach są w sekcjach A i B. Tu reszta, w kolejności z PROJEKT.md.

| ID | Twierdzenie (PROJEKT.md §2) | Co sprawdzić | Źródło startowe |
|---|---|---|---|
| C1 `[ ]` | Burza Éowyn (Irlandia, 2025): ok. 2,5 tygodnia bez prądu u części odbiorców | Liczba odbiorców i czas do pełnego przywrócenia; czy dotknęło szpitale | ESB Networks, `docs/research/ai-cyberataki-energetyka.md` |
| C2 `[ ]` | Sabotaż w Berlinie (2026): kilka dni, ucierpiały szpitale | Data, czas trwania, które szpitale, jak sobie radziły | Komunikaty Stromnetz Berlin, Senat Berlina |
| C3 `[ ]` | Półwysep Iberyjski 28.04.2025: awaria systemowa | Oficjalna przyczyna (raport ENTSO-E), czas trwania, sytuacja szpitali | Raport ENTSO-E |
| C4 `[ ]` | Cyberataki wyłączyły prąd na Ukrainie (2015, 2016, 2022) | Liczby odbiorców i czas; czy 2022 faktycznie spowodował przerwę | CISA, ESET, Mandiant |
| C5 `[ ]` | Atak XII 2025 uszkodził sterowanie polskich farm OZE | Data, skala, brak przerwy w dostawach | CERT Polska (raport I 2026) |
| C6 `[ ]` | NIK P/25/057: 8/15 bez instrukcji, 8/15 bez prób pod obciążeniem, 5/15 elektryk pod telefonem, 10/15 elektryk całą dobę | Każda liczba ze stroną raportu; data publikacji | https://www.nik.gov.pl/plik/id,31798,vp,35005.pdf |
| C7 `[ ]` | Każda dalsza zmiana w blackoucie to ręczne przełączenia w rozdzielni | **To wniosek, nie fakt.** Szukaj potwierdzenia: opisy SZR w przetargach, artykuły branżowe, rozmowa z elektrykiem szpitalnym | Przetargi z A1, `docs/research/szpitale-blackout-stan-obecny.md` |
| C8 `[ ]` | SZR przełącza w sekundy według stałych priorytetów | Jak działa typowy SZR; czy szpitale mają automatyczne zrzucanie obciążeń | Dokumentacja SZR, przetargi |
| C9 `[ ]` | Ukraina: w co trzeciej placówce agregat nie był zainstalowany albo nie działał (2024) | Źródło pierwotne (ocena WHO/MOZ), dokładne brzmienie | WHO, Health Policy Watch |
| C10 `[ ]` | Ukraina: procedury kolejności odcięć nie opublikowano | Czy MOZ wydało wytyczne priorytetów; jeśli tak, ich treść | moz.gov.ua |
| C11 `[ ]` | Gaza: Al-Shifa wyłączył dializy, żeby starczyło prądu dla OIOM-u (2025) | Źródło pierwotne (WHO, MSF, ministerstwo), data | Al Jazeera 10.07.2025 → szukaj WHO/OCHA |
| C12 `[ ]` | Portugalia: ustalenie stanu paliwa w szpitalach zajęło prawie 5 h | Dokładny cytat i kontekst | Frontiers in Public Health 2025 |
| C13 `[ ]` | ABB, ETAP, WHO HSI, HOMER nie liczą offline planu odcięć na godziny | Co dokładnie robią (ABB Ekip Power Controller, ETAP iLS); czy nie ma narzędzia, które robi to, co my | Strony produktów |
| C14 `[ ]` | NCSC: AI „niemal na pewno” zwiększy częstotliwość i intensywność zagrożeń | Dosłowny cytat | ncsc.gov.uk, raport z 7.05.2025 |

Gotowe dla każdego: cytat ze źródła pierwotnego + werdykt (potwierdzone / poprawione / fałszywe).

---

## D. Dopasowanie do jury (bez elektryków)

### D1. Język slajdów i odpowiedzi `[ ]`
- **Zadanie:** przejrzeć PROJEKT.md §2.1 (zdania na slajd) i §10 (pytania jury) pod kątem osób od AI i oprogramowania.
  - Terminy techniczne wytłumaczyć jednym zdaniem albo usunąć: SZR, kVA/kW, wet stacking, standby/prime.
  - Dodać pytania, które ta publiczność zada: „po co LLM”, „jak ograniczacie halucynacje”, „czemu lokalny model”, „jak działa ACP”, „czy to zadziała na słabszym sprzęcie”.
  - Pytania czysto elektryczne zostawić jako zapas.
- **Gotowe, gdy:** lista proponowanych zmian w `docs/weryfikacja/D1.md` (bez edycji PROJEKT.md, to robi E1).

---

## E. Decyzja o problemie (na końcu)

### E1. Przepisać problem na podstawie wyników `[ ]`
- **Zależy od:** wszystkich zadań A, B, C (przynajmniej A1, A2, B1, B2, B5, C6, C7).
- **Zadanie:** zaktualizować PROJEKT.md §2 i §2.1, README (sekcja „Problem”), `grid_config.yaml` i PROCEDURY według reguł:

| Jeśli wynik pokaże, że… | …to zmieniamy |
|---|---|
| Szpitale mają zwykle zapas paliwa na 3+ doby (A2) albo jakiś przepis wymaga ≥72 h (B5) | Oś problemu z „kończy się paliwo” na **„decyzje przy awarii agregatu, nagłym wzroście obciążenia i spóźnionej dostawie”**. Bilans mocy staje się główny, paliwo poboczne. Scenariusz demo (wypadek masowy) zostaje |
| Wartość 24 h z B2 się nie potwierdzi | Usuwamy liczbę z §2.1, zostaje „wymogi obejmują tylko część szpitala” |
| C7 się nie potwierdzi (szpitale mają automatyczne zrzucanie obciążeń) | Teza: „automatyka zrzuca według stałych priorytetów i nie zna paliwa, dostaw ani pacjentów”, zamiast „wszystko ręcznie” |
| Któraś liczba NIK (C6) jest inna | Poprawiamy liczbę; jeśli nie da się jej potwierdzić, usuwamy ze slajdu |
| Twierdzenie z C jest fałszywe | Usuwamy je z PROJEKT.md i README, wpis do „Czego NIE twierdzimy” (§2.3) |
| A1/A3/A7 dały realne dane | Podmieniamy wartości w `grid_config.yaml`, uruchamiamy `tests/test_smoke.py`, aktualizujemy oczekiwane liczby w ARCHITEKTURA.md §7 i PROJEKT.md §6 |

- **Gotowe, gdy:** każde zdanie w PROJEKT.md §2 ma źródło pierwotne, a w `docs/weryfikacja/E1.md` jest lista wprowadzonych zmian.

---

## Kolejność (gdy mało czasu)

1. **Najpierw:** B1, B2, C6, A2, C7. Na nich stoi teza problemu.
2. **Potem:** A1, A3, A7, B5. Dane do `grid_config.yaml`.
3. **Na końcu:** reszta C, A4–A6, B3, B4, B6, D1, a jako ostatnie E1.
4. **Opcjonalne:** A8.

## Format wyniku (`docs/weryfikacja/<ID>.md`)

```markdown
# <ID>: <tytuł zadania>

**Werdykt:** potwierdzone | poprawione | fałszywe | nie ustalono
**Jednym zdaniem:** <co z tego wynika dla projektu>

## Ustalenia
- <fakt> — „<dosłowny cytat ze źródła>” ([źródło](URL), str./§/tabela)

## Co zmienić w projekcie
- <plik>: <konkretna zmiana> (zrobi to E1)

## Czego nie udało się ustalić
- <...>
```
