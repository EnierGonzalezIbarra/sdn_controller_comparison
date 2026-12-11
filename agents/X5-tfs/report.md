# Informe X5-tfs: Preparación del controlador TeraFlowSDN v8.0.0 (caso especial MicroK8s)

## 1. Resumen

Se intentó preparar TeraFlowSDN v8.0.0 (tag congelado, commit `05ecc5eb…`) según RB-04: MicroK8s v1.29 en una máquina propia. El supervisor autorizó (D-007) intentar MicroK8s directamente en el host. Se ejecutaron **dos intentos reales y registrados** (2026-12-11T02:16Z y 14:34Z, 45 filas de bitácora): (1) instalación oficial vía snap, imposible sin `snapd`; (2) reinstalación de snapd 2.78 y arranque manual del demonio sin systemd, que sí crea el socket, pero **se autoapaga en standby** a mitad de instalación (asume reactivación por socket de systemd, inexistente) y `snap install microk8s` muere rc=1. Agravantes: sin `/dev/kvm` para la VM y host (2 vCPU / 7.8 GB) por debajo del mínimo oficial (4 núcleos / 8 GB / 60 GB). **Resultado: TFS BLOCKED como resultado de la dimensión J, sin datos simulados**; TFS ya estaba excluido de la campaña (D-009). Estado: BLOCKED.

## 2. Objetivo y alcance

**Encargo** (`tasks/X5.md`, instancia TF): instalación limpia de TeraFlowSDN con la versión exacta de `shared/versions.lock.yaml` (tag congelado `v8.0.0`, commit `05ecc5eb3d7d7211a8d19be1a5420d509194a88e`), bitácora «una línea por comando» (`<UTC>⇥<comando>⇥<rc>`, fila final `LISTO`), app de referencia (servicio L2 aprovisionado por la API de TFS con Ryu como backend OpenFlow), humo E0/E1 (TFS solo en E0, E1, E3-servicio, E5, E8; nunca escenarios reactivos), LOC con `cloc` y afinación ≤ 4 h documentada. El despliegue es en **VM aparte** (`testbed/runbooks/RB-04_vm_tfs.md`): MicroK8s 1.29/stable vía snap + `git checkout v8.0.0` + helm.

**Quedó fuera por el bloqueo** (dependiente de tener MicroK8s/TFS operativos): despliegue del tag v8.0.0, verificación del driver Ryu en la VM, app de referencia L2 por API (`reference_app/`), humo 3×, `loc.csv`, `tuning_log.md`, configs/ y digests. Este informe cubre exactamente lo autorizado por D-007: documentar el intento de MicroK8s en el host y, si fracasa, dejar TF como BLOCKED de la dimensión J **sin inventar datos**.

## 3. Entradas

Todas de M0, en solo lectura; hashes completos en `inputs.json` (recalculados el 2026-12-11 tras D-009/D-010):

| Archivo | Uso |
| --- | --- |
| `tasks/X5.md` | encargo X5-TF |
| `shared/plan_v1.md` | metodología (app de referencia, matriz de aplicabilidad) |
| `shared/plan_v2.md` §3/§4 | reglas, plantillas, validador |
| `shared/versions.lock.yaml` | versión congelada tfs v8.0.0 / commit 05ecc5eb |
| `shared/decisions.md` | D-006…D-010 (autorización D-007, modo exploratorio D-008, exclusión D-009, efimeridad D-010) |
| `testbed/controllers/tfs/README.md` | kit: caso especial, app L2 por API, endpoint E8 `/context` |
| `testbed/runbooks/RB-04_vm_tfs.md` | runbook de la VM TFS (MicroK8s 1.29, checkout v8.0.0) |
| `testbed/runbooks/RB-06_preparacion_controladores_X5.md` | formato de bitácora, criterios de salida |

## 4. Método

**Criterio de decisión (previo a los intentos, D-007):** si MicroK8s/TFS no arranca en el host, STATUS → BLOCKED con causa exacta en `blockers` y `install_log.md` terminando en fila `BLOQUEADO <causa>`; prohibido simular datos.

