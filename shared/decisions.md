# Bitácora del master (M0) — decisions.md

Proyecto: "Ryu vs. controladores SDN en 2026". Todas las horas en UTC.

## 2026-12-10T20:40:20Z — Fase 0 iniciada (registro de congelación)

- Plan v1 (fuente de verdad científica) copiado y congelado:
  `shared/plan_v1.md` sha256 = `b3fd67f102a94efe1ca8cd1a74083b988adad8be7a99ab33c265253299ec8b71`
- Plan v2 (protocolo multiagente) copiado y congelado:
  `shared/plan_v2.md` sha256 = `7b2c10922eb39be5940e566a65c3dfba2a0b465b369be38404ea92439c77cdee`
- Validador instalado en `shared/tools/validate_agent_dir.py`
  sha256 = `3acba022c5c8b95306ace7ccc82a1cfb54ab2737172f3dc41aaf6a00a608e3a9`

## 2026-12-10T20:41Z — Verificación de herramientas del entorno (G0)

| Herramienta | Estado | Detalle |
| --- | --- | --- |
| Python | DISPONIBLE | 3.12.16 |
| git | DISPONIBLE | 2.47.3 |
| pandas / scipy / matplotlib / psutil | DISPONIBLE | 2.2.3 / 1.14.1 / 3.9.2 / 7.2.2 |
| docker | NO DISPONIBLE | no instalado en este entorno |
| Mininet | NO DISPONIBLE | no instalado en este entorno |
| Open vSwitch | NO DISPONIBLE | no instalado en este entorno |
| tshark | NO DISPONIBLE | no instalado en este entorno |
| Acceso web | DISPONIBLE | WebSearch/WebFetch (restringido a lectura) |

**Decisión D-001.** Este entorno NO puede ejecutar las fases de medición (X3 testbed, X4 arnés sobre Mininet/OVS, X5 humo de red, X6 campañas E0–E8) ni los empaquetados con contenedores (X11 con Dockerfiles ejecutables). Motivo: ausencia de docker, Mininet, OVS y tshark, y sin privilegios para instalar servicios de red. Consecuencia operativa: en esta ejecución se completan las fases **independientes de hardware**: Fase 0 (G0), Fase 1 (X1, X2, revisión R1 → G1) y los productos documentales que no exigen medir (X7 `analysis_plan.md`, X8 parcial documental, X9 prep). Las fases F2–F4 quedan **BLOQUEADAS por entorno** y se entregan como especificaciones listas para ejecutar en el testbed real. Esto es una desviación de alcance registrada, no una enmienda científica: el plan v1 sigue mandando en lo metodológico.

**Decisión D-002.** El arrendamiento de hardware `shared/locks/hw.lease` se crea vacío (sin titular) porque ninguna tarea de medición puede ejecutarse aquí; se usará cuando el proyecto migre al escritorio Linux del testbed.

## 2026-12-10T20:45Z — Tareas de Fase 1 escritas

- `tasks/X1.md` — Literatura y trabajos relacionados (revisor: R1)
- `tasks/X2.md` — Auditoría de proyectos y congelación de versiones (revisor: R1)
- Ambas tareas se ejecutan en paralelo: no usan hardware ni compiten por `hw.lease`.

## 2026-12-10T23:12Z — Revisión R1 ciclo 2 y cierre de Fase 1

- **X1 v1.1: APROBADO** (R1-on-X1-v2.md). Correcciones F-1 a F-5 aplicadas y re-verificadas con Crossref. Sin hallazgos residuales de peso.
- **X2 v1.1: APROBADO** (R1-on-X2-v2.md). Autores de TFS canonizados por email (1111 commits, 9 autores, bus factor 1, gifrerenom 64,3 %); semántica de fechas declarada; versions.lock corregido. Hallazgos residuales menores R-1 (conteos de tfs_author_emails.json no coinciden con el raw final aunque la cifra reclamada 714/64,3 % es correcta; el archivo de evidencia debería regenerarse o anotar procedencia) y R-2 (fusión de Katsikas por nombre, no email) — **anotados, no bloquean** (regla: los menores se anotan). Pendiente para el artículo: el caso «mansoca» (email mal configurado en Git) merece una línea en la discusión.
- Estados actualizados por M0: X1 y X2 → APPROVED (2026-12-10T23:12:42Z). M0 solo cambia estado, no contenido (D-004).
- **D-004.** La transición de estado SUBMITTED→IN_REVIEW→APPROVED la ejecuta M0 sobre STATUS.json (único campo), porque el plan v2 sección 5 asigna a M0 el bucle de despacho y decisión de veredictos; la regla de «no editar directorios ajenos» se interpreta sobre el contenido de los entregables, no sobre el control de flujo.
- `shared/versions.lock.yaml` publicado desde la propuesta de X2 v1.1 (sha256 = 460135f3c8edafd1e094e25afb4b1befde710ac62b5b0e81b2ac06dd52a4f537), congelación 2026-12-10 (UTC).

