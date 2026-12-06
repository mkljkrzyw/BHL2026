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


class FakeConn:
    """Udaje IDE: zbiera aktualizacje sesji i w prośbie o zgodę klika przycisk `pick` (domyślnie pierwszy)."""
    def __init__(self, pick=None):
        self.updates, self.permissions, self.pick = [], [], pick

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
        a, conn = agent.WyspaAgent(), FakeConn()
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


def _tury(script, *wiadomosci):
    """Uruchamia agenta ze skryptowanym modelem. Zwraca (tekst widoczny dla operatora na każdą turę, agent, sesja)."""
    async def llm(messages):
        return script.pop(0)
    agent.llm_chat = llm
    a, conn = agent.WyspaAgent(), FakeConn()
    a.on_connect(conn)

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
            a, conn = agent.WyspaAgent(), FakeConn(pick)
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
            a, conn = agent.WyspaAgent(), FakeConn()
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


def test_stdio_handshake():
    p = subprocess.Popen([sys.executable, str(BASE / "agent.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
    req = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": 1}}
    p.stdin.write(json.dumps(req) + "\n")
    p.stdin.flush()
    line = p.stdout.readline()
    p.kill()
    resp = json.loads(line)
    assert resp["result"]["agentInfo"]["name"] == "wyspa-energetyczna", resp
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
    test_stdio_handshake()