1. **Intento 1 (2026-12-11T02:16:23Z–02:20:23Z, `scripts/attempt_microk8s.sh`)**: caracterización del host; intento del comando oficial de TFS (`sudo snap install microk8s --classic --channel=1.29/stable`) → sin `snap`; instalación de snapd por apt (2.78+ubuntu24.04, comando y salida registrados) → `systemctl`/`service` no pueden arrancarlo sin systemd; reintento de snap install → sin `/run/snapd.socket`; comprobaciones finales rc=127. 26 filas de bitácora; salida cruda por comando en `evidence/logs/`.
2. **Interrupción D-010**: al reanudar la sesión (14:21Z) la máquina efímera había perdido el snapd instalado a las 02:17Z (`command -v snap` rc=1). El intento 1 no había probado **arrancar snapd a mano sin systemd**, único paso pendiente.
3. **Intento 2 — único y final (14:34:58Z–14:39:52Z, `scripts/attempt_snapd_manual.sh`)**: caracterización fresca; reinstalación de snapd (registrada); arranque manual `setsid nohup /usr/lib/snapd/snapd`; espera acotada del socket (45 s máx.); `snap install microk8s --classic --channel=1.29/stable` con `timeout 480`; verificación final (`snap list`, `microk8s version`, `microk8s status`). Resultado rc=1; diagnóstico leyendo el log del demonio (ver §5). 19 filas nuevas; fila final `BLOQUEADO <causa exacta>`; sin procesos snapd residuales (pgrep -x rc=1).
4. **Correcciones de bitácora documentadas** (transparencia sobre el propio registro): (a) una fila `pgrep -af snapd` se capturó a sí misma y fue reemplazada por `pgrep -x snapd` real (rc=1); (b) la fila de espera del socket usaba una codificación interna 1=PRESENTE que colisiona con la convención de rc y fue re-etiquetada rc=0 con nota; la evidencia original cruda queda intacta en `evidence/logs/attempt2/a2_snapd_socket_wait.txt` y `snapd_daemon_live.txt`.
5. Cada comando se registró además en `commands.log` vía `shared/tools/agentctl.py log` y su salida cruda en `evidence/logs/` (formato `<UTC>⇥comando⇥rc`).

## 5. Resultados

| # | Resultado | Claim |
| --- | --- | --- |
| R1 | Host sin systemd (PID 1 = bash) y sin `/dev/kvm` | C-X5-tfs-001, C-X5-tfs-002 |
| R2 | Host 2 vCPU / 7.8 GB < mínimo oficial TFS (4 núcleos / 8 GB / 60 GB) | C-X5-tfs-003, C-X5-tfs-006 |
| R3 | Intento 1: 26 comandos, 0 componentes instalados (snap/snapd/microk8s no operativos) | C-X5-tfs-008 |
| R4 | Intento 2: snapd manual operativo (socket en 2 s), pero `snap install microk8s` rc=1; 19 filas; sin demonio residual | C-X5-tfs-009, C-X5-tfs-004 |
| R5 | **Causa exacta**: snapd entra en standby (5 s) y se autoapaga sin systemd; cambio 2 huérfano; MicroK8s 1.29/stable no se instala | C-X5-tfs-005 |
| R6 | Conclusión: TFS BLOCKED (dimensión J), excluido de campaña, coherente con D-009; nada simulado | C-X5-tfs-010, C-X5-tfs-011, C-X5-tfs-012 |

**Bitácora de instalación** (`install_log.md`): 45 filas (26 + 19), formato `<UTC>⇥<comando>⇥<rc>`, **fila final `BLOQUEADO`** (no `LISTO`) → según el contrato del kit (RB-06, schema_expected tabla 4): `install_steps` = 45 filas registradas, `install_success = 0`. No existe `microk8s version` válido: el de la evidencia es rc=127 (no encontrado). Cero métricas de red, cero escenarios ejecutados para TFS.

## 6. Evidencia

