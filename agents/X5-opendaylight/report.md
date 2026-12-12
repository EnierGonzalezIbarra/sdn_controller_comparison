# Informe X5-opendaylight: Preparación OpenDaylight

## 1. Resumen

OpenDaylight **Chromium SR1** (Karaf 0.24.1, congelación 2026-12-10) quedó instalado, configurado
y verificado en contenedor sobre Java 21 (C-X5OD-003). La imagen oficial de Docker Hub no tiene
tag Chromium (C-X5OD-002), por lo que se construyó `sdn-bench/odl:chromium-sr1`
(`sha256:ed25d335…72d91`, C-X5OD-013) desde `eclipse-temurin:21-jre` + la distribución oficial del
nexus (sha256 `ae04baa2…9524`, C-X5OD-001). **L2Switch 4.0.2 CONFIRMADO disponible** en la
distribución (8 features, C-X5OD-007) e **instalado con éxito** (6 features Started, C-X5OD-008),
persistente tras reinicio (C-X5OD-009). El puerto 6653 escucha y responde **OFPT_HELLO OpenFlow
1.3** (C-X5OD-005/006). Heap fijo `-Xms2g -Xmx2g` verificado en el proceso (C-X5OD-004). Bitácora
de 25 pasos con fila `LISTO` (C-X5OD-012). La humo de red con Mininet queda para campaña (M0
serializa; C-X5OD-016). RESTCONF activo en 8181 pero `admin:admin` NO autentica (C-X5OD-010).
Estado: **SUBMITTED**, sin bloqueos.

## 2. Objetivo y alcance

Encargo (tasks/X5.md + prompt de M0): preparar el controlador C=opendaylight y su app de
referencia hasta `SUBMITTED` válido — descarga de la distribución Karaf de Chromium (o SR1) desde
docs.opendaylight.org, contenedor con Java 21 (`eclipse-temurin:21-jre`), confirmación con
evidencia de que L2Switch está disponible (NO asumirlo), arranque y verificación del puerto 6653
**sin Mininet ni campañas** (M0 las serializa), y los entregables de control: `install_log.md`
(`<UTC>\t<comando>\t<rc>` + `LISTO`), `reference_app/` con la app L2 equivalente, `tuning_log.md`
(≤ 4 h), `loc.csv` con cloc, `Dockerfile`/`docker-compose.yml` (2 CPU/4 GB, 6653) con digest REAL,
`smoke_test_results/README.md`, claims, referencias, inputs y manifiesto.

Quedó FUERA del alcance (por diseño del encargo): la humo de red completa de RB-06 §2 (dos hosts
en ping con Mininet, 3 veces), los escenarios E0/E1 con `run_scenario.py`, la fijación de digest
humana de RB-01 §7 y cualquier medición de latencia. La etiqueta de modo del proyecto es
**EXPLORATORY** (D-008): esta tarea no produce mediciones de rendimiento.

## 3. Entradas

Agentes y archivos ajenos usados (hashes en `inputs.json`, 9 entradas con `from: M0`):

| Archivo | Uso |
| --- | --- |
| `tasks/X5.md` | Encargo de la tarea |
| `shared/versions.lock.yaml` | Contrato de versión: Chromium GA 29-jul-2026 / SR1 24-oct-2026, Java 21 |
| `shared/plan_v2.md` | Reglas §3 y plantillas §4 |
| `shared/plan_v1.md` | Requisito de heap fijo ON/OD |
| `shared/decisions.md` | D-005…D-010 (kit como input, máquina efímera, modo exploratorio) |
| `testbed/controllers/odl/README.md` | Instrucciones del kit para ODL (L2Switch, heap, 04-l2switch.xml) |
| `testbed/controllers/Dockerfile.opendaylight` | Contrato del kit (puertos, CMD, karaf 0.24.1) |
| `testbed/controllers/docker-compose.yml` | Límites idénticos (2 CPU/4 GB, red host, JAVA_OPTS) |
| `testbed/runbooks/RB-06_preparacion_controladores_X5.md` | Formato de bitácora, humo, LOC, afinación, NBI E8 |

