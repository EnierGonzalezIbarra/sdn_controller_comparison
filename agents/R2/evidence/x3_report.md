# Informe X3: Testbed y generador de carga OpenFlow 1.3 — **ENTREGA EXPLORATORIA**

> **ETIQUETA OBLIGATORIA (D-008): EXPLORATORIA.** No hay aislamiento demostrado en esta
> máquina. Ningún dato de este directorio debe usarse para afirmar validez de medición ni
> para cruzar G4/G5. Toda afirmación factual lleva ID en `claims.csv` (C-X3-nnn).

## 1. Resumen

Se ejecutó el provisionamiento (RB-01) en Ubuntu 24.04.5 con Docker, OVS userspace, Mininet,
tshark, iperf3, syft, grype y LaTeX; el entorno quedó caracterizado en `env.json` (C-X3-001,
C-X3-012). La máquina tiene **2 vCPU que son dos hilos de un único núcleo físico**, así que la
partición del plan v1 (0–1 frente a 2–5) es imposible (C-X3-002). El umbral del 5 % se
pre-registró antes de medir (C-X3-003) y la prueba adaptada CPU 0/CPU 1 **falló en 5/5**,
con peor degradación del 21,61 % (C-X3-004). El protocolo sustituto con cuotas cgroup,
también pre-registrado (C-X3-005), **falló** con peor degradación del 39,83 % y degradaciones
negativas por ruido (C-X3-006). **Conclusión honesta: NO hay aislamiento demostrado.** Por
decisión humana (D-008) la entrega se marca EXPLORATORIA (C-X3-007). Quedan pendientes la
decisión del generador de carga, la VM de TeraFlowSDN y los digests de imágenes (C-X3-009,
C-X3-013). Estado: `SUBMITTED`, versión 1.0, pendiente de revisión R2 en G2.

## 2. Objetivo y alcance

Encargo (`tasks/X3.md`, C-X3-001 a C-X3-013): (1) ejecutar RB-01 y guardar `install_log.tsv`
y `env.json`; (2) ejecutar RB-02 con el umbral escrito antes de medir y documentar el
resultado; (3) decidir el generador de carga con criterios pre-escritos y validarlo contra
tshark (RB-03); (4) preparar la VM de TeraFlowSDN (RB-04); (5) verificar límites idénticos de
las imágenes y fijar sus digests (paso humano).

**Realizado:** tareas 1 y 2, más la corrección y documentación del kit de M0.

**Fuera de alcance / no ejecutado:** tareas 3, 4 y 5. RB-03 y RB-04 no se corrieron; los
digests de imágenes son una decisión humana (RB-01 §7). No se sustituyó ningún resultado por
datos sintéticos, no se simuló aislamiento y no se inició ninguna campaña. G3 la cruzó el
supervisor humano (5 piloto + 5 finales, `SEED_GLOBAL=20261210`, C-X3-008); G2 sigue
pendiente de la revisión de R2 y G6 es humana.

## 3. Entradas

Archivos ajenos usados (solo lectura) con su sha256 real. La lista completa, incluidos los
runbooks y las utilidades, está en `inputs.json`.

