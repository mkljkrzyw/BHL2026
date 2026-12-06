"""Panel na żywo (Streamlit): „tablica odlotów” obok okna Air.

Co 2 s czyta te same pliki co agent (grid_config.yaml, telemetry.db, blackbox.jsonl) i pokazuje stan szpitala.
Nie używa modelu AI (decyzja D11): wszystkie liczby liczy tools.py.
Jedyny zapis: suwaki „co jeśli” -> tools.write_scenario(), i tylko po ruchu człowieka.
Na hostingu (zmienna BLACKOUT_PILOT_HOSTING=1) każda sesja przeglądarki ma własny scenariusz w pamięci, startuje
od stanu „po wypadku” i nie zapisuje nic do telemetry.db. Lokalnie obok Air wszyscy widzą wspólną bazę.

Wygląd: suwaki w pasku bocznym po lewej (stoi w miejscu przy przewijaniu), a obok sekcje rysowane jako HTML
przez st.html(). Kolor niesie znaczenie: czerwony = źle, żółty = na granicy, zielony = dobrze.
Wszystko działa offline: bez czcionek i ikon z internetu (ikony to emoji i ikony wbudowane w Streamlit).

Uruchom:  .venv/bin/streamlit run src/dashboard.py          (macOS/Linux)
          .venv/Scripts/streamlit.exe run src/dashboard.py   (Windows)
"""
import html
import json
import os
from datetime import datetime

import streamlit as st

import simulator  # stała WYPADEK: od niej startuje panel na hostingu
import tools





ODSWIEZANIE_S = 2   # co ile sekund panel sam czyta pliki od nowa
SKALA_H = 48        # oś „Czy zdążymy przed dostawą?” w godzinach (tyle, ile ma suwak dostawy)
WIDOCZNE_WPISY = 5  # tyle wpisów czarnej skrzynki widać od razu, reszta jest pod „Pokaż starsze”

# Kolory w zapisie HEX (#RRGGBB: ile czerwonego, zielonego i niebieskiego)
CZERWONY = "#E24B4A"   # źle: nie zdążymy, przeciążenie, awaria
ZOLTY = "#EF9F27"      # na granicy: zależy od tego, kiedy przyjedzie dostawa
ZIELONY = "#639922"    # dobrze
MORSKI = "#1D9E75"     # agregat pracuje w normie
SZARY_TEKST = "#8a8a8a"

# Kategorie obwodów: (podpis w legendzie, tło klocka, ramka, tekst). Którą dostaje obwód, mówi kategoria_obwodu().
KATEGORIE = {
    "zycie": ("życie", "#FAECE7", "#D85A30", "#712B13"),
    "lekarz": ("lekarz", "#FAEEDA", "#EF9F27", "#633806"),
    "technika": ("technika", "#E1F5EE", "#1D9E75", "#085041"),
    "odciecie": ("do odcięcia", "#E6F1FB", "#378ADD", "#0C447C"),
}

# Czarna skrzynka: typ zdarzenia -> (ikona, tło kwadratu, kolor ikony)
IKONY_ZDARZEN = {
    "wiadomosc_operatora": ("🧑", "#E6F1FB", "#185FA5"),
    "odpowiedz_agenta": ("🤖", "#EEEDFE", "#534AB7"),
    "narzedzie": ("🔧", "#F1EFE8", "#5F5E5A"),
    "zmiana_stanu_rozdzielni": ("⚡", "#FAEEDA", "#854F0B"),
    "odrzucono_zmiane": ("✋", "#FCEBEB", "#A32D2D"),
    "zdarzenie_symulatora": ("🎬", "#FBEAF0", "#993556"),
}
IKONA_NIEZNANA = ("•", "#F1EFE8", "#5F5E5A")

# Wspólne style. Tła są półprzezroczystą szarością, więc pasują do ciemnego i jasnego motywu Streamlita.
CSS = f"""<style>
.wx {{ font-size: 15px; line-height: 1.45; }}
.wx-karta {{ background: rgba(128,128,128,0.08); border: 1px solid rgba(128,128,128,0.22);
             border-radius: 12px; padding: 14px 16px; }}
.wx-maly {{ font-size: 13px; color: {SZARY_TEKST}; }}
.wx-tytul {{ font-weight: 600; font-size: 16px; display: flex; align-items: center; gap: 8px; }}
.wx-wiersz {{ display: flex; justify-content: space-between; align-items: center; gap: 4px 12px; flex-wrap: wrap; }}
.wx-legenda {{ display: inline-block; width: 11px; height: 11px; border-radius: 3px; vertical-align: -1px; }}
.wx-liczby {{ display: grid; grid-template-columns: 1.3fr 1fr 1fr; gap: 14px; }}
.wx-budzet {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; margin: 12px 0; }}
.wx-klocki {{ flex: 1; display: flex; gap: 6px; min-width: 0; }}
.wx-klocek {{ flex-grow: var(--kw); flex-basis: 0; min-width: 56px; border-radius: 7px; padding: 6px 8px; overflow: hidden;
              white-space: nowrap; position: relative; border: 1px solid; }}
.wx-opis {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.wx-klocek b {{ display: block; font-size: 14px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; }}
.wx-klocek span {{ display: block; font-size: 12px; overflow: hidden; text-overflow: ellipsis; }}
.wx-klocek .wx-numer {{ position: absolute; top: 4px; right: 4px; width: 19px; height: 19px; border-radius: 50%;
             background: {CZERWONY}; color: #fff; font-size: 12px; font-weight: 600;
             display: flex; align-items: center; justify-content: center; }}
.wx-krok {{ display: inline-flex; align-items: center; gap: 7px; border-radius: 20px; padding: 3px 12px 3px 3px;
            border: 1px solid #85B7EB; background: #E6F1FB; color: #0C447C; font-size: 14px; }}
.wx-krok i {{ width: 23px; height: 23px; border-radius: 50%; background: #185FA5; color: #fff; font-style: normal;
              font-size: 12px; font-weight: 600; display: flex; align-items: center; justify-content: center; }}
.wx-lekarz {{ display: inline-flex; align-items: center; gap: 6px; font-size: 14px; font-weight: 600;
              padding: 5px 12px; border-radius: 20px; background: {ZOLTY}; color: #412402; }}
.wx-zdarzenie {{ display: grid; grid-template-columns: 30px 70px minmax(0,1fr); gap: 10px; align-items: center;
                 padding: 6px 0; border-top: 1px solid rgba(128,128,128,0.2); }}
.wx-ikona {{ width: 30px; height: 30px; border-radius: 7px; display: flex; align-items: center;
             justify-content: center; font-size: 16px; }}

/* Dopasowanie do szerokości: liczy się miejsce, które ma sam panel (bez paska z suwakami), nie cały ekran.
   Dlatego @container, a nie @media. Przeglądarka bez container queries pokaże panel jak na szerokim ekranie. */
.wx-panel {{ container-type: inline-size; }}
@container (max-width: 760px) {{
  .wx-liczby {{ grid-template-columns: 1fr 1fr; }}
  .wx-liczby > :first-child {{ grid-column: 1 / -1; }}       /* zbiornik na całą szerokość, pod nim dwie karty */
  .wx-klocki {{ flex-wrap: wrap; }}
  .wx-klocek {{ flex: 1 1 110px; }}                          /* klocki zawijają się, nazwy zostają czytelne */
  .wx-klocek b, .wx-opis {{ white-space: normal; display: -webkit-box; -webkit-line-clamp: 2;
                           -webkit-box-orient: vertical; }}  /* do dwóch linijek zamiast ucinania */
}}
@container (max-width: 480px) {{
  .wx-liczby {{ grid-template-columns: 1fr; }}
  .wx-budzet {{ grid-template-columns: 1fr; }}                /* kafelki budżetu mocy jeden pod drugim */
  .wx-tytul-panelu {{ font-size: 22px !important; }}
}}
</style>"""


