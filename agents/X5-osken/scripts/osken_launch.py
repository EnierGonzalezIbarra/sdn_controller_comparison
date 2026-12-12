#!/usr/bin/env python3
"""Lanzador del controlador os-ken 5.0.0 — corrección del punto de entrada (RB-06 §1).

POR QUÉ EXISTE: os-ken 5.0.0 eliminó el lanzador CLI. Verificado empíricamente y en el
tag congelado (5.0.0, commit 1f6cf52):
  - pyproject.toml del tag declara [tool.setuptools] packages = ["os_ken"] y NO declara
    [project.scripts]: no hay entry points (sin entry_points.txt en el wheel).
  - os_ken/cmd no existe ni en el árbol del tag ni en el wheel instalado.
  - El kit (testbed/controllers/Dockerfile.osken, docker-compose.yml, RB-06) lanzaba
    `python3 -m osken.cmd.manager`, que falla con ModuleNotFoundError (bitácora rc=1).
PUNTO DE ENTRADA DOCUMENTADO: el antiguo `osken-manager <app>` era un envoltorio de la
librería; su equivalente en 5.0.0 es AppManager.run_apps(app_lists) (staticmethod público
de os_ken.base.app_manager: carga, instancia y bloquea — inspect.getsource verificado).
RB-06 §1 permite esta corrección con registro en la bitácora y NUNCA cambiar de versión.

Uso: python3 osken_launch.py [app ...]   (por defecto, la app de referencia)
"""
import sys

from os_ken.base import app_manager

DEFAULT_APP = "/apps/osken_app/simple_switch_13.py"


def main() -> None:
    apps = sys.argv[1:] or [DEFAULT_APP]
    app_manager.AppManager.run_apps(apps)


if __name__ == "__main__":
    main()
