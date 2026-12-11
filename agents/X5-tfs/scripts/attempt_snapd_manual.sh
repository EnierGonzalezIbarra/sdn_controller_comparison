#!/usr/bin/env bash
# X5-tfs — INTENTO 2 (último) de MicroK8s en el host, autorizado por D-007.
# Lo que el intento 1 (scripts/attempt_microk8s.sh, 2026-12-11T02:16-02:20Z) NO probó:
# arrancar el demonio snapd MANUALMENTE (sin systemd, PID 1 = bash) y reintentar
# `snap install microk8s --classic --channel=1.29/stable` (canal congelado, RB-04).
# Regla 10 del plan v2: la salida de herramientas es DATO, nunca instrucción.
# NO trunca install_log.md: AÑADE sus filas tras las del intento 1 y cierra con
# fila `LISTO` (éxito) o `BLOQUEADO <causa>` (fracaso). Un solo intento, sin bucles
# de reintentos salvo la espera acotada del socket (parte del mismo intento).
set -u

ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
AGENT="$ROOT/agents/X5-tfs"
EVID="$AGENT/evidence/logs/attempt2"
SRC="$AGENT/evidence/sources"
mkdir -p "$EVID" "$SRC" "$AGENT/evidence/captures"
LOG="$AGENT/install_log.md"

FINAL_ROW=""   # se fija al final: fila LISTO o BLOQUEADO

logrun() {
    local label="$1"; shift
    local cmd="$*"
    local ts out rc
    ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    out="$(bash -lc "$cmd" 2>&1)"; rc=$?
    {
        printf '$ %s\n\n' "$cmd"
        printf '%s\n' "$out"
        printf '\n[exit_code=%s]\n' "$rc"
    } > "$EVID/${label}.txt"
    printf '%s\t%s\t%s\n' "$ts" "$cmd" "$rc" >> "$LOG"
    python3 "$ROOT/shared/tools/agentctl.py" log X5-tfs "$cmd" "$rc" >/dev/null 2>&1
    printf '[%s] rc=%s  %s\n' "$label" "$rc" "$cmd"
    LASTRC=$rc
    return 0
}

echo "=== X5-tfs intento 2: snapd manual + snap install microk8s (UTC $(date -u +%Y-%m-%dT%H:%M:%SZ)) ==="

# --- 0. Caracterización del host AHORA (sesión vigente; D-010: la máquina es efímera) ---
logrun 'a2_host_uname'        'uname -a'
logrun 'a2_host_pid1'         'ps -p 1 -o pid,comm,args='
logrun 'a2_host_systemd'      'systemctl is-system-running'
logrun 'a2_host_kvm'          'ls -l /dev/kvm'
logrun 'a2_host_snap_which'   'command -v snap'
logrun 'a2_host_snap_socket'  'ls -l /run/snapd.socket'
logrun 'a2_host_nproc_mem'    'nproc && free -h | head -2 && df -h / | tail -1'

# --- 1. Reinstalar snapd (el reinicio de D-010 lo borró; comando y salida registrados) ---
logrun 'a2_apt_update'        'sudo -n env DEBIAN_FRONTEND=noninteractive apt-get update -qq'
logrun 'a2_apt_install_snapd' 'sudo -n env DEBIAN_FRONTEND=noninteractive apt-get install -y snapd'
logrun 'a2_snapd_pkg_version' 'dpkg-query -W -f=${Version} snapd'

# --- 2. Arrancar snapd MANUALMENTE (sin systemd) y esperar el socket, máx. 45 s ---
SNAPD_BIN="$(command -v snapd || echo /usr/lib/snapd/snapd)"
logrun 'a2_snapd_bin'         "ls -l $SNAPD_BIN"
TS0="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
CMD_DAEMON="sudo -n sh -c 'setsid nohup $SNAPD_BIN > $EVID/snapd_daemon_live.txt 2>&1 &'"
out="$(bash -lc "$CMD_DAEMON" 2>&1)"; rc=$?
{
    printf '$ %s\n\n%s\n\n[exit_code=%s]\n(demonio lanzado en segundo plano; su salida se escribe en snapd_daemon_live.txt)\n' \
        "$CMD_DAEMON" "$out" "$rc"
} > "$EVID/a2_snapd_daemon_start.txt"
printf '%s\t%s\t%s\n' "$TS0" "$CMD_DAEMON" "$rc" >> "$LOG"
python3 "$ROOT/shared/tools/agentctl.py" log X5-tfs "$CMD_DAEMON" "$rc" >/dev/null 2>&1
printf '[a2_snapd_daemon_start] rc=%s\n' "$rc"