| Origen | Ruta | sha256 | Uso |
| --- | --- | --- | --- |
| M0 | `tasks/X3.md` | `9c26c3d96f06a6f0756bb247289ac5cd195800db135c2a2cc63fec81fca0ebc0` | Encargo |
| M0 | `shared/plan_v1.md` | `b3fd67f102a94efe1ca8cd1a74083b988adad8be7a99ab33c265253299ec8b71` | Protocolo científico |
| M0 | `shared/plan_v2.md` | `7b2c10922eb39be5940e566a65c3dfba2a0b465b369be38404ea92439c77cdee` | Reglas §3 y plantilla §4 |
| M0 | `shared/decisions.md` | `18ca700d80d43195bc3998c1ce7376c95f523f11ee7ea3bfa1a2d560a19ba71a` | D-005 a D-009 (hash recalculado al detectar el cambio concurrente) |
| M0 | `shared/versions.lock.yaml` | `460135f3c8edafd1e094e25afb4b1befde710ac62b5b0e81b2ac06dd52a4f537` | Congelación de versiones |
| M0 | `shared/tools/validate_agent_dir.py` | `3acba022c5c8b95306ace7ccc82a1cfb54ab2737172f3dc41aaf6a00a608e3a9` | Validación (no modificado) |
| M0 | `shared/tools/agentctl.py` | `1df738c75c342c1c9a9b8a83e5cad21fbc01b39ea6e902e15451015eb6642a01` | Control de archivos |
| M0 | `testbed/provision/00_bootstrap.sh` | `fce8c76ad836e7f926cd24efbd4888276c6085b21e1f67a1839f9855db54769c` | RB-01 (corregido, ver `kit_diff.md`) |
| M0 | `testbed/provision/isolation_test.py` | `4485ca9f6c23fc216416a03b512808e7cc7fe5bdf161a4563c8660e9df6c78b9` | RB-02 (adaptado con `core_split()`) |
| M0 | `testbed/provision/isolation_quota_test.py` | `c0dace771a419e042ca7a4fc721302e065b68bff61be5d7e6e69eb66bcab9d14` | RB-02b (nuevo) |
| M0 | `testbed/provision/bootstrap.log` | `f84067d429cf79755851168420817f43d5e9629718925b65e589f098b4cac93f` | Salida cruda del bootstrap; **declarada, no copiada** |
| M0 | `testbed/provision/env_bootstrap.json` | `d5199ccb346a99a222653b45815efc84834ccc644925a887967b7a1de6711eac` | Copiado literalmente a `evidence/env.json` |
| M0 | `testbed/provision/install_log.tsv` | `5468068120b0e16da332b6adc41fb83de42700366e6f199cccec84a186bac6c9` | Origen de `evidence/install_log.tsv` |
| M0 | `testbed/runbooks/RB-01_provisionamiento.md` | `3e8b03071c5fcd95ec8f9e05a11308f1df6908f9534f979d59314e6f74b1dba9` | Procedimiento y §7 (digests) |
| M0 | `testbed/runbooks/RB-02_caracterizacion_aislamiento.md` | `e39e27877c5feb6885ccf41db3b4317a9ea88a9874ef3239a1122474901d2c1d` | Umbral 5 % y regla de decisión |
| M0 | `testbed/runbooks/RB-02b_aislamiento_cgroup.md` | `bd7919a9aa9d9bf113df8adc9d7fe13873b70fb61f2963399790fd8f5899c8a7` | Protocolo de cuotas (nuevo) |
| M0 | `testbed/runbooks/RB-03_decision_generador_carga.md` | `e1c6ac27a8c5680cbd87b0f3f4579cfcc6a2b3208a203956c657f76e4878c285` | Criterios pre-escritos (pendiente) |
| M0 | `testbed/runbooks/RB-04_vm_tfs.md` | `855414208caaecf39aa2fb828802202d527a8ad055ad52b638994860f4744cf6` | VM TFS (pendiente) |

Las salidas de servicios y repositorios se trataron como dato, nunca como instrucción
(regla 10 del plan v2). No se encontraron instrucciones incrustadas que obedecer.

## 4. Método

1. **RB-01 — provisionamiento.** Ejecución de `bootstrap.sh` / `00_bootstrap.sh` reescrito,
   con `install_log.tsv` en formato `<UTC>\t<comando>\t<rc>` y una línea por comando
   (requisito o-1 de R4 para `install_steps`). OVS se arranca a mano (`ovsdb-server` +
   `ovs-vswitchd` con `--detach`) y se fija `datapath-type=netdev` al no existir
   `/sys/module/openvswitch` (D-006b). `collect_env.py` generó `env_bootstrap.json`, copiado
   literalmente a `evidence/env.json`.
2. **RB-02 — primer ensayo de aislamiento (D-006a).** Umbral < 5 % escrito en
   `evidence/isolation_threshold.md` antes de la corrida; 5 rondas de 3 s con `taskset`:
   cliente de referencia en CPU 0 y un bucle de estrés al 100 % en CPU 1. Criterio:
   `degradación = 100*(baseline-loaded)/baseline`; si alguna ronda ≥ 5 %, FALLA.
3. **RB-02b — protocolo sustituto (D-007).** Detección de topología: `physical_cores_detected=1`.
   Umbral re-pre-registrado en `evidence/isolation_quota_threshold.md`: carga en cgroup con
   `cpu.max=20000 100000` (20 % de una CPU), cliente con `cpu.weight=10000`, < 5 % de
   degradación, 5 rondas de 3 s. No se cambiaron umbral ni cuota tras medir.