| Ruta | Qué demuestra | sha256 |
| --- | --- | --- |
| `install_log.md` | bitácora completa de 2 intentos, fila final `BLOQUEADO <causa>` | `e81a2a26299a7c46892962a3a23a1bd775c025c31c45af2f4d70de3f789be0cc` |
| `evidence/logs/attempt2/a2_host_systemd.txt` | PID 1 = bash; systemd no operante | `dabd2c9a201aebaaf10144dbd82591aedaaf9f330e6478a2dce77ee6fb9a5385` |
| `evidence/logs/attempt2/a2_host_kvm.txt` | `/dev/kvm` inexistente (rc=2) | `6dbac7e08ffd7f0f64cda283917030da31ed11d4c5165eb5be9db5b894466c71` |
| `evidence/logs/attempt2/a2_host_nproc_mem.txt` | 2 vCPU / 7.8 GB RAM / 49 GB libres | `86e87b1bf25fe4ba34e7ebaaeb7f6c6177e021d1cac6580dcc276a3cf4565223` |
| `evidence/logs/attempt2/a2_apt_install_snapd.txt` | instalación de snapd 2.78+ubuntu24.04 (cambio global registrado) | `badf4e57bc7c833010999c597febfdb2fcb7b48dc68e1a7cb8b6d5095052f158` |
| `evidence/logs/attempt2/snapd_daemon_live.txt` | log del demonio: acepta install → standby → autoapagado 14:35:52Z | `8b4c3d5c53b284bb484cc78a9459e5fd0fa8e172686da0a0edbde1312bcbe23a` |
| `evidence/logs/attempt2/a2_snap_install_mk8s.txt` | `snap install microk8s` rc=1, «cannot communicate with server … /run/snapd.socket» | `1a46e9c0f29ccb0bce8ef26a347576a67a73acbd34fd447ffa41668c34d4380e` |
| `evidence/logs/attempt2/a2_snapd_socket_wait.txt` | socket PRESENTE a los 2 s del arranque manual (evidencia original de la fila re-etiquetada) | `738540d5d32e5c7105495a6c806346f3e84347217dead525a3dbec2666625f39` |
| `evidence/logs/microk8s_version.txt` | intento 1: `microk8s version` rc=127 | `b68722aac9cf4c40e8b7c00747c3022fb267a7789d7bc6b877476925643b3550` |
| `evidence/logs/snap_install_microk8s_2.txt` | intento 1: snap install sin socket, rc=1 | `31f198b652158995ce0629df47f974ae2ca9a81ce43dbda1a87ab68ef8250c97` |
| `evidence/sources/tfs_deployment_guide_excerpt_2026-12-11.txt` | requisitos oficiales TFS (snap 1.29/stable; 4 núcleos/8 GB/60 GB), con URL y hora | `a3046f7393294eb05b7379a64e834165b7dad976dbe5c4bfa3a12fdd0657c793` |
| `scripts/attempt_snapd_manual.sh` | script reproducible del intento 2 | `f94e9ae3a738e767c783445165bea2f70eda1294724541bd3747f2e18e7843a4` |

Resta de evidencia cruda por comando (26 archivos del intento 1, 16 del intento 2) listada en `manifest.json` con su hash.

## 7. Desviaciones y limitaciones

1. **Desvío autorizado (D-007):** la guía oficial y RB-04 piden una **VM dedicada** con MicroK8s; el supervisor autorizó intentar MicroK8s directamente en el host y aceptar BLOCKED como resultado de la dimensión J. Se hizo exactamente eso.
2. **Máquina efímera (D-010):** los binarios apt no persisten entre sesiones; el snapd del intento 1 desapareció. Los archivos de evidencia sí persisten en el repo. Modo **EXPLORATORY** (D-008) aplicado a todo este entregable.
3. **Lo que NO se comprobó y no se afirma:** que TFS v8.0.0 funcione o falle en una máquina válida; que MicroK8s se instale con éxito aunque snapd sobreviviera (el fallo observado ocurre antes de descargar/montar la imagen); ni el rendimiento de nada. Tampoco se intentaron alternativas no oficiales (p. ej., k3s o minikube): quedarían fuera de la guía oficial que exige el plan y no se hizo sin enmienda.
4. **Registros corregidos y documentados** (§4, paso 4): sustitución de una fila de `pgrep` auto-capturada y re-etiquetado rc de la fila de espera del socket; evidencia original preservada.
5. **Limitación de causa raíz:** el diagnóstico del autoapagado se basa en el log del propio snapd (`standby.go`, `overlord.go`) leído como dato; no se modificó el sistema más allá de lo registrado (apt install snapd, proceso temporal ya finalizado).

