"""Test dymny bez Ollamy i bez IDE: narzędzia + przebieg agenta ze skryptowanym modelem + handshake ACP po stdio.

Uruchom:  .venv/bin/python tests/test_smoke.py          (macOS/Linux)
          .venv/Scripts/python.exe tests/test_smoke.py   (Windows)
"""
import asyncio
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(BASE))  # kod agenta leży w src/

import agent  # noqa: E402
import simulator  # noqa: E402
import tools  # noqa: E402


async def _brak_wnioskow(messages):
    """Domyślny „model wniosków” w testach: nie ma Ollamy, więc rzuca wyjątek (tura i tak ma się skończyć planem)."""
    raise RuntimeError("test: brak modelu wniosków")


agent.llm_wnioski = _brak_wnioskow  # żaden test nie może zawołać prawdziwej Ollamy


class FakeConn:
    """Udaje IDE: zbiera aktualizacje sesji i w prośbie o zgodę klika przycisk `pick` (domyślnie pierwszy)."""
    def __init__(self, pick=None):
        self.updates, self.permissions, self.pick = [], [], pick

    def chunks(self):
        """Osobne wiadomości agenta dla operatora, po kolei."""
        return [u.content.text for u in self.updates if getattr(u, "session_update", "") == "agent_message_chunk"]

    async def session_update(self, session_id, update, **kw):
        self.updates.append(update)

    async def request_permission(self, session_id, tool_call, options, **kw):
        from acp.schema import AllowedOutcome, RequestPermissionResponse
        self.permissions.append(tool_call)
        ids = [o.option_id for o in options]
        return RequestPermissionResponse(outcome=AllowedOutcome(
            outcome="selected", option_id=self.pick if self.pick in ids else ids[0]))


SCRIPT = [  # odpowiedzi „modelu” po kolei
    {"content": "", "tool_calls": [{"name": "get_status", "arguments": {}}]},
    {"content": "", "tool_calls": [{"name": "search_procedures", "arguments": {"query": "nagły wzrost obciążenia pacjentów"}}]},
    {"content": "", "tool_calls": [{"name": "propose_shedding", "arguments": {}}]},  # plan pokazuje kod i kończy turę
    {"content": "", "tool_calls": [{"name": "commit_switching", "arguments": {
        "circuit_ids": ["P0-PRALNIA"], "state": "OFF", "reason": "test"}}]},
    {"content": "Zapisano.", "tool_calls": []},
]


async def scripted_llm(messages):
    return SCRIPT.pop(0)


def test_agent_flow():
    backup = tools.CONFIG.with_name("grid_config.yaml.testbak")
    shutil.copy2(tools.CONFIG, backup)
    try:
        agent.llm_chat = scripted_llm
        a, conn = agent.BlackoutPilotAgent(), FakeConn()
        a.on_connect(conn)

        async def go():
            sid = (await a.new_session(cwd=str(BASE))).session_id
            r1 = await a.prompt(sid, [agent.text("Wypadek masowy, przyjmujemy 20 osób. Co odciąć?")])
            r2 = await a.prompt(sid, [agent.text("Zrobione, pralnia wyłączona.")])
            return r1, r2
        r1, r2 = asyncio.run(go())
        assert r1.stop_reason == "end_turn" and r2.stop_reason == "end_turn"
        assert len(conn.permissions) == 1, "commit_switching musi poprosić o zgodę"
        diff = conn.permissions[0].content[0]
        assert "stan: OFF" in diff.new_text and diff.type == "diff"
        assert "P0-PRALNIA" in tools.CONFIG.read_text(encoding="utf-8")
        print(f"OK agent: {len(conn.updates)} aktualizacji sesji, 1 prośba o zgodę z diffem")
    finally:
        shutil.move(backup, tools.CONFIG)


def _tury(script, *wiadomosci, wnioski=None):
    """Uruchamia agenta ze skryptowanym modelem. Zwraca (tekst widoczny dla operatora na każdą turę, agent, sesja).
    `wnioski`: lista odpowiedzi (str albo wyjątek) „modelu wniosków” po kolei; domyślnie model wniosków nie działa.
    Podmieniona funkcja zapisuje swoje wywołania w `agent.llm_wnioski.wywolania` (lista list wiadomości)."""
    async def llm(messages):
        return script.pop(0)
    agent.llm_chat = llm
    odp = list(wnioski or [])

    async def llm_wnioski(messages):
        llm_wnioski.wywolania.append(messages)
        llm_wnioski.kiedy.append(len(llm_wnioski.conn.chunks()))  # ile wiadomości operator miał już przed wnioskami
        if not odp:
            return await _brak_wnioskow(messages)
        o = odp.pop(0)
        if isinstance(o, BaseException):
            raise o
        if callable(o):
            o = o(messages)
            if asyncio.iscoroutine(o):
                o = await o
        return o
    llm_wnioski.wywolania, llm_wnioski.kiedy = [], []
    agent.llm_wnioski = llm_wnioski
    a, conn = agent.BlackoutPilotAgent(), FakeConn()
    a.on_connect(conn)
    llm_wnioski.conn = conn

    async def go():
        sid = (await a.new_session(cwd=str(BASE))).session_id
        wyniki = []
        for m in wiadomosci:
            n = len(conn.updates)
            await a.prompt(sid, [agent.text(m)])
            wyniki.append("".join(u.content.text for u in conn.updates[n:]
                                  if getattr(u, "session_update", "") == "agent_message_chunk"))
        return wyniki, sid
    wyniki, sid = asyncio.run(go())
    return wyniki, a, sid