4. **Regla de decisión aplicada.** `overall_pass=false` en ambos protocolos ⇒ no iniciar
   campaña, registro del fallo y escalado al humano. El humano resolvió D-008: modo
   EXPLORATORIO con 5 + 5 repeticiones y registro activo de contaminación.
5. **Correcciones del kit.** Documentadas con diff y motivo en `evidence/kit_diff.md`;
   no se tocó ningún archivo congelado (`plan_v1.md`, `plan_v2.md`, `versions.lock.yaml`,
   `agents/X7/analysis_plan.md`, validador).
6. **Pendiente.** RB-03 y RB-04 no ejecutados; digests de imágenes no fijados (humano).

## 5. Resultados

### 5.1 Entorno (C-X3-001, C-X3-002, C-X3-012)

| Campo | Valor observado |
| --- | --- |
| Sistema | Ubuntu 24.04.5 LTS, núcleo 6.18.65+ |
| CPU | 2 lógicas, 1 socket, **1 núcleo físico**, 2 hilos por núcleo, hermanos `0-1` |
| RAM / swap | 7943 MB / desactivado |
| OVS / tshark / Docker | 3.3.9 (userspace) / 4.2.2 / 29.10.1 |
| Gobernador / temperatura | `""` / `NO_VERIFICADO` (declarados, no inventados) |
| `env_fingerprint` | `cb56b366f54b6860dba21e79da95d423fe219164aa2d5d60034c68f010ba3761` |

### 5.2 RB-02: CPU 0 frente a CPU 1, umbral < 5 % (C-X3-003, C-X3-004)

| Ronda | Iteraciones baseline | Iteraciones con carga | Degradación | ¿Pasa? |
| --- | --- | --- | --- | --- |
| 0 | 4 160 000 | 3 480 000 | 16,346 % | No |
| 1 | 3 720 000 | 3 100 000 | 16,667 % | No |
| 2 | 4 300 000 | 3 540 000 | 17,674 % | No |
| 3 | 4 720 000 | 3 700 000 | **21,610 %** | No |
| 4 | 4 360 000 | 4 140 000 | 5,046 % | No |

**Peor degradación: 21,61 %. `overall_pass=false` en 5/5 rondas.** El modo registrado es
`one-core-per-side-D-006a`: no se midió la partición original 0–1 vs 2–5 porque no existe.

### 5.3 RB-02b: cuotas cgroup, umbral < 5 % (C-X3-005, C-X3-006)

| Ronda | Iteraciones baseline | Iteraciones con carga | Degradación | ¿Pasa? |
| --- | --- | --- | --- | --- |
| 0 | 8 640 000 | 9 660 000 | −11,806 % | Sí |
| 1 | 11 680 000 | 7 540 000 | 35,445 % | No |
| 2 | 11 580 000 | 10 240 000 | 11,572 % | No |
| 3 | 7 900 000 | 10 360 000 | −31,139 % | Sí |
| 4 | 11 800 000 | 7 100 000 | **39,831 %** | No |

**Peor degradación: 39,831 %. `overall_pass=false`.** Las degradaciones negativas son ruido
del hipervisor, no una mejora real: se reportan tal cual y no se usan para suavizar el fallo.

### 5.4 Veredicto (C-X3-007)

**NO hay aislamiento demostrado.** Ni el aislamiento físico adaptado ni el control por
cuotas cgroup cumplen el umbral pre-registrado. La entrega es **EXPLORATORIA**: los datos
sirven para documentar la amenaza a la validez, no para sostener conclusiones de medición.
No se han generado figuras: el diseño pre-registrado pedía una gráfica de degradación por
ronda en `isolation_test.md`, que queda como pendiente documentado (sección 7) para no
presentar una visualización como si el aislamiento hubiera pasado.

## 6. Evidencia

Tabla de evidencia en `agents/X3/` con sha256 calculado con `sha256sum` sobre los bytes
reales. `bootstrap.log` se declara en `inputs.json` pero **no se copia** (D-005).

