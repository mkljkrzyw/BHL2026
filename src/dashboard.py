"""Panel na żywo (Streamlit): „tablica odlotów” obok okna Air.

Co 2 s czyta te same pliki co agent (grid_config.yaml, telemetry.db, blackbox.jsonl) i pokazuje stan szpitala.
Nie używa modelu AI (decyzja D11): wszystkie liczby liczy tools.py.
Jedyny zapis: suwaki „co jeśli” -> tools.write_scenario(), i tylko po ruchu człowieka.

Uruchom:  .venv/bin/streamlit run src/dashboard.py          (macOS/Linux)
          .venv/Scripts/streamlit.exe run src/dashboard.py   (Windows)
"""
import html
import json
from datetime import datetime

import streamlit as st

import tools

ODSWIEZANIE_S = 2  # co ile sekund panel sam czyta pliki od nowa

# Kolory w zapisie HEX (#RRGGBB: ile czerwonego, zielonego i niebieskiego)
ZIELONY = "#2e7d32"       # obwód włączony (ON)
SZARY = "#616161"         # obwód wyłączony (OFF)
POMARANCZOWY = "#ff9800"  # ramka: obwód lekarski
CZERWONY = "#c62828"      # ostrzeżenie
NEUTRALNY = "#37474f"     # zwykła duża liczba, bez ostrzeżenia

st.set_page_config(page_title="Wyspa Energetyczna", layout="wide", initial_sidebar_state="collapsed")
st.title("Wyspa Energetyczna — zasilanie awaryjne szpitala")


# === 1. KAFELKI: kolorowe prostokąty (etap 1) ===

def kafelek(tekst: str, tlo: str, ramka: str | None = None) -> str:
    """Zwraca HTML jednego kolorowego prostokąta. Na ekran wstawia go dopiero st.markdown(..., unsafe_allow_html=True)."""
    kolor_ramki = ramka or tlo  # bez ramki: ramka w kolorze tła, żeby wszystkie kafelki miały ten sam rozmiar
    return (f'<div style="background:{tlo}; border:4px solid {kolor_ramki}; border-radius:8px; '
            f'color:white; padding:8px 12px; margin:4px 0; line-height:1.2;">{tekst}</div>')
# === 2. SUWAKI „CO JEŚLI”: sidebar, poza odświeżaniem (etap 2) ===

# Zwykłe suwaki: klucz w telemetry.db -> (podpis, minimum, maksimum, krok)
SUWAKI = {
    "paliwo_l": ("Paliwo w zbiorniku [l]", 0, 4000, 50),
    "pacjenci_OIOM": ("Dodatkowi pacjenci OIOM", 0, 10, 1),
    "pacjenci_SOR": ("Dodatkowi pacjenci SOR", 0, 40, 1),
    "sale_blok": ("Uruchomione sale operacyjne (pilne)", 0, 4, 1),
}


def wczytaj_suwaki(sc: dict) -> None:
    """Wpisuje do suwaków aktualne wartości z bazy. Wołana przed narysowaniem suwaków, więc niczego nie zapisuje."""
    for klucz, (_, minimum, maksimum, _) in SUWAKI.items():
        st.session_state[klucz] = min(max(int(round(sc[klucz])), minimum), maksimum)
    st.session_state["agregat_B_sprawny"] = bool(sc["agregat_B_sprawny"])
    st.session_state["dostawa"] = (min(float(sc["dostawa_min_h"]), 48.0), min(float(sc["dostawa_max_h"]), 48.0))


def zapisz_suwak(klucz: str) -> None:
    """Streamlit woła ją TYLKO wtedy, gdy człowiek ruszył suwak `klucz`. Zapisuje do bazy tylko tę jedną wartość."""
    wartosc = st.session_state[klucz]
    if klucz == "dostawa":  # suwak z dwoma uchwytami: (od, do)
        tools.write_scenario(dostawa_min_h=wartosc[0], dostawa_max_h=wartosc[1])
    else:
        tools.write_scenario(**{klucz: wartosc})