## 2026-12-10T23:15Z — Puerta G1: CRUZADA

Condiciones del plan v2: (1) `versions.lock.yaml` aprobado ✔ (R1 verificó SHAs con ls-remote; M0 la publica); (2) matriz de trabajos relacionados aprobada por R1 ✔ (APROBADO, 24 estudios, brecha respaldada); (3) auditoría de proyectos aprobada por R1 ✔ (APROBADO, ~25 cifras re-verificadas, cero contradicciones). Las dos novedades científicas que actualizan el plan v1: **os-ken ya publica 5.0.0 (18-nov-2026) con la eliminación de eventlet en release** (el plan v1 lo tenía pendiente) y **TeraFlowSDN v8.0.0 confirmada como tag en GitLab** (ya no solo «anunciada»). Estas dos actualizaciones afectan a X5-OK (elegir versión: 5.0.0 ya no conserva eventlet; si H1 exige eventlet, fijar 4.2.2 como comparación secundaria) y quedan registradas para las tareas de Fase 2.

## 2026-12-10T23:16Z — Estado de las fases restantes (condicionado a entorno)

- **Fase 2 (X3 testbed, X4 arnés, X5-\* preparación) y Fase 3/4 (campañas X6-\*, X7 análisis):** requieren docker, Mininet, Open vSwitch y tshark, NO DISPONIBLES en este entorno (D-001). En este entorno se entrega el material documental no-medible: `analysis_plan.md` de X7 y la rúbrica de X9 quedan como siguiente paso natural ejecutable aquí.
- G3 y G6 siguen siendo puertas humanas; no se cruzan sin decisión del supervisor humano.

## 2026-12-10T20:46Z — Decisión D-003 (desviación operativa menor)

La regla 1 del plan v2 dice que un agente solo escribe en `agents/<ID>/`, pero `versions.lock.yaml` debe vivir en `shared/`. Para no violar la regla: X2 entrega `agents/X2/versions.lock.yaml.propuesta` y M0 la publica en `shared/versions.lock.yaml` solo tras validarla (equivalente a la aprobación de M0 prevista en la tabla de archivos de control del plan v2, sección 4). Registrado aquí como enmienda operativa con motivo: compatibilidad entre regla 1 y flujo de aprobación.

## 2026-12-10T23:35Z — Fase 2 documental: tareas escritas y rúbrica promulgada

- Escritas `tasks/X7.md` (pre-registro del analysis_plan, firmado con hash; análisis con datos queda pendiente de X6) y `tasks/X8.md` (parte documental de H/I: CVE en NVD, TLS/NBI documental, checklist de operabilidad; SBOM/grype y prueba funcional de TLS quedan para la fase con testbed).
- Escrita y promulgada `shared/rubric.md` v1.0 (4 criterios con anclas 1–5, reglas de independencia y de acuerdo): pendiente de revisión de R3 antes de que X9a/X9b empiecen, como exige el plan v2.
- Despachados en paralelo: X7, X8 (ejecutores) y R3 (revisión de la rúbrica). Ninguno usa hardware.

## 2026-12-11T00:05Z — Enmienda de la rúbrica a v1.1 (aplicación de la revisión R3)