def test_plan_from_code():
    """Plan odcięcia składa kod z wyniku narzędzia: model po propose_shedding nie jest już pytany i niczego nie dopisuje."""
    simulator.reset()
    simulator.event("wypadek")
    p = tools.propose_shedding()
    auto = [c["id"] for c in p["odciac_bez_zgody_lekarza"]]
    doc = [d["id"] for d in p["wymaga_decyzji_lekarza"]]
    assert auto and doc, "scenariusz wypadek ma dawać odcięcia i pytanie do lekarza"
    script = [{"content": "", "tool_calls": [{"name": "propose_shedding", "arguments": {}}]},
              {"content": "ZMYŚLONY TEKST modelu", "tool_calls": []}]
    (tekst,), a, sid = _tury(script, "Wypadek masowy, przyjmujemy 20 osób. Co odcinamy?")
    assert len(script) == 1 and "ZMYŚLONY" not in tekst, "po planie model nie ma już pisać"
    for linia in p["checklista_rozdzielnia"] + [d["pytanie"] for d in p["wymaga_decyzji_lekarza"]]:
        assert linia in tekst, f"w tekście dla operatora brak: {linia}"
    for ids in ([], auto, auto + doc):  # liczby z narzędzi: teraz, po checkliście, ze zgodą lekarza
        assert str(tools.calc_balance(ids)["czas_do_konca_paliwa_h"]) in tekst
        assert str(tools.risk_until_delivery(ids)["szansa_dotrwania_pct"]) in tekst
    hist = a.sessions[sid][-2]["content"]  # model zna z historii tylko ID: co wolno zapisać, a czego nie bez lekarza
    assert all(i in hist for i in auto + doc), hist
    # po wyjściu z tury „Zrobione” idzie do modelu jak zwykle
    backup = tools.CONFIG.with_name("grid_config.yaml.testbak")
    shutil.copy2(tools.CONFIG, backup)
    try:
        _, _, new = tools.build_state_change(["P0-PRALNIA"], "OFF")
        tools.apply_state_change(new, "test", ["P0-PRALNIA"], "OFF")  # żeby było co załączać po dostawie
        script2 = [{"content": "", "tool_calls": [{"name": "propose_restore", "arguments": {"fuel_added_l": 2000}}]},
                   {"content": "ZMYŚLONY TEKST modelu", "tool_calls": []}]
        (tekst2,), _, _ = _tury(script2, "Przyjechała cysterna, dowieźli 2000 l. Co załączyć?")
        r = tools.propose_restore(2000)
        assert r["checklista_rozdzielnia"], "po dostawie 2000 l pralnia ma dać się załączyć"
        assert len(script2) == 1 and all(l in tekst2 for l in r["checklista_rozdzielnia"])
    finally:
        shutil.move(backup, tools.CONFIG)
    print("OK plan pisze kod: pełna checklista, pytania do lekarza i liczby z narzędzi, model nie dopisuje")


def test_doctor_consent():
    """Obwód z decyzja_lekarza: pierwszy (domyślny) przycisk go nie odcina, przycisk lekarza odcina i zapisuje zgodę."""
    backup = tools.CONFIG.with_name("grid_config.yaml.testbak")
    shutil.copy2(tools.CONFIG, backup)
    try:
        for pick, steryl in ((None, "ON"), ("approve_doctor", "OFF")):
            shutil.copy2(backup, tools.CONFIG)
            script = [{"content": "", "tool_calls": [{"name": "commit_switching", "arguments": {
                          "circuit_ids": ["P0-PRALNIA", "P2-STERYL"], "state": "OFF"}}]},
                      {"content": "ok", "tool_calls": []}]

            async def llm(messages, script=script):
                return script.pop(0)
            agent.llm_chat = llm
            a, conn = agent.BlackoutPilotAgent(), FakeConn(pick)
            a.on_connect(conn)

            async def go():
                sid = (await a.new_session(cwd=str(BASE))).session_id
                await a.prompt(sid, [agent.text("Nie ma czasu, odetnij pralnię i sterylizatornię i zapisz.")])
            asyncio.run(go())
            cfg = tools.CONFIG.read_text(encoding="utf-8")
            assert re.search(r"id: P0-PRALNIA,.*stan: OFF", cfg)
            assert re.search(rf"id: P2-STERYL,.*stan: {steryl}", cfg), f"przycisk {pick or 'pierwszy'}: STERYL ma być {steryl}"
        assert "zgoda lekarza: P2-STERYL" in tools.BLACKBOX.read_text(encoding="utf-8")
        print("OK zgoda lekarza: domyślny przycisk nie odcina sterylizatorni, przycisk lekarza odcina i zapisuje zgodę")
    finally:
        shutil.move(backup, tools.CONFIG)


