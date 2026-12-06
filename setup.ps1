# Blackout Pilot - przygotowanie srodowiska na Windows.
# Uruchom w katalogu repo:
#   powershell -ExecutionPolicy Bypass -File setup.ps1          (venv + pakiety)
#   powershell -ExecutionPolicy Bypass -File setup.ps1 -Test    (plus tests/test_smoke.py)
# Skrypt mozna uruchamiac wielokrotnie: istniejacy .venv zostaje, pakiety sa doinstalowane.
param([switch]$Test)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$Py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (Get-Command uv -ErrorAction SilentlyContinue) {
    if (-not (Test-Path $Py)) { uv venv -p 3.12 .venv; if ($LASTEXITCODE) { exit 1 } }
    uv pip install --python $Py -r requirements.txt
    if ($LASTEXITCODE) { exit 1 }
} else {
    Write-Host "Brak uv - uzywam python -m venv i pip (wolniej). Szybciej: https://docs.astral.sh/uv/"
    if (-not (Test-Path $Py)) {
        if (Get-Command py -ErrorAction SilentlyContinue) { py -3.12 -m venv .venv } else { python -m venv .venv }
        if ($LASTEXITCODE) { Write-Host "Nie udalo sie utworzyc .venv. Potrzebny Python 3.12."; exit 1 }
    }
    & $Py -m pip install --upgrade pip
    & $Py -m pip install -r requirements.txt
    if ($LASTEXITCODE) { exit 1 }
}

& $Py -c "import acp, ollama, yaml, numpy, streamlit; print('Pakiety OK')"
if ($LASTEXITCODE) { exit 1 }

if ($Test) {
    Write-Host "tests/test_smoke.py resetuje scenariusz w runtime/telemetry.db do stanu 'po wypadku'."
    & $Py tests/test_smoke.py
    if ($LASTEXITCODE) { exit 1 }
}

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host ""
    Write-Host "Ollama nie jest zainstalowana (potrzebna tylko agentowi z prawdziwym modelem):"
    Write-Host "  https://ollama.com/download, potem: ollama pull qwen3:14b"
}

$PyJson = $Py.Replace("\", "\\")
$AgentJson = (Join-Path $PSScriptRoot "src\agent.py").Replace("\", "\\")
Write-Host ""
Write-Host "Gotowe. Wpis do $env:USERPROFILE\.jetbrains\acp.json:"
Write-Host @"
{
  "agent_servers": {
    "Blackout Pilot": {
      "command": "$PyJson",
      "args": ["$AgentJson"],
      "env": { "BLACKOUT_PILOT_MODEL": "qwen3:14b" }
    }
  }
}
"@
Write-Host ""
Write-Host "Dalej: .venv\Scripts\python.exe src/simulator.py reset"
Write-Host "       .venv\Scripts\streamlit.exe run src/dashboard.py"