R3 emitió «APROBADO CON CAMBIOS» sobre `shared/rubric.md` v1.0 (0 bloqueantes, 3 mayores, 4 menores; revisión en agents/R3/reviews/R3-on-rubric-v1.md). M0 aplica el texto exacto propuesto por R3: F-1 (nota de equidad de C2 extendida a ONOS/OpenDaylight), F-2 (conteo único con cloc sobre todos los archivos que la app añade/modifica), F-3 (anclas 2–4 de C1 redefinidas para eliminar solapamientos), F-4 (kappa con pesos lineales, solo parejas completas), F-5 (ruta agents/X5-<C>/), F-6 (caso 0 incidencias en C4), F-7 (título de la nota). La rúbrica queda en v1.1 y R3 re-verificará puntualmente antes de liberar X9a/X9b. Condición de R3 registrada: tras el primer X5-C con evidencia, R3 re-leerá la rúbrica contra esa evidencia (sin cambiar descriptores salvo enmienda).

## 2026-12-11T00:06Z — Revisiones de X7 y X8 despachadas

- R4 revisa X7 (pre-registro del analysis_plan: firma con hash, umbrales H1–H4, determinismo de los tests).
- R5 revisa X8 (parte documental de H/I: criterio de CVEs, reproducibilidad NVD, checklist con evidencia).

## 2026-12-11T00:20Z — Cierre de la Fase 2 documental (todos los agentes en APPROVED)

- **X7 v1.1: APROBADO** (R4-on-X7-v2). Ciclo 1: APROBADO CON CAMBIOS (2 mayores: 4 métricas secundarias faltantes en schema_expected; figura RQ4 con eje simbólico). Corregido y re-verificado: pytest 23/23 en verde en dos corridas idénticas, sonda independiente de R4 confirma la corrección. **El analysis_plan.md quedó INTACTO: firma sha256 = e6032657c8fab48215fb29a6e98a99eca68e4ffd85b47d0feb6e92168bab2f83** (regla de firma: sha256 del contenido excluyendo la línea 1; hash del archivo completo 164eb9fc40dfaacc5fd48a864fe4c54a28030b599c3a25b26834968d80da3ebd). Queda PRE-REGISTRADO para G3: cualquier cambio exige enmienda con nuevo hash.
- **X8 v1.1: APROBADO** (R5-on-X8-v1: APROBADO sin cambios obligatorios; 2 menores corregidos voluntariamente en v1.1). 74 CVEs incluidos con criterio pre-escrito; muestra de R5 15/15 coincide con NVD; TLS/NBI verificado byte-idéntico; pendientes declarados (SBOM/grype, prueba funcional TLS, checklist sobre imágenes reales) para la fase con testbed.
- **Rúbrica v1.1: APROBADA** (R3-on-rubric-v2, 7/7 hallazgos aplicados verbatim, sin regresiones verificadas por diff byte-exacto). **X9a y X9b quedan LIBERADOS** para empezar cuando exista evidencia de X5. Condición vigente: R3 recalibrará los cortes tras el primer X5-C.
- **Requisito heredado a la fase con testbed (o-1 de R4):** X5/X6 deben fijar el formato «una línea por comando» de la bitácora de instalación ANTES de la campaña para que la métrica install_steps sea comparable.
- Estados actualizados por M0: X7, X8, R3, R4, R5 → APPROVED (2026-12-11T00:18:22Z).
- **Estado del proyecto tras esta fase:** Fase 0 ✔, Fase 1 ✔ (G0, G1 cruzadas), Fase 2 documental ✔ (pre-registro estadístico firmado, rúbrica aprobada, seguridad documental). Pendiente de entorno real: X3–X6 (testbed y campañas), X8 funcional, X9a/X9b, X10–X11. G3 y G6 siguen siendo puertas humanas.

## 2026-12-11T01:10Z — Decisión D-005: kit de testbed pre-producido por M0

A petición del supervisor humano («scripts y runbooks para todo lo que se debe ejecutar en el testbed»), M0 pre-produce el **kit de testbed** en `testbed/` (provision/, controllers/, harness/, campaign/, runbooks/ RB-01–RB-08) y las fichas `tasks/X3.md`–`tasks/X6.md`.

