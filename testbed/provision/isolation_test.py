#!/usr/bin/env python3
"""isolation_test.py — Demostración del aislamiento de núcleos (X3, tarea 4; condición de G2).

Umbral, ESCRITO ANTES DE MEDIR (plan v2 X3: «aislamiento demostrado con un umbral escrito
antes de medir»):

    Un cliente de referencia fijado a los núcleos 0–1 (los del controlador) sufre una
    degradación de rendimiento < 5 % en su bucle de cómputo cuando los núcleos 2–5
    (plano de datos + carga) están saturados al 100 % con un proceso por núcleo.

Si la degradación ≥ 5 %, el aislamiento FALLA y no se inicia la campaña (RB-02 §4).

Uso:
    sudo python3 isolation_test.py --rounds 5 --duration 3 --out isolation_test.json
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path

THRESHOLD_DEGRADATION_PCT = 5.0      # escrito antes de medir
STRESS_CORES = "2-5"                 # plano de datos + carga
REF_CORES = "0-1"                    # controlador (cliente de referencia)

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

    results = []
    for r in range(args.rounds):
        base = measure_iteration(args.duration, REF_CORES)

        n_stress = len(range(2, 6))                # núcleos 2..5
        stress = [subprocess.Popen(["taskset", "-c", str(c), sys.executable, "-c", REF_LOOP,
                                    str(args.duration + 1.0)],
                                   stdout=subprocess.DEVNULL) for c in range(2, 6)]
        time.sleep(0.3)                            # dejar que la carga alcance el 100 %
        loaded = measure_iteration(args.duration, REF_CORES)
        for s in stress: s.wait()

        degradation = 100.0 * (base - loaded) / base
        results.append({"round": r, "iters_baseline_0_1": base,
                        "iters_loaded_0_1": loaded,
                        "degradation_pct": round(degradation, 3),
                        "pass": degradation < THRESHOLD_DEGRADATION_PCT})
        print(f"ronda {r}: baseline={base} cargado={loaded} degradación={degradation:.2f} %")

    overall_pass = all(x["pass"] for x in results)
    worst = max(x["degradation_pct"] for x in results)
    out = {"schema": "isolation/1.0",
           "threshold_pct": THRESHOLD_DEGRADATION_PCT,
           "ref_cores": REF_CORES, "stress_cores": STRESS_CORES,
           "rounds": args.rounds, "duration_s": args.duration,
           "worst_degradation_pct": worst, "overall_pass": overall_pass,
           "samples": results,
           "note": "Umbral fijado antes de medir; condición de la puerta G2."}
    Path(args.out).write_text(json.dumps(out, indent=2) + "\n")
    print(f"RESULTADO: {'PASS' if overall_pass else 'FAIL'} (peor degradación {worst:.2f} %, umbral {THRESHOLD_DEGRADATION_PCT} %)")
    return 0 if overall_pass else 1

if __name__ == "__main__":
    sys.exit(main())
