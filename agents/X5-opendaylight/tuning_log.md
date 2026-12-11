# tuning_log.md — X5-OD (afinación, presupuesto máximo 4 h, igual para todos)

Regla RB-06 §5: cada cambio con su motivo; «lo que no está en tuning_log.md no existió».

| # | UTC | Cambio | Motivo | Dif. / verificación |
| --- | --- | --- | --- | --- |
| 1 | 2026-12-11T14:35Z | Heap JVM fijo `JAVA_OPTS="-Xms2g -Xmx2g"` (ENV del Dockerfile + `environment` del compose) | Obligatorio plan v1 para ON/OD (no medir el redimensionado del heap); valor idéntico al del kit `testbed/controllers/docker-compose.yml` | `Dockerfile` línea ENV; efectivo verificado con `ps` dentro del contenedor → `evidence/karaf_java_process.txt` |
| 2 | 2026-12-11T14:40Z | `WORKDIR /opt/opendaylight` + symlink `/opt/opendaylight → /opt/karaf-0.24.1` | Que el CMD y los volúmenes del kit (`/opt/opendaylight/...`) funcionen sin cambiar el kit | `Dockerfile`; inspección de imagen → `evidence/image_digest.txt` |

Sin más afinación: no se tocaron GC, sysctl, `featuresBoot` ni parámetros del hub
(OpenFlow) — el presupuesto restante se reserva y cualquier cambio posterior requeriría
re-abrir esta bitácora antes de la campaña (y queda prohibido tras G3).

Tiempo dedicado a afinación: < 15 min de 4 h.