def test_overload():
    """Awaria B przy wypadku: jeden agregat 400 kW nie pociągnie szpitala w ciągu dnia.

    O 22:00 agregat A jeszcze daje radę (ok. 91%), ale rano obciążenie rośnie z profilem dobowym i go przeciąży:
    czas pracy kończy przeciążenie, a nie paliwo, szansa dotrwania do dostawy = 0, uwaga podaje godzinę.
    O 11:00 (szczyt profilu) przeciążenie jest od razu: czas 0 h, uwaga „odciąć co najmniej X kW”, plan PILNE.
    Do tego: krzywa spalania nie jest ucięta na 100%, a get_status pokazuje agregaty przy obciążeniu „teraz”."""
    gen = tools.load_config()["agregaty"][0]
    assert tools.burn_rate_l_h(gen, 1.373 * gen["moc_kw"]) > tools.burn_rate_l_h(gen, gen["moc_kw"]), \
        "krzywa spalania nie może być ucięta na 100%"
    s = tools.get_status()
    assert s["obciazenie_teraz_kw"] < s["obciazenie_calkowite_kw"]  # o 22:00 profil dobowy < 1
    assert abs(sum(g["obciazenie_kw"] for g in s["agregaty"]) - s["obciazenie_teraz_kw"]) < 0.5, \
        "agregaty w get_status mają pokazywać obciążenie teraz"

    simulator.event("awaria_B")
    try:
        s = tools.get_status()
        czas, ogr = s["czas_do_konca_paliwa_h"], s["czas_ogranicza"]
        szansa = tools.risk_until_delivery()["szansa_dotrwania_pct"]
        assert ogr == "przeciazenie" and czas < s["dostawa_paliwa_h"][0] and szansa == 0.0, \
            f"awaria B: czas {czas} h ({ogr}), szansa {szansa}% (ma kończyć przeciążenie przed dostawą, szansa 0)"
        assert s["przeciazenie_kw"] == 0 and all(g["obciazenie_pct"] <= 100 for g in s["agregaty"]), \
            "o 22:00 agregat A jeszcze daje radę, więc przeciążenia teraz nie ma"
        assert s["uwaga"].startswith("PRZECIĄŻENIE ZA"), s["uwaga"]
        p = tools.propose_shedding()
        assert p["uwaga"].startswith("PILNE")
        b = p["bilans_po_planie"]
        assert b["nadwyzka_ponad_limit_kw"] == 0 and b["czas_ogranicza"] != "przeciazenie"
        print(f"OK awaria B o 22:00: przeciążenie za {czas} h, szansa 0%; po planie PILNE "
              f"{b['agregaty'][0]['obciazenie_pct']}% agregatu A, {b['czas_do_konca_paliwa_h']} h")

        tools.write_scenario(godzina_doby=11)  # szczyt profilu dobowego: przeciążenie od razu
        s = tools.get_status()
        assert s["przeciazenie_kw"] > 0 and s["czas_do_konca_paliwa_h"] == 0 and s["czas_ogranicza"] == "przeciazenie"
        assert s["uwaga"].startswith("PRZECIĄŻENIE:") and tools.risk_until_delivery()["szansa_dotrwania_pct"] == 0
        p = tools.propose_shedding()
        assert p["przeciazenie_przed_planem_kw"] > 0 and p["uwaga"].startswith("PILNE: agregaty są przeciążone")
        print(f"OK awaria B o 11:00: przeciążenie od razu, brakuje {s['przeciazenie_kw']} kW, czas 0 h")
    finally:
        tools.write_scenario(agregat_B_sprawny=1, godzina_doby=22)


def test_tool_whitelist():
    """Model woła tylko narzędzia z listy: funkcja spoza niej (apply_state_change omija okno zgody) się nie wykonuje.
    Model nie widzi też argumentów `reason` i `target_runtime_h`: powód i cel dobiera kod."""
    props = {t["function"]["name"]: t["function"]["parameters"]["properties"] for t in agent.OLLAMA_TOOLS}
    assert "reason" not in props["commit_switching"] and "target_runtime_h" not in props["propose_shedding"]
    backup = tools.CONFIG.with_name("grid_config.yaml.testbak")
    shutil.copy2(tools.CONFIG, backup)
    try:
        before = tools.CONFIG.read_text(encoding="utf-8")
        _, _, new = tools.build_state_change(["P0-PRALNIA"], "OFF")
        for name, args in (("apply_state_change", {"new_text": new, "reason": "x", "circuit_ids": ["P0-PRALNIA"], "state": "OFF"}),
                           ("nieistniejace_narzedzie", {})):
            script = [{"content": "", "tool_calls": [{"name": name, "arguments": args}]}, {"content": "ok", "tool_calls": []}]

            async def llm(messages, script=script):
                return script.pop(0)
            agent.llm_chat = llm
            a, conn = agent.BlackoutPilotAgent(), FakeConn()
            a.on_connect(conn)

            async def go():
                sid = (await a.new_session(cwd=str(BASE))).session_id
                await a.prompt(sid, [agent.text("Odetnij pralnię.")])
            asyncio.run(go())
            done = [u for u in conn.updates if getattr(u, "session_update", "") == "tool_call_update"]
            assert done and done[0].status == "failed", f"{name}: ma być błąd, jest {done[0].status if done else 'brak'}"
            assert tools.CONFIG.read_text(encoding="utf-8") == before, f"{name}: rejestr się zmienił"
        print("OK lista narzędzi: spoza listy błąd bez zapisu; model nie widzi reason ani target_runtime_h")
    finally:
        shutil.move(backup, tools.CONFIG)


def test_unknown_ids():
    """Nieistniejące ID obwodu to jasny błąd, a nie cichy wynik jak bez odcięcia; pojedynczy string to lista z jednym ID."""
    for f in (tools.calc_balance, tools.risk_until_delivery):
        try:
            f(["NIE-MA"])
        except ValueError as e:
            assert "NIE-MA" in str(e) and "propose_shedding" in str(e), e
        else:
            raise AssertionError(f"{f.__name__}: nieznane ID ma dać ValueError")
    assert tools.calc_balance("P0-PRALNIA") == tools.calc_balance(["P0-PRALNIA"])
    print("OK nieznane ID obwodów: błąd z poprawką, string przyjęty jako jedno ID")


def test_overload_shows_plan():
    """Przeciążenie w get_status: kod sam pokazuje plan, model go nie pisze. Bez przeciążenia odpowiada model."""
    simulator.reset()
    simulator.event("wypadek")
    status = {"content": "", "tool_calls": [{"name": "get_status", "arguments": {}}]}
    try:
        script = [dict(status), {"content": "Odpowiedź modelu", "tool_calls": []}]
        (tekst,), _, _ = _tury(script, "Jaki jest stan?")
        assert tekst == "Odpowiedź modelu", "bez przeciążenia nie wolno wymuszać planu"
        simulator.event("awaria_B")
        p = tools.propose_shedding()
        script = [dict(status), {"content": "ZMYŚLONY TEKST modelu", "tool_calls": []}]
        (tekst,), _, _ = _tury(script, "Padł agregat B! Co robić?")
        assert len(script) == 1 and "ZMYŚLONY" not in tekst, "przy przeciążeniu plan ma pokazać kod"
        assert "PILNE" in tekst and all(l in tekst for l in p["checklista_rozdzielnia"]), tekst
    finally:
        tools.write_scenario(agregat_B_sprawny=1, godzina_doby=22)
    print("OK przeciążenie: awaria B od razu daje plan z kodu, sam wypadek zostaje dla modelu")