st.set_page_config(page_title="Blackout Pilot", layout="wide", initial_sidebar_state="auto")  # auto: zwinięty na telefonie
st.html(CSS)  # sam <style>: Streamlit dokłada go do strony, nie zajmuje miejsca


def kolor_szansy(pct: float) -> str:
    """Kolor dla szansy dotrwania: poniżej 30% czerwony, poniżej 70% żółty, reszta zielony."""
    return CZERWONY if pct < 30 else ZOLTY if pct < 70 else ZIELONY


def h(liczba: float) -> str:
    """Godziny po polsku, z przecinkiem: 9.53 -> „9,5”."""
    return f"{liczba:.1f}".replace(".", ",")


# === 0. TRYB HOSTINGU: każdy użytkownik ma własny scenariusz ===

HOSTING = os.environ.get("BLACKOUT_PILOT_HOSTING") == "1"
SCENARIUSZ_SESJI = "_scenariusz_sesji"  # klucz w st.session_state (osobny dla każdej karty przeglądarki)


def podepnij_scenariusz() -> None:
    """Na hostingu kieruje odczyt i zapis scenariusza w tools.py do scenariusza tej sesji. Lokalnie nic nie robi.

    Wołana na początku KAŻDEGO przebiegu: całej strony, odświeżanego fragmentu i zapisu suwaka. Streamlit może
    wykonać przebieg innej osoby w tym samym wątku, więc nie zakładamy, że raz podpięty scenariusz zostanie.
    """
    if not HOSTING:
        return
    if SCENARIUSZ_SESJI not in st.session_state:  # pierwsze wejście: stan bazowy + wypadek masowy
        start = {**tools.load_baseline()[0], **simulator.WYPADEK}
        st.session_state[SCENARIUSZ_SESJI] = {k: float(v) for k, v in start.items()}
    tools.ustaw_scenariusz_sesji(st.session_state[SCENARIUSZ_SESJI])


# === 1. SUWAKI „CO JEŚLI”: pasek boczny, poza odświeżaniem ===

# Zwykłe suwaki: klucz w telemetry.db -> (podpis, minimum, maksimum, krok). :material/...: to ikony wbudowane w Streamlit.
SUWAKI = {
    "paliwo_l": (":material/local_gas_station: Paliwo w zbiorniku [l]", 0, 4000, 50),
    "pacjenci_OIOM": (":material/monitor_heart: Dodatkowi pacjenci OIOM", 0, 10, 1),
    "pacjenci_SOR": (":material/ambulance: Dodatkowi pacjenci SOR", 0, 40, 1),
    "sale_blok": (":material/surgical: Sale operacyjne (pilne)", 0, 4, 1),
}


def wczytaj_suwaki(sc: dict) -> None:
    """Wpisuje do suwaków aktualne wartości z bazy. Wołana przed narysowaniem suwaków, więc niczego nie zapisuje."""
    for klucz, (_, minimum, maksimum, _) in SUWAKI.items():
        st.session_state[klucz] = min(max(int(round(sc[klucz])), minimum), maksimum)
    st.session_state["agregat_B_sprawny"] = bool(sc["agregat_B_sprawny"])
    st.session_state["dostawa"] = (min(float(sc["dostawa_min_h"]), 48.0), min(float(sc["dostawa_max_h"]), 48.0))


def zapisz_suwak(klucz: str) -> None:
    """Streamlit woła ją TYLKO wtedy, gdy człowiek ruszył suwak `klucz`. Zapisuje do bazy tylko tę jedną wartość."""
    podepnij_scenariusz()  # callback biegnie przed resztą strony: na hostingu zapis idzie do scenariusza tej sesji
    wartosc = st.session_state[klucz]
    if klucz == "dostawa":  # suwak z dwoma uchwytami: (od, do)
        tools.write_scenario(dostawa_min_h=wartosc[0], dostawa_max_h=wartosc[1])
    else:
        tools.write_scenario(**{klucz: wartosc})


