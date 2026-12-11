#!/usr/bin/env bash
# 00_bootstrap.sh — Instalación desde cero del testbed (X3, tareas 1–3 del plan v2 §3).
# Objetivo: dejar el escritorio Ubuntu 22.04 LTS listo, idempotente y auditable.
# Uso:      sudo bash 00_bootstrap.sh            (idempotente: puede re-ejecutarse)
# Bitácora: cada comando queda en install_log.tsv (formato «una línea por comando»,
#           requisito o-1 de R4 para la métrica install_steps de E0).
set -euo pipefail

LOG="$(pwd)/install_log.tsv"
msg()  { printf '[bootstrap %s] %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" | tee -a bootstrap.log; }
step() { # step <comando> — registra en TSV: fecha, comando, código de salida
  local cmd="$1"; msg "RUN: $cmd"
  if eval "$cmd" 2>&1 | tee -a bootstrap.log; then printf '%s\t%s\t0\n' "$(date -u +%FT%TZ)" "$cmd" >> "$LOG"
  else rc=$?; printf '%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$cmd" "$rc" >> "$LOG"; return $rc; fi
}

[[ $EUID -eq 0 ]] || { msg "ERROR: ejecutar con sudo"; exit 1; }
grep -q 22.04 /etc/os-release || msg "AVISO: este script fue probado para Ubuntu 22.04; revisar /etc/os-release"
mkdir -p /var/log/testbed

# ---------------------------------------------------------------- 1. Paquetes base
export DEBIAN_FRONTEND=noninteractive
step "apt-get update -y"
step "apt-get install -y git python3 python3-pip python3-venv curl wget jq ethtool \
      openvswitch openvswitch-testcontroller mininet tshark iperf3 sysstat cpufrequtils \
      linux-tools-common linux-tools-generic htop cloc tcpdump"

# tshark sin prompt de usuario no-root (el arnés captura el canal OpenFlow)
step "debconf-set-selections <<< 'tshark tshark/install-setuid boolean true' || true"

# ---------------------------------------------------------------- 2. Docker
if ! command -v docker >/dev/null 2>&1; then
  step "curl -fsSL https://get.docker.com -o /tmp/get-docker.sh"
  step "sh /tmp/get-docker.sh"
fi
step "docker --version"

# ---------------------------------------------------------------- 3. Servicios y plan de datos
step "systemctl enable --now openvswitch-switch"
step "ovs-vsctl --version"
step "mn --version"

# El testbed NO usa el test-controller de Mininet: los switches apuntan al controlador real (puerto 6653).
step "ovs-vsctl set-manager ptcp:6640 2>/dev/null || true"

# ---------------------------------------------------------------- 4. Entorno de medición limpio
# Gobernador performance y swap desactivado (plan v1 «Ruido»); ambos pasos son parte del
# protocolo, NO una afinación de controlador, y quedan registrados en env.json.
step "cpupower frequency-set -g performance || true"
step "swapoff -a"
step "sed -i.bak -E 's/^[^#].*swap/#&/' /etc/fstab"

# ---------------------------------------------------------------- 5. Núcleos reservados (aislamiento)
# Controlador: núcleos 0–1 · plano de datos y carga: núcleos 2–5 (plan v1 §«Preparación»).
# El aislamiento por cpuset se aplica en docker-compose.yml; aquí solo se documenta y se
# avisa si la máquina no tiene >= 6 núcleos.
NCPU=$(nproc)
if [[ $NCPU -lt 6 ]]; then
  msg "ERROR: se requieren >= 6 núcleos (>= 8 recomendados); esta máquina tiene $NCPU"; exit 2
fi
msg "Núcleos: $NCPU — controlador=0-1, datos+carga=2-5 (demostración en isolation_test.py)"

# ---------------------------------------------------------------- 6. Usuario del arnés
ARNES_USER="${SUDO_USER:-$USER}"
usermod -aG docker,tshark "$ARNES_USER" 2>/dev/null || true
msg "Añade los grupos con 'newgrp docker' o relogin antes de usar el arnés sin sudo."

# ---------------------------------------------------------------- 7. Python del arnés
# El arnés corre en el host (no en contenedores) para psutil/tshark sobre el sistema completo.
python3 -m venv /opt/arnes-venv 2>/dev/null || step "python3 -m venv /opt/arnes-venv"
step "/opt/arnes-venv/bin/pip install -r $(dirname "$0")/../harness/requirements.txt"

msg "Bootstrap terminado. Verificar con: python3 ../provision/collect_env.py --out env.json"
msg "Pendiente humano: fijar DIGESTS de imágenes (RB-01 §7) antes de RB-06."