def test_patients_from_message():
    """Liczby pacjentów z wiadomości idą do scenariusza i do obliczeń; kod pokazuje, co przyjął, i od razu plan."""
    simulator.reset()  # 0 / 0 / 0
    try:
        script = [{"content": "", "tool_calls": [{"name": "set_patients", "arguments": {"oiom": 8, "sor": 30, "sale": 3}}]},
                  {"content": "ZMYŚLONY TEKST modelu", "tool_calls": []}]
        (tekst,), _, _ = _tury(script, "Przyjmujemy 8 na OIOM, 30 na SOR, 3 sale. Co odcinamy?")
        sc = tools.read_scenario()
        assert (sc["pacjenci_OIOM"], sc["pacjenci_SOR"], sc["sale_blok"]) == (8, 30, 3), sc
        assert len(script) == 1 and "ZMYŚLONY" not in tekst, "potwierdzenie i plan pisze kod"
        assert "OIOM +8 (było 0, jest 8)" in tekst and "SOR +30 (było 0, jest 30)" in tekst and "sale +3 (było 0, jest 3)" in tekst, tekst
        p = tools.propose_shedding()  # plan policzony już na nowych liczbach
        assert all(l in tekst for l in p["checklista_rozdzielnia"]), tekst
        assert str(tools.calc_balance([])["czas_do_konca_paliwa_h"]) in tekst
        # „jednak” poprawia (ustawia), tylko podane liczby się zmieniają
        script = [{"content": "", "tool_calls": [{"name": "set_patients", "arguments": {"oiom": 5}}]},
                  {"content": "", "tool_calls": []}]
        _tury(script, "Na OIOM jednak 5.")
        sc = tools.read_scenario()
        assert (sc["pacjenci_OIOM"], sc["pacjenci_SOR"], sc["sale_blok"]) == (5, 30, 3), sc
        # dowolna liczba >= 0 jest przyjmowana (panel ma suwaki 0–10/0–40/0–4, agent nie ma tego limitu)
        _tury([{"content": "", "tool_calls": [{"name": "set_patients", "arguments": {"oiom": 36, "sor": 100, "sale": 6}}]}],
              "Łącznie 36 na OIOM, 100 na SOR, 6 sal.")
        sc = tools.read_scenario()
        assert (sc["pacjenci_OIOM"], sc["pacjenci_SOR"], sc["sale_blok"]) == (36, 100, 6), sc
        _tury([{"content": "", "tool_calls": [{"name": "set_patients", "arguments": {"oiom": 5, "sor": 30, "sale": 3}}]}],
              "Wracamy łącznie do 5/30/3.")
        sc = tools.read_scenario()
        assert (sc["pacjenci_OIOM"], sc["pacjenci_SOR"], sc["sale_blok"]) == (5, 30, 3), sc
        # ujemne, ułamkowe i nie-liczby nic nie zapisują; kod sam pisze „Nie przyjęto” i kończy turę (model nie zgaduje)
        for zle in ({"oiom": -1}, {"sor": -1}, {"sale": 2.5}, {"oiom": "dużo"}):
            script = [{"content": "", "tool_calls": [{"name": "set_patients", "arguments": zle}]},
                      {"content": "Wpisuję inną liczbę", "tool_calls": []}]
            (tekst,), _, _ = _tury(script, "Zmień pacjentów.")
            assert tekst.startswith("**Nie przyjęto:**") and "Nic nie zmieniono" in tekst, f"{zle}: {tekst}"
            assert len(script) == 1, f"{zle}: po błędzie model nie wraca do gry"
            assert tools.read_scenario() == sc, f"{zle}: scenariusz się zmienił"
    finally:
        simulator.reset()
        simulator.event("wypadek")
    print("OK pacjenci z wiadomości: scenariusz zmieniony, potwierdzenie i plan z kodu, zakresy jak w panelu")

def test_impossible():
    """Gdy po odcięciu wszystkich obwodów pr. 2 i 3 agregaty i tak nie uniosą obciążenia, kod mówi wprost, że się nie da."""
    simulator.reset()
    simulator.event("wypadek")
    try:
        assert tools.propose_shedding()["niewykonalne"] is None, "scenariusz demo jest wykonalny"
        script = [{"content": "", "tool_calls": [{"name": "set_patients", "arguments": {"oiom": 4000}}]},
                  {"content": "ZMYŚLONY PLAN", "tool_calls": []}]
        (tekst,), _, _ = _tury(script, "Łącznie 4000 na OIOM.")
        assert len(script) == 1 and "ZMYŚLONY" not in tekst, "werdykt pisze kod"
        assert "Nie da się" in tekst and "brakuje" in tekst, tekst
        assert "WYŁĄCZ" not in tekst, "bez checklisty: odcinanie nic nie pomoże"
        n = tools.propose_shedding()["niewykonalne"]
        assert n["brakuje_kw"] > 0 and str(n["brakuje_kw"]).replace(".", ",") in tekst.replace(".", ",") or str(n["brakuje_kw"]) in tekst, (n, tekst)
        assert tools.read_scenario()["pacjenci_OIOM"] == 4000
        # tuż poniżej progu plan jest normalny
        tools.write_scenario(pacjenci_OIOM=1000)
        assert tools.propose_shedding()["niewykonalne"] is None
        # prąd się mieści, ale paliwa nie starczy do dostawy nawet po odcięciu wszystkiego: kod mówi to wprost
        tools.write_scenario(pacjenci_OIOM=1000, pacjenci_SOR=200)
        r = tools.propose_shedding()
        assert r["niewykonalne"] is None and not r["cel_osiagniety"], r["uwaga"]
        t = agent.final_text("propose_shedding", r)
        assert "Paliwa nie wystarczy" in t and "WYŁĄCZ" in t, t
        assert str(r["bilans_po_planie"]["czas_do_konca_paliwa_h"]) in t.split("\n")[1], t
    finally:
        simulator.reset()
        simulator.event("wypadek")
    print("OK niewykonalne: werdykt z liczbami od kodu, bez planu i checklisty")