def sidebar_suwaki() -> None:
    """Rysuje suwaki w pasku bocznym po lewej. Zapisuje do bazy tylko po ruchu człowieka."""
    wczytaj_suwaki(tools.read_scenario())
    with st.sidebar:
        st.subheader(":material/tune: Co jeśli?")
        for klucz, (podpis, minimum, maksimum, krok) in SUWAKI.items():
            st.slider(podpis, minimum, maksimum, step=krok, key=klucz, on_change=zapisz_suwak, args=(klucz,))
        st.toggle(":material/bolt: Agregat B sprawny", key="agregat_B_sprawny",
                  on_change=zapisz_suwak, args=("agregat_B_sprawny",))
        st.slider(":material/local_shipping: Dostawa paliwa za [h]", 0.0, 48.0, step=0.5, key="dostawa",
                  on_change=zapisz_suwak, args=("dostawa",))
        if HOSTING:
            st.caption("Tryb pokazowy: Twoje zmiany widzisz tylko Ty. Odśwież stronę, żeby wrócić do stanu po wypadku.")
        else:
            st.caption("Suwaki pokazują stan z chwili ostatniego ruchu. Aktualne liczby są na panelu.")


# === 2. CZARNA SKRZYNKA: odczyt pliku i zamiana wpisów na zdania ===

MAX_ZNAKOW = 120  # dłuższe wiadomości operatora i agenta przycinamy, żeby jeden wpis = jedna linijka

# Jak opisać wynik znanego narzędzia: nazwa -> mała funkcja (wynik -> zdanie). Nieznane narzędzie: tylko nazwa.
OPISY_NARZEDZI = {
    "get_status": lambda w: f"sprawdził stan szpitala: paliwa na {w['czas_do_konca_paliwa_h']} h",
    "calc_balance": lambda w: f"policzył bilans: {w['obciazenie_kw']} kW, paliwa na {w['czas_do_konca_paliwa_h']} h",
    "propose_shedding": lambda w: (f"ułożył plan (obwody do odcięcia: {len(w['odciac_bez_zgody_lekarza'])}, "
                                   f"pytania do lekarza: {len(w['wymaga_decyzji_lekarza'])})"),
    "risk_until_delivery": lambda w: f"policzył ryzyko: szansa dotrwania do dostawy {w['szansa_dotrwania_pct']}%",
    "propose_restore": lambda w: f"sprawdził, co załączyć po dostawie (obwody: {len(w['mozna_zalaczyc'])})",
    "search_procedures": lambda w: "szukał w procedurach: " + (", ".join(x["paragraf"] for x in w["wyniki"]) or "nic nie znalazł"),
    "commit_switching": lambda w: "zapisał zmianę stanu rozdzielni" if w.get("zapisano") else "nie zapisał zmiany",
}

NAZWY_ZDARZEN_SYMULATORA = {
    "wypadek": "wypadek masowy (+4 OIOM, +14 SOR, 2 sale operacyjne)",
    "awaria_B": "awaria agregatu B",
}

# Wpisy pokazowe, gdy nie ma jeszcze prawdziwej czarnej skrzynki (np. na hostingu, gdzie agent nie działa).
# Tekst jest na sztywno i celowo bez liczb, żeby nie rozjechał się z tym, co panel pokazuje po ruchu suwaków.
WPISY_PRZYKLADOWE = [
    {"czas": "2026-12-06T09:02:10", "zdarzenie": "zdarzenie_symulatora", "nazwa": "wypadek"},
    {"czas": "2026-12-06T09:02:40", "zdarzenie": "zdarzenie_symulatora", "nazwa": "awaria_B"},
    {"czas": "2026-12-06T09:03:05", "zdarzenie": "wiadomosc_operatora", "tekst": "co mamy odciąć, żeby agregat wytrzymał?"},
    {"czas": "2026-12-06T09:03:08", "zdarzenie": "narzedzie", "nazwa": "get_status"},
    {"czas": "2026-12-06T09:03:09", "zdarzenie": "narzedzie", "nazwa": "propose_shedding"},
    {"czas": "2026-12-06T09:03:15", "zdarzenie": "odpowiedz_agenta",
     "tekst": "Plan odciążenia gotowy. Wykonaj przełączenia po kolei i napisz „zrobione”."},
    {"czas": "2026-12-06T09:05:30", "zdarzenie": "wiadomosc_operatora", "tekst": "zrobione"},
][::-1]  # najnowsze na górze, jak w prawdziwej skrzynce


def wczytaj_czarna_skrzynke(ile: int = 15) -> list[dict]:
    """Ostatnie `ile` wpisów z blackbox.jsonl, najnowsze pierwsze. Brak pliku -> []. Uszkodzone linijki pomijamy."""
    if not tools.BLACKBOX.exists():
        return []
    linie = tools.BLACKBOX.read_text(encoding="utf-8", errors="replace").splitlines()[-ile:]
    wpisy = []
    for linia in linie:
        try:
            wpis = json.loads(linia)
        except json.JSONDecodeError:
            continue  # linijka w połowie zapisu albo pusta: pomijamy
        if isinstance(wpis, dict):
            wpisy.append(wpis)
    return wpisy[::-1]  # [::-1] odwraca listę: najnowsze na górę


def opisz_narzedzie(nazwa: str, wynik) -> str:
    """Jedno zdanie o tym, co zrobiło narzędzie agenta. Odporne na błędy i nieznane narzędzia."""
    if not isinstance(wynik, dict):
        wynik = {}
    if "blad" in wynik:
        return f"użył narzędzia {nazwa}, które zgłosiło błąd: {str(wynik['blad'])[:80]}"
    opis = OPISY_NARZEDZI.get(nazwa)
    if opis is None:
        return f"użył narzędzia {nazwa}"
    try:
        return opis(wynik)
    except (KeyError, TypeError):  # wynik ma inny kształt, niż się spodziewamy
        return f"użył narzędzia {nazwa}"