Fuentes externas: página oficial de descargas de ODL, artefacto del nexus oficial, API de Docker
Hub, release notes de Chromium, documentación Karaf (todas en `references.bib` con
x-tier/x-retrieved/x-method/x-verified-by).

## 4. Método

1. **Verificación de entorno**: Docker 29.10.1 activo, 51 GB en `/var/lib/docker`, 2 vCPU,
   `shared/locks/hw.lease` existente sin titular (no se tomó: esta tarea no ejecuta medición
   alguna — sin Mininet, sin arnés, sin campañas).
2. **Descarga** de `karaf-0.24.1.tar.gz` (Chromium SR1) desde el nexus oficial, con HTTP HEAD
   previo (Content-Length 251 981 797), reanudación `-C -` tras un corte por timeout de sesión,
   y verificación sha256/tamaño (C-X5OD-001).
3. **Confirmación de L2Switch ANTES de asumir**: listado del tarball (78 entradas `l2switch`),
   XML de features (`features-l2switch-4.0.2-features.xml` con los 8 features) y luego
   confirmación en runtime con `feature:list` (C-X5OD-007).
4. **Construcción de imagen**: `docker pull eclipse-temurin:21-jre` (fijado por digest en el
   Dockerfile; el primer pull falló por red y el reintento tuvo éxito), `docker build` con `ADD`
   del tarball, symlink `/opt/opendaylight`, `ENV JAVA_OPTS="-Xms2g -Xmx2g"`, `EXPOSE 6653 8181
   8101`, `CMD ["/opt/opendaylight/bin/karaf", "server"]` — respetando el contrato del kit.
5. **Arranque y verificación**: contenedor con red host y límites 2 CPU (cpuset 0-1)/4 GB
   (memswap 4 GB); «Karaf started»; `java -version` = OpenJDK 21.0.13.1 LTS Temurin; `ps` del
   proceso con `-Xms2g -Xmx2g` efectivo; listener 6653; sonda OFPT_HELLO OF 1.3 propia
   (`scripts/of13_hello_probe.py`), porque el encargo prohíbe Mininet.
6. **Instalación de la app de referencia**: `feature:install odl-l2switch-switch` vía consola
   Karaf (`docker exec -t … client '…'`); verificación `feature:list -i` (6 Started) y log
   («L2Switch will install a dropall flow on each switch», «L2Switch will react to network traffic
   and install flows»); prueba de persistencia con `docker restart`.
7. **RESTCONF (NBI de E8)**: `feature:install odl-restconf` (8181 LISTEN); prueba del endpoint de
   RB-06 §6 → HTTP 401 con `admin:admin` y sin auth (C-X5OD-010; pendiente de X6).
8. **LOC con cloc 1.98** sobre los ficheros que el agente añade/modifica (rúbrica F-2); nota de
   que la app L2 es upstream (0 líneas propias).
9. **Control**: claims.csv, references.bib, inputs.json (agentctl), manifest (agentctl), validador.

Decisiones destacadas: (a) NO montar `04-l2switch.xml` (módulo `l2switch-config` confirmado con
defaults correctos; plantilla documentada pero no activa — C-X5OD-014); (b) la imagen queda con la
distribución limpia y el `feature:install` es un paso documentado repetible (un contenedor nuevo
requiere re-instalarlo — comportamiento documentado, no un fallo); (c) la consola Karaf solo
funciona con TTY (`docker exec -t`) y comando citado como argumento único — documentado para R2.

## 5. Resultados