- **Naturaleza:** el kit es INPUT para X3–X6, no un entregable aprobado. La regla 1 del plan v2 (un agente escribe solo en su directorio) se respeta porque `testbed/` es un directorio de M0 compartido como lectura para los ejecutores, igual que `tasks/`.
- **Validación parcial en este entorno (D-001):** el circuito de validación del arnés con controlador sintético (retardo conocido 50 ms ± 5 ms, seed 20261210) corre aquí porque solo necesita sockets TCP: **PASS con 50/50 pares recuperados y error mediano |e| = 0,237 ms** (umbral 5 ms), IC 95 % del error medio [0,235, 0,247] ms. Evidencia: `testbed/harness/camp_evidence/validation_report.json` y `pytest_output.txt` (10 passed, 2 skipped — tshark/Mininet ausentes por D-001). Esta validación NO sustituye a la de RB-05 con captura tshark en el testbed.
- **Contrato respetado:** el arnés no pre-calcula latencias ni agregados (schema_expected.md v1.1); `pairing.py` solo produce QA de emparejamiento. El motivo de descarte, las semillas y los rótulos cerrados del analysis_plan.md §0/§5 están codificados en el kit.
- **Pendiente humano:** fijar los DIGEST de las imágenes (RB-01 §7) y cruzar las puertas G2 y G3 en el testbed real.

## 2026-12-11T01:58Z — D-006: cambio de máquina, levantamiento operativo de D-001 y desviaciones de hardware

El supervisor humano informa que la ejecución continúa en una **máquina nueva** con privilegios y red. Verificación ejecutada por M0 antes de cualquier despacho:

| Hecho | Valor comprobado |
| --- | --- |
| Sistema | Ubuntu 24.04.5 LTS (núcleo 6.18.65+, sin `/lib/modules` ni módulo `openvswitch`) |
| Privilegios | `sudo -n` sin contraseña; `capsh` = `=ep`; `ip netns add/del` OK; cgroup v2 |
| Docker | 29.10.1, driver overlayfs, demonio activo; usuario en grupo `docker` |
| CPU / RAM / disco | 2 vCPU (0,1) · 7,8 GB · 51 GB libres — **no hay núcleos 2–5** |
| Init | PID 1 = bash, `systemctl is-system-running` = offline (sin systemd) |
| Red | apt y PyPI responden 200; Docker y registros accesibles |
| Ausentes al inicio | tshark, Mininet, OVS, iperf3, cloc, syft, grype, snap |

**D-006.** D-001 queda **sin efecto operativo en esta máquina** una vez completado el bootstrap (sigue siendo el registro verídico de la ejecución anterior). Se reanuda el plan desde el punto exacto en que se quedó: Fase 0 ✔, Fase 1 ✔ (G0/G1), Fase 2 documental ✔ (X7 pre-registrado, X8 documental, rúbrica v1.1); pendientes X3–X6, X8 funcional, X9a/X9b, X10, X11 y revisiones R2–R7.

**D-006a (desviación operativa, no enmienda científica).** Con 2 vCPU es imposible el diseño del plan v1 «controlador en 0–1, plano de datos y carga en 2–5». `isolation_test.py` usará la **misma idea con un núcleo por lado: controlador/cliente de referencia en CPU 0, plano de datos y carga en CPU 1**, con el umbral del 5 % escrito ANTES de medir, y R2 lo revisará en G2. Es un aislamiento físico más débil (un solo núcleo por lado, sin núcleos de sobra para el generador de carga); el informe dirá exactamente qué se aisló y qué no, y no se inventará aislamiento que no existe.

**D-006b.** Sin módulo kernel de OVS, el arranque manual de OVS usa **datapath userspace (`datapath_type=netdev`)**. Si el circuito Mininet/OVS sobre userspace no funciona, X3 se declara `BLOCKED` con la causa y se escala al humano; no se sustituirá por datos sintéticos.

**D-006c.** Se mantiene `bootstrap.sh` en la raíz como entrada única y se reescribe `testbed/provision/00_bootstrap.sh` para ser idempotente en Ubuntu 22.04/24.04+, con bitácora `<UTC>|<comando>|<rc>` (tabulado) en `install_log.tsv` (o-1 de R4). Toda corrección al kit se documenta con diff en `agents/X3/`.

La congelación científica no cambia: plan v1, `versions.lock.yaml`, la firma de `analysis_plan.md` y la rúbrica v1.1 siguen vigentes. G3 y G6 siguen siendo **puertas humanas**; M0 no las cruza sin respuesta del supervisor.