def opisz_zdarzenie(wpis: dict) -> tuple[str, str, str]:
    """Zamienia jeden wpis czarnej skrzynki na (typ zdarzenia, godzina, zdanie). Typ wybiera ikonę i kolor."""
    godzina = str(wpis.get("czas", ""))[11:19]  # "2026-12-06T02:12:21" -> "02:12:21"
    rodzaj = str(wpis.get("zdarzenie", "?"))
    tekst = str(wpis.get("tekst", ""))
    if len(tekst) > MAX_ZNAKOW:
        tekst = tekst[:MAX_ZNAKOW] + "…"
    obwody = ", ".join(wpis.get("obwody", []))

    if rodzaj == "wiadomosc_operatora":
        opis = f"Operator: „{tekst}”"
    elif rodzaj == "odpowiedz_agenta":
        opis = f"Agent: „{tekst}”"
    elif rodzaj == "narzedzie":
        opis = "Agent " + opisz_narzedzie(str(wpis.get("nazwa", "?")), wpis.get("wynik"))
    elif rodzaj == "zmiana_stanu_rozdzielni":
        czynnosc = "wyłączono" if wpis.get("stan") == "OFF" else "włączono"
        opis = f"Rozdzielnia: {czynnosc} {obwody} (powód: {wpis.get('powod') or 'nie podano'})"
    elif rodzaj == "odrzucono_zmiane":
        opis = f"Operator odrzucił zapis: {obwody} → {wpis.get('stan', '?')}"
    elif rodzaj == "zdarzenie_symulatora":
        nazwa = wpis.get("nazwa", "?")
        opis = f"Symulator: {NAZWY_ZDARZEN_SYMULATORA.get(nazwa, nazwa)}"
    else:  # nowy typ zdarzenia, którego jeszcze nie znamy
        opis = f"Zdarzenie: {rodzaj}"
    return rodzaj, godzina, opis


def html_zdarzenia(wpis: dict) -> str:
    """Jedna linijka czarnej skrzynki: kolorowy kwadrat z ikoną, godzina, zdanie."""
    rodzaj, godzina, opis = opisz_zdarzenie(wpis)
    ikona, tlo, kolor = IKONY_ZDARZEN.get(rodzaj, IKONA_NIEZNANA)
    opis = html.escape(opis)  # tekst operatora traktujemy jako zwykły tekst, nie jako kod HTML
    return (f'<div class="wx-zdarzenie"><div class="wx-ikona" style="background:{tlo}; color:{kolor};">{ikona}</div>'
            f'<span style="font-family:monospace; font-size:13px; color:{SZARY_TEKST};">{godzina}</span>'
            f'<span class="wx-opis" title="{opis}">{opis}</span></div>')


# === 3. SEKCJE EKRANU: każda składa jedną część strony (zbiera HTML, rysuje panel_na_zywo) ===

BUFOR = "_bufor_html"  # klucz w st.session_state: lista kawałków HTML z jednego przebiegu panelu (osobna dla każdej sesji)


def _rysuj(kod: str) -> None:
    """Dokłada kawałek HTML do bufora. Faktyczne rysowanie robi panel_na_zywo, jednym st.html() na końcu."""
    st.session_state[BUFOR].append(kod)


def sekcja_naglowek() -> None:
    """Nazwa panelu i godzina ostatniego odczytu."""
    _rysuj(f'''<div class="wx wx-wiersz">
  <div class="wx-tytul-panelu" style="font-size:26px; font-weight:700;"><span style="color:{ZOLTY};">⚡</span> Blackout Pilot</div>
  <span class="wx-maly">↻ odświeżono {datetime.now():%H:%M:%S}</span>
</div>''')


def sekcja_alarm(s: dict, cfg: dict, risk: dict, plan: dict, risk_po: dict) -> None:
    """Czerwony pasek, gdy agregat nie pracuje, przekracza limit, paliwa nie starczy do dostawy albo trzeba odciąć obwody.

    Pola `alarm` i `uwaga` z get_status() (ostrzeżenie backendu, np. o przeciążeniu) pokazujemy, gdy są.
    Gdy backend sam opisał przeciążenie w `uwaga`, nie dokładamy własnego zdania o nim, żeby się nie dublowało.
    """
    limit_pct = cfg["szpital"]["bezpieczne_obciazenie_agregatu_pct"]
    pracujace = {g["id"]: g for g in s["agregaty"]}
    komunikaty = []
    if s.get("alarm"):  # to pole może dodać osoba od agenta; dopóki go nie ma, nic nie pokazujemy
        komunikaty.append(str(s["alarm"]))
    if s.get("uwaga"):  # ostrzeżenie z tools.get_status(), np. „PRZECIĄŻENIE: … odciąć co najmniej X kW”
        komunikaty.append(str(s["uwaga"]))
    for g in cfg["agregaty"]:
        if g["id"] not in pracujace:
            komunikaty.append(f"Awaria agregatu {g['id']}.")
        elif not s.get("uwaga") and pracujace[g["id"]]["obciazenie_pct"] > limit_pct:
            komunikaty.append(f"Agregat {g['id']} przeciążony: {pracujace[g['id']]['obciazenie_pct']:.0f}% "
                              f"(limit {limit_pct}%).")
    dostawa_min, dostawa_max = s["dostawa_paliwa_h"]
    if s.get("czas_ogranicza") == "paliwo" and s["czas_do_konca_paliwa_h"] < dostawa_max:
        komunikaty.append(f"PALIWO: starczy na {h(s['czas_do_konca_paliwa_h'])} h, a dostawa może przyjechać dopiero za "
                          f"{dostawa_min:g}–{dostawa_max:g} h (szansa dotrwania {risk['szansa_dotrwania_pct']:.0f}%).")
    kroki, pytania = plan["odciac_bez_zgody_lekarza"], plan["wymaga_decyzji_lekarza"]
    if kroki or pytania:  # plan jest pusty, gdy bilans już się domyka bez odcinania
        czesci = []
        if kroki:
            czesci.append(f"obwody do odcięcia bez zgody lekarza: {len(kroki)} (−{sum(k['kw'] for k in kroki):.0f} kW)")
        if pytania:
            czesci.append(f"pytania do lekarza: {len(pytania)}")
        zdanie = f"ODCIĄŻENIE: {'; '.join(czesci)}; szansa dotrwania {risk['szansa_dotrwania_pct']:.0f}% → {risk_po['szansa_dotrwania_pct']:.0f}%."
        if not plan["cel_osiagniety"]:
            zdanie += " Cel nieosiągalny nawet po odcięciu obwodów priorytetu 2 i 3."
        komunikaty.append(zdanie)
    # Pasek stoi zawsze i ma stałą wysokość (min-height): bez tego strona skakałaby o jego wysokość przy każdym alarmie.
    styl = ("display:flex; align-items:center; gap:10px; padding:10px 14px; min-height:104px; box-sizing:border-box; "
            "border-radius:10px; font-size:14px; line-height:1.45;")
    if komunikaty:
        _rysuj(f'''<div class="wx" style="{styl} background:#FCEBEB; border:1px solid {CZERWONY}; color:#791F1F; font-weight:600;">
  <div>⚠️ {"<br>".join(html.escape(k) for k in komunikaty)}</div></div>''')
    else:
        najwyzsze = max((g["obciazenie_pct"] for g in s["agregaty"]), default=0)
        _rysuj(f'''<div class="wx" style="{styl} background:#EAF3DE; border:1px solid {ZIELONY}; color:#27500A;">
  <span style="font-size:22px; font-weight:700;">✓</span>
  <div><div style="font-weight:700; font-size:16px;">Brak alarmów</div>
    <div>Pracują wszystkie agregaty ({len(pracujace)} z {len(cfg["agregaty"])}), najwyższe obciążenie {najwyzsze:.0f}% przy limicie {limit_pct}%.</div></div></div>''')


