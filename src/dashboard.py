"""Panel „co jeśli” (Streamlit): suwaki zmieniają scenariusz symulatora, wyniki liczą narzędzia z tools.py.

Suwaki NIE uruchamiają modelu językowego — tylko obliczenia (milisekundy CPU). LLM działa na żądanie w IDE.
Uruchom:  .venv/bin/streamlit run src/dashboard.py          (macOS/Linux)
          .venv/Scripts/streamlit.exe run src/dashboard.py   (Windows)
"""
import json

import streamlit as st

import tools

st.set_page_config(page_title="Wyspa Energetyczna", layout="wide")
st.title("Wyspa Energetyczna — zasilanie awaryjne szpitala")

sc = tools.read_scenario()
with st.sidebar:
    st.header("Scenariusz")
    new = {
        "paliwo_l": st.slider("Paliwo w zbiorniku [l]", 0, 4000, int(sc["paliwo_l"]), 50),
        "pacjenci_OIOM": st.slider("Dodatkowi pacjenci OIOM", 0, 10, int(sc["pacjenci_OIOM"])),
        "pacjenci_SOR": st.slider("Dodatkowi pacjenci SOR", 0, 40, int(sc["pacjenci_SOR"])),
        "sale_blok": st.slider("Uruchomione sale operacyjne (pilne)", 0, 4, int(sc["sale_blok"])),
        "agregat_B_sprawny": int(st.toggle("Agregat B sprawny", bool(sc["agregat_B_sprawny"]))),
    }
    lo, hi = st.slider("Dostawa paliwa za [h]", 0.0, 48.0, (float(sc["dostawa_min_h"]), float(sc["dostawa_max_h"])), 0.5)
    new.update(dostawa_min_h=lo, dostawa_max_h=hi)
    if any(float(new[k]) != float(sc[k]) for k in new):
        tools.write_scenario(**new)
        st.rerun()

s = tools.get_status()
risk = tools.risk_until_delivery()
plan = tools.propose_shedding()
plan_ids = [c["id"] for c in plan["odciac_bez_zgody_lekarza"]]
risk_after = tools.risk_until_delivery(plan_ids)

if s["uwaga"]:
    st.error(s["uwaga"])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Zostało paliwa na", f"{s['czas_do_konca_paliwa_h']} h",
          help="Krótszy z: czas do końca paliwa, czas do przeciążenia agregatów. "
               f"Teraz ogranicza: {s['czas_ogranicza']}.")
c2.metric("Obciążenie teraz", f"{s['obciazenie_teraz_kw']} kW",
          help=f"Suma mocy włączonych obwodów i pacjentów: {s['obciazenie_calkowite_kw']} kW, "
               "przemnożona przez profil dobowy (w nocy szpital bierze mniej). "
               f"Moc pracujących agregatów: {s['moc_agregatow_kw']} kW.")
c3.metric("Szansa dotrwania do dostawy", f"{risk['szansa_dotrwania_pct']}%")
c4.metric("…po odcięciach priorytetu 3", f"{risk_after['szansa_dotrwania_pct']}%",
          delta=f"{risk_after['szansa_dotrwania_pct'] - risk['szansa_dotrwania_pct']:+.1f} pp")

st.subheader("Agregaty")
st.dataframe(s["agregaty"], width="stretch")

st.subheader("Piętra")
cfg = tools.load_config()
cols = st.columns(len(cfg["pietra"]))
for col, floor in zip(cols, cfg["pietra"]):
    col.markdown(f"**Piętro {floor['pietro']} ({floor['rozdzielnia']})**")
    for c in tools.all_circuits(cfg):
        if c["pietro"] != floor["pietro"]:
            continue
        icon = "🟢" if c["stan"] == "ON" else ("🟠" if c["decyzja_lekarza"] else "⚫")
        col.write(f"{icon} {c['nazwa']} — {c['kw']} kW")

st.subheader("Proponowany plan (narzędzie propose_shedding)")
st.write(plan["checklista_rozdzielnia"] or "Brak odcięć — bilans się domyka.")
if plan["wymaga_decyzji_lekarza"]:
    st.warning("Wymaga decyzji lekarza: " + ", ".join(c["nazwa"] for c in plan["wymaga_decyzji_lekarza"]))

with st.expander("Czarna skrzynka (ostatnie 20 wpisów)"):
    if tools.BLACKBOX.exists():
        for line in tools.BLACKBOX.read_text(encoding="utf-8").splitlines()[-20:][::-1]:
            st.code(json.dumps(json.loads(line), ensure_ascii=False)[:400])