| Resultado | Valor | Claim |
| --- | --- | --- |
| Distribución Chromium SR1 | `karaf-0.24.1.tar.gz`, 251 981 797 bytes, sha256 `ae04baa2…9524` | C-X5OD-001 |
| Imagen oficial Docker Hub | sin tag Chromium (última 0.18.2, 2023) | C-X5OD-002 |
| Imagen construida | `sdn-bench/odl:chromium-sr1` = `sha256:ed25d33571cbd100e986657a4babaa40edf4602e66e60d6a1ab8bc1375172d91` | C-X5OD-013 |
| Java efectivo en contenedor | OpenJDK **21.0.13.1** LTS (Temurin-21.0.13.1+2) | C-X5OD-003 |
| Heap efectivo | `-Xms2g -Xmx2g` (fijo) | C-X5OD-004 |
| Puerto OpenFlow | `LISTEN 0.0.0.0:6653` | C-X5OD-005 |
| Diálogo OpenFlow | OFPT_HELLO recibido, versión `0x04` (OF 1.3), xid echo | C-X5OD-006 |
| L2Switch disponible | 8 features `odl-l2switch-*` 4.0.2 (runtime `feature:list`; 78 ficheros en el tarball) | C-X5OD-007 |
| L2Switch instalado | 6 features **Started**; L2SwitchMain inicializado (drop-all + reactivo) | C-X5OD-008 |
| Persistencia instal. | 6 features Started tras `docker restart` | C-X5OD-009 |
| RESTCONF NBI (8181) | ACTIVO (LISTEN), endpoint `/rests/…network-topology` responde **HTTP 401** con `admin:admin` y sin auth | C-X5OD-010 |
| LOC (dimensión G) | **0 líneas propias para la app L2**; 150 LOC instrumentales en 5 ficheros (Python 61, Markdown 51, XML 18, YAML 13, Dockerfile 7; cloc 1.98) | C-X5OD-011 |
| Bitácora de instalación | 25 pasos `<UTC>\t<comando>\t<rc>` + `LISTO` (install_steps=25) | C-X5OD-012 |
| Límites de contenedor | 2 CPU (cpuset 0-1), 4 GB, memswap 4 GB, red host | C-X5OD-015 |

Cifra clave para la comparación de desarrollabilidad: la app L2 equivalente a `simple_switch_13`
de Ryu se logra en ODL **sin escribir código** (`feature:install odl-l2switch-switch` + defaults),
con fricción documental y operativa (consola Karaf) en lugar de fricción de código.

## 6. Evidencia

| Ruta | Qué demuestra | sha256 (ver manifest.json) |
| --- | --- | --- |
| `evidence/karaf_tarball_sha256.txt` | sha256/tamaño/URL del artefacto oficial | en manifest |
| `evidence/sources/nexus_head_0241.txt` | HTTP HEAD 200 del nexus (Content-Length coincide) | en manifest |
| `evidence/sources/dockerhub_opendaylight_tags.json` | Sin tag Chromium en la imagen oficial | en manifest |
| `evidence/sources/tarball_l2switch_files.txt` | 78 entradas L2Switch 4.0.2 en la distribución | en manifest |
| `evidence/sources/features_l2switch_402.xml` | XML de features con los 8 features L2Switch | en manifest |
| `evidence/sources/l2switch-config_yang.txt` | Módulo `l2switch-config` y sus defaults | en manifest |
| `evidence/sources/base_image_digest.txt` | Digest real de `eclipse-temurin:21-jre` | en manifest |
| `evidence/image_digest.txt` | Digest real de la imagen construida | en manifest |
| `evidence/java_version.txt` | Java 21.0.13.1 LTS dentro del contenedor | en manifest |
| `evidence/karaf_java_process.txt` | Heap fijo `-Xms2g -Xmx2g` en el proceso | en manifest |
| `evidence/karaf_boot.log` | Arranque («Karaf started in 1s») | en manifest |
| `evidence/karaf_l2switch_init_log.txt` | Inicialización de los providers L2Switch | en manifest |
| `evidence/karaf_log_full.txt` | Log completo de Karaf de la sesión | en manifest |
| `evidence/feature_list_full.txt` | `feature:list` completo (388 líneas) | en manifest |
| `evidence/feature_list_l2switch.txt` | 8 features L2Switch disponibles (Uninstalled) | en manifest |
| `evidence/feature_installed_l2switch.txt` | 6 features L2Switch Started (tras restart) | en manifest |
| `evidence/of13_hello_probe.json` | HELLO OF 1.3 respondido en 6653 | en manifest |
| `evidence/of13_listener_ss.txt` | Puertos en escucha (6653, 8101, 8181, 16653) | en manifest |
| `evidence/restconf_nbi_check.txt` | HTTP 401 del endpoint RESTCONF (auth pendiente) | en manifest |
| `evidence/docker_logs_odl_x5.txt` | Logs del contenedor | en manifest |
| `evidence/features_boot_after_install.txt` | Estado featuresBoot de Karaf 4.4.11 (UUID) | en manifest |
| `evidence/feature_list_full.txt` | Listado completo para reproducción | en manifest |