def sekcja_liczby(s: dict, risk: dict, cfg: dict) -> None:
    """Trzy karty: zbiornik z godzinami, kółko z szansą dotrwania, okno dostawy. Pod nimi paski agregatów."""
    dostawa_min, dostawa_max = s["dostawa_paliwa_h"]
    godziny = s["czas_do_konca_paliwa_h"]
    zbiornik_l = cfg["paliwo"]["zbiornik_l"]
    napelnienie = max(0, min(100, round(100 * s["paliwo_l"] / zbiornik_l)))
    kolor_paliwa = CZERWONY if godziny < dostawa_min else ZOLTY if godziny < dostawa_max else ZIELONY
    kolor_godzin = CZERWONY if godziny < dostawa_max else "inherit"  # nie dotrwamy do najpóźniejszej dostawy
    # Obciążenie teraz (z profilem dobowym) wobec mocy pracujących agregatów; pola przez .get() jak `czas_ogranicza`.
    obciazenie_html = ""
    if s.get("obciazenie_teraz_kw") is not None and s.get("moc_agregatow_kw") is not None:
        obciazenie_html = (f'<div class="wx-maly" title="średni pobór {s["obciazenie_calkowite_kw"]:.0f} kW, przemnożony '
                           f'przez profil dobowy">teraz {s["obciazenie_teraz_kw"]:.0f} kW z {s["moc_agregatow_kw"]:.0f} kW '
                           f'mocy agregatów</div>')

    # Co kończy czas pracy: pole `czas_ogranicza` z get_status(). Brak pola = stary backend, liczymy, że paliwo.
    ogranicza = s.get("czas_ogranicza", "paliwo")
    podpis_godzin, dopisek = {
        "przeciazenie": ("agregaty wytrzymają", f'<div style="color:{CZERWONY}; font-weight:600;">'
                                                'ogranicza: przeciążenie, nie paliwo</div>'),
        "brak_agregatow": ("żaden agregat nie pracuje", ""),
        "horyzont_14_dni": ("paliwa starczy na ponad", ""),
    }.get(ogranicza, ("paliwa starczy na", ""))

    szansa = risk["szansa_dotrwania_pct"]
    # Kółko z samego CSS (st.html wycina SVG): conic-gradient maluje łuk do `szansa`%, środek zasłania mniejsze koło.
    luk = f"conic-gradient({kolor_szansy(szansa)} {min(szansa, 100):.1f}%, rgba(128,128,128,0.25) 0)"

    _rysuj(f'''<div class="wx wx-liczby">
  <div class="wx-karta" style="display:flex; gap:14px; align-items:center;">
    <div style="width:36px; height:84px; border-radius:7px; border:2px solid rgba(128,128,128,0.6);
                position:relative; overflow:hidden; flex-shrink:0;">
      <div style="position:absolute; bottom:0; left:0; right:0; height:{napelnienie}%; background:{kolor_paliwa};"></div>
    </div>
    <div><div class="wx-maly">{podpis_godzin}</div>
      <div style="font-size:34px; font-weight:700; color:{kolor_godzin};">{h(godziny)} h</div>
      <div style="min-height:22px;">{dopisek}</div><div class="wx-maly">{s["paliwo_l"]:.0f} l w zbiorniku ({napelnienie}%)</div>
      {obciazenie_html}</div>
  </div>
  <div class="wx-karta" style="display:flex; gap:14px; align-items:center;">
    <div style="position:relative; width:84px; height:84px; flex-shrink:0;">
      <div style="position:absolute; inset:0; border-radius:50%; background:{luk};
                  -webkit-mask:radial-gradient(farthest-side, transparent calc(100% - 10px), #000 calc(100% - 9px));
                  mask:radial-gradient(farthest-side, transparent calc(100% - 10px), #000 calc(100% - 9px));"></div>
      <div style="position:absolute; inset:0; display:flex; align-items:center; justify-content:center;
                  font-size:19px; font-weight:700;">{szansa:.0f}%</div>
    </div>
    <div class="wx-maly">szansa dotrwania<br>do dostawy</div>
  </div>
  <div class="wx-karta" style="display:flex; gap:14px; align-items:center;">
    <div style="width:52px; height:52px; border-radius:10px; background:#EEEDFE; color:#534AB7; font-size:26px;
                display:flex; align-items:center; justify-content:center; flex-shrink:0;">🚚</div>
    <div><div class="wx-maly">dostawa paliwa za</div>
      <div style="font-size:28px; font-weight:700;">{dostawa_min:g}–{dostawa_max:g} h</div></div>
  </div>
</div>''')

    # Paski agregatów: każdy agregat z grid_config.yaml. Ten, który nie pracuje, ma napis „awaria”.
    limit_pct = cfg["szpital"]["bezpieczne_obciazenie_agregatu_pct"]  # 80% wg PROCEDURY_SIECIOWE.md §3.1
    pracujace = {g["id"]: g for g in s["agregaty"]}
    paski = ""
    for g in cfg["agregaty"]:
        stan = pracujace.get(g["id"])
        if stan is None:
            procent, kolor, napis = 0, CZERWONY, f'<span style="color:{CZERWONY};">awaria</span>'
        else:
            procent = stan["obciazenie_pct"]
            kolor = CZERWONY if procent > limit_pct else ZOLTY if procent > limit_pct - 15 else MORSKI
            napis = f'<span style="color:{CZERWONY if procent > limit_pct else "inherit"};">{procent:.0f}%</span>'
        paski += f'''<div style="display:flex; align-items:center; gap:12px; margin-top:10px;">
  <span style="width:18px; font-weight:700;">{g["id"]}</span>
  <div style="flex:1; position:relative; height:14px; border-radius:7px; background:rgba(128,128,128,0.18);">
    <div style="height:14px; border-radius:7px; width:{min(procent, 100):.0f}%; background:{kolor};"></div>
    <div style="position:absolute; left:{limit_pct}%; top:-4px; bottom:-4px; width:2px; background:{SZARY_TEKST};"></div>
  </div>
  <span style="width:70px; text-align:right; font-weight:700;">{napis}</span>
</div>'''
    _rysuj(f'''<div class="wx wx-karta">
  <div class="wx-wiersz"><span class="wx-tytul">⚙️ Agregaty</span>
    <span class="wx-maly">kreska: limit {limit_pct}% [PROCEDURY_SIECIOWE.md §3.1]</span></div>
  {paski}
</div>''')


