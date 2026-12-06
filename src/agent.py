"""Wyspa Energetyczna — agent ACP (stdio) dla JetBrains IDE (wtyczka Air).

Pętla: wiadomość operatora → lokalny model (Ollama) wybiera narzędzia z tools.py → wyniki wracają do
modelu → odpowiedź z cytatami źródeł. Każde wywołanie narzędzia widać w IDE jako osobną kartę.
Zmiana rejestru stanu rozdzielni idzie WYŁĄCZNIE przez diff + session/request_permission.

UWAGA: stdout należy do protokołu ACP. Niczego nie wypisujemy przez print() — logi idą na stderr.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import sys
import uuid
from typing import Any

import acp
from acp import PROTOCOL_VERSION, InitializeResponse, NewSessionResponse, PromptResponse
from acp.schema import (
    AgentCapabilities,
    AgentMessageChunk,
    AllowedOutcome,
    ContentToolCallContent,
    FileEditToolCallContent,
    Implementation,
    PermissionOption,
    TextContentBlock,
    ToolCallLocation,
    ToolCallProgress,
    ToolCallStart,
    ToolCallUpdate,
)

import tools

logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="[agent] %(message)s")
log = logging.getLogger("wyspa")

MODEL = os.environ.get("WYSPA_MODEL", "qwen3:14b")
MAX_STEPS = 8

SYSTEM_PROMPT = """Jesteś asystentem dyżurnego elektryka szpitala podczas wielodniowego blackoutu. Działasz offline.
Twój użytkownik zna się na elektryce, ale NIE ma wiedzy medycznej.

ZASADY (bezwzględne):
1. Nie podajesz żadnej liczby, której nie zwróciło narzędzie. Niczego nie liczysz w pamięci.
2. Przy każdej liczbie i zaleceniu podajesz źródło w nawiasie, np. [źródło: calc_balance()] albo [PROCEDURY_SIECIOWE.md §3.1].
3. Najpierw sprawdzasz stan (get_status), potem liczysz (calc_balance / propose_shedding / risk_until_delivery),
   potem szukasz procedury (search_procedures), dopiero potem odpowiadasz.
4. Obwodów z listy „wymaga_decyzji_lekarza” NIE odcinasz. Formułujesz dla lekarza dyżurnego krótkie pytanie.
5. Odpowiedź: najpierw jedno zdanie sytuacji, potem plan i checklista przełączeń w rozdzielni, potem pytania do lekarza.
   Jeśli narzędzie zwróciło „przeciazenie_kw” > 0 albo „uwaga” z PRZECIĄŻENIEM, zaczynasz od tego: agregat się
   wyłączy (teraz albo o godzinie podanej w uwadze), checklista jest pilna, czas pracy na paliwie nie ma wtedy znaczenia.
6. Rejestr stanu rozdzielni (commit_switching) zmieniasz DOPIERO, gdy operator napisze, że przełączenia wykonał
   („zrobione”, „wykonane”). Nigdy wcześniej.
