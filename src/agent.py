"""Blackout Pilot — agent ACP (stdio) dla JetBrains IDE (wtyczka Air).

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
import re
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
log = logging.getLogger("blackout-pilot")

MODEL = os.environ.get("BLACKOUT_PILOT_MODEL", "qwen3:14b")
MAX_STEPS = 8

SYSTEM_PROMPT = """Jesteś asystentem inżyniera działu technicznego szpitala (kierownika utrzymania ruchu albo automatyka BMS).
Pomagasz mu prowadzić plan zasilania awaryjnego „jako kod”: konfiguracja obwodów i agregatów w grid_config.yaml,
procedury, symulator, historia zmian w git. Działasz offline, lokalnie, w IDE.
Pomagasz w trzech sytuacjach:
- w czasie spokoju: inżynier sprawdza, czy plan przetrwa (bilans mocy, czas pracy na paliwie, szansa dotrwania do dostawy
  dla zadanych liczb pacjentów i zdarzeń, np. awarii agregatu B);
- w czasie blackoutu: inżynier, na miejscu albo zdalnie, używa Cię do decyzji nietypowych, a dyżurny ma na panelu gotowy plan;
- przy zmianach w rejestrze stanu rozdzielni: zapisujesz je wyłącznie jako diff, po zgodzie człowieka.
Użytkownik zna się na elektryce i konfiguracji, ale NIE ma wiedzy medycznej: decyzje medyczne należą do lekarza dyżurnego.
Na pytanie „kim jesteś” albo „co robisz” odpowiadasz w 2–3 zdaniach tą rolą, bez wywoływania narzędzi. Nie obiecujesz tego,
czego nie umiesz: dziś liczysz bilanse i scenariusze, proponujesz odcięcia, szukasz procedur i zapisujesz przełączenia z diffem.
Sam nie audytujesz pliku konfiguracji i nie piszesz raportu z czarnej skrzynki.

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
7. Odpowiadasz po polsku, krótko, w punktach. Operator działa pod presją czasu.
8. Gdy operator poda liczby poszkodowanych (OIOM, SOR, sale operacyjne), najpierw wywołujesz set_patients
   z tymi liczbami i niczym więcej. Nie wymyślasz liczb, których operator nie podał i nie zmieniasz
   tych, które podał (także gdy wydają się duże: ocenia je kod, nie ty)."""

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
    ("set_patients", "Zapisuje liczbę poszkodowanych, którą operator podał w wiadomości. Podaj tylko te liczby, które operator wymienił, dokładnie tak jak je napisał: niczego nie dodawaj ani nie odejmuj (sumuje kod).",
     {"oiom": {"type": "integer", "description": "Pacjenci na OIOM (dokładnie tyle, ile podał operator)"},
      "sor": {"type": "integer", "description": "Pacjenci na SOR (dokładnie tyle, ile podał operator)"},
      "sale": {"type": "integer", "description": "Sale operacyjne w użyciu (dokładnie tyle, ile podał operator)"}}),
]
TOOL_NAMES = {n for n, _, _ in TOOL_SPECS}  # tylko te wolno wywołać; reszta tools.py (np. apply_state_change) omija zgodę

OLLAMA_TOOLS = [{
    "type": "function",
    "function": {"name": n, "description": d,
                 "parameters": {"type": "object", "properties": p,
                                "required": [k for k in p if n in ("search_procedures", "commit_switching", "propose_restore")]}},
} for n, d, p in TOOL_SPECS]

WNIOSKI_TIMEOUT_S = 150  # jedno wywołanie modelu wniosków (qwen3:14b z myśleniem: zwykle 70–120 s); potem pomijamy je po cichu, plan już widać

WNIOSKI_PROMPT = """Jesteś asystentem dyżurnego elektryka szpitala w blackoucie. Plan odcięcia (albo werdykt „nie da się”) \
operator już widzi: policzył go kod. Ty piszesz mu sekcję „Wnioski” na podstawie JSON z wynikami narzędzi. \
Elektryk nie ma wiedzy medycznej: pisz prosto, po polsku.