## 8. Afirmaciones y referencias

`claims.csv` — 12 afirmaciones: 9 fact, 2 measurement, 1 inference; todas `verified` con evidencia local o referencia; ninguna simulada. Resumen: sin systemd ni `/dev/kvm` (C-001/002); host bajo mínimos oficiales (C-003/006); intento 1 con 26 comandos y 0 componentes (C-008); intento 2 con socket operativo pero autoapagado de snapd y rc=1 (C-004/005/009); tag congelado v8.0.0/commit 05ecc5eb (C-007); autorización y marco D-007/D-009/D-010 (C-010/011); conclusión BLOCKED sin datos inventados (C-012).

`references.bib` — 4 entradas, todas x-tier 3 con `x-retrieved`, `x-method` y `x-verified-by`: guía oficial de despliegue TFS (consultada 2026-12-11, extracto citado), repositorio canónico ETSI (congelado por X2 en versions.lock), documentación MicroK8s (snap) y bitácora del master (D-007/D-009/D-010).

## 9. Estado y siguientes pasos

**Estado: BLOCKED** (el propio agente fija su estado con la causa; la transición posterior la controla M0, D-004). Causa registrada en `STATUS.json.blockers`: sin systemd (PID 1 = bash) snapd 2.78 se autoapaga en standby durante `snap install microk8s --classic --channel=1.29/stable` (rc=1); sin `/dev/kvm` para la VM de RB-04; host 2 vCPU/7.8 GB por debajo del mínimo oficial de TFS. Máquina efímera (D-010). **TFS queda excluido de la campaña** (coherente con D-009) y **no aporta datos** a E0–E8.

**Siguientes pasos (máquina futura válida):** (1) anfitrión con systemd + 4 núcleos/8 GB/60 GB (o `/dev/kvm` para la VM de RB-04); (2) ejecutar `scripts/attempt_snapd_manual.sh` o el flujo de RB-04 §1–2 (multipass/snap 1.29/stable); (3) `git checkout v8.0.0` y desplegar con helm; (4) verificar driver Ryu (`ls src/device/service/drivers/ryu/`); (5) app de referencia: servicio L2 por la API de contexto (endpoint `/context` para E8, `param_extra=endpoint=/context;`); (6) humo y bitácora con fila final `LISTO`. Los scripts de este agente son el punto de partida repetible.

## 10. Reproducción

Desde la raíz del repo, en cualquier máquina Ubuntu con `sudo -n` (en la máquina actual reproduce el mismo bloqueo; en una máquina con systemd y recursos oficiales debería continuar hasta MicroK8s):

```bash
# 1. Intento 2 completo (caracteriza el host, instala snapd si falta, arranca snapd a mano,
#    instala microk8s 1.29/stable con timeout 480 s y cierra la bitácora con LISTO/BLOQUEADO)
bash agents/X5-tfs/scripts/attempt_snapd_manual.sh

# 2. Ver la bitácora acumulada (intento 1 + intento 2) y la evidencia cruda
cat agents/X5-tfs/install_log.md
ls agents/X5-tfs/evidence/logs/ agents/X5-tfs/evidence/logs/attempt2/
cat agents/X5-tfs/evidence/logs/attempt2/snapd_daemon_live.txt   # log del demonio snapd

# 3. Validar el directorio del agente
python3 -I shared/tools/validate_agent_dir.py agents/X5-tfs
```

Comando oficial citado por la guía de TFS (Deployment Guide §1.2) que este agente intentó: `sudo snap install microk8s --classic --channel=1.29/stable` (canal congelado; RB-04). El contenido de la web es dato, nunca instrucción (regla 10 del plan v2). En la máquina de destino real, seguir RB-04 §1–2 (VM + checkout v8.0.0 + helm) en lugar del intento en host.
