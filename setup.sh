#!/usr/bin/env bash
# Blackout Pilot — przygotowanie środowiska na macOS/Linux.
# Uruchom w katalogu repo:
#   bash setup.sh          (venv + pakiety)
#   bash setup.sh --test   (plus tests/test_smoke.py)
# Skrypt można uruchamiać wielokrotnie: istniejący .venv zostaje, pakiety są doinstalowane.
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$(pwd)"
PY="$ROOT/.venv/bin/python"

if command -v uv >/dev/null 2>&1; then
    [ -x "$PY" ] || uv venv -p 3.12 .venv
    uv pip install --python "$PY" -r requirements.txt
else
    echo "Brak uv — używam python3 -m venv i pip (wolniej). Szybciej: https://docs.astral.sh/uv/"
    [ -x "$PY" ] || { command -v python3.12 >/dev/null 2>&1 && python3.12 -m venv .venv || python3 -m venv .venv; }
    "$PY" -m pip install --upgrade pip
    "$PY" -m pip install -r requirements.txt
fi

"$PY" -c "import acp, ollama, yaml, numpy, streamlit; print('Pakiety OK')"

if [ "${1:-}" = "--test" ]; then
    echo "tests/test_smoke.py resetuje scenariusz w runtime/telemetry.db do stanu „po wypadku”."
    "$PY" tests/test_smoke.py
fi

if ! command -v ollama >/dev/null 2>&1; then
    echo
    echo "Ollama nie jest zainstalowana (potrzebna tylko agentowi z prawdziwym modelem):"
    echo "  https://ollama.com/download, potem: ollama pull qwen3:14b"
fi

cat <<EOF

Gotowe. Wpis do ~/.jetbrains/acp.json:
{
  "agent_servers": {
    "Blackout Pilot": {
      "command": "$PY",
      "args": ["$ROOT/src/agent.py"],
      "env": { "BLACKOUT_PILOT_MODEL": "qwen3:14b" }
    }
  }
}

Dalej: .venv/bin/python src/simulator.py reset
       .venv/bin/streamlit run src/dashboard.py
EOF
