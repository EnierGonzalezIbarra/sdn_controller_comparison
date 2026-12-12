# Informe X5-osken: Preparación del controlador os-ken 5.0.0

## 1. Resumen

Instalación limpia de os-ken 5.0.0 (versión congelada en `shared/versions.lock.yaml`) en
una imagen Docker construida desde `python:3.11-slim`, con la app de referencia
`simple_switch_13` paritaria con la de Ryu (diferencia solo el prefijo de import).
Verificación real sin Mininet: arranque del contenedor, puerto 6653 a la escucha y
handshake OpenFlow 1.3 completo (HELLO, FEATURES_REQUEST, FLOW_MOD de table-miss) con
`scripts/of_hello_probe.py`. **Humo de red y campaña los ejecuta M0 de forma serializada.**
Estado: SUBMITTED, modo EXPLORATORY (D-008). Sin ajustes de afinación.

## 2. Objetivo y alcance

Encargo: `tasks/X5.md` (ficha X5-C del plan v2). Instalar desde cero con documentación
oficial, implementar la app de referencia, preparar Dockerfile/compose con límites
idénticos y documentar la dimensión J. Fuera de alcance: medición con Mininet y E0–E8.

## 3. Entradas

- `shared/versions.lock.yaml` (os-ken 5.0.0, commit 1f6cf522, 18-nov-2026).
- `testbed/controllers/osken_app/simple_switch_13.py` (app del kit) y `agents/X5-ryu/`
  (paridad R3). `shared/decisions.md` D-006…D-010.
- Hashes de todas las entradas en `inputs.json`.

## 4. Método

1. Verificación PyPI (`evidence/pypi_osken_500.json`) y tag `5.0.0` con
   `git ls-remote` (`evidence/osken_tag_lsremote.txt`).
2. `docker pull python:3.11-slim` (2 fallos de red reales documentados en `commands.log`,
   reintento con éxito) y `docker build` desde `Dockerfile` propio.
3. Arranque real: os-ken 5.0.0 **no tiene** `osken.cmd.manager` (comprobado en
   `evidence/version_check_failed_oskencmd.txt`): se usa `scripts/osken_launch.py`
   con `AppManager.run_apps([...])`, documentado como corrección del kit.
4. Sonda OpenFlow 1.3 contra 127.0.0.1:16653 (el 6653 estaba ocupado por el humo
   concurrente de X5-FA): `evidence/smoke_controller.txt`, PASS.
5. `cloc` 1.98 sobre la app (`loc.csv`, 49 líneas ejecutables), bitácora
   «una línea por comando» (`install_log.md`, fila final `LISTO`).

## 5. Resultados

| Resultado | Evidencia |
| --- | --- |
| Imagen `x5-osken:5.0.0`, Id `sha256:cbd4e50fe3b1…` | `evidence/image_digest.txt` |
| Handshake OF1.3 PASS (HELLO/FEATURES/FLOW_MOD) | `evidence/smoke_controller.txt` |
| Paridad con Ryu: 49 líneas idénticas tras normalizar imports | `evidence/parity_normalized_check.txt`, `parity_ryu_vs_osken.diff` |
| install_steps = filas TSV de la bitácora | `install_log.md` |
| Sin ajustes (0/4 h) | `tuning_log.md` |

## 6. Evidencia

Ver `manifest.json` (sha256 y bytes de cada archivo). Salidas crudas en `evidence/`.

## 7. Desviaciones y limitaciones

- Corrección del kit: el compose original lanzaba un módulo inexistente en 5.0.0.
- Hub eventlet eliminado en 5.0.0 (G1): `OSKEN_HUB_TYPE=native` es inerte; H1 no puede
  comparar hubs con esta versión (se registró en G1 y se reporta en el artículo).
- Host 6653 ocupado durante la verificación: se publicó 16653; M0 debe liberar 6653
  para la campaña.

## 8. Afirmaciones y referencias

`claims.csv` liga cada afirmación a evidencia; `references.bib` con `x-tier` y verificación.

## 9. Estado y siguientes pasos

SUBMITTED. Pendiente revisión R3 (paridad/equidad) y campaña X6-osken por M0.

## 10. Reproducción

```bash
python3 agents/X5-osken/scripts/make_install_log.py   # regenera bitácora
docker build -t x5-osken:5.0.0 -f agents/X5-osken/Dockerfile agents/X5-osken
docker compose -f agents/X5-osken/docker-compose.yml up -d
python3 agents/X5-osken/scripts/of_hello_probe.py 127.0.0.1 6653
```
