# Correcciones al kit de M0 aplicadas por X3 (D-005, D-006, D-006a, D-007)

Fecha UTC de registro: 2026-12-11 · Agente: X3 · Revisor asignado: R2 (G2)

El kit `testbed/` es INPUT de M0, no entregable aprobado. Lo que sigue documenta las
correcciones necesarias para ejecutarlo en la máquina nueva (Ubuntu 24.04.5, 2 vCPU que son
dos hilos de un único núcleo físico, sin systemd y sin módulo kernel de OVS). Ningún archivo
fuera de `agents/X3/` fue modificado por X3 en esta sesión de entrega: los cambios del kit
ya estaban aplicados y aquí solo se documentan. Los archivos ajenos usados se declaran en
`inputs.json` con su sha256.

## 1. Resumen de cambios

| Archivo ajeno | Acción | Motivo |
| --- | --- | --- |
| `testbed/provision/00_bootstrap.sh` | Reescrito (modo 100644 → 100755) | Idempotente en Ubuntu 22.04/24.04+; sin systemd arranca OVS a mano; sin módulo kernel usa `datapath_type=netdev`; no aborta con <6 núcleos (D-006a); bitácora `<UTC>\t<comando>\t<rc>` con una línea por comando (o-1 de R4); instala syft/grype/LaTeX y crea `/opt/arnes-venv`. |
| `testbed/provision/isolation_test.py` | Adaptado con `core_split()` | La partición fija 0–1 vs 2–5 no existe aquí. Con ≥6 núcleos conserva el diseño del plan v1; con 2 núcleos usa CPU 0 (referencia) vs CPU 1 (carga). El modo queda registrado en el JSON (`isolation_mode`). |
| `testbed/provision/isolation_quota_test.py` | Archivo NUEVO | Protocolo sustituto de D-007: cuotas cgroup v2 (`cpu.max=20000 100000`, `cpu.weight=10000`), umbral re-pre-registrado en `agents/X3/evidence/isolation_quota_threshold.md`. Detecta la topología y con ≥6 núcleos físicos usa automáticamente el modo original. |
| `testbed/runbooks/RB-02b_aislamiento_cgroup.md` | Archivo NUEVO | Runbook reproducible del protocolo de cuotas y de su regla de decisión (FAIL ⇒ no iniciar campaña). |
| `bootstrap.sh` (raíz del repo) | Archivo NUEVO | Entrada única de provisionamiento, delega en `00_bootstrap.sh`. |
| `shared/tools/agentctl.py` | Archivo NUEVO | Utilidad de M0 para crear/actualizar `manifest.json`, `inputs.json`, `commands.log` y `STATUS.json`. |

`git diff --stat` sobre los archivos versionados del kit (salida real):

```
 shared/decisions.md                 |  45 ++++++++++
 testbed/provision/00_bootstrap.sh   | 174 +++++++++++++++++++++++++-----------
 testbed/provision/isolation_test.py |  39 +++++---
 3 files changed, 194 insertions(+), 64 deletions(-)
```

## 2. Diff exacto de `testbed/provision/isolation_test.py`

