# RB-01 · Provisionamiento desde cero (X3, tareas 1–3)

**Objetivo:** escritorio Ubuntu 22.04 LTS listo y auditable. Todo instalable con un script
(criterio de aceptación X3). Duración estimada: 1–2 h.

## 1. Requisitos del escritorio
- Ubuntu 22.04 LTS, ≥ 8 hilos lógicos, ≥ 16 GB RAM (plan v1 §«Preparación del testbed»).
- Conexión a internet SOLO para instalar; las mediciones no la necesitan (y el monitor de
  contaminación penaliza cargas ajenas).

## 2. Ejecutar el bootstrap

```bash
cd testbed/provision
sudo bash 00_bootstrap.sh          # idempotente; bitácora en install_log.tsv + bootstrap.log
```

El script: instala Mininet, Open vSwitch, tshark, docker, iperf3, pidstat (sysstat), cloc,
cpufrequtils; activa `openvswitch-switch`; fija gobernador `performance`; desactiva swap;
verifica ≥ 6 núcleos; crea el venv del arnés en `/opt/arnes-venv`.

## 3. Verificación post-bootstrap

```bash
source /opt/arnes-venv/bin/activate
python3 collect_env.py --out /tmp/env_check.json   # debe terminar sin excepciones
ovs-vsctl show                                      # bridge vacío, servicio activo
mn --version && ovs-ofctl --version && tshark --version | head -1
docker run --rm hello-world                         # docker operativo
```

Registra las versiones EXACTAS de OVS, Mininet y tshark en `campaign_log.md` (dimensión A del
manifiesto del entorno; `env_fingerprint` las congela por corrida).

## 4. Núcleos reservados
- Controlador: núcleos **0–1** (lo aplica docker-compose: `cpuset: 0-1`).
- Plano de datos + carga: núcleos **2–5** (`taskset -c 2-5 mn …`; el bootstrap lo deja listo).
- NO uses `isolcpus` del kernel: contamina la comparabilidad con otros estudios y complica
  docker; el aislamiento se demuestra con `isolation_test.py` (RB-02).

## 5. El arnés sin sudo
```bash
newgrp docker          # o relogin: el bootstrap añadió el usuario a los grupos docker y tshark
```

## 6. VM de TeraFlowSDN
En paralelo, preparar la VM según **RB-04** (MicroK8s; no depende de este escritorio).

## 7. Fijar imágenes por DIGEST (paso humano, obligatorio)

Construir y anotar el digest de cada imagen ANTES de RB-06 (imágenes fijadas por digest, plan v1):

```bash
cd testbed/controllers
docker build -f Dockerfile.ryu         -t sdn-bench/ryu .
docker build -f Dockerfile.osken       -t sdn-bench/osken .
docker build -f Dockerfile.faucet      -t sdn-bench/faucet .
docker images --digests | grep sdn-bench     # anota repo:tag + sha256 en .env
cat > .env <<'EOF'
RYU_IMAGE=sdn-bench/ryu:latest@sha256:<digest>
OSKEN_IMAGE=sdn-bench/osken:latest@sha256:<digest>
FAUCET_IMAGE=sdn-bench/faucet:latest@sha256:<digest>
ONOS_IMAGE=onosproject/onos:2.7.0@sha256:<digest-verificado-con-docker-pull>
ODL_IMAGE=opendaylight/opendaylight:<tag-chromium>@sha256:<digest>
EOF
```

Para las imágenes oficiales (`onosproject/onos:2.7.0`, ODL Chromium) el digest se obtiene con
`docker pull` y se registra con la fecha de consulta. Los `sha256:REEMPLAZAR_EN_RB01` de los
Dockerfiles base se sustituyen en este paso. Registra CADA digest y su fecha en
`shared/decisions.md` vía M0 (son parte del manifiesto reproducible).

## 8. Criterios de salida de este runbook
- [ ] `install_log.tsv` con 0 códigos de salida ≠ 0
- [ ] `collect_env.py` genera env.json con menos de 2 campos NO_VERIFICADO (los faltantes se
      declaran, no se inventan)
- [ ] digests de las 5 imágenes anotados con fecha
- [ ] swap desactivado y gobernador `performance` verificados en env.json
