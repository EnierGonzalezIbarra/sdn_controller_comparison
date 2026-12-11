#!/usr/bin/env bash
# 00_bootstrap_arch.sh — Instalación idempotente del testbed en Arch Linux.
#
# Uso:   ./testbed/provision/00_bootstrap_arch.sh
#        sudo bash testbed/provision/00_bootstrap_arch.sh
#        INSTALL_LATEX=0 ./testbed/provision/00_bootstrap_arch.sh
#        INSTALL_MININET=0 ./testbed/provision/00_bootstrap_arch.sh
#        MININET_REF=master ./testbed/provision/00_bootstrap_arch.sh
#        INSTALL_LOG=/ruta/install_log.tsv ./testbed/provision/00_bootstrap_arch.sh
#
# Bitácora: una línea por comando en install_log.tsv: <UTC>\t<comando>\t<rc>.
# Requiere Arch Linux o una distribución compatible con pacman.
# Mininet se instala desde su repositorio upstream si `mn` no está disponible.
set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
LOG="${INSTALL_LOG:-$REPO_ROOT/testbed/provision/install_log.tsv}"
BOOT_LOG="${BOOTSTRAP_LOG:-$REPO_ROOT/testbed/provision/bootstrap.log}"
mkdir -p "$(dirname "$LOG")" "$(dirname "$BOOT_LOG")"
touch "$LOG" "$BOOT_LOG"

have() { command -v "$1" >/dev/null 2>&1; }
systemd_running() { [[ -d /run/systemd/system ]] && have systemctl; }

if [[ $EUID -ne 0 ]]; then
  if ! have sudo; then
    printf 'ERROR: ejecuta este script como root o instala sudo.\n' >&2
    exit 1
  fi
  exec sudo env \
    INSTALL_LOG="$LOG" \
    BOOTSTRAP_LOG="$BOOT_LOG" \
    INSTALL_LATEX="${INSTALL_LATEX:-1}" \
    INSTALL_MININET="${INSTALL_MININET:-1}" \
    MININET_REF="${MININET_REF:-2.3.0}" \
    bash "$0" "$@"
fi

msg() {
  printf '[bootstrap %s] %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" | tee -a "$BOOT_LOG"
}

# Ejecuta comandos en un subshell para que las opciones del shell no se filtren
# entre pasos. Se conserva el código de retorno en install_log.tsv.
step() {
  local cmd="$1" rc
  msg "RUN: $cmd"
  if ( set -o pipefail; eval "$cmd" ) >>"$BOOT_LOG" 2>&1; then
    rc=0
  else
    rc=$?
  fi
  printf '%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$cmd" "$rc" >>"$LOG"
  [[ $rc -eq 0 ]] || msg "WARN rc=$rc: $cmd (ver $BOOT_LOG)"
  return "$rc"
}

optional() {
  step "$1" || msg "OPCIONAL no disponible: $1"
}

