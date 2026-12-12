# Dockerfile — Controlador Ryu 4.34 (agente X5-RY, congelación 2026-12-10)
#
# Versión congelada (shared/versions.lock.yaml): ryu 4.34
#   commit_sha: c776e4cb68600b2ee0a4f38364f4a355502777f1 (tag v4.34, ligero)
# PyPI declara Ryu 4.34 hasta Python 3.7 → imagen base python:3.7-slim.
# El intento real de instalar ryu==4.34 en el Python del sistema (3.12) falla
# (ryu/hooks.py vs setuptools moderno) y está documentado como resultado de la
# dimensión J: evidence/logs/j_py312_pip_install.log
FROM python:3.7-slim

# Dependencias de construcción fijadas: pbr 5.x y setuptools 59.8.0 son la pareja
# contemporánea a Ryu 4.34 (mayo 2020) y evitan el fallo del hook pbr con
# setuptools modernos (mismo síntoma que en Python 3.12, dimensión J).
# --no-build-isolation hace que la instalación use ESTAS versiones fijadas.
#
# eventlet==0.30.1 + greenlet==0.4.17: con la resolución por defecto (eventlet
# 0.38.2) ryu-manager 4.34 no arranca: ryu/app/wsgi.py hace
# `from eventlet.wsgi import ALREADY_HANDLED`, y esa constante se eliminó en
# eventlet 0.31.0 (verificado en los wheels: presente en 0.30.1, ausente en
# 0.31.1 en adelante; fallo real registrado en la bitácora de instalación).
# Ryu 4.34 declara eventlet>=0.18.2 SIN cota superior (requires.txt del sdist),
# por lo que el propio pip elige una versión rota: fricción documentada (dim. J).
# H1 exige el hub eventlet para Ryu (RB-06 §1), así que NO se sustituye eventlet.
RUN pip install --no-cache-dir "setuptools==59.8.0" "pbr==5.11.1" \
 && pip install --no-cache-dir --no-build-isolation "ryu==4.34" \
      "eventlet==0.30.1" "greenlet==0.4.17"

WORKDIR /app
COPY reference_app/simple_switch_13.py /app/simple_switch_13.py
COPY configs/ryu.conf /app/ryu.conf

# H1: hub eventlet para Ryu (RB-06 §1). La variable la lee ryu-manager 4.34.
ENV RYU_HUB_TYPE=eventlet

EXPOSE 6653
CMD ["ryu-manager", "--config-file", "/app/ryu.conf", "/app/simple_switch_13.py"]