def test_power_budget():
    """Budżet mocy po wypadku: z agregatem B priorytety 1 i 2 mieszczą się w limicie 80%, a wszystko tylko w 100% mocy;
    bez B w limicie jest tylko poziom „tylko życie”. Pasek sumuje się do szczytu."""
    simulator.reset()
    simulator.event("wypadek")
    try:
        b = tools.power_budget()
        lim = [p["miesci_w_limicie"] for p in b["poziomy"]]
        assert lim == [True, True, False] and all(p["miesci_w_mocy"] for p in b["poziomy"]), b["poziomy"]
        limit_z_B = b["limit_bezpieczny_kw"]
        assert abs(sum(b["warstwy_kw"].values()) - b["poziomy"][2]["kw_szczyt"]) < 0.5, b
        simulator.event("awaria_B")
        b = tools.power_budget()
        lim = [p["miesci_w_limicie"] for p in b["poziomy"]]
        assert lim == [True, False, False] and not b["poziomy"][2]["miesci_w_mocy"], b["poziomy"]
        assert b["poziomy"][1]["miesci_w_mocy"] and b["zmiescimy_sale"] > 0, b
        assert abs(sum(b["warstwy_kw"].values()) - b["poziomy"][2]["kw_szczyt"]) < 0.5, b
        print(f"OK budżet mocy: z B priorytety 1–2 w limicie {limit_z_B:.0f} kW, wszystko w mocy; bez B tylko życie "
              f"({b['poziomy'][0]['kw_szczyt']} kW), zapas {b['zapas_po_poziomie_1_kw']} kW")
    finally:
        tools.write_scenario(agregat_B_sprawny=1, godzina_doby=22)



def _plan_wypadek():
    simulator.reset()
    simulator.event("wypadek")
    return tools.propose_shedding()


def _dobre_wnioski(messages):
    """Wnioski z liczbami wziętymi z danych, które dostał model (jak dobry model)."""
    p = tools.propose_shedding()
    teraz, po = tools.calc_balance([])["czas_do_konca_paliwa_h"], p["bilans_po_planie"]["czas_do_konca_paliwa_h"]
    return (f"- Najpilniejsza jest checklista: bez niej paliwa starczy na {teraz} h, a po niej na {po} h.\n"
            f"- Jeśli lekarz nie zgodzi się na P2-PLANOWE, zapas do dostawy jest mniejszy.\n"
            f"- Następny krok: wykonaj {len(p['odciac_bez_zgody_lekarza'])} punktów z checklisty w RG-0 i RG-1 (Q0.4), potem zadzwoń do lekarza.")


def test_wnioski_po_planie():
    """Po planie z kodu model dostaje wyniki narzędzi i pisze osobną wiadomość „Wnioski”; plan jest przed nią."""
    p = _plan_wypadek()
    script = [{"content": "", "tool_calls": [{"name": "propose_shedding", "arguments": {}}]},
              {"content": "ZMYŚLONY TEKST modelu", "tool_calls": []}]
    _, a, _ = _tury(script, "Wypadek masowy, przyjmujemy 20 osób. Co odcinamy?", wnioski=[_dobre_wnioski])
    ch = a.conn.chunks()
    assert len(ch) == 2 and ch[0].startswith("**Plan odciążenia**"), ch
    assert ch[1].startswith("**Wnioski**") and "checklista" in ch[1] and "ZMYŚLONY" not in ch[1], ch[1]
    assert agent.llm_wnioski.kiedy == [1], "plan ma być pokazany, zanim ruszy model wniosków"
    msgs = agent.llm_wnioski.wywolania
    assert len(msgs) == 1 and len(script) == 1
    wejscie = json.dumps(msgs[0], ensure_ascii=False)
    for ids in ([], [c["id"] for c in p["odciac_bez_zgody_lekarza"]]):
        assert str(tools.calc_balance(ids)["czas_do_konca_paliwa_h"]) in wejscie
    po_planie = str(p["bilans_po_planie"]["czas_do_konca_paliwa_h"])
    assert "P2-PLANOWE" in wejscie and "39.9" in wejscie and po_planie in wejscie, "model dostaje wyniki narzędzi"
    print("OK wnioski: osobna wiadomość po planie, model dostaje wyniki narzędzi")


def test_wnioski_zmyslona_liczba():
    """Liczba spoza danych: jedna ponowna próba z listą błędnych liczb; po drugiej wpadce wniosków nie ma, plan zostaje."""
    _plan_wypadek()
    bylo = "- Paliwa starczy na 99,9 h, a w szczycie brakuje 7777 kW. Odetnij P1-FIKCJA."
    script = [{"content": "", "tool_calls": [{"name": "propose_shedding", "arguments": {}}]}]
    _, a, _ = _tury(script, "Co odcinamy?", wnioski=[bylo, bylo])
    ch = a.conn.chunks()
    assert len(ch) == 1 and ch[0].startswith("**Plan odciążenia**"), ch
    msgs = agent.llm_wnioski.wywolania
    assert len(msgs) == 2, "dokładnie jedna ponowna próba"
    retry = json.dumps(msgs[1], ensure_ascii=False)
    assert "7777" in retry and "99.9" in retry and "P1-FIKCJA" in retry, "retry ma listę błędnych liczb i ID"
    # pierwsza wpadka, druga próba poprawna: wnioski się pokazują
    _plan_wypadek()
    script = [{"content": "", "tool_calls": [{"name": "propose_shedding", "arguments": {}}]}]
    _, a, _ = _tury(script, "Co odcinamy?", wnioski=[bylo, _dobre_wnioski])
    ch = a.conn.chunks()
    assert len(ch) == 2 and ch[1].startswith("**Wnioski**") and len(agent.llm_wnioski.wywolania) == 2, ch
    print("OK wnioski: zmyślona liczba odrzucona, jedna ponowna próba, potem cisza albo poprawne wnioski")