Los hashes exactos por fichero están en `manifest.json` (regenerado al cerrar).

## 7. Desviaciones y limitaciones

1. **Imagen oficial no usable (desviación prevista por el encargo):** `opendaylight/opendaylight`
   no tiene tag Chromium (C-X5OD-002). Se construyó desde `eclipse-temurin:21-jre` + distribución
   oficial del nexus, ruta autorizada explícitamente por el encargo («o usa la imagen oficial si
   existe»).
2. **Descarga interrumpida una vez:** el primer `curl` fue cancelado por el timeout de la sesión
   (rc 143, al 92 %); se reanudó con `-C -` y el artefacto quedó exacto (tamaño y sha256
   verificados). El primer `docker pull` de la base falló por red (connection reset); el segundo
   tuvo éxito. Ambos quedan en la bitácora.
3. **Humo de red NO ejecutada (limitación de alcance impuesta):** sin Mininet por orden de M0
   (serialización de corridas), la verificación de red posible aquí es la sonda OFPT_HELLO. El
   criterio de aceptación «humo 3× sin fallo» queda para la fase de campaña con el lease.
4. **Consola Karaf con fricción (hallazgo operativo):** `bin/client` sin TTY cierra la sesión
   («Closed»); requiere `docker exec -t` y comando citado como argumento único. Documentado como
   nota para R2 y X6-OD (afecta a cualquier automatización de features en campañas).
5. **RESTCONF sin credenciales confirmadas:** el NBI responde 401 con `admin:admin` y sin auth;
   NO se inventaron credenciales. X6-OD debe fijar la autenticación AAA antes de E8 (posible
   riesgo para esa celda de la campaña).
6. **`04-l2switch.xml` no montado:** decisión justificada (defaults correctos del módulo
   confirmado; plantilla incluida pero no activa, como pide el kit: «no dejar el archivo sin
   efecto» — aquí el efecto es documental y verificable).
7. **Persistencia del feature ligada al contenedor:** un contenedor nuevo desde la imagen arranca
   con la distribución limpia; el `feature:install` debe re-ejecutarse (1 paso documentado). No
   se pre-horneó el feature en la imagen para no romper la reproducibilidad del Dockerfile limpio.
8. **Máquina efímera (D-010):** los binarios apt (p. ej. cloc) pueden perderse tras un reinicio;
   la evidencia y los artefactos del repo permanecen válidos y el Dockerfile permite reconstruir
   la imagen desde cero.
9. **Bug de herramienta de M0:** `agentctl.py init` falla en su última llamada interna
   (Namespace sin `desc`); el esqueleto quedó creado y se completó con `agentctl.py manifest
   --desc`. No afecta a los entregables; se comunica a M0.

## 8. Afirmaciones y referencias

16 claims en `claims.csv` (15 verified, 1 inference documentada como limitación de alcance);
todas con `evidence_path` existente en el directorio y/o `reference_key` en `references.bib`:

- Distribución y digest: C-X5OD-001, C-X5OD-013 (fuentes: odl_downloads, odl_nexus_artifact).
- Java 21 y heap: C-X5OD-003, C-X5OD-004 (odl_release_notes, odl_versions_lock).
- L2Switch disponible e instalado: C-X5OD-007, C-X5OD-008, C-X5OD-009, C-X5OD-014.
- Red OpenFlow: C-X5OD-005, C-X5OD-006.
- NBI RESTCONF: C-X5OD-010.
- LOC (dimensión G): C-X5OD-011.
- Bitácora y límites: C-X5OD-012, C-X5OD-015.
- Alcance (sin Mininet): C-X5OD-016 (inference).
- Docker Hub: C-X5OD-002 (odl_dockerhub).