def sekcja_budzet(budzet: dict) -> None:
    """Budżet mocy: trzy kafelki (po jednym na poziom odcinania), każdy ze wskaźnikiem zajętości mocy agregatów."""
    moc, limit = budzet["moc_agregatow_kw"], budzet["limit_bezpieczny_kw"]
    limit_pct = round(100 * limit / moc) if moc > 0 else 0
    kreska = (f'<div style="position:absolute; left:{limit_pct}%; top:-3px; bottom:-3px; width:2px; background:currentColor;"></div>'
              if moc > 0 else "")
    kafelki = ""
    for pz in budzet["poziomy"]:
        kw = pz["kw_szczyt"]
        if moc > 0:
            wypelnienie, zajete = min(100.0, 100 * kw / moc), f"{100 * kw / moc:.0f}% mocy"
        else:  # oba agregaty nie działają: nie ma do czego liczyć procentu
            wypelnienie, zajete = 100.0, "brak mocy agregatów"
        if pz["miesci_w_limicie"]:
            kolor, opis = ZIELONY, "mieści się"
        elif pz["miesci_w_mocy"]:
            kolor, opis = ZOLTY, f"ponad limit {limit_pct}%"
        else:
            kolor, opis = CZERWONY, f"brakuje {kw - moc:.0f} kW"
        kafelki += (f'<div style="background:rgba(128,128,128,0.08); border-radius:8px; padding:12px;">'
                    f'<div class="wx-maly">{pz["nazwa"]}</div>'
                    f'<div style="font-size:24px; font-weight:600; line-height:1.3;">{kw:.0f} kW</div>'
                    f'<div style="position:relative; height:10px; background:rgba(128,128,128,0.2); border-radius:5px; margin:8px 0 6px;">'
                    f'<div style="width:{wypelnienie:.1f}%; height:100%; background:{kolor}; border-radius:5px;"></div>{kreska}</div>'
                    f'<div style="font-size:13px; font-weight:600; color:{kolor};">{zajete} · {opis}</div></div>')
    _rysuj(f'''<div class="wx wx-karta">
  <div class="wx-wiersz"><span class="wx-tytul">🔋 Budżet mocy</span>
    <span class="wx-maly">szczyt doby{f", kreska: limit {limit_pct}% [PROCEDURY_SIECIOWE.md §3.1]" if moc > 0 else ""}</span></div>
  <div class="wx-budzet">{kafelki}</div>
  <div class="wx-maly" style="padding-top:8px; border-top:1px solid rgba(128,128,128,0.2);">
    po poziomie „tylko życie” zostaje zapasu <b>{budzet["zapas_po_poziomie_1_kw"]:.0f} kW</b>:
    zmieścimy jeszcze sal operacyjnych: <b>{budzet["zmiescimy_sale"]}</b></div>
</div>''')


def sekcja_niepewnosc(risk: dict, s: dict) -> None:
    """Pasek: na ile godzin starczy paliwa (p10–p90 z Monte Carlo) na tle okna dostawy."""
    p10, p50, p90 = risk["czas_pracy_p10_p50_p90_h"]
    dostawa_min, dostawa_max = s["dostawa_paliwa_h"]
    skala = max(SKALA_H, p90, dostawa_max)  # prawy koniec osi w godzinach

    def x(godziny: float) -> float:
        """Godziny -> procent szerokości paska."""
        return max(0.0, min(100.0, 100 * godziny / skala))

    if p10 >= dostawa_max:
        kolor = ZIELONY  # nawet w pesymistycznym wariancie dotrwamy do najpóźniejszej dostawy
    elif p90 < dostawa_min:
        kolor = CZERWONY  # nawet w optymistycznym wariancie nie dotrwamy do najwcześniejszej dostawy
    else:
        kolor = ZOLTY  # zależy od tego, kiedy przyjedzie dostawa

    os_h = "".join(f"<span>{round(skala * i / 4):g}{' h' if i in (0, 4) else ''}</span>" for i in range(5))
    _rysuj(f'''<div class="wx wx-karta">
  <div class="wx-wiersz"><span class="wx-tytul">⏱️ Czy zdążymy przed dostawą?</span>
    <span class="wx-maly"><span class="wx-legenda" style="background:{kolor};"></span> paliwo &nbsp;
      <span class="wx-legenda" style="background:#AFA9EC;"></span> dostawa</span></div>
  <div style="position:relative; height:32px; margin-top:12px; border-radius:16px; background:rgba(128,128,128,0.15);">
    <div style="position:absolute; top:0; bottom:0; left:{x(dostawa_min):.1f}%; width:{max(1.0, x(dostawa_max) - x(dostawa_min)):.1f}%;
                background:#CECBF6; border:1px solid #AFA9EC; border-radius:16px;"></div>
    <div style="position:absolute; top:8px; height:16px; left:{x(p10):.1f}%; width:{max(1.0, x(p90) - x(p10)):.1f}%;
                background:{kolor}; border-radius:8px;"></div>
    <div style="position:absolute; top:3px; bottom:3px; left:{x(p50):.1f}%; width:3px; border-radius:2px; background:currentColor;"></div>
  </div>
  <div class="wx-maly" style="display:flex; justify-content:space-between; margin-top:3px;">{os_h}</div>
  <div class="wx-maly" style="margin-top:6px;">pesymistycznie <b>{h(p10)} h</b> · typowo <b>{h(p50)} h</b> ·
    optymistycznie <b>{h(p90)} h</b> · 10 000 losowań czasu dostawy i spalania (montecarlo.py)</div>
</div>''')