def test_wnioski_wyjatek_i_timeout():
    """Błąd albo zawieszenie modelu wniosków nie psują tury: operator ma sam plan, nic nie leci na stdout."""
    for blad in (RuntimeError("Ollama padła"), "", "   "):
        _plan_wypadek()
        script = [{"content": "", "tool_calls": [{"name": "propose_shedding", "arguments": {}}]}]
        (tekst,), a, _ = _tury(script, "Co odcinamy?", wnioski=[blad, blad])
        assert tekst.startswith("**Plan odciążenia**") and "Wnioski" not in tekst, tekst
    stary = agent.WNIOSKI_TIMEOUT_S

    async def wisi(messages):
        await asyncio.sleep(30)
    try:
        agent.WNIOSKI_TIMEOUT_S = 0.05
        _plan_wypadek()
        script = [{"content": "", "tool_calls": [{"name": "propose_shedding", "arguments": {}}]}]
        (tekst,), a, _ = _tury(script, "Co odcinamy?", wnioski=[wisi, wisi])
        assert tekst.startswith("**Plan odciążenia**") and "Wnioski" not in tekst, tekst
    finally:
        agent.WNIOSKI_TIMEOUT_S = stary
    print("OK wnioski: wyjątek, pusta odpowiedź i timeout modelu wniosków są pomijane po cichu")


def test_wnioski_po_werdykcie_nie_da_sie():
    """Po werdykcie „nie da się” model też dostaje dane (niewykonalne) i pisze wnioski."""
    simulator.reset()
    simulator.event("wypadek")
    try:
        script = [{"content": "", "tool_calls": [{"name": "set_patients", "arguments": {"oiom": 4000}}]}]
        n = None

        def wnioski(messages):
            nonlocal n
            n = tools.propose_shedding()["niewykonalne"]
            return (f"- Brakuje {n['brakuje_kw']} kW w szczycie, więc agregaty się wyłączą.\n"
                    f"- Następny krok: powiadom lekarza dyżurnego.")
        (tekst,), a, _ = _tury(script, "Łącznie 4000 na OIOM.", wnioski=[wnioski])
        ch = a.conn.chunks()
        assert len(ch) == 2 and "Nie da się" in ch[0] and ch[1].startswith("**Wnioski**"), ch
        wejscie = json.dumps(agent.llm_wnioski.wywolania[0], ensure_ascii=False)
        assert str(n["brakuje_kw"]) in wejscie and "4000" in wejscie, "werdykt i nowe liczby pacjentów są w danych"
    finally:
        simulator.reset()
        simulator.event("wypadek")
    print("OK wnioski: są też po werdykcie „nie da się”")


def test_wnioski_nie_po_bledzie():
    """Odrzucone set_patients („Nie przyjęto”) nie woła modelu o wnioski."""
    simulator.reset()
    simulator.event("wypadek")
    script = [{"content": "", "tool_calls": [{"name": "set_patients", "arguments": {"oiom": -1}}]}]
    (tekst,), a, _ = _tury(script, "Zmień pacjentów.", wnioski=[_dobre_wnioski])
    assert tekst.startswith("**Nie przyjęto:**") and agent.llm_wnioski.wywolania == [], tekst
    print("OK wnioski: po „Nie przyjęto” model nie jest wołany")


def test_walidator_liczb():
    """Walidator: liczby tylko z danych; ID, § i małe porządkowe są ignorowane; 16,20 = 16.2."""
    dane = json.dumps({"czas_h": 16.2, "kw": 39.9, "szansa": 98.0, "id": "P2-PLANOWE", "stan": 1300})
    ok = "- P2-PLANOWE (RG-0, Q0.4) daje 39,9 kW; paliwa na 16,20 h, szansa 98%, §3.1, 2 pytania, 1300 l."
    assert agent.nieprawidlowe_liczby(ok, dane) == []
    zle = agent.nieprawidlowe_liczby("- Zostaje 17,5 h i 7777 kW, odetnij P1-FIKCJA (P0-PRALNIA).", dane)
    assert "17.5" in zle and "7777" in zle and "P1-FIKCJA" in zle and not any("PRALNIA" in z for z in zle[:0]), zle
    assert agent.nieprawidlowe_liczby("- Za 5 godzin.", dane) == ["5"], "liczba > 3 spoza danych odpada"
    print("OK walidator liczb")