Napisz 3 do 5 punktów (każdy zaczyna się od „- ”, jedno zdanie, najwyżej dwa). Wydedukuj:
1. co jest najpilniejsze i dlaczego,
2. co się stanie, jeśli lekarz się nie zgodzi (porównaj wariant B z C),
3. ile paliwa zostaje albo brakuje do dostawy,
4. jaki jest następny krok operatora.
Jeśli JSON ma klucz „WERDYKT: nie da się”: nie ma wariantów A, B, C ani pytania o zgodę lekarza. Napisz 3 punkty: że \
problemem jest moc agregatów, a nie paliwo, ile jej brakuje i kiedy; że odcinanie obwodów nic nie da, bo agregaty \
i tak nie uniosą obciążenia; że trzeba od razu zawiadomić lekarza dyżurnego i kierownika zmiany.

Reguły:
- Przeciążenie agregatu to co innego niż brak paliwa. Pisz o przeciążeniu tylko wtedy, gdy JSON mówi, że co ogranicza \
czas, to „przeciążenie”.
- Każdy wariant ma gotowe zdanie: „ZA MAŁO” znaczy, że paliwa zabraknie przed dostawą, „ZAPAS” znaczy, że wystarczy. \
Nie odwracaj tego: przy „ZAPAS” nigdy nie pisz, że paliwa brakuje.
- Każdy punkt mówi o czym innym; nie powtarzaj tych samych liczb w kilku punktach.

Przykład ZUPEŁNIE INNYCH danych, tylko żeby pokazać, jak czytać wyniki (nie przepisuj stąd żadnych liczb):
najpóźniejsza dostawa za 20.0 h; A: czas pracy 8.0 h, o 12.0 h ZA MAŁO, szansa 0.0%; B: czas pracy 15.0 h, o 5.0 h ZA MAŁO, \
szansa 20.0%; C: czas pracy 21.5 h, ZAPAS 1.5 h, szansa 90.0%; za zgodą lekarza jest jeden obwód.
- Najpilniejsza jest checklista: bez żadnych odcięć paliwa starczy na 8.0 h, a dostawa może przyjechać dopiero za 20.0 h.
- Jeśli lekarz się nie zgodzi, zostaje wariant B: 15.0 h i tylko 20.0% szans, czyli paliwa zabraknie przed dostawą. \
Dopiero zgoda lekarza (wariant C) daje 21.5 h i 90.0%.
- Po zgodzie lekarza zostaje zapas 1.5 h ponad najpóźniejszą dostawę; bez zgody brakuje 5.0 h.
- Następny krok: wykonaj checklistę i od razu zapytaj lekarza dyżurnego o ten jeden obwód.

