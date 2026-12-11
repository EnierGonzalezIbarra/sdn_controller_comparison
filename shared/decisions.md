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