def sidebar_suwaki() -> None:
    """Rysuje suwaki w sidebarze. Zapisuje do bazy tylko po ruchu człowieka."""
    wczytaj_suwaki(tools.read_scenario())
    with st.sidebar:
        st.header("Co jeśli?")
        for klucz, (podpis, minimum, maksimum, krok) in SUWAKI.items():
            st.slider(podpis, minimum, maksimum, step=krok, key=klucz, on_change=zapisz_suwak, args=(klucz,))
        st.toggle("Agregat B sprawny", key="agregat_B_sprawny", on_change=zapisz_suwak, args=("agregat_B_sprawny",))
        st.slider("Dostawa paliwa za [h]", 0.0, 48.0, step=0.5, key="dostawa", on_change=zapisz_suwak, args=("dostawa",))
        st.caption("Suwaki pokazują stan z chwili ostatniego ruchu. Aktualne liczby są na panelu.")


# === 3. CZARNA SKRZYNKA: odczyt pliku i zamiana wpisów na zdania (etap 4) ===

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


def opisz_zdarzenie(wpis: dict) -> str:
    """Zamienia jeden wpis czarnej skrzynki na zdanie: ikona, godzina, opis."""
    godzina = str(wpis.get("czas", ""))[11:19]  # "2026-12-06T02:12:21" -> "02:12:21"
    rodzaj = wpis.get("zdarzenie")
    tekst = str(wpis.get("tekst", ""))
    if len(tekst) > MAX_ZNAKOW:
        tekst = tekst[:MAX_ZNAKOW] + "…"
    obwody = ", ".join(wpis.get("obwody", []))

    if rodzaj == "wiadomosc_operatora":
        ikona, opis = "🧑", f"Operator: „{tekst}”"
    elif rodzaj == "odpowiedz_agenta":
        ikona, opis = "🤖", f"Agent: „{tekst}”"
    elif rodzaj == "narzedzie":
        ikona, opis = "🔧", "Agent " + opisz_narzedzie(str(wpis.get("nazwa", "?")), wpis.get("wynik"))
    elif rodzaj == "zmiana_stanu_rozdzielni":
        czynnosc = "wyłączono" if wpis.get("stan") == "OFF" else "włączono"
        ikona, opis = "⚡", f"Rozdzielnia: {czynnosc} {obwody} (powód: {wpis.get('powod') or 'nie podano'})"
    elif rodzaj == "odrzucono_zmiane":
        ikona, opis = "✋", f"Operator odrzucił zapis: {obwody} → {wpis.get('stan', '?')}"
    elif rodzaj == "zdarzenie_symulatora":
        nazwa = wpis.get("nazwa", "?")
        ikona, opis = "🎬", f"Symulator: {NAZWY_ZDARZEN_SYMULATORA.get(nazwa, nazwa)}"
    else:  # nowy typ zdarzenia, którego jeszcze nie znamy
        ikona, opis = "•", f"Zdarzenie: {rodzaj}"
    return f"{ikona} {godzina} {opis}"
# === 4. SEKCJE EKRANU: każda rysuje jedną część strony ===

def sekcja_liczby(s: dict, risk: dict, cfg: dict) -> None:
    """Pasek dużych liczb: paliwo, szansa, agregaty, dostawa. Czerwone tło = ostrzeżenie."""
    dostawa_min, dostawa_max = s["dostawa_paliwa_h"]
    godziny = s["czas_do_konca_paliwa_h"]
    limit_pct = cfg["szpital"]["bezpieczne_obciazenie_agregatu_pct"]  # 80% wg PROCEDURY_SIECIOWE.md §3.1
    za_malo_paliwa = godziny < dostawa_max  # nie dotrwamy do najpóźniejszej możliwej dostawy

    # Lista kafelków do pokazania: (podpis, wartość, czy_ostrzezenie)
    liczby = [
        ("Paliwa starczy na", f"{godziny:.1f} h", za_malo_paliwa),
        ("Szansa dotrwania do dostawy", f"{risk['szansa_dotrwania_pct']:.0f}%", za_malo_paliwa),
    ]
    for g in s["agregaty"]:
        liczby.append((f"Obciążenie agregatu {g['id']}", f"{g['obciazenie_pct']:.0f}%", g["obciazenie_pct"] > limit_pct))
    if not s["agregaty"]:
        liczby.append(("Agregaty", "żaden nie pracuje", True))
    liczby.append(("Paliwo w zbiorniku", f"{s['paliwo_l']:.0f} l", False))
    liczby.append(("Dostawa paliwa za", f"{dostawa_min:g}–{dostawa_max:g} h", False))

    alarm = s.get("alarm")  # to pole może dodać osoba od agenta; dopóki go nie ma, nic nie pokazujemy
    if alarm:
        st.markdown(kafelek(f"⚠️ {alarm}", CZERWONY), unsafe_allow_html=True)

    # Rysujemy po 3 kafelki w rzędzie
    for i in range(0, len(liczby), 3):
        kolumny = st.columns(3)
        for kolumna, (podpis, wartosc, ostrzezenie) in zip(kolumny, liczby[i:i + 3]):
            tlo = CZERWONY if ostrzezenie else NEUTRALNY
            tekst = (f'<div style="font-size:0.9rem; opacity:0.85;">{podpis}</div>'
                     f'<div style="font-size:2.2rem; font-weight:700;">{wartosc}</div>')
            kolumna.markdown(kafelek(tekst, tlo), unsafe_allow_html=True)