## 2026-12-11T02:09:49Z — D-007: sustitución del aislamiento físico por cuotas cgroup y cruce de G3

El supervisor humano responde a la escalada de D-006a. Hechos verificados: `lscpu` reporta `Thread(s) per core: 2`, `Core(s) per socket: 1` y `/sys/devices/system/cpu/cpu{0,1}/topology/thread_siblings_list` = `0-1` para ambos: **los dos vCPU son hilos hermanos de un único núcleo físico**. El umbral pre-escrito del 5 % falló en 5/5 rondas (peor degradación 21,61 %; evidencia `agents/X3/evidence/isolation_test.json`). No existe aislamiento físico posible en esta máquina.

**D-007 (enmienda operativa aprobada por el humano; NO cambia la metodología científica del plan v1).** Se sustituye el aislamiento físico por **control de contaminación + cuotas cgroup v2**: la carga ajena se confina en un cgroup con `cpu.max` limitado y el controlador/cliente de referencia en otro con `cpu.weight` alto. El umbral de degradación se **re-pre-registra ANTES de medir** en un archivo con marca de tiempo y hash; cualquier cambio posterior exige nueva enmienda. La limitación (un núcleo físico compartido) se documenta como amenaza a la validez en el manuscrito y la revisa R2 en G2. Se entregan el runbook `testbed/runbooks/RB-02b_aislamiento_cgroup.md` y el script `testbed/provision/isolation_quota_test.py`, que detecta la topología y usa el modo original (0–1 vs 2–5) automáticamente en una máquina futura con suficientes núcleos físicos.

**G3 (puerta HUMANA) — CRUZADA por decisión del supervisor 2026-12-11T02:09Z.** Repeticiones aprobadas: **piloto 5 + campaña final 5**. La potencia estadística será limitada; los intervalos bootstrap y los veredictos no concluyentes se reportan sin sobreafirmar. El orden aleatorizado se genera por script con `SEED_GLOBAL=20261210`, nunca a mano.

**TeraFlowSDN.** El supervisor autoriza intentar MicroK8s directamente en el host; si fracasa (no hay `/dev/kvm`, `snapd` ni systemd), se documenta el intento y TF queda `BLOCKED` como resultado de dimensión J, sin datos inventados.

## 2026-12-11T02:15Z — D-008: modo exploratorio tras el fallo de D-007

Se ejecutó el protocolo sustituto con umbral re-pre-registrado ANTES de medir (`agents/X3/evidence/isolation_quota_threshold.md`). Resultado: **FAIL**, peor degradación 39,83 % en 5 rondas, con degradaciones negativas por ruido del hipervisor (`agents/X3/evidence/isolation_quota_test.json`). No se ajustaron ni el umbral ni la cuota después de medir; el runbook reproducible está en `testbed/runbooks/RB-02b_aislamiento_cgroup.md`.

El supervisor humano decide: **modo exploratorio**. Se registran ambos fallos de aislamiento y se mantiene la campaña reducida (piloto 5 + final 5) bajo registro activo de contaminación. Consecuencias obligatorias:

1. Ninguna puerta G4/G5 puede afirmar validez de medición: los datos se etiquetan **exploratorios** en `STATUS.json`, informes, artículos y artefacto.
2. La amenaza a la validez (un núcleo físico compartido por dos hilos, hipervisor ruidoso, sin aislamiento demostrado) va explícitamente en el manuscrito y en `final_audit.md`.
3. Los veredictos de hipótesis se emiten con la cautela de un estudio exploratorio: IC anchos y predominio de «no concluyente» donde corresponda; no se sobreafirma.
4. R2 y R4 verifican que la etiqueta exploratoria aparece en todos los entregables de medición; su ausencia es hallazgo bloqueante.

## 2026-12-11T02:20Z — D-009: matriz exploratoria reducida (ajuste de G3)

Bajo la autoridad de G3 (puerta cruzada por el humano con 5 repeticiones) y dado que el plan v2 faculta ajustar parámetros numéricos en G2/G3 con los datos del piloto, M0 fija para esta máquina la matriz reducida ejecutable por `testbed/campaign/exploratory_campaign.py`:

