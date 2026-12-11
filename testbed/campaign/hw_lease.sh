#!/usr/bin/env bash
# hw_lease.sh — Arrendamiento exclusivo del hardware (plan v2 §6: «solo las mediciones compiten
# por el hardware»; una campaña a la vez). Uso:
#   bash hw_lease.sh acquire "X6-RY"     → 0 si se obtiene el lease
#   bash hw_lease.sh refresh "X6-RY"     → refresca la marca de tiempo (llamar por corrida)
#   bash hw_lease.sh release "X6-RY"     → libera
# El arnés (orchestrator.py) se niega a medir sin lease vigente (< 2 h).
set -euo pipefail
LEASE="${LEASE:-$(dirname "$0")/../../shared/locks/hw.lease}"
mkdir -p "$(dirname "$LEASE")"

case "${1:-}" in
  acquire)
    exec 9>>"$LEASE"   # no truncar: preserva el mensaje del titular actual si está ocupado
    if flock -n 9; then
      echo "TITULAR: ${2:?falta el titular} · DESDE: $(date -u +%FT%TZ)" > "$LEASE"
      flock -u 9
      echo "lease adquirido por $2 en $LEASE"
    else
      echo "lease OCUPADO por: $(cat "$LEASE")"; exit 1
    fi ;;
  refresh)
    [[ -s "$LEASE" ]] || { echo "no hay lease que refrescar"; exit 1; }
    touch "$LEASE"; echo "lease refrescado: $(date -u +%FT%TZ)" ;;
  release)
    echo "sin titular" > "$LEASE"
    echo "lease liberado" ;;
  *)
    echo "uso: $0 {acquire|refresh|release} <titular>"; exit 2 ;;
esac