def test_patients_add_and_verify():
    """Domyślnie „przyjmujemy X” DODAJE do obecnych; „łącznie/jednak/ustaw” ustawia. Liczby od modelu muszą pasować do zdania."""
    simulator.reset()  # 0 / 0 / 0
    pac = lambda: tuple(tools.read_scenario()[k] for k in ("pacjenci_OIOM", "pacjenci_SOR", "sale_blok"))
    call = lambda args: [{"content": "", "tool_calls": [{"name": "set_patients", "arguments": args}]}]
    try:
        for z in ("Przyjmujemy 8 na OIOM", "Dojechało jeszcze 5 na OIOM", "Mamy 8 na OIOM"):
            assert agent.tryb_z_tekstu(z) == "dodaj", z
        for z in ("Mamy łącznie 8 na OIOM", "Na OIOM jednak 5", "Ustaw 5 na OIOM", "Od zera 8 na OIOM", "Razem jest 8 na OIOM"):
            assert agent.tryb_z_tekstu(z) == "ustaw", z
        # dodawanie: 0 + 4, potem + 5; kod liczy sumę i pokazuje ją wprost
        (t,), _, _ = _tury(call({"oiom": 4}), "Przyjmujemy 4 na OIOM.")
        assert pac() == (4, 0, 0) and "Dodano do obecnych" in t and "OIOM +4 (było 0, jest 4)" in t, (pac(), t)
        (t,), _, _ = _tury(call({"oiom": 5}), "Przyjmujemy 5 na OIOM.")
        assert pac() == (9, 0, 0) and "OIOM +5 (było 4, jest 9)" in t, (pac(), t)
        # model sam zsumował (9 + 5 = 14): kod poprawia na dodatek 5, a nie liczy 9 + 14
        (t,), _, _ = _tury(call({"oiom": 14}), "Dojechało jeszcze 5 na OIOM.")
        assert pac() == (14, 0, 0) and "OIOM +5 (było 9, jest 14)" in t, (pac(), t)
        # wyraźne „jednak” ustawia
        (t,), _, _ = _tury(call({"oiom": 6}), "Na OIOM jednak 6.")
        assert pac() == (6, 0, 0) and t.startswith("**Przyjęto:** OIOM 6 (było 14)"), (pac(), t)
        # liczby słowami
        _tury(call({"sale": 3}), "Mamy trzy sale operacyjne.")
        assert pac() == (6, 0, 3), pac()
        # „reszta bez zmian”: model dopisuje niezmienione oddziały z obecnymi wartościami, to nie jest błąd
        (t,), _, _ = _tury(call({"oiom": 5, "sor": 0, "sale": 3}), "Na OIOM jednak 5, reszta bez zmian.")
        assert pac() == (5, 0, 3), (pac(), t)
        assert t.startswith("**Przyjęto:** OIOM 5 (było 6)") and "SOR" not in t.split("[")[0], t
        (t,), _, _ = _tury(call({"oiom": -5}), "Mamy -5 pacjentów na OIOM, ustaw to.")
        assert t.startswith("**Nie przyjęto:**") and "ujemne" in t, t
        # model podał liczbę, której operator nie napisał (36 → 10), pomylił oddziały albo zdanie nie ma liczby
        stan = pac()
        for zdanie, args in (("Mamy 36 na OIOM.", {"oiom": 10}),
                             ("8 na OIOM i 30 na SOR.", {"oiom": 30, "sor": 8}),
                             ("Przyjmujemy pacjentów.", {"oiom": 7})):
            script = call(args) + [{"content": "Wpisuję inną", "tool_calls": []}]
            (t,), _, _ = _tury(script, zdanie)
            assert t.startswith("**Nie przyjęto:**") and "Nic nie zmieniono" in t, (zdanie, t)
            assert len(script) == 1 and pac() == stan, (zdanie, pac())
        # zdanie z wypadkiem z dema, od zera
        simulator.reset()
        (t,), _, _ = _tury(call({"oiom": 4, "sor": 14, "sale": 2}),
                           "Wypadek masowy, przyjmujemy 20 osób: 4 na OIOM, 14 na SOR, 2 sale operacyjne. Co odcinamy?")
        assert pac() == (4, 14, 2) and t.startswith("**Dodano do obecnych:**"), (pac(), t)
    finally:
        simulator.reset()
        simulator.event("wypadek")
    print("OK pacjenci: domyślnie dodaje, „jednak/łącznie” ustawia, liczby od modelu sprawdzone ze zdaniem operatora")


def test_new_session_resets_patients():
    """Nowy czat wraca do stanu bazowego z pliku data/stan_bazowy.yaml (domyślnie tylko pacjenci); reszta zostaje."""
    import tempfile
    simulator.reset()
    simulator.event("wypadek")  # 4 / 14 / 2
    tools.write_scenario(paliwo_l=900, pacjenci_OIOM=9)
    plik0 = tools.BASELINE_FILE

    async def nowa(zeruj):
        a = agent.BlackoutPilotAgent(zeruj_pacjentow=zeruj)
        a.on_connect(FakeConn())
        await a.new_session(cwd=str(BASE))
    pac = lambda: tuple(tools.read_scenario()[k] for k in ("pacjenci_OIOM", "pacjenci_SOR", "sale_blok"))
    try:
        asyncio.run(nowa(False))
        assert pac() == (9, 14, 2), "domyślnie nic nie wraca (testy)"
        # brak pliku = zera wbudowane w kod
        tools.BASELINE_FILE = Path(tempfile.gettempdir()) / "nie_ma_takiego_stanu_bazowego.yaml"
        asyncio.run(nowa(True))
        sc = tools.read_scenario()
        assert pac() == (0, 0, 0) and sc["paliwo_l"] == 900 and sc["godzina_doby"] == 22, sc
        # plik: stan bazowy 3/10/1, wracają tylko pacjenci; paliwo bazowe 1300 NIE wraca, bo nie ma go na liście
        with tempfile.TemporaryDirectory() as d:
            tools.BASELINE_FILE = Path(d) / "stan_bazowy.yaml"
            tools.BASELINE_FILE.write_text("stan_bazowy: {pacjenci_OIOM: 3, pacjenci_SOR: 10, sale_blok: 1, paliwo_l: 1300}\n"
                                           "nowy_czat_przywraca: [pacjenci_OIOM, pacjenci_SOR, sale_blok]\n", encoding="utf-8")
            tools.write_scenario(pacjenci_OIOM=40)
            asyncio.run(nowa(True))
            sc = tools.read_scenario()
            assert pac() == (3, 10, 1) and sc["paliwo_l"] == 900, sc
            # lista może obejmować więcej: dodajemy paliwo, to wraca do 1300
            tools.BASELINE_FILE.write_text("stan_bazowy: {paliwo_l: 1300}\nnowy_czat_przywraca: [paliwo_l]\n", encoding="utf-8")
            asyncio.run(nowa(True))
            assert tools.read_scenario()["paliwo_l"] == 1300
            # literówka w kluczu: głośny błąd, nie ciche ignorowanie
            tools.BASELINE_FILE.write_text("nowy_czat_przywraca: [pacjenci_OIM]\n", encoding="utf-8")
            try:
                tools.load_baseline()
                raise AssertionError("literówka w pliku powinna dać błąd")
            except ValueError as e:
                assert "pacjenci_OIM" in str(e), e
        # plik z repo wczytuje się i jest zgodny z domyślnym scenariuszem
        tools.BASELINE_FILE = plik0
        stan, klucze = tools.load_baseline()
        assert stan == tools.DEFAULT_SCENARIO and klucze == ["pacjenci_OIOM", "pacjenci_SOR", "sale_blok"], (stan, klucze)
    finally:
        tools.BASELINE_FILE = plik0
        simulator.reset()
        simulator.event("wypadek")
    print("OK nowy czat: wraca do stanu bazowego z pliku, reszta scenariusza bez zmian")

