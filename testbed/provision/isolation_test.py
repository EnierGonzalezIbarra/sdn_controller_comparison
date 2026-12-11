#!/usr/bin/env python3
"""isolation_test.py — Demostración del aislamiento de núcleos (X3, tarea 4; condición de G2).

Umbral, ESCRITO ANTES DE MEDIR (plan v2 X3: «aislamiento demostrado con un umbral escrito
antes de medir»):

    Un cliente de referencia fijado a los núcleos del controlador sufre una degradación
    de rendimiento < 5 % en su bucle de cómputo cuando los núcleos de plano de datos
    y carga están saturados al 100 % con un proceso por núcleo.

Con >= 6 núcleos se usa la partición original del plan v1 (controlador 0–1, datos 2–5).
Con 2 núcleos (D-006a) se adapta a controlador 0 frente a datos/carga 1. El modo
empleado se registra en el JSON de salida; no se simula ningún aislamiento.

Si la degradación ≥ 5 %, el aislamiento FALLA y no se inicia la campaña (RB-02 §4).

Uso:
    sudo python3 isolation_test.py --rounds 5 --duration 3 --out isolation_test.json
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path

THRESHOLD_DEGRADATION_PCT = 5.0      # escrito antes de medir

def core_split() -> tuple[str, list[int]]:
    """Partición written-before-measuring: 0-1 vs 2-5 si hay >=6 núcleos; si no, 0 vs 1 (D-006a)."""
    cores = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else list(range(os.cpu_count() or 1))
    if len(cores) >= 6:
        ref = ",".join(str(c) for c in cores[:2])
        stress = cores[2:6]
    else:
        ref = str(cores[0])
        stress = cores[1:]
    return ref, stress

REF_LOOP = r"""
import sys, time
deadline = time.monotonic() + float(sys.argv[1])
x = 1103515245; it = 0
while time.monotonic() < deadline:
    for _ in range(20000):
        x = (x * 1103515245 + 12345) & 0x7fffffff
    it += 20000
print(it)
"""

def run_pinned(cmd: str, pin: str, duration: float) -> subprocess.Popen:
    return subprocess.Popen(["taskset", "-c", pin, sys.executable, "-c", cmd, str(duration)],
                            stdout=subprocess.PIPE, text=True)

def measure_iteration(duration: float, pin: str) -> int:
    p = run_pinned(REF_LOOP, pin, duration)
    iters = int(p.communicate()[0].strip())
    if p.returncode != 0:
        raise RuntimeError("cliente de referencia falló; ¿taskset disponible y sudo?")
    return iters

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rounds", type=int, default=5)
    ap.add_argument("--duration", type=float, default=3.0, help="s por medición")
    ap.add_argument("--out", default="isolation_test.json")
    args = ap.parse_args()

    if os.geteuid() != 0:
        print("ERROR: ejecutar con sudo (taskset sobre hilos del sistema y medición de carga)")
        return 2

    ref_cores, stress_cores = core_split()
    stress_pinned = ",".join(str(c) for c in stress_cores)
    results = []
    for r in range(args.rounds):
        base = measure_iteration(args.duration, ref_cores)

        stress = [subprocess.Popen(["taskset", "-c", str(c), sys.executable, "-c", REF_LOOP,
                                    str(args.duration + 1.0)],
                                   stdout=subprocess.DEVNULL) for c in stress_cores]
        time.sleep(0.3)                            # dejar que la carga alcance el 100 %
        loaded = measure_iteration(args.duration, ref_cores)
        for s in stress: s.wait()

        degradation = 100.0 * (base - loaded) / base
        results.append({"round": r, "iters_baseline": base,
                        "iters_loaded": loaded,
                        "degradation_pct": round(degradation, 3),
                        "pass": degradation < THRESHOLD_DEGRADATION_PCT})
        print(f"ronda {r}: baseline={base} cargado={loaded} degradación={degradation:.2f} %")

    overall_pass = all(x["pass"] for x in results)
    worst = max(x["degradation_pct"] for x in results)
    out = {"schema": "isolation/1.0",
           "threshold_pct": THRESHOLD_DEGRADATION_PCT,
           "ref_cores": ref_cores, "stress_cores": stress_pinned,
           "isolation_mode": "physical-cores" if len(stress_cores) == 4 else "one-core-per-side-D-006a",
           "rounds": args.rounds, "duration_s": args.duration,
           "worst_degradation_pct": worst, "overall_pass": overall_pass,
           "samples": results,
           "note": "Umbral fijado antes de medir; condición de la puerta G2."}
    Path(args.out).write_text(json.dumps(out, indent=2) + "\n")
    print(f"RESULTADO: {'PASS' if overall_pass else 'FAIL'} (peor degradación {worst:.2f} %, umbral {THRESHOLD_DEGRADATION_PCT} %)")
    return 0 if overall_pass else 1

if __name__ == "__main__":
    sys.exit(main())