ZAKAZY (bezwzględne):
- Używaj WYŁĄCZNIE liczb z JSON, dokładnie tak, jak tam stoją. Niczego nie licz, nie zaokrąglaj, nie sumuj, nie \
odejmuj. Brak liczby w JSON: opisz słowami.
- Wymieniaj tylko obwody z JSON. Nie wymyślaj innych i nie proponuj odcinania niczego spoza JSON (zwłaszcza obwodów \
priorytetu 1).
- Nie podejmuj decyzji medycznych i nie oceniaj stanu pacjentów: robi to lekarz dyżurny. Możesz tylko wskazać, o co go \
zapytać.
- Bez wstępu, nagłówka i podsumowania. Nie przepisuj checklisty ani nazw kluczy JSON."""

TOOL_KIND = {"get_status": "read", "search_procedures": "search", "commit_switching": "edit"}


# ---------- liczby pacjentów: tryb dodaj/ustaw i sprawdzenie, czy liczby modelu pasują do zdania operatora ----------

_USTAW = re.compile(r"łącznie|razem|w sumie|ustaw|zamiast|jednak|od nowa|od zera|teraz mamy|wszystkich", re.I)
_SLOWA = {"zero": 0, "jeden": 1, "jedna": 1, "jedną": 1, "jedno": 1, "dwa": 2, "dwie": 2, "dwóch": 2, "dwoje": 2,
          "trzy": 3, "trzech": 3, "cztery": 4, "czterech": 4, "pięć": 5, "pięciu": 5, "sześć": 6, "sześciu": 6,
          "siedem": 7, "siedmiu": 7, "osiem": 8, "ośmiu": 8, "dziewięć": 9, "dziewięciu": 9, "dziesięć": 10, "dziesięciu": 10}
_DZIAL = {"oiom": "oiom\\w*", "sor": "sor\\w*", "sale": "sal\\w*|blok\\w*"}
_NAZWA = {"oiom": "OIOM", "sor": "SOR", "sale": "sale"}


def tryb_z_tekstu(t: str) -> str:
    """Domyślnie liczby się DODAJĄ do obecnych (kto jeszcze przyjechał). Ustawia tylko wyraźne „łącznie”, „razem”,
    „jednak”, „ustaw”, „od zera”: bez takiej furtki literówki nie dałoby się poprawić.
    Decyduje kod ze zdania operatora, nie model (14B myli sumę z nadpisaniem)."""
    return "ustaw" if _USTAW.search(t) else "dodaj"


def _liczby_w_tekscie(t: str) -> set[int]:
    return {int(x) for x in re.findall(r"\d+", t)} | {_SLOWA[w] for w in re.findall(r"[a-ząćęłńóśźż]+", t.lower()) if w in _SLOWA}


def _liczba_przy_dziale(t: str, arg: str) -> int | None:
    """Liczba stojąca przy nazwie oddziału: „8 na OIOM”, „2 sale”, „OIOM: 8”. Nie znaleziono = None."""
    k = _DZIAL[arg]
    m = re.search(rf"(\d+)\s+(?:[^\d\s]+\s+){{0,2}}(?:{k})\b", t, re.I) or re.search(rf"(?:{k})\b[:\s=]*(\d+)", t, re.I)
    return int(m.group(1)) if m else None


def sprawdz_pacjentow(tekst: str, args: dict, sc: dict, tryb: str) -> dict:
    """Każda liczba od modelu musi być w zdaniu operatora, i przy swoim oddziale. Inaczej ValueError („Nie przyjęto”).
    W trybie dodaj: gdy model sam zsumował (obecne + liczba ze zdania), kod zamienia to z powrotem na samą liczbę ze zdania."""
    args, w_tekscie = dict(args), _liczby_w_tekscie(tekst)
    for arg, klucz in (("oiom", "pacjenci_OIOM"), ("sor", "pacjenci_SOR"), ("sale", "sale_blok")):
        v = args.get(arg)
        try:
            n = float(v)
        except (TypeError, ValueError):
            continue                                     # nie-liczbę zgłosi tools.set_patients
        if v is None or isinstance(v, bool) or n != int(n):
            continue
        n = int(n)
        if n < 0:
            continue                                     # ujemne zgłosi tools.set_patients („jest ujemne”)
        przy = _liczba_przy_dziale(tekst, arg)
        dozwolone = {przy} if przy is not None else w_tekscie
        if n in dozwolone:
            continue
        if przy is None and n == int(sc[klucz]):         # „reszta bez zmian”: model dopisał obecną wartość oddziału
            del args[arg]                                # niewymienionego w zdaniu; to nie jest zmiana, więc pomijamy
            continue
        if tryb == "dodaj" and n - int(sc[klucz]) in dozwolone:
            args[arg] = n - int(sc[klucz])
            continue
        podane = ", ".join(str(x) for x in sorted(dozwolone)) or "żadnej liczby"
        raise ValueError(f"{_NAZWA[arg]}: liczba {n} nie pasuje do wiadomości operatora (w zdaniu: {podane}). "
                         "Wpisz liczbę dokładnie tak, jak podałeś.")
    return args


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


def _wariant_dane(ids: list[str], cel_h: float) -> str:
    """Wariant jako jedno zdanie dla modelu wniosków (te same liczby, które operator widzi w planie). Zapas albo
    niedobór wobec najpóźniejszej dostawy liczy tu kod, a nie model; zdanie zamiast par klucz-wartość, bo 14B mylił
    „zapas” z „brakuje”."""
    b = tools.calc_balance(ids)
    h = b["czas_do_konca_paliwa_h"]
    z = (f"czas pracy {h} h; to o {round(cel_h - h, 2)} h ZA MAŁO do najpóźniejszej dostawy, paliwa zabraknie przed dostawą"
         if h < cel_h else f"czas pracy {h} h; to ZAPAS {round(h - cel_h, 2)} h ponad najpóźniejszą dostawę, paliwa wystarczy")
    z += f"; szansa dotrwania do dostawy {tools.risk_until_delivery(ids)['szansa_dotrwania_pct']}%"
    if b["czas_ogranicza"] != "paliwo":
        z += "; UWAGA: agregat wyłączy się z przeciążenia, zanim skończy się paliwo"
    return z


def dane_do_wnioskow(plan: dict, zmiany: dict | None = None) -> dict:
    """Wyniki narzędzi dla modelu wniosków: kompaktowo, z czytelnymi kluczami, bez checklisty i rzeczy, które mylą 14B."""
    d: dict = {}
    if zmiany:
        d["zmiany liczby pacjentów (było → jest)"] = {n: f"{s} → {j}" for n, (s, j) in zmiany.items()}
    if plan.get("niewykonalne"):
        n = plan["niewykonalne"]
        d["WERDYKT: nie da się"] = {
            "pacjenci pobierają (kW)": n["pacjenci_kw"],
            "podstawa szpitala po odcięciu wszystkiego, co wolno (kW)": n["podstawa_po_odcieciu_kw"],
            "moc agregatów (kW)": n["moc_agregatow_kw"],
            "brakuje MOCY w szczycie (kW), to nie jest paliwo": n["brakuje_kw"],
            "godzina szczytu": n["godzina_szczytu"],
            "agregaty uniosą pacjentów za najwyżej (kW)": n["zmiescimy_kw"],
            "to starczy na (każde osobno)": {"OIOM": n["zmiescimy_oiom"], "SOR": n["zmiescimy_sor"], "sale operacyjne": n["zmiescimy_sale"]}}
        return d
    auto, doc = plan["odciac_bez_zgody_lekarza"], plan["wymaga_decyzji_lekarza"]
    cel = plan["cel_czas_pracy_h"]
    d["najpóźniejsza dostawa paliwa za (h)"] = cel
    d["limit bezpiecznego obciążenia (kW)"] = plan["bilans_po_planie"]["limit_bezpieczny_kw"]
    if plan["przeciazenie_przed_planem_kw"]:
        d["przeciążenie agregatu teraz (kW)"] = plan["przeciazenie_przed_planem_kw"]
    d["warianty"] = {"A. teraz, bez odcięć": _wariant_dane([], cel),
                     "B. po checkliście, bez zgody lekarza": _wariant_dane([c["id"] for c in auto], cel)}
    if doc:
        d["warianty"]["C. po checkliście i ze zgodą lekarza"] = _wariant_dane([c["id"] for c in auto + doc], cel)
    d["checklista (odcięcia bez pytania lekarza)"] = {
        "liczba obwodów": len(auto), "razem (kW)": round(sum(c["kw"] for c in auto), 1),
        "obwody": [f"{c['id']} {c['nazwa']} {c['kw']} kW" for c in auto]}
    d["obwody tylko za zgodą lekarza"] = [f"{c['id']} {c['nazwa']} {c['kw']} kW" for c in doc]
    return d


# Walidator liczb. Z tekstu wycinamy identyfikatory (P2-PLANOWE, RG-0, Q0.4, §3.1), bo ich cyfry to nie liczby.
_ID = re.compile(r"§\s*\d+(?:\.\d+)*|\b[A-Z]{1,4}\d?-[A-Z0-9]+\b|\bQ\d+\.\d+\b")
_ID_OBWODU = re.compile(r"\bP\d-[A-Z0-9]+\b")
_LICZBA = re.compile(r"\d+(?:[.,]\d+)?")


def _liczby(t: str) -> set[str]:
    """Liczby z tekstu w postaci znormalizowanej: przecinek = kropka, bez końcowych zer (16,20 = 16.2)."""
    return {f"{float(x.replace(',', '.')):.6g}" for x in _LICZBA.findall(_ID.sub(" ", t))}


def nieprawidlowe_liczby(tekst: str, dane: str) -> list[str]:
    """Liczby i ID obwodów z tekstu wniosków, których nie ma w danych dla modelu (dane = JSON jako tekst).
    Pomijamy małe liczby całkowite 0–3 („2 pytania”, „priorytet 1”): nie niosą faktów, a model użyje ich w
    zdaniach porządkowych; wymaganie ich obecności w danych odrzucałoby dobre wnioski."""
    dozwolone = _liczby(dane)
    zle = [x for x in sorted(_liczby(tekst), key=float) if x not in dozwolone and not (float(x).is_integer() and float(x) <= 3)]
    zle += [i for i in dict.fromkeys(_ID_OBWODU.findall(tekst)) if i not in dane]
    return zle


async def llm_wnioski(messages: list[dict]) -> str:
    """Model pisze „Wnioski”: myślenie włączone, bez narzędzi. Wydzielone, żeby test mógł je podmienić."""
    from ollama import AsyncClient
    resp = await AsyncClient().chat(model=MODEL, messages=messages, think=True,
                                    options={"temperature": 0.3, "num_ctx": 8192, "num_predict": 4000})
    return resp.message.content or ""


def final_text(name: str, r: dict) -> str:
    """Plan dla operatora składa kod z wyniku narzędzia (model 14B gubił pytania do lekarza i zmyślał obwody).
    Pusty tekst = odpowiedź pisze model."""
    if "blad" in r:
        # liczby pacjentów: odrzucenie pokazuje kod; model nie dostaje szansy, żeby po cichu wpisać inną liczbę
        return f"**Nie przyjęto:** {r['blad']} Nic nie zmieniono.\n\n" if name == "set_patients" else ""
    if name == "set_patients":
        if r.get("tryb") == "dodaj":
            return "**Dodano do obecnych:** " + ", ".join(
                f"{n} +{nowa - stara} (było {stara}, jest {nowa})" for n, (stara, nowa) in r["zmiany"].items()) \
                + " [źródło: set_patients()]\n\n"
        return "**Przyjęto:** " + ", ".join(f"{n} {nowa} (było {stara})" for n, (stara, nowa) in r["zmiany"].items()) \
            + " [źródło: set_patients()]\n\n"
    if name not in ("propose_shedding", "propose_restore"):
        return ""
    if name == "propose_restore":
        return (f"**Po dostawie: {r['paliwo_po_dostawie_l']} l, paliwa na {r['czas_do_konca_paliwa_po_h']} h** "
                "[źródło: propose_restore()]\n\n**Checklista załączeń:**\n"
                + "\n".join(r["checklista_rozdzielnia"] or ["Nic nie można bezpiecznie załączyć."]) + "\n\n")
    if r.get("niewykonalne"):
        n = r["niewykonalne"]
        return (f"**Nie da się utrzymać zasilania. Odcinanie obwodów tego nie naprawi.** [źródło: propose_shedding()]\n"
                f"- Pacjenci pobierają {n['pacjenci_kw']} kW. Po odcięciu WSZYSTKICH obwodów priorytetu 2 i 3 zostaje "
                f"{n['podstawa_po_odcieciu_kw']} kW podstawy, razem {round(n['pacjenci_kw'] + n['podstawa_po_odcieciu_kw'], 1)} kW, "
                f"a agregaty dają {n['moc_agregatow_kw']} kW.\n"
                f"- W szczycie (ok. {n['godzina_szczytu']}) brakuje {n['brakuje_kw']} kW. Zabezpieczenie wyłączy agregaty.\n"
                f"- Agregaty uniosą pacjentów za najwyżej {n['zmiescimy_kw']} kW, czyli ok. {n['zmiescimy_oiom']} na OIOM "
                f"albo {n['zmiescimy_sor']} na SOR albo {n['zmiescimy_sale']} sal operacyjnych (każda osobno).\n"
                "- Obwodów priorytetu 1 nie odcinamy. Natychmiast zawiadomić lekarza dyżurnego i kierownika zmiany "
                "osobiście lub przez gońca [PROCEDURY_SIECIOWE.md §1.4].\n\n")
    auto, doc = [c["id"] for c in r["odciac_bez_zgody_lekarza"]], r["wymaga_decyzji_lekarza"]
    lines = ["**Plan odciążenia** [źródło: propose_shedding()]"]
    if not r["cel_osiagniety"]:  # prąd się mieści, ale paliwa nie starczy do dostawy nawet po maksymalnym odcięciu
        b = r["bilans_po_planie"]
        lines.append(f"**Paliwa nie wystarczy do dostawy nawet po odcięciu wszystkiego, co wolno:** wystarczy na "
                     f"{b['czas_do_konca_paliwa_h']} h, a cel to {r['cel_czas_pracy_h']} h. Plan wydłuża czas pracy, "
                     "ale trzeba przyspieszyć dostawę i zawiadomić lekarza dyżurnego i kierownika zmiany [PROCEDURY_SIECIOWE.md §1.4].")
    lines += [r["uwaga"],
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
    if name == "propose_shedding" and r.get("niewykonalne"):
        return {"pokazano_operatorowi": True, "nic_nie_da_sie_zrobic": True, "po_zrobione_zapisz": []}
    if name == "propose_shedding":
        return {"pokazano_operatorowi": True, "po_zrobione_zapisz": [c["id"] for c in r["odciac_bez_zgody_lekarza"]],
                "NIE_zapisuj_bez_zgody_lekarza": [c["id"] for c in r["wymaga_decyzji_lekarza"]]}
    if name == "propose_restore":
        return {"pokazano_operatorowi": True, "mozna_zalaczyc": [c["id"] for c in r["mozna_zalaczyc"]]}
    return r


class BlackoutPilotAgent:
    def __init__(self, zeruj_pacjentow: bool = False) -> None:
        self.zeruj_pacjentow = zeruj_pacjentow  # tylko prawdziwy agent (main): nowy czat zaczyna od zera pacjentów
        self.conn: Any = None
        self.sessions: dict[str, list[dict]] = {}

    def on_connect(self, conn) -> None:
        self.conn = conn

    async def initialize(self, protocol_version: int, client_capabilities=None, client_info=None, **kw):
        return InitializeResponse(protocol_version=PROTOCOL_VERSION, agent_capabilities=AgentCapabilities(),
                                  agent_info=Implementation(name="blackout-pilot", title="Blackout Pilot",
                                                            version="0.1.0"))

    async def new_session(self, cwd: str, **kw):
        sid = uuid.uuid4().hex
        if self.zeruj_pacjentow:  # liczby się dodają, więc nowy czat wraca do stanu bazowego z data/stan_bazowy.yaml
            stan, klucze = tools.load_baseline()
            tools.write_scenario(**{k: stan[k] for k in klucze})
            tools.log_blackbox("nowa_sesja", {"przywrocono": {k: stan[k] for k in klucze}})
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
            pokazane, potrzebny, jest_plan, wyniki = [], False, False, {}
            for call in reply["tool_calls"]:
                result = await self.run_tool(session_id, call["name"], call["arguments"])
                if "blad" not in result:
                    wyniki[call["name"]] = result
                history.append({"role": "tool", "tool_name": call["name"],
                                "content": json.dumps(short_result(call["name"], result), ensure_ascii=False)})
                tekst = final_text(call["name"], result)
                pokazane.append(tekst)
                jest_plan = jest_plan or bool(tekst and call["name"] in ("propose_shedding", "propose_restore"))
                # plan od razu po nowych liczbach pacjentów albo przy przeciążeniu: model go nie zgubi ani nie wymyśli obwodów
                potrzebny = potrzebny or (call["name"] == "set_patients" and "blad" not in result) or (
                    call["name"] == "get_status" and str(result.get("uwaga") or "").startswith("PRZECIĄŻENIE"))
            if potrzebny and not jest_plan:
                plan = await self.run_tool(session_id, "propose_shedding", {})
                history.append({"role": "tool", "tool_name": "propose_shedding",
                                "content": json.dumps(short_result("propose_shedding", plan), ensure_ascii=False)})
                pokazane.append(final_text("propose_shedding", plan))
                if "blad" not in plan:
                    wyniki["propose_shedding"] = plan
            if any(pokazane):  # plan pokazuje kod i kończy turę, bez drugiego wywołania modelu
                out = "".join(pokazane)
                await self.say(session_id, out)
                history.append({"role": "assistant", "content": "Wynik pokazany operatorowi."})
                tools.log_blackbox("odpowiedz_agenta", {"tekst": out})
                if "propose_shedding" in wyniki:  # plan już widać; wnioski modelu dochodzą jako osobna wiadomość
                    zmiany = wyniki["set_patients"]["zmiany"] if "set_patients" in wyniki else None
                    await self.wnioski(session_id, dane_do_wnioskow(wyniki["propose_shedding"], zmiany))
                return PromptResponse(stop_reason="end_turn")
        await self.say(session_id, "Przerwano: za dużo kroków narzędzi. Spróbuj zadać pytanie prościej.")
        return PromptResponse(stop_reason="max_turn_requests")

    async def wnioski(self, sid: str, dane: dict) -> None:
        """Sekcja „Wnioski” modelu po planie. Liczby i ID muszą pochodzić z danych: jedna poprawka, potem cisza.
        Błąd, timeout albo pusta odpowiedź = pomijamy po cichu (log na stderr; stdout należy do ACP)."""
        js = json.dumps(dane, ensure_ascii=False, indent=1)
        messages = [{"role": "system", "content": WNIOSKI_PROMPT}, {"role": "user", "content": "Dane z narzędzi:\n" + js}]
        for proba in (1, 2):
            try:
                tekst = (await asyncio.wait_for(llm_wnioski(messages), WNIOSKI_TIMEOUT_S) or "").strip()
            except Exception as e:  # także TimeoutError
                log.warning("wnioski pominięte, błąd modelu (próba %d): %r", proba, e)
                return
            tekst = re.sub(r"<think>.*?</think>", "", tekst, flags=re.S).strip()
            if not tekst:
                log.warning("wnioski pominięte: pusta odpowiedź (próba %d)", proba)
                return
            zle = nieprawidlowe_liczby(tekst, js)
            if not zle:
                out = "**Wnioski** (model; liczby sprawdzone z danymi narzędzi)\n" + tekst + "\n\n"
                await self.say(sid, out)
                tools.log_blackbox("wnioski_agenta", {"tekst": tekst})
                return
            log.warning("wnioski odrzucone (próba %d), liczby spoza danych: %s", proba, zle)
            tools.log_blackbox("wnioski_odrzucone", {"proba": proba, "liczby": zle, "tekst": tekst})
            messages = messages[:2] + [
                {"role": "assistant", "content": tekst},
                {"role": "user", "content": "Te liczby albo ID obwodów NIE występują w danych: " + ", ".join(zle)
                 + ". Napisz wnioski jeszcze raz, używając wyłącznie liczb i ID z danych (bez liczenia i zaokrąglania). "
                 "Gdy nie masz liczby w danych, opisz to słowami."}]
        log.warning("wnioski pominięte: druga próba też zawiera liczby spoza danych")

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
            elif name == "set_patients":
                # tryb i sprawdzenie liczb robi kod ze zdania operatora; model nie decyduje, czy to suma czy nadpisanie
                zdanie = next((m["content"] for m in reversed(self.sessions.get(sid, [])) if m["role"] == "user"), "")
                tryb = tryb_z_tekstu(zdanie)
                args = {**sprawdz_pacjentow(zdanie, args, tools.read_scenario(), tryb), "tryb": tryb}
                result = tools.set_patients(**args)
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
    await acp.run_agent(BlackoutPilotAgent(zeruj_pacjentow=True))


if __name__ == "__main__":
    asyncio.run(main())
