# kit_diff.md — Correcciones y sincronización del arnés de X4 (2026-12-11)

Contexto: la entrega de X4 parte de una copia del kit de M0 (`testbed/harness/`). Este
documento registra TODO diff entre la copia de X4 (`agents/X4/harness/`) y el kit, con
motivo y verificación. `testbed/` es INPUT de M0 (D-005): no se modificó ningún archivo
fuera de `agents/X4/`.

## Diff 1 — `harness/scenarios.py`: e1 leía el banner por stdin (corrección de M0, sincronizada)

- **Estado original de la copia X4:** `mn.p.stdin.readline()` en `e1()`.
- **Corrección ya aplicada en `testbed/harness/scenarios.py`:** `mn.p.stdout.readline()` —
  el banner de arranque de Mininet se escribe en **stdout**, no en stdin; leer stdin
  bloqueaba (o devolvía vacío) y deformaba `t_all_switches_s`.
- **Acción:** aplicada en la copia de X4 (línea 84). Adicionalmente se sincronizaron dos
  hunks que M0 corrigió concurrentemente en el kit durante esta entrega (verificados en
  el sha256 final): el bloque de RSS en reposo de `e0()` y el de `e1()` ahora capturan
  excepciones (`try/except`) cuando no hay contenedor y registran
  `ctx.notes["rss_rest_mb_error"]` en lugar de tumbar la corrida (se registra, no se simula).
- **Verificación:** `diff agents/X4/harness/scenarios.py testbed/harness/scenarios.py` →
  idénticos. sha256 final: `701e92322698ec1043956c15bc232e4566f53fbadc501d102477c40abb3a760a`
  (igual al del kit en el momento de la sincronización).

## Diff 2 — `harness/capture.py`: decode-as para puertos no estándar (corrección nueva de X4)

- **Causa real detectada al ejecutar RB-05 §2:** la captura tshark se lanzó en el puerto
  46653 (RB-05 §2 usa ese puerto de ejemplo; el 6653 estaba ocupado por una instancia
  sintética de otra sesión, ver Desviaciones del informe §7). La extracción devolvió
  `frames_openflow_kept=0` sin error: el disector `openflow` de tshark 4.2.2 solo está
  registrado en `tcp.port 6653` (`tshark -G decodes`), de modo que con cualquier otro
  puerto configurable —que el propio docstring de `Capture.start()` promete— el pcap se
  graba bien pero `extract_events` no decodifica ninguna trama OF.
- **Diff exacto contra `testbed/harness/capture.py`** (única divergencia restante del arnés):

```diff
--- testbed/harness/capture.py
+++ agents/X4/harness/capture.py (extract_events)
         cmd = ["tshark", "-r", str(self.pcap), "-Y", "openflow_v4", "-T", "fields"]
+        if self.port not in (6653, 6633):
+            # El disector openflow solo está registrado en 6653/6633; con el puerto
+            # configurable de start() la extracción necesita el decode-as explícito
+            # (verificado: sin él, -Y openflow_v4 no decodifica ninguna trama).
+            cmd += ["-d", f"tcp.port=={self.port},openflow"]
         for f in fields:
             cmd += ["-e", f]
```

- **Verificación:** con el fix, el mismo pcap de la sonda pasa de 0 a 8 tramas OF extraídas
  (`evidence/captures/pairing_qa_probe_46654.json`) y el pcap de validación n=50 extrae
  102 tramas OF con pairing 50/50 (`evidence/captures/pairing_qa_validation_46653.json`).
  En 6653/6633 el comportamiento no cambia (no se añade argumento).
  sha256: `5eb5976d52155f3e6f7c3cb9f11b159a2671a75ee40d764b2d5dec9b905d1bf7`.
  **Pendiente para M0:** replicar este parche en `testbed/harness/capture.py` si lo aprueba.

## Diff 3 — NUEVO `provision/collect_env.py`: copia con fingerprint inmutable

- **Causa:** `harness/orchestrator.py` (líneas 24–27) carga `collect_env.py` desde
  `<raíz_del_agente>/provision/collect_env.py` (en X4: `agents/X4/provision/`), y ese
  archivo no existía en la entrega. El fingerprint del entorno debe ser **inmutable**:
  si incluyera `collected_at_utc`, `load_avg_1m` o `temperature_c`, cada corrida produciría
  un fingerprint distinto y el orchestrator descartaría por `off_protocol` (§5.5) aunque el
  entorno no hubiera cambiado.
- **Acción:** copia byte a byte de `testbed/provision/collect_env.py` actual, que ya
  contiene la corrección de M0: `fingerprint()` calcula el sha256 del JSON canónico solo
  sobre `IMMUTABLE_FIELDS` (hostname, kernel, os_release, cpu_model, cpu_cores_logical,
  cpu_sockets, lscpu, mem_total_mb, ovs_version, ofctl_version, mininet_version,
  tshark_version, docker_version, docker_images, kernel_cmdline) y **excluye**
  `collected_at_utc`, `load_avg_1m` y `temperature_c`.