- calentamiento 2 s (frente a 30 s del plan v1); escenarios E0, E1 con n∈{1,5}, E2 con ventana 10 s, E3 con 1000 flujos, E4, E6 y E7 con duración 60 s;
- E5 solo si se proporciona `restart_cmd` real; E8 solo si se proporciona URL NBI real; TFS queda excluido porque no hay Medición válida (X5-TF intento documentado);
- semilla de orden derivada de `SEED_GLOBAL=20261210`, sin reordenación manual; `hw.lease` exclusivo y `env.json` antes/después por corrida;
- todas las tablas llevan columna `mode = EXPLORATORY`, y E7 se reporta como tendencia de 60 s, no como estabilidad de 1–2 h.

Esto NO cambia hipótesis, escenarios ni umbrales científicos: reduce alcance operativo por recursos y se declara en todos los informes y en el manuscrito. R4 comprueba que no se afirmen resultados de las condiciones no ejecutadas.

## 2026-12-11T14:12Z — D-010: la máquina es efímera; el bootstrap se re-ejecuta tras cada reinicio

La máquina se reinició entre sesiones (uptime 1 h 10 m al volver) y perdió **todos** los paquetes instalados por apt (tshark, Mininet, OVS, cloc, syft, grype, TeX) y `/opt/arnes-venv`; Docker (parte de la imagen base) sobrevive. Consecuencias operativas:

1. `bootstrap.sh` (raíz) es la entrada única y **debe re-ejecutarse tras cada reinicio** antes de cualquier medición; es idempotente y su bitácora se acumula en `agents/X3/evidence/install_log.tsv`.
2. Los entregables con evidencia ya generada siguen siendo válidos (los archivos están en el repo); lo que se invalida son solo los binarios, no los resultados.
3. El `install_log.tsv` acumula ejecuciones de distintos arranques: cada línea lleva su marca UTC, y el informe X3 debe declarar esta naturaleza efímera.

## 2026-12-12T01:00:00Z — D-011: ejecución real completada y estado de cierre de fases

El supervisor autorizó continuar con la ejecución real sobre la máquina efímera (D-010) tras re-ejecutar `./bootstrap.sh` (4ª vez, idempotente, OK). Se ejecutaron, de forma serializada bajo `hw.lease` y sin saltarse ninguna revisión:

**Correcciones al kit de M0 (INPUT, documentadas con diff en `agents/X4/evidence/kit_diff.md` y `agents/X5-*/report.md §7`):**
- `testbed/harness/scenarios.py`: `e1` leía `stdin` en vez de `stdout` (bloqueaba); `E2` redirigía ping a fichero sin prompt (bloqueaba el CLI de Mininet); `_first_host` no soportaba `hosts_per_switch>=2` (necesario para Faucet, un solo dp_id).
- `testbed/harness/topology.py`: forzar `datapath_type=netdev` en los bridges de `mn` (sin módulo kernel de OVS, D-006b); limpieza de veths/bridges huérfanas de corridas abortadas (`RTNETLINK File exists`); `cmd()` con `select.select` y timeout real en vez de `readline()` bloqueante.
- `testbed/provision/collect_env.py`: `fingerprint()` ahora solo sobre campos inmutables (versiones/digests/kernel), excluyendo reloj/carga/temperatura; antes descartaba TODAS las corridas como `off_protocol`.
- `testbed/campaign/hw_lease.sh`: `exec 9>>"$LEASE"` para no truncar el mensaje del titular vigente al comprobar el lock.

**Campañas X6 ejecutadas (5 repeticiones cada una, G3 cruzada D-009, matriz reducida D-009, todas `mode=EXPLORATORY`):**
- X6-faucet: 50 corridas, 44 ok, 6 descartadas/crashed; mediana t_reconverge 1006.4 ms (n=5).
- X6-ryu: 50 corridas, 42 ok, 8 descartadas/crashed; mediana t_reconverge 1009.95 ms (n=4).
- X6-opendaylight: 50 corridas, 45 ok, 5 descartadas/crashed; mediana t_reconverge 1006.4 ms (n=5).
- X6-osken: 50 corridas, 40 ok, 10 descartadas/crashed; mediana t_reconverge 1006.4 ms (n=5).
- X6-tfs y X6-onos: no ejecutadas (X5-tfs y X5-onos BLOCKED, sin imagen).