def sekcja_pietra(cfg: dict) -> None:
    """Schemat pięter: kolumna na piętro, kafelek na obwód. Tło = stan, pomarańczowa ramka = obwód lekarski."""
    st.subheader("Rozdzielnie na piętrach")
    st.caption("🟩 włączony · ⬛ wyłączony · 🟧 ramka: odciąć można tylko za zgodą lekarza")
    obwody = tools.all_circuits(cfg)  # NIE surowy YAML: all_circuits() zamienia True/False na "ON"/"OFF"
    kolumny = st.columns(len(cfg["pietra"]))
    for kolumna, pietro in zip(kolumny, cfg["pietra"]):
        kolumna.markdown(f"**Piętro {pietro['pietro']}** ({pietro['rozdzielnia']})")
        for c in obwody:
            if c["pietro"] != pietro["pietro"]:
                continue  # obwód z innego piętra: pomijamy
            tlo = ZIELONY if c["stan"] == "ON" else SZARY
            ramka = POMARANCZOWY if c["decyzja_lekarza"] else None
            tekst = (f'<div style="font-size:0.95rem; font-weight:600;">{c["nazwa"]}</div>'
                     f'<div style="font-size:0.8rem; opacity:0.85;">{c["kw"]} kW · {c["wylacznik"]} · {c["stan"]}</div>')
            kolumna.markdown(kafelek(tekst, tlo, ramka), unsafe_allow_html=True)


def sekcja_czarna_skrzynka() -> None:
    """Ostatnie kroki agenta i symulatora jako zdania, najnowsze na górze."""
    st.subheader("Czarna skrzynka: ostatnie kroki")
    wpisy = wczytaj_czarna_skrzynke()
    if not wpisy:
        st.caption("Brak zdarzeń.")
        return
    # html.escape: tekst operatora traktujemy jako zwykły tekst, nie jako kod HTML
    linie = "".join(f'<div style="padding:3px 0;">{html.escape(opisz_zdarzenie(w))}</div>' for w in wpisy)
    st.html(f'<div style="font-size:1rem; line-height:1.35;">{linie}</div>')


def sekcja_plan(plan: dict, risk: dict, risk_po: dict) -> None:
    """Co zrobić teraz: checklista do rozdzielni, ile da jej wykonanie, pytania do lekarza."""
    st.subheader("Proponowany plan")
    checklista = plan["checklista_rozdzielnia"]
    if checklista:
        przed, po = risk["szansa_dotrwania_pct"], risk_po["szansa_dotrwania_pct"]
        st.markdown(f"Po wykonaniu checklisty szansa dotrwania do dostawy: **{przed:.0f}% → {po:.0f}%**")
        kroki = "".join(f'<div style="padding:3px 0;">☐ {html.escape(krok)}</div>' for krok in checklista)
        st.html(f'<div style="font-size:0.95rem; line-height:1.35;">{kroki}</div>')
    else:
        st.markdown("Brak odcięć bez zgody lekarza.")

    for pytanie in plan["wymaga_decyzji_lekarza"]:  # pomarańczowa ramka, jak na schemacie pięter
        st.markdown(kafelek(f"🩺 Pytanie do lekarza: {html.escape(pytanie['pytanie'])}", NEUTRALNY, POMARANCZOWY),
                    unsafe_allow_html=True)
    if plan.get("uwaga"):
        st.caption(plan["uwaga"])

    # Pola, które może dodać osoba od agenta. Pokazujemy je tylko wtedy, gdy są.
    dodatkowe = {"czas_pracy_h": "czas pracy po planie [h]", "szansa_dotrwania_pct": "szansa po planie [%]",
                 "nadwyzka_mocy_kw": "nadwyżka mocy [kW]"}
    znalezione = [f"{podpis}: {plan[pole]}" for pole, podpis in dodatkowe.items() if plan.get(pole) is not None]
    if znalezione:
        st.caption("Z planu: " + " · ".join(znalezione))