7. Odpowiadasz po polsku, krótko, w punktach. Operator działa pod presją czasu."""

TOOL_SPECS = [
    ("get_status", "Aktualny stan: paliwo, agregaty (obciążenie %, spalanie, przeciążenie), pacjenci, obciążenie pięter, czas do końca paliwa.", {}),
    ("calc_balance", "Bilans mocy i czas pracy na paliwie dla wariantu z odciętymi obwodami.",
     {"off_circuits": {"type": "array", "items": {"type": "string"}, "description": "ID obwodów do odcięcia, np. P0-PRALNIA"}}),
    ("propose_shedding", "Dobór obwodów do odcięcia wg priorytetów, z checklistą do rozdzielni i pytaniami do lekarza.", {}),
    ("risk_until_delivery", "Monte Carlo: szansa (%), że paliwa starczy do dostawy, dla wariantu z odciętymi obwodami.",
     {"off_circuits": {"type": "array", "items": {"type": "string"}}}),
    ("propose_restore", "Po dostawie paliwa: które obwody można z powrotem załączyć.",
     {"fuel_added_l": {"type": "number", "description": "Ile litrów paliwa dowieziono"}}),
    ("search_procedures", "Szuka paragrafu w procedurach zasilania awaryjnego szpitala. Zwraca numer § i treść.",
     {"query": {"type": "string"}}),
    ("commit_switching", "Zapisuje w rejestrze stanu rozdzielni przełączenia, które operator JUŻ wykonał. Wymaga zgody w IDE.",
     {"circuit_ids": {"type": "array", "items": {"type": "string"}},
      "state": {"type": "string", "enum": ["ON", "OFF"]}}),
]
TOOL_NAMES = {n for n, _, _ in TOOL_SPECS}  # tylko te wolno wywołać; reszta tools.py (np. apply_state_change) omija zgodę

OLLAMA_TOOLS = [{
    "type": "function",
    "function": {"name": n, "description": d,
                 "parameters": {"type": "object", "properties": p,
                                "required": [k for k in p if n in ("search_procedures", "commit_switching", "propose_restore")]}},
} for n, d, p in TOOL_SPECS]

TOOL_KIND = {"get_status": "read", "search_procedures": "search", "commit_switching": "edit"}


async def llm_chat(messages: list[dict]) -> dict:
    """Jedno wywołanie lokalnego modelu. Wydzielone, żeby test mógł je podmienić."""
    from ollama import AsyncClient
    resp = await AsyncClient().chat(model=MODEL, messages=messages, tools=OLLAMA_TOOLS, think=False,
                                    options={"temperature": 0.1, "num_ctx": 16384})  # historia po 2–3 turach ma ok. 3400 tokenów; domyślne 4096 ucinałoby ją (to ochrona, nie przyspieszenie)
    msg = resp.message
    calls = [{"name": c.function.name, "arguments": dict(c.function.arguments or {})} for c in (msg.tool_calls or [])]
    return {"content": msg.content or "", "tool_calls": calls}


def text(t: str) -> TextContentBlock:
    return TextContentBlock(type="text", text=t)


def _wariant(ids: list[str]) -> str:
    b = tools.calc_balance(ids)
    h = f"{b['czas_do_konca_paliwa_h']} h" + (" (do przeciążenia)" if b["czas_ogranicza"] == "przeciazenie" else "")
    return f"{h}, szansa dotrwania do dostawy {tools.risk_until_delivery(ids)['szansa_dotrwania_pct']}%"


def final_text(name: str, r: dict) -> str:
    """Plan dla operatora składa kod z wyniku narzędzia (model 14B gubił pytania do lekarza i zmyślał obwody).
    Pusty tekst = odpowiedź pisze model."""
    if "blad" in r or name not in ("propose_shedding", "propose_restore"):
        return ""
    if name == "propose_restore":
        return (f"**Po dostawie: {r['paliwo_po_dostawie_l']} l, paliwa na {r['czas_do_konca_paliwa_po_h']} h** "
                "[źródło: propose_restore()]\n\n**Checklista załączeń:**\n"
                + "\n".join(r["checklista_rozdzielnia"] or ["Nic nie można bezpiecznie załączyć."]) + "\n\n")
    auto, doc = [c["id"] for c in r["odciac_bez_zgody_lekarza"]], r["wymaga_decyzji_lekarza"]
    lines = ["**Plan odciążenia** [źródło: propose_shedding()]", r["uwaga"],
             f"- Teraz: {_wariant([])}", f"- Po checkliście: {_wariant(auto)}"]
    if doc:
        lines.append(f"- Ze zgodą lekarza: {_wariant(auto + [d['id'] for d in doc])}")
    lines += ["", "**Checklista dla rozdzielni:**", *(r["checklista_rozdzielnia"] or ["Brak odcięć."])]
    if doc:
        lines += ["", "**Pytania do lekarza dyżurnego** (przekaż osobiście lub radiotelefonem) [PROCEDURY_SIECIOWE.md §1.3]:",
                  *[f"- {d['pytanie']}" for d in doc]]
    return "\n".join(lines) + "\n\n"


def short_result(name: str, r: dict) -> dict:
    """Co z wyniku narzędzia trafia do historii modelu: plan widzi operator, model potrzebuje tylko ID do zapisu."""
    if "blad" in r:
        return r
    if name == "propose_shedding":
        return {"pokazano_operatorowi": True, "po_zrobione_zapisz": [c["id"] for c in r["odciac_bez_zgody_lekarza"]],
                "NIE_zapisuj_bez_zgody_lekarza": [c["id"] for c in r["wymaga_decyzji_lekarza"]]}
    if name == "propose_restore":
        return {"pokazano_operatorowi": True, "mozna_zalaczyc": [c["id"] for c in r["mozna_zalaczyc"]]}
    return r


class WyspaAgent:
    def __init__(self) -> None:
        self.conn: Any = None
        self.sessions: dict[str, list[dict]] = {}

    def on_connect(self, conn) -> None:
        self.conn = conn

    async def initialize(self, protocol_version: int, client_capabilities=None, client_info=None, **kw):
        return InitializeResponse(protocol_version=PROTOCOL_VERSION, agent_capabilities=AgentCapabilities(),
                                  agent_info=Implementation(name="wyspa-energetyczna", title="Wyspa Energetyczna",
                                                            version="0.1.0"))

    async def new_session(self, cwd: str, **kw):
        sid = uuid.uuid4().hex
        self.sessions[sid] = [{"role": "system", "content": SYSTEM_PROMPT}]
        return NewSessionResponse(session_id=sid)

    async def cancel(self, session_id: str, **kw) -> None:
        pass

    async def say(self, sid: str, t: str) -> None:
        await self.conn.session_update(session_id=sid, update=AgentMessageChunk(session_update="agent_message_chunk",
                                                                                content=text(t)))

    async def prompt(self, session_id: str, prompt: list, **kw):
        history = self.sessions.setdefault(session_id, [{"role": "system", "content": SYSTEM_PROMPT}])
        user_text = "\n".join(getattr(b, "text", "") for b in prompt)
        history.append({"role": "user", "content": user_text})
        tools.log_blackbox("wiadomosc_operatora", {"tekst": user_text})

        for _ in range(MAX_STEPS):
            try:
                reply = await llm_chat(history)
            except Exception as e:  # brak Ollamy, brak modelu itp.
                await self.say(session_id, f"Błąd lokalnego modelu ({MODEL}): {e}. Czy działa `ollama serve`?")
                return PromptResponse(stop_reason="end_turn")
            history.append({"role": "assistant", "content": reply["content"],
                            "tool_calls": [{"function": c} for c in reply["tool_calls"]]})
            if not reply["tool_calls"]:
                await self.say(session_id, reply["content"])
                tools.log_blackbox("odpowiedz_agenta", {"tekst": reply["content"]})
                return PromptResponse(stop_reason="end_turn")
            pokazane = []
            for call in reply["tool_calls"]:
                result = await self.run_tool(session_id, call["name"], call["arguments"])
                history.append({"role": "tool", "tool_name": call["name"],
                                "content": json.dumps(short_result(call["name"], result), ensure_ascii=False)})
                pokazane.append(final_text(call["name"], result))
            if any(pokazane):  # plan pokazuje kod i kończy turę, bez drugiego wywołania modelu
                out = "".join(pokazane)
                await self.say(session_id, out)
                history.append({"role": "assistant", "content": "Wynik pokazany operatorowi."})
                tools.log_blackbox("odpowiedz_agenta", {"tekst": out})
                return PromptResponse(stop_reason="end_turn")
        await self.say(session_id, "Przerwano: za dużo kroków narzędzi. Spróbuj zadać pytanie prościej.")
        return PromptResponse(stop_reason="max_turn_requests")

    async def run_tool(self, sid: str, name: str, args: dict) -> dict:
        call_id = uuid.uuid4().hex[:8]
        await self.conn.session_update(session_id=sid, update=ToolCallStart(
            session_update="tool_call", tool_call_id=call_id, title=f"{name}({json.dumps(args, ensure_ascii=False)})",
            kind=TOOL_KIND.get(name, "think"), status="in_progress", raw_input=args))
        try:
            if name not in TOOL_NAMES:
                raise ValueError(f"Nieznane narzędzie: {name}. Dostępne: {', '.join(sorted(TOOL_NAMES))}")
            if name == "commit_switching":
                result = await self.commit_switching(sid, call_id, **args)
            else:
                result = getattr(tools, name)(**args)
            status = "completed"
        except Exception as e:
            result, status = {"blad": str(e)}, "failed"
        tools.log_blackbox("narzedzie", {"nazwa": name, "argumenty": args, "wynik": result})
        await self.conn.session_update(session_id=sid, update=ToolCallProgress(
            session_update="tool_call_update", tool_call_id=call_id, status=status,
            content=[ContentToolCallContent(type="content", content=text(
                "```json\n" + json.dumps(result, ensure_ascii=False, indent=1)[:3000] + "\n```"))]))
        return result

    async def commit_switching(self, sid: str, call_id: str, circuit_ids: list[str], state: str,
                               reason: str = "") -> dict:
        reason = reason or "operator potwierdził wykonanie przełączeń w rozdzielni"
        path, old, new = tools.build_state_change(circuit_ids, state)
        # Zgodę lekarza [§2.2] daje człowiek kliknięciem w IDE, nie model: pierwszy przycisk jest najbezpieczniejszy.
        doctor = [c["id"] for c in tools.all_circuits(tools.load_config())
                  if c["id"] in circuit_ids and c.get("decyzja_lekarza")] if state == "OFF" else []
        reject = PermissionOption(option_id="reject", name="Odrzuć", kind="reject_once")
        options = ([PermissionOption(option_id="approve_safe", name="Zatwierdź bez obwodów lekarskich", kind="allow_once"),
                    PermissionOption(option_id="approve_doctor", kind="allow_once",
                                     name=f"Lekarz zgodził się na {', '.join(doctor)}: zatwierdź wszystko"), reject]
                   if doctor else [PermissionOption(option_id="approve", name="Zatwierdź", kind="allow_once"), reject])
        resp = await self.conn.request_permission(
            session_id=sid,
            tool_call=ToolCallUpdate(
                tool_call_id=call_id, title=f"Zapis stanu rozdzielni: {', '.join(circuit_ids)} → {state}",
                kind="edit", status="pending", locations=[ToolCallLocation(path=path)],
                content=[FileEditToolCallContent(type="diff", path=path, old_text=old, new_text=new)]),
            options=options)
        choice = resp.outcome.option_id if isinstance(resp.outcome, AllowedOutcome) else "reject"
        if choice in ("approve", "approve_doctor"):
            if doctor:
                reason = f"zgoda lekarza: {', '.join(doctor)}; {reason}"
            return tools.apply_state_change(new, reason, circuit_ids, state)
        if choice == "approve_safe":
            rest = [c for c in circuit_ids if c not in doctor]
            if not rest:
                return {"zapisano": False, "powod": f"{', '.join(doctor)} czeka na zgodę lekarza dyżurnego [§2.2]"}
            return {**tools.apply_state_change(tools.build_state_change(rest, state)[2], reason, rest, state),
                    "czeka_na_zgode_lekarza": doctor}
        tools.log_blackbox("odrzucono_zmiane", {"obwody": circuit_ids, "stan": state})
        return {"zapisano": False, "powod": "operator odrzucił zmianę"}


async def main() -> None:
    await acp.run_agent(WyspaAgent())


if __name__ == "__main__":
    asyncio.run(main())
