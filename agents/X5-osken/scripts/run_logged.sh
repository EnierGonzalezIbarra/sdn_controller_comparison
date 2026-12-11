#!/usr/bin/env bash
# run_logged.sh — ejecuta UN comando y registra <UTC>\t<comando>\t<rc>.
# Uso: bash agents/X5-osken/scripts/run_logged.sh "<comando>"
# Efectos:
#   1) ejecuta el comando con bash -c desde el directorio de trabajo actual (raíz del repo);
#   2) anade la fila a agents/X5-osken/evidence/install_log.tsv (bitacora cruda o-1 de R4);
#   3) anade la fila a agents/X5-osken/commands.log via agentctl (contrato plan v2 seccion 4);
#   4) propaga el codigo de salida real del comando.
set -u
ROOT="/home/gonzalezibarraenier/sdn_controller_comparison"
RAW="$ROOT/agents/X5-osken/evidence/install_log.tsv"
[ -f "$RAW" ] || printf '' > "$RAW"
cmd="${1:?falta el comando entre comillas}"
utc="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
bash -c "$cmd"
rc=$?
printf '%s\t%s\t%s\n' "$utc" "$cmd" "$rc" >> "$RAW"
python3 "$ROOT/shared/tools/agentctl.py" log X5-osken "$cmd" "$rc"
exit "$rc"
