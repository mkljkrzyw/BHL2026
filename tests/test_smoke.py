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
    {"content": "", "tool_calls": [{"name": "propose_shedding", "arguments": {}}]},
    {"content": "", "tool_calls": [{"name": "search_procedures", "arguments": {"query": "nagły wzrost obciążenia pacjentów"}}]},
    {"content": "Plan gotowy [źródło: propose_shedding()].", "tool_calls": []},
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
    """Awaria B przy wypadku: jeden agregat na ok. 109% mocy (437 kW) nie pociągnie szpitala, więc czas paliwa i szansa to 0.
    Do tego: krzywa spalania nie jest ucięta na 100%, komunikat PRZECIĄŻENIE i pilny plan odcięć,
    get_status pokazuje agregaty przy obciążeniu „teraz” (to samo, którym liczy się spalanie)."""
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
        czas = s["czas_do_konca_paliwa_h"]
        szansa = tools.risk_until_delivery()["szansa_dotrwania_pct"]
        assert czas == 0.0 and szansa == 0.0, f"przeciążenie: czas {czas} h, szansa {szansa}% (ma być 0 i 0)"
        assert s["przeciazenie_kw"] > 0 and s["czas_ogranicza"] == "przeciazenie" and "PRZECIĄŻENIE" in s["uwaga"]
        p = tools.propose_shedding()
        assert p["przeciazenie_przed_planem_kw"] > 0 and p["uwaga"].startswith("PILNE")
        b = p["bilans_po_planie"]
        assert b["nadwyzka_ponad_limit_kw"] == 0 and all(g["obciazenie_pct"] <= 80 for g in b["agregaty"])
        print(f"OK przeciążenie: awaria B przy wypadku daje 0 h i 0%, brakuje {s['przeciazenie_kw']} kW; "
              f"po planie PILNE {b['agregaty'][0]['obciazenie_pct']}% agregatu A, {b['czas_do_konca_paliwa_h']} h")
    finally:
        tools.write_scenario(agregat_B_sprawny=1)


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
    test_agent_flow()
    test_doctor_consent()
    test_stdio_handshake()