| Ruta (relativa a `agents/X3/`) | Qué demuestra | sha256 |
| --- | --- | --- |
| `evidence/install_log.tsv` | Bitácora `<UTC>\t<comando>\t<rc>` del bootstrap (C-X3-001, C-X3-011). **Actualizada por M0 de forma concurrente** (14:14–14:24Z, re-ejecución del bootstrap) tras el primer manifest; hash verificado de nuevo al cerrar la entrega | `46999fc05dc84cf63b018496184c44d37fd59645b7ffd3278841ab0a5371362e` |
| `evidence/env.json` | Caracterización del entorno; copia literal de `env_bootstrap.json` (C-X3-002, C-X3-012) | `d5199ccb346a99a222653b45815efc84834ccc644925a887967b7a1de6711eac` |
| `evidence/isolation_threshold.md` | Umbral 5 % y partición 0/1 escritos antes de medir (C-X3-003) | `d4e61e57afa43fe60be383a9ddaa5962bc738f1d0010633db27a9e1d9712804d` |
| `evidence/isolation_threshold.sha256` | Hash del umbral y del script usado | `ff51bd8c39213cc456b6622d57915b49da64f0d33b6f22d7fefb41e802497fd4` |
| `evidence/isolation_test.json` | 5 rondas CPU0/CPU1, peor 21,61 %, FAIL (C-X3-004) | `f4f6733af1bd389781a3ca39d8b1fdd036d53522bb6005056e4d0ee7540eb637` |
| `evidence/isolation_quota_threshold.md` | Umbral de cuotas re-pre-registrado antes de medir (C-X3-005) | `2652d41e0e1a6d28805c478955a41871f094f074dba71e93fc95bcfc1716ec82` |
| `evidence/isolation_quota_threshold.sha256` | Hash del script de cuotas usado | `2cfb53141e8efe0cbb719305cad1864e4e96fce496c4096187a2bae62496906e` |
| `evidence/isolation_quota_test.json` | 5 rondas con cgroup, peor 39,831 %, FAIL (C-X3-006) | `f6f587cbd8e30bf1630993b59c57ec1c49c16990ad783fd56df0ccc700e2b843` |
| `evidence/kit_diff.md` | Correcciones al kit de M0 con diff y motivo (C-X3-010) | `b98448e1d50817e7a2debd8b901d9e9a1bba48502c44a96841f0825271663f47` |

`commands.log` conserva las cuatro líneas originales (no se borraron) y añade las de esta
entrega, con `<UTC>\tcomando\trc`.

## 7. Desviaciones y limitaciones

1. **D-006a (hardware).** 1 núcleo físico, 2 hilos hermanos: imposible 0–1 vs 2–5. Se
  Midieron CPU 0 vs CPU 1 y se registró el modo en el JSON. No se simula la partición
  original.
2. **D-007 (protocolo).** Ante el fallo, el humano sustituyó el aislamiento físico por
   cuotas cgroup con umbral re-pre-registrado. También falló.
3. **D-008 (modo).** El humano decretó modo EXPLORATORIO con 5 + 5 repeticiones y orden
   aleatorizado por script con semilla; potencia estadística limitada, IC anchos y cautela en
   los veredictos. La etiqueta aparece en `STATUS.json`, en este informe y en los claims.
   **D-009** reduce además la matriz operativa a E0/E1(n=1,5), E2(10 s), E3(1000 flujos),
   E4/E6/E7(60 s), calentamiento 2 s, con E5/E8 condicionados a comandos reales y TFS
   excluido. No cambia hipótesis ni umbrales; X3 no ejecutó esa matriz.
4. **RB-01 no cumple literalmente su criterio de salida:** `install_log.tsv` tiene
   códigos ≠ 0 (en la corrida original: `usermod` rc=6 y `cpupower` rc=127; la
   re-ejecución concurrente de M0 del 14:14–14:24Z añadió `apt-get update` rc=100 y
   `cpupower` rc=127 de nuevo) y no hay fila final `LISTO` (C-X3-011); `bootstrap.log`
   termina con «Bootstrap terminado… / done.». La instalación sí quedó operativa,
   verificada por `collect_env.py` y por los comandos de versión. El cambio concurrente
   del archivo fue detectado por el propio validador (hash del manifest) al re-ejecutarlo
   antes de cerrar la entrega; los ocho archivos de evidencia restantes conservan el hash
   del reporte.
5. **Campos NO_VERIFICADO en el entorno:** `temperature_c`, gobernador vacío y
   `mininet_version` vacío (C-X3-012). No se inventaron valores.