pacman_pkgs() {
  local missing=() p
  for p in "$@"; do
    pacman -Qq "$p" >/dev/null 2>&1 || missing+=("$p")
  done
  if [[ ${#missing[@]} -gt 0 ]]; then
    step "pacman -S --needed --noconfirm ${missing[*]}"
  fi
}

# ---------------------------------------------------------------- 0. Validación del sistema y actualización
if [[ ! -r /etc/os-release ]]; then
  msg "ERROR: no se encuentra /etc/os-release; no se puede identificar el sistema."
  exit 1
fi
# shellcheck disable=SC1091
. /etc/os-release
if [[ "${ID:-}" != "arch" && " ${ID_LIKE:-} " != *" arch "* ]]; then
  msg "ERROR: este script está destinado a Arch Linux o derivados compatibles con pacman (ID=${ID:-desconocido})."
  exit 1
fi
if ! have pacman; then
  msg "ERROR: pacman no está disponible."
  exit 1
fi

msg "Bootstrap en ${PRETTY_NAME:-Arch Linux} · kernel=$(uname -r) · núcleos=$(nproc) · usuario=${SUDO_USER:-root}"

# Evita competir con otra operación de pacman. No borra locks: podrían ser válidos.
for ((i = 1; i <= 60; i++)); do
  [[ ! -e /var/lib/pacman/db.lck ]] && break
  msg "esperando lock de pacman (intento $i/60)"
  sleep 1
done
if [[ -e /var/lib/pacman/db.lck ]]; then
  msg "WARN: el lock de pacman sigue presente; se intentará actualizar y se registrará el resultado."
fi

# Arch no soporta actualizaciones parciales: actualizar repositorios y sistema juntos.
step "pacman -Syu --noconfirm"

# ---------------------------------------------------------------- 1. Herramientas del arnés
# wireshark-cli proporciona tshark/dumpcap; openvswitch proporciona OVS y sus units.
pacman_pkgs \
  git curl wget jq ca-certificates base-devel \
  python python-pip \
  iproute2 iputils net-tools ethtool tcpdump wireshark-cli iperf3 \
  sysstat cpupower htop cloc \
  openvswitch docker syft

# ---------------------------------------------------------------- 2. Docker
if have docker; then
  step "docker --version"
  if ! docker info >/dev/null 2>&1; then
    if systemd_running; then
      optional "systemctl enable --now docker.service"
    elif ! pgrep -x dockerd >/dev/null 2>&1; then
      optional "nohup dockerd </dev/null >/var/log/dockerd.log 2>&1 &"
    fi
  fi
  if docker info >/dev/null 2>&1; then
    msg "Docker daemon disponible."
  else
    msg "WARN: Docker está instalado, pero el daemon no responde (ver $BOOT_LOG)."
  fi
else
  msg "ERROR: Docker no está instalado; revisar la salida de pacman."
fi

# Añadir el usuario que invocó sudo a los grupos pertinentes.
# Los cambios de grupos requieren cerrar e iniciar sesión para aplicarse.
if [[ -n "${SUDO_USER:-}" && "${SUDO_USER}" != "root" ]] && id "$SUDO_USER" >/dev/null 2>&1; then
  groups_to_add=()
  if ! getent group docker >/dev/null 2>&1 && have groupadd; then
    step "groupadd docker"
  fi
  getent group docker >/dev/null 2>&1 && groups_to_add+=(docker)
  getent group wireshark >/dev/null 2>&1 && groups_to_add+=(wireshark)
  if [[ ${#groups_to_add[@]} -gt 0 ]]; then
    group_csv="$(IFS=,; printf '%s' "${groups_to_add[*]}")"
    optional "usermod -aG '$group_csv' '$SUDO_USER'"
  else
    msg "WARN: no se encontraron los grupos docker/wireshark para asignar al usuario $SUDO_USER."
  fi
fi

# ---------------------------------------------------------------- 3. Open vSwitch
if have ovsdb-server && have ovs-vswitchd && have ovs-vsctl; then
  OVS_RUN=/run/openvswitch

  # En un host Arch normal, ovs-vswitchd.service inicia también ovsdb-server.service.
  if systemd_running; then
    optional "systemctl enable --now ovs-vswitchd.service"
  fi

  # Fallback para contenedores o sistemas sin systemd.
  if ! pgrep -x ovsdb-server >/dev/null 2>&1; then
    msg "Iniciando ovsdb-server manualmente (sin systemd o unit no disponible)."
    step "install -d -m 0755 '$OVS_RUN' /var/log/openvswitch /etc/openvswitch"
    if [[ ! -f /etc/openvswitch/conf.db ]]; then
      step "ovsdb-tool create /etc/openvswitch/conf.db /usr/share/openvswitch/vswitch.ovsschema"
    fi
    step "ovsdb-server --remote=punix:$OVS_RUN/db.sock --remote=ptcp:6640:127.0.0.1 --remote=db:Open_vSwitch,Open_vSwitch,manager_options --log-file=/var/log/openvswitch/ovsdb-server.log --pidfile=$OVS_RUN/ovsdb-server.pid --detach"
  else
    msg "ovsdb-server ya está activo."
  fi

  step "ovs-vsctl --no-wait init"

  if ! pgrep -x ovs-vswitchd >/dev/null 2>&1; then
    step "ovs-vswitchd unix:$OVS_RUN/db.sock --log-file=/var/log/openvswitch/ovs-vswitchd.log --pidfile=$OVS_RUN/ovs-vswitchd.pid --detach"
  else
    msg "ovs-vswitchd ya está activo."
  fi

  # Intentar cargar el módulo si está disponible en el kernel instalado.
  if [[ ! -d /sys/module/openvswitch ]]; then
    optional "modprobe openvswitch"
  fi
  # En kernels sin el módulo OVS, solicitar el datapath userspace.
  if [[ ! -d /sys/module/openvswitch ]]; then
    msg "AVISO: módulo openvswitch ausente; solicitando datapath_type=netdev."
    optional "ovs-vsctl set Open_vSwitch . other_config:datapath-type=netdev"
  fi

  step "ovs-vsctl --version"
  step "ovs-ofctl --version"
else
  msg "ERROR: OVS no está disponible; X3 quedará BLOCKED."
fi

# ---------------------------------------------------------------- 4. Mininet
# No se presupone un paquete mininet en los repositorios oficiales. Se usa el
# repositorio upstream y el target `make install`; OVS ya se instala con pacman.
install_mininet() {
  local src=/opt/mininet-src
  local ref="${MININET_REF:-2.3.0}"

  if have mn; then
    step "mn --version"
    return 0
  fi
  if [[ "${INSTALL_MININET:-1}" != "1" ]]; then
    msg "INSTALL_MININET=0: se omite Mininet; X3 quedará BLOCKED si no se instala por otra vía."
    return 0
  fi
  if [[ ! "$ref" =~ ^[A-Za-z0-9._/-]+$ ]]; then
    msg "ERROR: MININET_REF contiene caracteres no permitidos: $ref"
    return 1
  fi

  if [[ -d "$src/.git" ]]; then
    step "git -C '$src' fetch --depth 1 origin '$ref' && git -C '$src' checkout --force FETCH_HEAD" || return 1
  elif [[ -e "$src" ]]; then
    msg "ERROR: $src existe, pero no es un clon Git; no se sobrescribirá."
    return 1
  else
    step "git clone --depth 1 --branch '$ref' https://github.com/mininet/mininet.git '$src'" || return 1
  fi

  step "make -C '$src' PYTHON=python3 install" || return 1
  if have mn; then
    step "mn --version"
  else
    msg "ERROR: no se encontró el comando mn después de instalar Mininet."
    return 1
  fi
}

install_mininet || msg "ERROR: Mininet no quedó disponible; X3 quedará BLOCKED."

# ---------------------------------------------------------------- 5. Aislamiento / ruido
optional "cpupower frequency-set -g performance"
optional "swapoff -a"
NCPU=$(nproc)
if [[ $NCPU -lt 6 ]]; then
  msg "AVISO D-006a: $NCPU núcleos (<6). No se puede reservar 0-1 vs 2-5; isolation_test.py usará CPU 0 (controlador) vs CPU 1 (datos/carga) y lo registrará."
fi
# cpu.max es un archivo en cgroup v2, no un directorio.
if [[ -f /sys/fs/cgroup/cpu.max ]]; then
  msg "cgroup v2 disponible: $(cat /sys/fs/cgroup/cpu.max)"
fi

# ---------------------------------------------------------------- 6. Python del arnés
VENV=/opt/arnes-venv
REQ_FILE="$REPO_ROOT/testbed/harness/requirements.txt"
if [[ ! -x "$VENV/bin/python" ]]; then
  printf -v Q_VENV '%q' "$VENV"
  step "python -m venv $Q_VENV"
fi

printf -v Q_PY '%q' "$VENV/bin/python"
printf -v Q_REQ '%q' "$REQ_FILE"
step "$Q_PY -m pip install --disable-pip-version-check -r $Q_REQ"
step "$Q_PY -m pip install --disable-pip-version-check pytest pyyaml scipy pandas matplotlib scikit-posthocs statsmodels"
step "$Q_PY -c 'import pandas,psutil,pytest,scipy,matplotlib; print(\"arnes python OK\")'"

# ---------------------------------------------------------------- 7. Seguridad (X8)
# Syft se instala desde Extra; Grype se instala mediante el instalador upstream.
if ! have syft; then
  optional "pacman -S --needed --noconfirm syft"
fi
if ! have grype; then
  optional "curl -sSfL https://get.anchore.io/grype | sh -s -- -b /usr/local/bin"
fi
have syft && step "syft version" || msg "WARN: syft no está disponible."
have grype && step "grype version" || msg "WARN: grype no está disponible."

# ---------------------------------------------------------------- 8. LaTeX (X10)
if [[ "${INSTALL_LATEX:-1}" == "1" ]]; then
  # latexmk forma parte de texlive-binextra en Arch.
  pacman_pkgs texlive-xetex texlive-latex texlive-latexrecommended \
    texlive-latexextra texlive-fontsrecommended texlive-binextra
  step "pdflatex --version"
  step "latexmk --version"
else
  msg "INSTALL_LATEX=0: se omite TeX (X10 deberá compilarse en otro entorno)."
fi

# ---------------------------------------------------------------- 9. Verificación final
printf -v Q_COLLECT '%q' "$REPO_ROOT/testbed/provision/collect_env.py"
printf -v Q_ENV_OUT '%q' "$REPO_ROOT/testbed/provision/env_bootstrap.json"
step "$Q_PY $Q_COLLECT --out $Q_ENV_OUT"
msg "Bootstrap terminado. Bitácora: $LOG"
msg "Pendiente humano: DIGEST de imágenes (RB-01 §7), puertas G2/G3 y G6."