def kategoria_obwodu(c: dict) -> str:
    """Kolor klocka z danych obwodu: lekarz > do odcięcia (priorytet 3) > technika > życie."""
    if c["decyzja_lekarza"]:
        return "lekarz"
    if c["priorytet"] == 3:
        return "odciecie"
    if c.get("oddzial") == "technika":
        return "technika"
    return "zycie"


def sekcja_pietra(cfg: dict, plan: dict) -> None:
    """Przekrój szpitala: piętro = wiersz (najwyższe na górze), obwód = klocek o szerokości zależnej od kW."""
    numery = {c["id"]: i for i, c in enumerate(plan["odciac_bez_zgody_lekarza"], 1)}  # obwód -> numer kroku planu
    obwody = tools.all_circuits(cfg)  # NIE surowy YAML: all_circuits() zamienia True/False na "ON"/"OFF"

    legenda = "".join(f'<span><span class="wx-legenda" style="background:{k[2]};"></span> {k[0]}</span>'
                      for k in KATEGORIE.values())
    legenda += '<span><span class="wx-legenda" style="border:1px dashed rgba(128,128,128,0.8);"></span> wyłączony</span>'

    wiersze = ""
    for pietro in reversed(cfg["pietra"]):  # najwyższe piętro na górze, jak w budynku
        klocki = ""
        for c in obwody:
            if c["pietro"] != pietro["pietro"]:
                continue  # obwód z innego piętra: pomijamy
            nazwa = html.escape(c["nazwa"])
            opis = f'{c["kw"]} kW · {c["wylacznik"]}'
            if c["stan"] == "OFF":
                styl = f"background:transparent; border:1px dashed rgba(128,128,128,0.8); color:{SZARY_TEKST};"
                opis += " · OFF"
            else:
                _, tlo, ramka, tekst = KATEGORIE[kategoria_obwodu(c)]
                styl = f"background:{tlo}; border-color:{ramka}; color:{tekst};"
            numer = ""
            if c["id"] in numery and c["stan"] == "ON":
                numer = f'<span class="wx-numer">{numery[c["id"]]}</span>'
                styl += " padding-right:28px;"  # miejsce na czerwony numer kroku, żeby nie zasłaniał nazwy
            klocki += (f'<div class="wx-klocek" title="{nazwa} · {opis}" style="--kw:{c["kw"]}; {styl}">'
                       f'{numer}<b>{nazwa}</b><span>{opis}</span></div>')
        wiersze += f'''<div style="display:flex; gap:8px; align-items:stretch;">
  <div style="width:50px; display:flex; flex-direction:column; justify-content:center;">
    <span style="font-weight:700;">P{pietro["pietro"]}</span><span class="wx-maly">{pietro["rozdzielnia"]}</span></div>
  <div class="wx-klocki">{klocki}</div>
</div>'''

    _rysuj(f'''<div class="wx wx-karta">
  <div class="wx-wiersz" style="margin-bottom:10px;"><span class="wx-tytul">🏥 Rozdzielnie na piętrach</span>
    <span class="wx-maly" style="display:flex; gap:12px; flex-wrap:wrap; justify-content:flex-end;">{legenda}</span></div>
  <div style="display:flex; flex-direction:column; gap:8px;">{wiersze}
    <div style="height:6px; margin-left:58px; border-radius:3px; background:rgba(128,128,128,0.45);"></div></div>
</div>''')