6. **Marcas de tiempo de los umbrales (C-X3-014, menor, para R2):** el cuerpo de
   `isolation_threshold.md` declara 02:04:00Z y el de `isolation_quota_threshold.md`
   02:12:00Z, posteriores a las ejecuciones registradas en `commands.log` (02:02:59Z y
   02:10:34Z). Sin embargo, el `mtime` de los archivos es 02:02:54Z y 02:10:30Z,
   respectivamente, es decir, anterior a cada corrida; `decisions.md` también registra el
   pre-registro. R2 debe confirmar esta discrepancia de marcas en el cuerpo del archivo. No
   se alteró el contenido de los archivos para «arreglarla».
7. **Salidas pendientes de la ficha X3:** `isolation_test.md` con figuras,
   `decision_record_loadgen.md` (RB-03) y la guía/validación de la VM TFS (RB-04) no se
   produjeron (C-X3-013). Se prefiere declarar la ausencia antes que rellenar con datos no
   medidos. Las figuras de las dos pruebas de aislamiento tampoco se generan: los datos
   crudos y las tablas de la sección 5 son la evidencia completa y sin procesar.
8. **Digests de imágenes no fijados:** pendiente humano (C-X3-009). Los límites de
   recursos (2 CPU / 4 GB / cpuset 0–1, heap JVM fijo) quedan para verificación de R2 en G2.
9. **`shared/locks/hw.lease`:** la carpeta `shared/locks/` no existe en este checkout.
   No se creó ni se usó: las pruebas de aislamiento de esta entrega se ejecutaron antes de
   cualquier campaña y sin medir controladores. Debe crearse antes de cualquier campaña.
10. **Sin campaña:** ninguna corrida E0–E8, ningún dato descartado, ninguna inferencia sobre
    H1–H4. Los números de la sección 5 son de calibración de hardware, no rendimiento de
    controladores.
11. **Cambio concurrente de M0:** `shared/decisions.md` se modificó durante la redacción de
    este informe (añadió D-009); el hash citado se recalculó y `inputs.json` declara la
    versión efectivamente usada (`18ca700d…`). Ninguna otra entrada cambió. No se editó
    `decisions.md`: pertenece a M0.

## 8. Afirmaciones y referencias

Resumen de `claims.csv` (14 filas; `id,statement,type,evidence_path,reference_key,
confidence,status`). Las afirmaciones `fact`/`measurement` apuntan a evidencia existente
dentro de `agents/X3/` o a una clave presente en `references.bib`; las inference se marcan
con su confianza y, cuando procede, `status=unverified`.

| ID | Tipo | Afirmación (resumen) | Respaldo |
| --- | --- | --- | --- |
| C-X3-001 | fact | Entorno instalado y verificado | `install_log.tsv`; `X3_rb01` |
| C-X3-002 | measurement | 2 hilos de 1 núcleo → partición imposible | `env.json`; `X3_decisions` |
| C-X3-003 | fact | Umbral < 5 % pre-registrado | `isolation_threshold.md`; `X3_rb02` |
| C-X3-004 | measurement | FAIL 5/5, peor 21,61 % | `isolation_test.json` |
| C-X3-005 | fact | Umbral de cuotas re-pre-registrado | `isolation_quota_threshold.md`; `X3_rb02b` |
| C-X3-006 | measurement | FAIL cuotas, peor 39,831 % | `isolation_quota_test.json` |
| C-X3-007 | inference | Sin aislamiento; modo EXPLORATORIO | `isolation_test.json`; `X3_decisions` |
| C-X3-008 | fact | G3 cruzada: 5 + 5, semilla 20261210 | `X3_decisions` |
| C-X3-009 | fact | Digests pendientes de humano | `X3_rb01` |
| C-X3-010 | fact | Correcciones del kit documentadas | `kit_diff.md`; `X3_agentctl` |
| C-X3-011 | measurement | rc≠0 (4 tras re-ejecución concurrente de M0) y sin fila LISTO | `install_log.tsv`; `X3_rb01` |
| C-X3-012 | measurement | Campos NO_VERIFICADO del entorno | `env.json` |
| C-X3-013 | inference | RB-03/RB-04 no ejecutados: NO VERIFICADO | `X3_rb03`; `X3_rb04` |
| C-X3-014 | inference | Discrepancia de marcas de tiempo de umbrales | `isolation_threshold.md`; `X3_decisions` |

