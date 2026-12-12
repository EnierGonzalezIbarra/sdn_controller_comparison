# Dockerfile — os-ken 5.0.0 (versions.lock.yaml, congelación 2026-12-10) sobre python:3.11-slim.
# Orden de M0 para X5-OK: os-ken 5.0.0 exige Python >=3.10 (requires_python PyPI; classifiers
# 3.10-3.13) y la imagen base indicada es python:3.11-slim.
#
# DIFERENCIA RESPECTO AL KIT (testbed/controllers/Dockerfile.osken, diff documentado en
# report.md §7): el kit usa python:3.12-slim@sha256:REEMPLAZAR_EN_RB01 (marcador pendiente de
# RB-01 §7). Aquí se fija la base por etiqueta y se registra su digest REAL (config Id de
# docker image inspect) en evidence/image_digest.txt; NUNCA se inventa un RepoDigest.
# La versión del controlador (os-ken==5.0.0) es idéntica al kit y NO es negociable.
FROM python:3.11-slim

ARG OSKEN_VERSION=5.0.0
RUN pip install --no-cache-dir "os-ken==${OSKEN_VERSION}"

# Verificación de la versión congelada por metadatos del paquete: el build falla si no es 5.0.0.
RUN pip show os-ken | grep -q "Version: ${OSKEN_VERSION}"

COPY reference_app/simple_switch_13.py /apps/osken_app/simple_switch_13.py
COPY scripts/osken_launch.py /apps/osken_launch.py

# CORRECCIÓN 5.0.0 (RB-06 §1, anotada en install_log.md): os-ken 5.0.0 eliminó el lanzador.
# Ni las CLI (`osken-manager`) ni el módulo del kit (`python3 -m osken.cmd.manager`) existen
# (pyproject.toml del tag: packages=["os_ken"], sin [project.scripts]; os_ken/cmd ausente).
# El punto de entrada documentado equivalente es AppManager.run_apps([...]) de la librería.
# Puerto OpenFlow del plan v1: 6653. Con network_mode: host (compose) se enlaza en el host.
EXPOSE 6653
CMD ["python3", "/apps/osken_launch.py", "/apps/osken_app/simple_switch_13.py"]
