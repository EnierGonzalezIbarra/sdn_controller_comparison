#!/usr/bin/env bash
# x6_run.sh — Campaña exploratoria X6-<C> bajo hw.lease (D-008/D-009), con control de
# prerrequisitos: contenedor del controlador en marcha y puerto 6653 a la escucha.
# Uso: bash x6_run.sh ryu ryu-sdn [escenarios]     (escenarios: E0,E1,E2,E3,E4,E6,E7)
set -euo pipefail
C="${1:?falta controlador}"; CONTAINER="${2:?falta contenedor}"
SCEN="${3:-E0,E1,E2,E3,E4,E6,E7}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
X6="$ROOT/agents/X6-$C"
PY=/opt/arnes-venv/bin/python
LOG="$ROOT/shared/tools/agentctl.py"

cd "$ROOT"
[[ -x $X6/../X6-$C ]] || true
[[ -d $X6 ]] || python3 "$LOG" init "X6-$C" "Campaña exploratoria $C" --mode EXPLORATORY

docker inspect -f '{{.State.Running}}' "$CONTAINER" | grep -q true || {
  echo "ERROR: contenedor $CONTAINER no está en marcha"; exit 2; }
timeout 5 bash -c "echo > /dev/tcp/127.0.0.1/6653" 2>/dev/null || {
  echo "ERROR: el controlador no escucha en 6653 (host)"; exit 3; }

TS=$(date -u +%FT%TZ)
python3 "$LOG" log "X6-$C" "campaña exploratoria $C escenarios=$SCEN contenedor=$CONTAINER" 0
sudo -n "$PY" testbed/campaign/exploratory_campaign.py \
  --controller "$C" --container "$CONTAINER" --out "$X6" \
  --scenarios "$SCEN" --repetitions 5 --warmup-s 2 \
  --install-log "$ROOT/agents/X5-$C/install_log.md" \
  2>&1 | tee "$X6/campaign_stdout.log"
python3 "$LOG" log "X6-$C" "campaña terminada $(date -u +%FT%TZ)" 0
python3 "$LOG" input "X6-$C" "X5-$C" "agents/X5-$C/install_log.md" || true
python3 "$LOG" input "X6-$C" "M0" "shared/decisions.md"
python3 "$LOG" input "X6-$C" "M0" "testbed/campaign/exploratory_campaign.py"
echo "campaña X6-$C terminada; completar report.md/claims/references y manifest con agentctl"