Fuentes (`references.bib`, todas nivel 3 — documentación/configuración oficial del repo,
verificada por lectura local y sha256, `x-verified-by = X3`): `X3_ficha`, `X3_plan_v1`,
`X3_plan_v2`, `X3_decisions`, `X3_versions_lock`, `X3_rb01`, `X3_rb02`, `X3_rb02b`,
`X3_rb03`, `X3_rb04`, `X3_validador`, `X3_agentctl`. No se citan fuentes de nivel 4 ni
DOI/URL externos porque X3 no emitió afirmaciones sobre literatura: las reseñas corresponderán
a X1/R1.

## 9. Estado y siguientes pasos

**Estado: PARCIAL — `SUBMITTED` (v1.0), modo `EXPLORATORY`, a la espera de R2 en G2.**
`STATUS.json` registra como `blockers` la causa real: ambos ensayos de aislamiento fallaron,
no hay digests fijados y faltan RB-03/RB-04. No se ha puesto `APPROVED`: la transición
la ejecuta M0 (D-004) y la revisión la hace R2.

Siguientes pasos (no ejecutados por X3 sin autorización): (a) R2 reproduce las dos pruebas y
verifica la pre-registración, especialmente la discrepancia de marcas de la sección 7.6;
(b) M0 decide sobre la bitácora sin `LISTO` y crea `shared/locks/` antes de cualquier
campaña; (c) humano fija los digests (RB-01 §7); (d) X3 completa RB-03 y RB-04 si el humano
lo autoriza; (e) la campaña 5 + 5 se ejecuta con etiqueta EXPLORATORIA y registro de
contaminación, sin afirmar validez de medición en G4/G5.

## 10. Reproducción

Desde la raíz del repo, con privilegios `sudo -n` y después de `./bootstrap.sh`:

```bash
cd /home/gonzalezibarraenier/sdn_controller_comparison

# 0. Kit y archivos congelados (solo lectura)
sha256sum shared/plan_v1.md shared/plan_v2.md shared/decisions.md \
          testbed/provision/00_bootstrap.sh testbed/provision/isolation_test.py \
          testbed/provision/isolation_quota_test.py

# 1. Provisionamiento (idempotente; bitácora <UTC>\t<comando>\t<rc>)
sudo ./bootstrap.sh                       # o: sudo bash testbed/provision/00_bootstrap.sh
cp testbed/provision/env_bootstrap.json agents/X3/evidence/env.json
cp testbed/provision/install_log.tsv agents/X3/evidence/install_log.tsv

# 2. Umbral escrito ANTES de medir (no reordenar estos dos pasos)
#    evidence/isolation_threshold.md queda fijado con sha256 en commands.log
sudo /opt/arnes-venv/bin/python testbed/provision/isolation_test.py \
     --rounds 5 --duration 3 --out agents/X3/evidence/isolation_test.json

# 3. Umbral re-pre-registrado ANTES de medir (D-007), sobre el mismo núcleo físico
#    evidence/isolation_quota_threshold.md queda fijado antes de esta corrida
sudo /opt/arnes-venv/bin/python testbed/provision/isolation_quota_test.py \
     --rounds 5 --duration 3 --out agents/X3/evidence/isolation_quota_test.json

# 4. En máquina con >= 6 núcleos físicos, modo original del plan v1:
sudo /opt/arnes-venv/bin/python testbed/provision/isolation_quota_test.py \
     --mode auto --rounds 5 --duration 3 \
     --out agents/X3/evidence/isolation_quota_test_future.json

# 5. Correcciones del kit y validación del directorio
git diff -- testbed/provision/00_bootstrap.sh testbed/provision/isolation_test.py
python3 shared/tools/agentctl.py manifest X3
python3 -I shared/tools/validate_agent_dir.py agents/X3    # Expected: OK
```

Regla de decisión reproducida: `jq '.worst_degradation_pct,.overall_pass'`
sobre ambos JSON; con `overall_pass=false` en cualquiera, **no iniciar campaña** y mantener
la etiqueta EXPLORATORIA. Versiones de Python y dependencias: `/opt/arnes-venv` construido
por `00_bootstrap.sh` desde `testbed/harness/requirements.txt` (ver
`evidence/install_log.tsv`). No se han fijado digests de imágenes: paso humano pendiente.