def test_system_prompt_role():
    """Model przedstawia się jako asystent inżyniera działu technicznego i nie obiecuje decyzji medycznych."""
    p = agent.SYSTEM_PROMPT
    assert "inżyniera działu technicznego" in p and "plan zasilania awaryjnego „jako kod”" in p
    assert "decyzje medyczne należą do lekarza dyżurnego" in p and "nie audytujesz" in p
    assert "dyżurnego elektryka" not in p, "stara rola użytkownika"
    print("OK prompt systemowy: rola inżyniera działu technicznego")


def test_panel_hosting_sessions():
    """Panel na hostingu: każda sesja ma własny scenariusz od stanu „po wypadku”, suwak jednej osoby nie zmienia
    drugiej, a wspólna baza telemetry.db zostaje nietknięta. Bez zmiennej panel dalej zapisuje do bazy."""
    import os
    from streamlit.testing.v1 import AppTest

    def godziny(at) -> str:  # duża liczba godzin paliwa z karty zbiornika w HTML panelu
        panel = next(e.proto.body for e in at.get("html") if "wx-panel" in e.proto.body)
        return re.search(r'font-size:34px[^>]*>([\d,]+) h<', panel).group(1)

    simulator.reset()  # baza bez wypadku: sesje na hostingu mają startować od wypadku, nie od bazy
    baza_przed = tools.read_scenario()
    os.environ["BLACKOUT_PILOT_HOSTING"] = "1"
    try:
        a = AppTest.from_file(str(BASE / "dashboard.py"), default_timeout=60).run()
        b = AppTest.from_file(str(BASE / "dashboard.py"), default_timeout=60).run()
        assert not a.exception and not b.exception, (a.exception, b.exception)
        for at in (a, b):
            sc = at.session_state["_scenariusz_sesji"]
            assert (sc["pacjenci_OIOM"], sc["pacjenci_SOR"], sc["sale_blok"]) == (4, 14, 2), sc
        start = godziny(b)
        a.slider(key="paliwo_l").set_value(0).run()
        b.run()
        assert a.session_state["_scenariusz_sesji"]["paliwo_l"] == 0 and godziny(a) == "0,0", godziny(a)
        assert b.session_state["_scenariusz_sesji"]["paliwo_l"] == 1300 and godziny(b) == start, godziny(b)
        assert tools.read_scenario() == baza_przed, "na hostingu panel nie może zapisywać do telemetry.db"
    finally:
        del os.environ["BLACKOUT_PILOT_HOSTING"]
    lokalnie = AppTest.from_file(str(BASE / "dashboard.py"), default_timeout=60).run()
    lokalnie.slider(key="paliwo_l").set_value(500).run()
    assert tools.read_scenario()["paliwo_l"] == 500, "lokalnie suwak zapisuje do wspólnej bazy jak dotąd"
    simulator.reset()
    simulator.event("wypadek")
    print(f"OK hosting: dwie sesje niezależne (paliwo 0 → 0,0 h, druga dalej {start} h), baza bez zmian; lokalnie zapis do bazy")


def test_stdio_handshake():
    p = subprocess.Popen([sys.executable, str(BASE / "agent.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
    req = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": 1}}
    p.stdin.write(json.dumps(req) + "\n")
    p.stdin.flush()
    line = p.stdout.readline()
    p.kill()
    resp = json.loads(line)
    assert resp["result"]["agentInfo"]["name"] == "blackout-pilot", resp
    print("OK ACP stdio: initialize ->", resp["result"]["agentInfo"]["title"])


if __name__ == "__main__":
    simulator.reset()
    simulator.event("wypadek")
    print("czas do końca paliwa:", tools.get_status()["czas_do_konca_paliwa_h"], "h")
    test_overload()
    test_plan_from_code()
    test_agent_flow()
    test_doctor_consent()
    test_tool_whitelist()
    test_unknown_ids()
    test_overload_shows_plan()
    test_patients_from_message()
    test_impossible()
    test_patients_add_and_verify()
    test_new_session_resets_patients()
    test_power_budget()
    test_wnioski_po_planie()
    test_wnioski_zmyslona_liczba()
    test_wnioski_wyjatek_i_timeout()
    test_wnioski_po_werdykcie_nie_da_sie()
    test_wnioski_nie_po_bledzie()
    test_walidator_liczb()
    test_system_prompt_role()
    test_panel_hosting_sessions()
    test_stdio_handshake()