Referencias (todas x-tier 3, con x-retrieved, x-method y x-verified-by): odl_downloads,
odl_nexus_artifact, odl_dockerhub, odl_release_notes, odl_versions_lock, karaf_client.

## 9. Estado y siguientes pasos

**Estado: SUBMITTED** (v1.0, modo EXPLORATORY). Sin bloqueos.

Siguientes pasos:
1. **R3** revisa la paridad de la app de referencia (L2Switch vs `simple_switch_13` de Ryu) y la
   rúbrica G; **R2** reproduce la instalación y la humo documentada aquí.
2. **X6-OD** (campaña, con `hw.lease`): ejecutar la humo de red completa (Mininet linear,2, pingall
   3×), E0/E1 con `run_scenario.py --no-warmup`, y fijar la autenticación del NBI RESTCONF para E8
   (credenciales AAA o alternativa documentada).
3. **M0/RB-01 §7**: fijar el digest final de la imagen en el paso humano (el Dockerfile y el
   compose ya llevan el campo de sustitución).
4. Si M0 estima necesario hornear el feature en la imagen (evitar re-instalación por contenedor),
   requiere enmienda documentada en `decisions.md` (cambia el artefacto entregado).

## 10. Reproducción

Desde un directorio limpio con docker y red (máquina D-006/D-010):

```bash
# 0. Entrada única del proyecto (idempotente; re-ejecutar tras cada reinicio — D-010)
./bootstrap.sh

# 1. Descargar la distribución oficial Chromium SR1 (240 MB)
mkdir -p /tmp/opencode/x5-odl && cd /tmp/opencode/x5-odl
curl -fSL -o karaf-0.24.1.tar.gz \
  https://nexus.opendaylight.org/content/repositories/opendaylight.release/org/opendaylight/integration/karaf/0.24.1/karaf-0.24.1.tar.gz
sha256sum karaf-0.24.1.tar.gz
# esperado: ae04baa22ae9591128762a672eea3b607470b4a0e18d2abf0aeb3ca314939524  (251981797 bytes)

# 2. Construir la imagen (Dockerfile de agents/X5-opendaylight, ya fijado por digest)
cp agents/X5-opendaylight/Dockerfile .
docker build --network host -t sdn-bench/odl:chromium-sr1 .
docker image inspect sdn-bench/odl:chromium-sr1 --format '{{.Id}}'
# esperado (este build): sha256:ed25d33571cbd100e986657a4babaa40edf4602e66e60d6a1ab8bc1375172d91

# 3. Arrancar con los límites del kit (2 CPU/4 GB, red host, 6653)
cd agents/X5-opendaylight && docker compose up -d

# 4. Instalar la app de referencia y verificar
docker exec -t $(docker compose ps -q opendaylight) /opt/opendaylight/bin/client 'feature:install odl-l2switch-switch'
docker exec -t $(docker compose ps -q opendaylight) /opt/opendaylight/bin/client 'feature:list -i' | grep l2switch
# esperado: 6 features odl-l2switch-* en estado Started

# 5. Verificar Java 21, heap fijo y OpenFlow 1.3 en 6653 (sin Mininet)
docker exec $(docker compose ps -q opendaylight) java -version           # openjdk 21.0.13.1 LTS
docker exec $(docker compose ps -q opendaylight) sh -c "ps aux | grep [j]ava | grep -o '\-Xms2g -Xmx2g'"
python3 scripts/of13_hello_probe.py --host 127.0.0.1 --port 6653 --out /tmp/of13_hello.json
# esperado: "of_version_received": "0x04", interpretation: OFPT_HELLO recibido
```

La humo de red completa (Mininet, pingall 3×) se ejecuta en campaña conforme a RB-06 §2 y RB-07,
con el lease de M0 (`shared/locks/hw.lease`).