def sekcja_plan(plan: dict, risk: dict, risk_po: dict, bilans_po: dict, cfg: dict) -> None:
    """Co zrobić teraz: kroki do rozdzielni, ile da ich wykonanie, pytania do lekarza."""
    obwody = {c["id"]: c for c in tools.all_circuits(cfg)}
    kroki = [obwody.get(k["id"], k) for k in plan["odciac_bez_zgody_lekarza"]]  # pełne dane: wyłącznik, rozdzielnia
    przed, po = risk["szansa_dotrwania_pct"], risk_po["szansa_dotrwania_pct"]

    if kroki:
        suma_kw = sum(k["kw"] for k in kroki) or 1
        pasek = "".join(f'<div title="{html.escape(k["nazwa"])}" style="width:{100 * k["kw"] / suma_kw:.1f}%; '
                        f'background:#85B7EB; border-right:3px solid rgba(0,0,0,0);"></div>' for k in kroki)
        pastylki = "".join(
            f'<span class="wx-krok" title="{html.escape(k.get("rozdzielnia", ""))}, wyłącznik {k.get("wylacznik", "?")}">'
            f'<i>{i}</i>{html.escape(k["nazwa"])} · {k.get("wylacznik", "?")} · −{k["kw"]} kW</span>'
            for i, k in enumerate(kroki, 1))
        zapas = bilans_po["limit_bezpieczny_kw"] - bilans_po["obciazenie_kw"]
        zapas_tekst = (f"zapas mocy {zapas:.0f} kW" if zapas >= 0
                       else f'<span style="color:{CZERWONY};">brak zapasu mocy: {zapas:.0f} kW</span>')
        po_planie = (f'🕐 po planie {h(risk_po["czas_pracy_p10_p50_p90_h"][1])} h · ⚡ {zapas_tekst} · '
                     f'po każdym kroku odczekaj 30 s i sprawdź agregat [PROCEDURY_SIECIOWE.md §4.1–4.2]')
        kroki_html = f'''<div style="display:flex; height:12px; border-radius:6px; overflow:hidden; margin:12px 0; gap:3px;">{pasek}</div>
  <div style="display:flex; flex-wrap:wrap; gap:8px;">{pastylki}</div>
  <div class="wx-maly" style="margin-top:10px;">{po_planie}</div>'''
    else:
        kroki_html = '<div class="wx-maly" style="margin-top:10px;">Brak odcięć bez zgody lekarza.</div>'

    lekarz_html = ""
    if plan["wymaga_decyzji_lekarza"]:
        pytania = "".join(f'<span class="wx-lekarz" title="{html.escape(p["pytanie"])}">❓ {html.escape(p["nazwa"])} · {p["kw"]} kW</span>'
                          for p in plan["wymaga_decyzji_lekarza"])
        lekarz_html = f'''<div style="margin-top:12px; padding:10px 12px; border-radius:10px; background:#FAEEDA; border:1px solid {ZOLTY};">
    <div style="color:#633806; font-weight:700;">🩺 Zapytaj lekarza <span style="font-weight:400; color:#854F0B;">· osobiście albo radiotelefonem</span></div>
    <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:8px;">{pytania}</div>
  </div>'''

    uwagi = [html.escape(plan["uwaga"])] if plan.get("uwaga") else []
    # Pola, które może dodać osoba od agenta. Pokazujemy je tylko wtedy, gdy są.
    dodatkowe = {"czas_pracy_h": "czas pracy po planie [h]", "szansa_dotrwania_pct": "szansa po planie [%]",
                 "nadwyzka_mocy_kw": "nadwyżka mocy [kW]"}
    uwagi += [f"{podpis}: {plan[pole]}" for pole, podpis in dodatkowe.items() if plan.get(pole) is not None]
    uwagi_html = "".join(
        f'<div class="wx-maly" style="margin-top:6px;{f" color:{CZERWONY}; font-weight:600;" if u.startswith("PILNE") else ""}">ⓘ {u}</div>'
        for u in uwagi)

    _rysuj(f'''<div class="wx wx-karta">
  <div class="wx-wiersz"><span class="wx-tytul">📋 Plan odciążenia</span>
    <span style="font-size:20px; font-weight:700;"><span style="color:{kolor_szansy(przed)};">{przed:.0f}%</span>
      → <span style="color:{kolor_szansy(po)};">{po:.0f}%</span>
      <span class="wx-maly" style="font-weight:400;">szansa dotrwania</span></span></div>
  {kroki_html}
  {lekarz_html}
  {uwagi_html}
</div>''')


def sekcja_czarna_skrzynka() -> list[dict]:
    """Ostatnie kroki agenta i symulatora, najnowsze na górze. Zwraca starsze wpisy (te pod „Pokaż starsze”)."""
    wpisy = wczytaj_czarna_skrzynke()
    przyklad = not wpisy  # brak prawdziwych wpisów: pokazujemy przykład, żeby karta nie była pusta
    if przyklad:
        wpisy = WPISY_PRZYKLADOWE
    podpis = "przykładowe zdarzenia (demo)" if przyklad else f"{len(wpisy)} ostatnich wpisów"
    naglowek = (f'<div class="wx-wiersz" style="margin-bottom:4px;"><span class="wx-tytul">🗃️ Czarna skrzynka</span>'
                f'<span class="wx-maly">{podpis}</span></div>')
    widoczne = "".join(html_zdarzenia(w) for w in wpisy[:WIDOCZNE_WPISY])
    _rysuj(f'<div class="wx wx-karta">{naglowek}{widoczne}</div>')
    return wpisy[WIDOCZNE_WPISY:]  # starsze wpisy rysuje panel_na_zywo pod „Pokaż starsze”, już po głównej ramce


# === 4. PANEL NA ŻYWO: fragment, który sam przelicza się co ODSWIEZANIE_S sekund ===

@st.fragment(run_every=ODSWIEZANIE_S)
def panel_na_zywo() -> None:
    """Czyta wszystkie dane naraz, składa sekcje w jedną ramkę HTML i rysuje ją naraz.

    Jedna ramka zamiast kilkunastu: Streamlit podmienia elementy po kolei, więc gdy zmieniała się liczba sekcji
    (np. pojawiał się pasek alarmu), strona na chwilę robiła się krótsza i przewinięcie skakało. Teraz zmiana jest atomowa.
    Błąd odczytu -> szary napis pod tym, co udało się złożyć, zamiast czerwonego błędu.
    """
    podepnij_scenariusz()  # fragment co 2 s biegnie sam, bez reszty strony
    st.session_state[BUFOR] = []
    starsze: list[dict] = []
    blad = None
    try:
        cfg = tools.load_config()
        s = tools.get_status()
        risk = tools.risk_until_delivery()
        plan = tools.propose_shedding()
        plan_ids = [c["id"] for c in plan["odciac_bez_zgody_lekarza"]]
        risk_po = tools.risk_until_delivery(plan_ids)
        bilans_po = tools.calc_balance(plan_ids)
        budzet = tools.power_budget()

        sekcja_naglowek()
        sekcja_alarm(s, cfg, risk, plan, risk_po)
        sekcja_liczby(s, risk, cfg)
        sekcja_budzet(budzet)
        sekcja_niepewnosc(risk, s)
        sekcja_pietra(cfg, plan)
        sekcja_plan(plan, risk, risk_po, bilans_po, cfg)
        starsze = sekcja_czarna_skrzynka()
    except Exception as e:
        blad = e
    if st.session_state[BUFOR]:
        st.html(f'<div class="wx-panel">{"".join(st.session_state[BUFOR])}</div>')  # cały panel jednym elementem
    if starsze:
        with st.expander(f"Pokaż starsze ({len(starsze)})"):
            st.html(f'<div class="wx-panel"><div class="wx">{"".join(html_zdarzenia(w) for w in starsze)}</div></div>')
    if blad is not None:
        st.caption(f"⏳ Odczyt danych w trakcie zapisu, ponowię za {ODSWIEZANIE_S} s. ({type(blad).__name__}: {blad})")

# === 5. START: kolejność rysowania strony ===

podepnij_scenariusz()
sidebar_suwaki()
panel_na_zywo()