- **Verificación:** `sha256sum` de la copia = `3543589068d35d7bdb7e39a6b0d6a4cc55c83d3177f3fee06bfbf855bdd4d20f`,
  idéntico a `testbed/provision/collect_env.py` en el momento de la copia. Sin diff.

## Diff 4 — `harness/orchestrator.py`: ruta del hw.lease (hallazgo nuevo de X4)

- **Causa real, verificada en ejecución:** `DEFAULT_LEASE` se construye con tres
  `parent` desde `__file__`. En `testbed/harness/` tres padres llegan a la raíz del repo,
  pero la copia de X4 vive un nivel más abajo (`agents/X4/harness/`), de modo que el lease
  se buscaba en `agents/shared/locks/hw.lease` —inexistente— en vez de
  `<raíz>/shared/locks/hw.lease`. Con ese defecto, el arnés de X4 jamás encontraría el
  lease real y `run_one` fallaría siempre con «hw.lease sin lease vigente».
- **Diff exacto contra `testbed/harness/orchestrator.py`:**

```diff
--- testbed/harness/orchestrator.py
+++ agents/X4/harness/orchestrator.py
-DEFAULT_LEASE = Path(__file__).resolve().parent.parent.parent / "shared" / "locks" / "hw.lease"
+# En agents/X4/harness hay un nivel más que en testbed/harness: la raíz del repo son
+# CUATRO padres (harness→X4→agents→raíz), no tres. Sin este ajuste el lease se buscaría
+# en agents/shared/locks/ en vez de <raíz>/shared/locks/ (hallazgo R2-potencial, ver kit_diff.md).
+DEFAULT_LEASE = Path(__file__).resolve().parent.parent.parent.parent / "shared" / "locks" / "hw.lease"
```

- **Verificación:** tras el cambio, `DEFAULT_LEASE` == `/home/gonzalezibarraenier/
  sdn_controller_comparison/shared/locks/hw.lease` (imprimido por el propio módulo) y el
  guardián se comporta igual: `lease_is_held()` → False (el checkout no tiene
  `shared/locks/`) y `run_one(...)` lanza `RuntimeError: hw.lease sin lease vigente: el
  arnés no mide sin lease (regla 5)` — verificado real, no simulado (punto 5 de la ficha X4).
  sha256: `d899a6796f69c9d99494c97afd5d94fd37a7124ee662e7e50aac3a87403050eb`.
  **Pendiente para M0:** decidir si se generaliza con `parents[3]` parametrizado en el kit.

## No se modificó

`capture.py` (solo Diff 2), `orchestrator.py` (solo Diff 4), `pairing.py`, `run_scenario.py`,
`sampler.py`, `schema.py`, `synthetic_controller.py`, `synthetic_switch.py`, `topology.py`,
`validate_synthetic.py`, `requirements.txt` y `tests/test_harness.py`: idénticos byte a byte
a `testbed/harness/` salvo los diffs documentados arriba (verificado con `diff` al cierre).
Ningún archivo congelado (`shared/plan_*.md`, `shared/versions.lock.yaml`,
`agents/X7/analysis_plan.md`, validador) fue tocado.

## 6. `topology.py` — limpieza de veths huérfanas y timeout real de `cmd()`

- **Síntoma real:** tras una corrida abortada quedaban `h1-eth0`/`s1-eth1`, y la
  siguiente creación de Mininet fallaba con `RTNETLINK answers: File exists`; además
  `readline()` bloqueaba sin respetar el `deadline` cuando el CLI no devolvía prompt.
- **Corrección:** `_cleanup_stale()` antes de `mn` (borra solo `hN-ethM`, `sN-ethM`, `sN`),
  y `select.select()` con timeout de 0,5 s dentro de `cmd()` para que el límite sea real.

## 7. `scenarios.py` — E2 sin redirección y hosts pareados

- **Síntoma real:** `ping ... > /tmp/e2_latency.out` dejaba el CLI sin prompt (bloqueo
  confirmado con volcado de pila en `topology.cmd`); las corridas E2Never terminaban.
- **Corrección:** se captura la salida del ping directamente y se cuentan las líneas
  `bytes from`; se añaden parámetros `n_pings`/`ping_interval` (defaults del plan v1,
  reducidos por G3/D-009) y `-W 2` para acotar cada ping.
- **Corrección adicional:** `_first_host()` devuelve `(h1,h2)` si `hosts_per_switch>=2`,
  para que la config de referencia de Faucet (un solo `dp_id`) pueda medir E2/E6 con
  dos hosts en el mismo switch (matriz D-009, `n_switches=1, hosts_per_switch=2`).