def sekcja_niepewnosc(risk: dict, s: dict) -> None:
    """Pasek: na ile godzin starczy paliwa (p10–p90 z Monte Carlo) na tle okna dostawy."""
    p10, p50, p90 = risk["czas_pracy_p10_p50_p90_h"]
    dostawa_min, dostawa_max = s["dostawa_paliwa_h"]
    skala = max(p90, dostawa_max, 1.0) * 1.1  # prawy koniec osi w godzinach (z zapasem 10%)

    if p10 >= dostawa_max:
        kolor = ZIELONY  # nawet w pesymistycznym wariancie dotrwamy do najpóźniejszej dostawy
    elif p90 < dostawa_min:
        kolor = CZERWONY  # nawet w optymistycznym wariancie nie dotrwamy do najwcześniejszej dostawy
    else:
        kolor = "#f9a825"  # żółty: zależy od tego, kiedy przyjedzie dostawa

    st.subheader("Czy zdążymy przed dostawą?")
    st.html(f'''
<div style="position:relative; height:46px; background:#263238; border-radius:6px;">
  <div style="position:absolute; left:{100 * dostawa_min / skala:.1f}%; width:{100 * (dostawa_max - dostawa_min) / skala:.1f}%;
              top:0; bottom:0; background:rgba(255,255,255,0.22);"></div>
  <div style="position:absolute; left:{100 * p10 / skala:.1f}%; width:{100 * (p90 - p10) / skala:.1f}%;
              top:14px; height:18px; background:{kolor}; border-radius:4px;"></div>
  <div style="position:absolute; left:{100 * p50 / skala:.1f}%; top:6px; height:34px; width:3px; background:white;"></div>
</div>
<div style="font-size:0.9rem; margin-top:6px;">
  Paliwa starczy na: pesymistycznie <b>{p10} h</b> · typowo <b>{p50} h</b> · optymistycznie <b>{p90} h</b>
  &nbsp;|&nbsp; jasne pole: dostawa za {dostawa_min:g}–{dostawa_max:g} h
</div>''')
    st.caption("Kolorowy pasek: 10 000 losowań czasu dostawy i spalania (montecarlo.py). Biała kreska: wynik typowy.")


# === 5. PANEL NA ŻYWO: fragment, który sam przelicza się co ODSWIEZANIE_S sekund ===

@st.fragment(run_every=ODSWIEZANIE_S)
def panel_na_zywo() -> None:
    """Czyta wszystkie dane naraz, a potem rysuje sekcje. Błąd odczytu -> szary napis zamiast czerwonego błędu."""
    try:
        cfg = tools.load_config()
        s = tools.get_status()
        risk = tools.risk_until_delivery()
        plan = tools.propose_shedding()
        plan_ids = [c["id"] for c in plan["odciac_bez_zgody_lekarza"]]
        risk_po = tools.risk_until_delivery(plan_ids)

        st.caption(f"Odświeżono {datetime.now():%H:%M:%S}")
        sekcja_liczby(s, risk, cfg)
        sekcja_pietra(cfg)
        sekcja_czarna_skrzynka()
        sekcja_plan(plan, risk, risk_po)
        sekcja_niepewnosc(risk, s)
    except Exception as e:
        st.caption(f"⏳ Odczyt danych w trakcie zapisu, ponowię za {ODSWIEZANIE_S} s. ({type(e).__name__}: {e})")

# === 6. START: kolejność rysowania strony ===

sidebar_suwaki()
panel_na_zywo()