# Dockerfile — Faucet 1.10.12 (versions.lock.yaml, commit del tag 29b167bd92b35431ff678e1e3677823405de7636).
# Basado en el kit de M0 (testbed/controllers/Dockerfile.faucet) y en el Dockerfile.faucet
# oficial del proyecto (tag 1.10.12): pip install + COPY de la config + CMD ["faucet"].
#
# DIFFS documentados frente al kit de M0 (kit = INPUT, D-005):
#   1. CMD: el kit usa ["faucet", "--config", "/etc/faucet/faucet.yaml"], pero el script
#      «faucet» de 1.10.12 (faucet/__main__.py del tag, evidence/sources/) NO acepta
#      --config: argparse fallaría con «unrecognized arguments». La ruta del config se
#      selecciona con la variable documentada FAUCET_CONFIG (docs «Environment variables»,
#      por defecto ya es /etc/faucet/faucet.yaml). Corregido: CMD ["faucet"] como el
#      Dockerfile.faucet oficial del proyecto.
#   2. EXPOSE: el kit expone 6653 9497; 9497 no es puerto por defecto documentado de
#      Faucet 1.10.12. Corregido a 6653 (OpenFlow) y 9302 (Prometheus, FAUCET_PROMETHEUS_PORT).
#   3. FROM fijado por el RepoDigest REAL de python:3.11-slim observado en esta máquina
#      (el placeholder sha256:REEMPLAZAR_EN_RB01 del kit se resuelve en RB-01 §7).
# Instalación repetible desde cero: scripts/build_faucet_image.py (bitácora en install_log.md).
FROM python:3.11-slim@sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34

ARG FAUCET_VERSION=1.10.12
ENV FAUCET_CONFIG=/etc/faucet/faucet.yaml \
    FAUCET_LOG=/var/log/faucet/faucet.log \
    FAUCET_EXCEPTION_LOG=/var/log/faucet/faucet_exception.log

# pytricia>=1.0.0 (dependencia de faucet) solo publica sdist en PyPI (sin ruedas cp311:
# https://pypi.org/pypi/pytricia/json) y es una extensión C ⇒ hace falta toolchain:
# gcc Y libc6-dev (python:3.11-slim no trae cabeceras de libc: sin libc6-dev falla con
# «fatal error: assert.h: No such file or directory», error real capturado en
# evidence/pip_pytricia_diagnostico.txt). Los headers de Python (/usr/local/include/
# python3.11/Python.h) SÍ vienen en la imagen oficial. Ambos paquetes se purgan en la
# MISMA capa para no engordar la imagen final. Paso documentado en install_log.md
# (dimensión J: requisitos de instalación, no afinación).
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libc6-dev \
    && pip install --no-cache-dir "faucet==${FAUCET_VERSION}" \
    && pip show faucet | grep -q "Version: ${FAUCET_VERSION}" \
    && faucet -V | grep -q "Faucet ${FAUCET_VERSION}" \
    && apt-get purge -y --auto-remove gcc libc6-dev \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /var/log/faucet

COPY reference_app/faucet.yaml /etc/faucet/faucet.yaml

EXPOSE 6653 9302
# La lógica de reenvío es la del controlador (config declarativa); no recibe app externa (plan v1).
CMD ["faucet"]