**Análisis X7 (v1.3, sobre datos reales de X6):**
- Recalculo independiente de R4 (`agents/R4/scripts/recompute.py`, sin reusar código de X7 ni del arnés): schema OK, crudos completos, medianas de E4 coinciden con X7 (faucet 1006.4, ryu 1009.95, opendaylight 1006.4, os-ken 1006.4), descartes conservados con motivo, 0 fallos.
- `agents/X7/analysis_plan.md` permanece INTACTO (firma `e6032657…` verificada). Veredictos H1–H4: **NO CONCLUYENTES** con causas verificadas (sin pares PACKET_IN→FLOW_MOD por xid: PACKET_IN con xid=0 en datapath userspace de OVS y Faucet proactivo; ONOS/TFS sin datos; n=5).

**X8 funcional (v1.2, APPROVED):** SBOM con syft y escaneo con grype sobre 4 imágenes reales (ryu-sdn:4.34, x5-osken:5.0.0, sdn-cmp/faucet:1.10.12, sdn-bench/odl:chromium-sr1); grype sobre ryu-sdn:4.34: 821 hallazgos (33 Critical, 273 High, 341 Medium); base de vulnerabilidades 2026-12-11 (v6.1.10), caché movida a /var/tmp por falta de espacio en /home (fallo real documentado). TLS/NBI y prueba funcional: NO DISPONIBLE (sin canal TLS; RESTCONF de ODL responde 401 sin credenciales).

**X9a y X9b (SUBMITTED):** 16 puntuaciones cada uno (4 criterios × 4 controladores; ONOS y TFS no puntuados por falta de evidencia, regla 5 de la rúbrica). Kappa ponderado con pesos lineales = 0,7576, IC95 [0,543, 0,907], acuerdo aceptable. Independencia respetada (ninguno leyó al otro).

**Estado de validadores (todos OK):** X3, X4, X5-ryu, X5-osken, X5-faucet (APPROVED), X5-opendaylight, X5-onos (BLOCKED, imagen `onosproject/onos:2.7.0` no descargable tras 4 intentos, rc=124/143), X5-tfs (BLOCKED, MicroK8s sin systemd y debajo del mínimo oficial 4c/8GB/60GB, sin /dev/kvm), X6-faucet, X6-ryu, X6-opendaylight, X6-osken, X7, X8 (APPROVED v1.2), X9a, X9b, R2, R3, R4.

**Revisiones completadas (SUBMITTED, validador OK):**
- R2 (testbed/arnés): APROBADO CON CAMBIOS. RB-05 real con tshark: PASS, mediana |error| 0,593 ms < 5 ms, 50/50 pares. Hallazgos: aislamiento físico imposible (1 núcleo físico, 2 hilos hermanos); 7 diffs documentados del kit.
- R3 (equidad/rúbrica): APROBADO CON CAMBIOS. Límites idénticos 2 CPU/4 GB; heap JVM fijo verificado en ODL, NO verificable en ONOS (imagen BLOCKED); tuning_logs SIN AJUSTES; paridad Ryu/os-ken (solo prefijo de import); kappa 0,7576.
- R4 (datos/estadística): APROBADO CON CAMBIOS. Recalculo independiente coincide con X7; tabla `mode=EXPLORATORY` aceptada como extensión aprobada (D-008/D-009); no se afirman resultados de condiciones no ejecutadas.

**Pendientes (no ejecutados en esta sesión):** R1 (referencias/X10), R5 (seguridad/X11), R6 (manuscrito), R7 (auditoría final), X10 (manuscrito IEEE), X11 (artefacto `make reproduce`). Puertas G4 y G5 las decide M0; G3 ya cruzada (humano); G6 la aprueba un humano, no M0.

**Riesgo operativo abierto:** los datos son exploratorios por falta de aislamiento (un núcleo físico compartido). Ninguna puerta G4/G5 puede afirmar validez de medición; repetir las campañas en hardware con ≥6 núcleos físicos distintos es requisito para datos confirmatorios. El script `testbed/provision/isolation_quota_test.py --mode auto` repite automáticamente el modo original (0–1 vs 2–5) en una máquina futura sin cambios metodológicos.





