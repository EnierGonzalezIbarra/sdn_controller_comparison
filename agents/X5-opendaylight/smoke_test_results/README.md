# Prueba de humo — X5-OD (OpenDaylight Chromium SR1)

**Fecha:** 2026-12-11 · **Contenedor:** `odl-x5` (imagen `sdn-bench/odl:chromium-sr1`,
ID `sha256:ed25d335…72d91`) · **Red:** host · **Límites:** 2 CPU (cpuset 0-1), 4 GB.

## Qué se probó en esta fase (tarea X5-OD, sin Mininet/campañas)

| # | Prueba | Resultado | Evidencia |
| --- | --- | --- | --- |
| 1 | Arranque limpio del contenedor | OK — «Karaf started» (`evidence/karaf_boot.log`) | `evidence/docker_logs_odl_x5.txt` |
| 2 | Java 21 dentro del contenedor | OK — `openjdk 21.0.13.1 LTS (Temurin)` | `evidence/java_version.txt` |
| 3 | Heap fijo efectivo | OK — proceso java con `-Xms2g -Xmx2g` | `evidence/karaf_java_process.txt` |
| 4 | Listener OpenFlow 6653 | OK — `LISTEN 0.0.0.0:6653` | `evidence/of13_listener_ss.txt` |
| 5 | Diálogo OpenFlow 1.3 (sin Mininet) | OK — OFPT_HELLO recibido, versión `0x04` | `evidence/of13_hello_probe.json` |
| 6 | L2Switch disponible en Chromium SR1 | OK — 8 features 4.0.2 en `feature:list` | `evidence/feature_list_l2switch.txt` |
| 7 | `feature:install odl-l2switch-switch` | OK — 6 features en estado **Started** | `evidence/feature_installed_l2switch.txt`, `evidence/karaf_l2switch_init_log.txt` |
| 8 | Persistencia del feature tras `docker restart` | OK — 6 features Started tras reinicio | `evidence/feature_installed_l2switch.txt` (regenerado tras restart) |
| 9 | RESTCONF NBI (8181) | PARCIAL — feature `odl-restconf` instalado, 8181 LISTEN; endpoint responde **HTTP 401** con `admin:admin` y sin auth | `evidence/restconf_nbi_check.txt` |

## Lo que NO se probó aquí (queda para campaña, M0 serializa)

- **Humo de red completo (RB-06 §2): dos hosts en ping con Mininet (linear,2), 3 veces
  seguidas con 0 % de pérdida**, y los escenarios E0/E1 con `run_scenario.py --no-warmup`.
  Esta tarea se ejecutó sin Mininet por orden de M0 (las corridas se serializan con
  `shared/locks/hw.lease`); el resultado 5 (HELLO OF 1.3) es la verificación de red posible
  sin Mininet.
- La nota HTTP 401 del RESTCONF: las credenciales por defecto de Chromium NO son
  `admin:admin` (probado; `evidence/restconf_nbi_check.txt`). Para E8, X6-OD debe fijar la
  autenticación (usuario AAA o bypass documentado) — **NO se inventaron credenciales**.

## Cómo repetir esta humo

```bash
cd agents/X5-opendaylight
# 1. construir (requiere karaf-0.24.1.tar.gz del nexus oficial en este directorio)
curl -fSL -o karaf-0.24.1.tar.gz https://nexus.opendaylight.org/content/repositories/opendaylight.release/org/opendaylight/integration/karaf/0.24.1/karaf-0.24.1.tar.gz
docker build --network host -t sdn-bench/odl:chromium-sr1 .
# 2. arrancar con los límites del kit
docker compose up -d
# 3. instalar la app de referencia y verificar
docker exec -t $(docker ps -qf name=opendaylight) /opt/opendaylight/bin/client 'feature:install odl-l2switch-switch'
docker exec -t $(docker ps -qf name=opendaylight) /opt/opendaylight/bin/client 'feature:list -i' | grep l2switch
# 4. sonda OpenFlow 1.3
python3 scripts/of13_hello_probe.py --host 127.0.0.1 --port 6653 --out of13_hello.json
```
