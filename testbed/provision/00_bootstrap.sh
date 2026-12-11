#!/usr/bin/env bash
# 00_bootstrap.sh — Instalación idempotente del testbed (kit de M0, X3, D-005).
#
# Uso:   bootstrap.sh  (raíz del repo)  o  sudo bash testbed/provision/00_bootstrap.sh
#        INSTALL_LATEX=0 ./bootstrap.sh   omite TeX (X10) en máquinas pequeñas
#        INSTALL_LOG=/ruta/install_log.tsv ./bootstrap.sh
#
# Bitácora: una línea por comando en install_log.tsv: <UTC>\t<comando>\t<rc>,
# requisito o-1 de R4 para la métrica install_steps de E0. Sobrevive a re-ejecuciones.
# Soporta Ubuntu 22.04/24.04+: si no hay systemd (contenedor) arranca OVS a mano y
# usa datapath userspace; si hay <6 núcleos no aborta, registra la desviación y
# deja el aislamiento por cgroups a isolation_test.py (D-006).
set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
LOG="${INSTALL_LOG:-$REPO_ROOT/testbed/provision/install_log.tsv}"
BOOT_LOG="${BOOTSTRAP_LOG:-$REPO_ROOT/testbed/provision/bootstrap.log}"
mkdir -p "$(dirname "$LOG")" "$(dirname "$BOOT_LOG")"
touch "$LOG" "$BOOT_LOG"

if [[ $EUID -ne 0 ]]; then
  exec sudo -n env INSTALL_LOG="$LOG" BOOTSTRAP_LOG="$BOOT_LOG" \
    INSTALL_LATEX="${INSTALL_LATEX:-1}" bash "$0" "$@"
fi

