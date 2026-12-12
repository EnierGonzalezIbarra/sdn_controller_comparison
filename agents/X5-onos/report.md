# Informe X5-onos: Preparación de ONOS 2.7.0 (BLOQUEADO por descarga)

## 1. Resumen

La versión congelada es ONOS 2.7.0 (`shared/versions.lock.yaml`, commit a821487e). Se
hicieron **cuatro intentos reales** de `docker pull onosproject/onos:2.7.0` (el último
con `timeout 1500`): todos agotaron tiempo (`rc=124`/`143`) después de descargar capas,
sin llegar a producir una imagen final. No hay imagen, digest propio, arranque ni
handshake verificado. `STATUS=BLOCKED`, con la causa registrada. **No se inventa ningún
resultado de ONOS.**

## 2. Objetivo y alcance

Encargo: `tasks/X5.md` (X5-C). Instalación limpia desde documentación oficial, app de
referencia, humo de red y límites idénticos (2 CPU/4 GB, heap fijo). Solo se completó
la preparación documental; la instalación y el humo están bloqueados.

## 3. Entradas

`shared/versions.lock.yaml`, `testbed/controllers/onos/`, `testbed/runbooks/RB-06`,
`shared/decisions.md` (D-006…D-010). Hashes en `inputs.json`.

## 4. Método

1. Comprobación del tag 2.7.0 en Docker Hub (HTTP 200; `evidence/`).
2. `docker pull onosproject/onos:2.7.0` en 4 intentos, con bitácora y salida cruda de
   los reintentos (`evidence/pull_final.log`).
3. Preparación de `Dockerfile`, `docker-compose.yml` (heap `-Xms2g -Xmx2g`, CPU/mem,
   red host), `reference_app/activate_apps.sh`, `loc.csv` con cloc 1.98.

## 5. Resultados

- Imagen: **NO DISPONIBLE**. Sin digest; `evidence/image_digest.txt` no existe.
- Arranque, puerto 6653, versión de Java y app: **NO VERIFICADOS**.
- `tuning_log.md` se corrigió: el heap está *declarado* en la configuración, no
  *verificado en el proceso* (el agente anterior afirmó lo contrario sin evidencia).
- `references.bib` se corrigió del mismo modo.

## 6. Evidencia

| Ruta | Qué demuestra |
| --- | --- |
| `install_log.md` | 5 líneas `<UTC>\tcmd\trc`, última fila `BLOQUEADO` |
| `evidence/pull_final.log` | Cuatro intentos, capas completas y timeout final rc=124 |
| `loc.csv` + `evidence/cloc_stderr.txt` | 46 líneas instrumentales contadas con cloc 1.98 |
| `Dockerfile`, `docker-compose.yml` | Configuración preparada (no ejecutada) |

## 7. Desviaciones y limitaciones

- Bloqueo real de red/descarga en una máquina efímera (D-010): la imagen no se pudo
  obtener en 25 min. No se sustituyó por otra versión (congelación científica).
- Sin datos de ONOS en campaña. R3 debe tratar la ausencia como dimensión J, no como
  fallo del banco de pruebas (plan v2 §5 «Manejo de fallos»).
- H2 (ONOS/ODL) queda NO CONCLUYENTE; X9a/X9b no puntuaron ONOS por falta de evidencia.

## 8. Afirmaciones y referencias

`claims.csv` solo contiene afirmaciones con evidencia presente. Referencias en
`references.bib` con `x-tier`, `x-retrieved`, `x-method`, `x-verified-by`.

## 9. Estado y siguientes pasos

`BLOCKED`. Para reanudar en otra máquina: repetir `docker pull onosproject/onos:2.7.0`
y ejecutar RB-06 §3 con la configuración preparada.

## 10. Reproducción

```bash
timeout 1500 docker pull onosproject/onos:2.7.0   # falló aquí (rc=124)
docker compose -f agents/X5-onos/docker-compose.yml config   # sintaxis válida, no ejecutado
```