```diff
diff --git a/testbed/provision/isolation_test.py b/testbed/provision/isolation_test.py
index 509b045..cb881c3 100644
--- a/testbed/provision/isolation_test.py
+++ b/testbed/provision/isolation_test.py
@@ -4,9 +4,13 @@
 Umbral, ESCRITO ANTES DE MEDIR (plan v2 X3: «aislamiento demostrado con un umbral escrito
 antes de medir»):

-    Un cliente de referencia fijado a los núcleos 0–1 (los del controlador) sufre una
-    degradación de rendimiento < 5 % en su bucle de cómputo cuando los núcleos 2–5
-    (plano de datos + carga) están saturados al 100 % con un proceso por núcleo.
+    Un cliente de referencia fijado a los núcleos del controlador sufre una degradación
+    de rendimiento < 5 % en su bucle de cómputo cuando los núcleos de plano de datos
+    y carga están saturados al 100 % con un proceso por núcleo.
+
+Con >= 6 núcleos se usa la partición original del plan v1 (controlador 0–1, datos 2–5).
+Con 2 núcleos (D-006a) se adapta a controlador 0 frente a datos/carga 1. El modo
+empleado se registra en el JSON de salida; no se simula ningún aislamiento.

 Si la degradación ≥ 5 %, el aislamiento FALLA y no se inicia la campaña (RB-02 §4).

@@ -17,8 +21,17 @@ import argparse, json, os, subprocess, sys, time
 from pathlib import Path

 THRESHOLD_DEGRADATION_PCT = 5.0      # escrito antes de medir
-STRESS_CORES = "2-5"                 # plano de datos + carga
-REF_CORES = "0-1"                    # controlador (cliente de referencia)
+
+def core_split() -> tuple[str, list[int]]:
+    """Partición written-before-measuring: 0-1 vs 2-5 si hay >=6 núcleos; si no, 0 vs 1 (D-006a)."""
+    cores = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else list(range(os.cpu_count() or 1))
+    if len(cores) >= 6:
+        ref = ",".join(str(c) for c in cores[:2])
+        stress = cores[2:6]
+    else:
+        ref = str(cores[0])
+        stress = cores[1:]
+    return ref, stress

 REF_LOOP = r"""
 import sys, time
@@ -53,21 +66,22 @@ def main() -> int:
         print("ERROR: ejecutar con sudo (taskset sobre hilos del sistema y medición de carga)")
         return 2

+    ref_cores, stress_cores = core_split()
+    stress_pinned = ",".join(str(c) for c in stress_cores)
     results = []
     for r in range(args.rounds):
-        base = measure_iteration(args.duration, REF_CORES)
+        base = measure_iteration(args.duration, ref_cores)

-        n_stress = len(range(2, 6))                # núcleos 2..5
         stress = [subprocess.Popen(["taskset", "-c", str(c), sys.executable, "-c", REF_LOOP,
                                     str(args.duration + 1.0)],
-                                   stdout=subprocess.DEVNULL) for c in range(2, 6)]
+                                   stdout=subprocess.DEVNULL) for c in stress_cores]
         time.sleep(0.3)                            # dejar que la carga alcance el 100 %
-        loaded = measure_iteration(args.duration, REF_CORES)
+        loaded = measure_iteration(args.duration, ref_cores)
         for s in stress: s.wait()

         degradation = 100.0 * (base - loaded) / base
-        results.append({"round": r, "iters_baseline_0_1": base,
-                        "iters_loaded_0_1": loaded,
+        results.append({"round": r, "iters_baseline": base,
+                        "iters_loaded": loaded,
                         "degradation_pct": round(degradation, 3),
                         "pass": degradation < THRESHOLD_DEGRADATION_PCT})
         print(f"ronda {r}: baseline={base} cargado={loaded} degradación={degradation:.2f} %")
@@ -76,7 +90,8 @@ def main() -> int:
     worst = max(x["degradation_pct"] for x in results)
     out = {"schema": "isolation/1.0",
            "threshold_pct": THRESHOLD_DEGRADATION_PCT,
-           "ref_cores": REF_CORES, "stress_cores": STRESS_CORES,
+           "ref_cores": ref_cores, "stress_cores": stress_pinned,
+           "isolation_mode": "physical-cores" if len(stress_cores) == 4 else "one-core-per-side-D-006a",
           "rounds": args.rounds, "duration_s": args.duration,
           "worst_degradation_pct": worst, "overall_pass": overall_pass,
           "samples": results,
```

## 3. Cambios clave de `testbed/provision/00_bootstrap.sh`

El diff completo se obtiene de forma reproducible con:

```bash
cd /home/gonzalezibarraenier/sdn_controller_comparison
git diff -- testbed/provision/00_bootstrap.sh
```

Hunks principales (verificado por lectura del diff):

1. `set -euo pipefail` → `set -uo pipefail`: los pasos **opcionales** no abortan el bootstrap;
   cada `step` registra su `rc` real en `install_log.tsv` en vez de detenerse.
2. `LOG` y `BOOT_LOG` se fijan respecto a la raíz del repo (`INSTALL_LOG` / `BOOTSTRAP_LOG`
   permiten redirigirlos); `sudo -n` re-ejecuta el mismo script con las variables conservadas.
3. Instalación por paquetes con `dpkg-query` (`apt_pkgs`) en lugar de `apt-get install`
   incondicional; se añaden `iproute2`, `net-tools`, `ca-certificates`, `build-essential`.
4. OVS: si no hay systemd, arranque manual de `ovsdb-server` y `ovs-vswitchd` con `--detach`;
   si falta `/sys/module/openvswitch`, se fija `other_config:datapath-type=netdev` (D-006b).
5. Gobernador y swap pasan a `optional` (en esta máquina `cpupower` no existe: rc=127);
   `usermod` es opcional (rc=6 reportado).
6. Si `nproc < 6`, aviso D-006a en vez de `exit 2`; se informa de cgroup v2.
7. Se crea `/opt/arnes-venv`, se instalan `requirements.txt` del arnés y dependencias
   estadísticas, y se instalan/verifican `syft`, `grype` y `pdflatex` (`INSTALL_LATEX=0` lo omite).
8. Verificación final: `collect_env.py` escribe `testbed/provision/env_bootstrap.json` y el
   bootstrap informa de los campos `NO_VERIFICADO` y del pendiente humano de los digests.

## 4. Lo que NO se corrigió

- No se fijaron los digests de las imágenes: es un paso **humano** (RB-01 §7, D-005).
- No se modificó `shared/plan_v1.md`, `shared/plan_v2.md`, `shared/versions.lock.yaml`,
  `agents/X7/analysis_plan.md` ni `shared/tools/validate_agent_dir.py`.
- No se simuló ningún aislamiento: ambos protocolos fallaron y se reportan tal cual.