msg() { printf '[bootstrap %s] %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" | tee -a "$BOOT_LOG"; }
step() {
  local cmd="$1" rc
  msg "RUN: $cmd"
  set +e
  eval "$cmd" >>"$BOOT_LOG" 2>&1
  rc=$?
  set -e
  printf '%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$cmd" "$rc" >> "$LOG"
  [[ $rc -eq 0 ]] || msg "WARN rc=$rc: $cmd (ver $BOOT_LOG)"
  return $rc
}
have() { command -v "$1" >/dev/null 2>&1; }
apt_pkgs() {
  local missing=() p
  for p in "$@"; do
    dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep -q '^install ok installed$' || missing+=("$p")
  done
  [[ ${#missing[@]} -eq 0 ]] || step "DEBIAN_FRONTEND=noninteractive apt-get install -y ${missing[*]}"
}
optional() { step "$1" || msg "OPCIONAL no disponible: $1"; }

export DEBIAN_FRONTEND=noninteractive
msg "Bootstrap en $(. /etc/os-release && echo "$PRETTY_NAME") · nucleusos=$(nproc) · usuario=${SUDO_USER:-root}"
# Esperar el lock de apt (Cloud Shell/otros procesos): reintento 60 s, no rompe idempotencia.
for i in $(seq 1 60); do
  if ! sudo -n fuser /var/lib/apt/lists/lock /var/lib/dpkg/lock-frontend >/dev/null 2>&1; then break; fi
  msg "esperando lock de apt (intento $i/60)"; sleep 1
done
step "apt-get update -y"

# ---------------------------------------------------------------- 1. Herramientas del arnés
apt_pkgs git curl wget jq ca-certificates build-essential python3 python3-pip python3-venv \
         iproute2 net-tools ethtool tcpdump tshark iperf3 sysstat cpufrequtils htop cloc \
         openvswitch-switch openvswitch-common mininet
# tshark captura el canal OpenFlow sin root (el arnés corre como usuario)
step "debconf-set-selections <<< 'tshark tshark/install-setuid boolean true' || true"

# ---------------------------------------------------------------- 2. Docker (si falta)
if ! have docker; then
  step "curl -fsSL https://get.docker.com -o /tmp/get-docker.sh"
  step "sh /tmp/get-docker.sh"
fi
step "docker --version"
if ! docker info >/dev/null 2>&1; then
  optional "systemctl enable --now docker"
  optional "dockerd >/var/log/dockerd.log 2>&1 &"
fi
if [[ -n "${SUDO_USER:-}" ]]; then
  getent group tshark >/dev/null 2>&1 || step "groupadd tshark"
  optional "usermod -aG docker,tshark '$SUDO_USER'"
fi

# ---------------------------------------------------------------- 3. OVS sin systemd
if have ovsdb-server && have ovs-vswitchd; then
  OVS_RUN=/var/run/openvswitch
  step "mkdir -p $OVS_RUN /var/log/openvswitch /etc/openvswitch"
  [[ -f /etc/openvswitch/conf.db ]] || step "ovsdb-tool create /etc/openvswitch/conf.db /usr/share/openvswitch/vswitch.ovsschema"
  if pgrep -x ovsdb-server >/dev/null 2>&1; then
    msg "ovsdb-server ya activo"
  else
    step "ovsdb-server --remote=punix:$OVS_RUN/db.sock --remote=ptcp:6640:127.0.0.1 --log-file=/var/log/openvswitch/ovsdb-server.log --pidfile=$OVS_RUN/ovsdb-server.pid --detach"
  fi
  step "ovs-vsctl --no-wait init"
  if pgrep -x ovs-vswitchd >/dev/null 2>&1; then
    msg "ovs-vswitchd ya activo"
  else
    step "ovs-vswitchd --log-file=/var/log/openvswitch/ovs-vswitchd.log --pidfile=$OVS_RUN/ovs-vswitchd.pid --detach"
  fi
  # Sin módulo kernel (núcleo personalizado): datapath userspace por defecto.
  if [[ ! -d /sys/module/openvswitch ]]; then
    msg "AVISO: módulo openvswitch ausente; forzando datapath_type=netdev"
    optional "ovs-vsctl set Open_vSwitch . other_config:datapath-type=netdev"
  fi
  step "ovs-vsctl --version"
  step "ovs-ofctl --version"
else
  msg "ERROR: OVS no se instaló; X3 quedará BLOCKED"
fi
step "mn --version"

# ---------------------------------------------------------------- 4. Aislamiento / ruido
# cpupower puede no existir con núcleos personalizados; nobody swapoff en contenedores.
optional "cpupower frequency-set -g performance"
optional "swapoff -a"
NCPU=$(nproc)
if [[ $NCPU -lt 6 ]]; then
  msg "AVISO D-006a: $NCPU núcleos (<6). No se puede reservar 0-1 vs 2-5; isolation_test.py usará CPU 0 (controlador) vs CPU 1 (datos/carga) y lo registrará."
fi
if [[ -d /sys/fs/cgroup/cpu.max ]]; then
  msg "cgroup v2 disponible: $(cat /sys/fs/cgroup/cpu.max)"
fi

# ---------------------------------------------------------------- 5. Python del arnés
VENV=/opt/arnes-venv
[[ -x $VENV/bin/python ]] || step "python3 -m venv $VENV"
step "$VENV/bin/pip install --disable-pip-version-check -r $REPO_ROOT/testbed/harness/requirements.txt"
step "$VENV/bin/pip install --disable-pip-version-check pytest pyyaml scipy pandas matplotlib scikit-posthocs statsmodels"
step "$VENV/bin/python -c 'import pandas,psutil,pytest,scipy,matplotlib; print(\"arnes python OK\")'"

# ---------------------------------------------------------------- 6. Seguridad (X8)
if ! have syft; then
  optional "curl -sSfL https://raw.githubusercontent.com/anchore/syft/main/install.sh | sh -s -- -b /usr/local/bin"
fi
if ! have grype; then
  optional "curl -sSfL https://raw.githubusercontent.com/anchore/grype/main/install.sh | sh -s -- -b /usr/local/bin"
fi
have syft && step "syft version" || true
have grype && step "grype version" || true

# ---------------------------------------------------------------- 7. LaTeX (X10)
if [[ "${INSTALL_LATEX:-1}" == "1" ]]; then
  if ! have pdflatex; then
    apt_pkgs texlive-xetex texlive-latex-extra texlive-fonts-recommended latexmk
  fi
  step "pdflatex --version"
else
  msg "INSTALL_LATEX=0: se omite TeX (X10 deberá compilarse en otro entorno)"
fi

# ---------------------------------------------------------------- 8. Verificación final
step "$VENV/bin/python $REPO_ROOT/testbed/provision/collect_env.py --out $REPO_ROOT/testbed/provision/env_bootstrap.json"
msg "Bootstrap terminado. Bitácora: $LOG"
msg "Pendiente humano: DIGEST de imágenes (RB-01 §7), puertas G2/G3 y G6."