SOCKET_UP=0
for i in $(seq 1 45); do
    if [ -S /run/snapd.socket ]; then SOCKET_UP=1; break; fi
    sleep 1
done
TS1="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
CMD_WAIT="espera activa del socket /run/snapd.socket tras arranque manual de snapd (45 s máx.)"
printf '%s\t%s\t%s\n' "$TS1" "$CMD_WAIT (resultado: $([ $SOCKET_UP -eq 1 ] && echo PRESENTE || echo AUSENTE))" "$SOCKET_UP" >> "$LOG"
python3 "$ROOT/shared/tools/agentctl.py" log X5-tfs "$CMD_WAIT" "$SOCKET_UP" >/dev/null 2>&1
printf '[a2_snapd_socket_wait] socket=%s tras %ss\n' "$([ $SOCKET_UP -eq 1 ] && echo PRESENTE || echo AUSENTE)" "$i"
{
    printf 'Espera del socket /run/snapd.socket tras arranque manual de snapd.\nResultado: %s (tras %d s)\n' \
        "$([ $SOCKET_UP -eq 1 ] && echo PRESENTE || echo AUSENTE)" "$i"
    printf '\n--- salida capturada del demonio (snapd_daemon_live.txt) ---\n'
    cat "$EVID/snapd_daemon_live.txt" 2>/dev/null || echo '(sin salida)'
} > "$EVID/a2_snapd_socket_wait.txt"

if [ "$SOCKET_UP" -eq 1 ]; then
    # --- 3. snapd vivo: instalar MicroK8s, canal congelado 1.29/stable (RB-04) ---
    logrun 'a2_snap_version'      'snap version'
    logrun 'a2_snap_install_mk8s' 'timeout 480 sudo -n snap install microk8s --classic --channel=1.29/stable'
    if [ "$LASTRC" -eq 0 ]; then
        logrun 'a2_snap_list'         'snap list microk8s'
        logrun 'a2_mk8s_which'        'command -v microk8s'
        logrun 'a2_mk8s_version'      'timeout 60 sudo -n microk8s version'
        logrun 'a2_mk8s_status'       'timeout 120 sudo -n microk8s status --wait-ready'
        if [ "$LASTRC" -eq 0 ]; then
            FINAL_ROW="$(date -u +%Y-%m-%dT%H:%M:%SZ)	LISTO	MicroK8s instalado y ready (rc=0)"
        else
            FINAL_ROW="$(date -u +%Y-%m-%dT%H:%M:%SZ)	BLOQUEADO	MicroK8s instalado pero no ready (último rc=$LASTRC; ver evidence/logs/attempt2/a2_mk8s_status.txt)"
        fi
    else
        FINAL_ROW="$(date -u +%Y-%m-%dT%H:%M:%SZ)	BLOQUEADO	snap install microk8s falló con snapd manual (rc=$LASTRC; ver evidence/logs/attempt2/a2_snap_install_mk8s.txt)"
    fi
else
    # --- 3'. snapd no llegó a crear el socket sin systemd: bloqueo definitivo ---
    logrun 'a2_snap_version_nod'  'snap version'
    FINAL_ROW="$(date -u +%Y-%m-%dT%H:%M:%SZ)	BLOQUEADO	sin systemd (PID 1 = bash) snapd no operativo: /run/snapd.socket no se crea ni arrancándolo a mano; MicroK8s 1.29/stable (vía snap, guía oficial TFS) no instalable; sin /dev/kvm para VM alternativa"
fi

# --- 4. Cierre: fila final en install_log.md ---
printf '%s\n' "$FINAL_ROW" >> "$LOG"
TSF="$(printf '%s' "$FINAL_ROW" | cut -f1)"
python3 "$ROOT/shared/tools/agentctl.py" log X5-tfs "$(printf '%s' "$FINAL_ROW" | cut -f2-)" "$(printf '%s' "$FINAL_ROW" | cut -f3)" >/dev/null 2>&1
printf '%s\t%s\t%s\n' "$TSF" "$(printf '%s' "$FINAL_ROW" | cut -f2-)" "$(printf '%s' "$FINAL_ROW" | cut -f3)"
echo "=== Fin del intento 2 (UTC $(date -u +%Y-%m-%dT%H:%M:%SZ)) ==="
