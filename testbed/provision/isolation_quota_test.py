#!/usr/bin/env python3
"""isolation_quota_test.py — control de contaminación con cuotas cgroup v2 (X3, D-007).

Umbral re-pre-registrado ANTES de medir (ver agents/X3/evidence/isolation_quota_threshold.md):

    Un cliente de referencia sufre una degradación < 5 % en su bucle de cómputo cuando
    la carga ajena está confinada en un cgroup con cpu.max = 20000/100000 (20 % de una CPU)
    y el cliente tiene cpu.weight = 10000. Si la degradación >= 5 %, FALLA y no se inicia
    la campaña.

Modos:
  * cores  (>=6 núcleos EN NÚCLEOS FÍSICOS distintos): partición original del plan v1,
    controlador 0-1 frente a datos 2-5. Es el modo que debe usarse en una máquina futura.
  * quota  (esta máquina: 1 núcleo físico, 2 hilos hermanos): cuotas cgroup v2.

Uso:
  sudo python3 isolation_quota_test.py --rounds 5 --duration 3 \
       --out agents/X3/evidence/isolation_quota_test.json [--mode auto|cores|quota]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

THRESHOLD_PCT = 5.0          # re-pre-registrado antes de medir (D-007)
QUOTA_US = 20000             # 20 % de una CPU
PERIOD_US = 100000
REF_WEIGHT = 10000
CG_ROOT = Path("/sys/fs/cgroup")
REF_CG = CG_ROOT / "x3-ref"
STRESS_CG = CG_ROOT / "x3-stress"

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


def physical_core_count(cores: list[int]) -> int:
    groups = set()
    for c in cores:
        p = Path(f"/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list")
        try:
            groups.add(p.read_text().strip())
        except OSError:
            groups.add(str(c))
    return len(groups)


def detect_mode() -> tuple[str, str, list[int]]:
    cores = sorted(os.sched_getaffinity(0))
    if len(cores) >= 6 and physical_core_count(cores) >= 2:
        return "cores", ",".join(str(c) for c in cores[:2]), cores[2:6]
    return "quota", str(cores[0]), cores[1:]


def setup_cgroups() -> None:
    for cg in (REF_CG, STRESS_CG):
        cg.mkdir(exist_ok=True)
    (REF_CG / "cpu.weight").write_text(str(REF_WEIGHT))
    (STRESS_CG / "cpu.max").write_text(f"{QUOTA_US} {PERIOD_US}")


def cleanup_cgroups() -> None:
    for cg in (STRESS_CG, REF_CG):
        try:
            cg.rmdir()
        except OSError:
            pass


def spawn(loop_file: str, duration: float, pin: str | None, cg: Path | None) -> subprocess.Popen:
    parts = []
    if pin:
        parts.append(f"taskset -c {pin}")
    parts.append(sys.executable)
    parts.append(loop_file)
    parts.append(str(duration))
    cmd = " ".join(parts)
    if cg is not None:
        cmd = f"echo $$ > {cg}/cgroup.procs; exec {cmd}"
    return subprocess.Popen(["bash", "-c", cmd], stdout=subprocess.PIPE, text=True)


def measure(loop_file: str, duration: float, pin: str | None, cg: Path | None) -> int:
    p = spawn(loop_file, duration, pin, cg)
    out = p.communicate()[0].strip()
    if p.returncode != 0:
        raise RuntimeError(f"cliente de referencia falló (rc={p.returncode}): {out}")
    return int(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rounds", type=int, default=5)
    ap.add_argument("--duration", type=float, default=3.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["auto", "cores", "quota"], default="auto")
    args = ap.parse_args()
    if os.geteuid() != 0:
        print("ERROR: ejecutar con sudo (escritura en cgroup.procs y taskset)")
        return 2

    mode, ref_pin, stress_cores = detect_mode()
    if args.mode != "auto":
        mode = args.mode
        if mode == "cores":
            cores = sorted(os.sched_getaffinity(0))
            ref_pin, stress_cores = ",".join(str(c) for c in cores[:2]), cores[2:6]

    created = False
    if mode == "quota":
        setup_cgroups()
        created = True
    fd, loop_file = tempfile.mkstemp(suffix="_x3_ref_loop.py")
    Path(loop_file).write_text(REF_LOOP)

    results = []
    try:
        for r in range(args.rounds):
            base = measure(loop_file, args.duration, ref_pin, REF_CG if created else None)
            stress = [spawn(loop_file, args.duration + 1.0, str(c), STRESS_CG if created else None)
                      for c in stress_cores]
            time.sleep(0.3)
            loaded = measure(loop_file, args.duration, ref_pin, REF_CG if created else None)
            for s in stress:
                s.wait()
            degradation = 100.0 * (base - loaded) / base
            results.append({"round": r, "iters_baseline": base, "iters_loaded": loaded,
                            "degradation_pct": round(degradation, 3),
                            "pass": degradation < THRESHOLD_PCT})
            print(f"ronda {r}: baseline={base} cargado={loaded} degradación={degradation:.2f} %")
    finally:
        os.unlink(loop_file)
        if created:
            cleanup_cgroups()

    overall = all(x["pass"] for x in results)
    worst = max(x["degradation_pct"] for x in results)
    out = {"schema": "isolation/1.1", "mode": mode,
           "threshold_pct": THRESHOLD_PCT, "ref_cores": ref_pin,
           "stress_cores": ",".join(str(c) for c in stress_cores),
           "cgroup_quota_us": QUOTA_US if mode == "quota" else None,
           "cgroup_period_us": PERIOD_US if mode == "quota" else None,
           "physical_cores_detected": physical_core_count(sorted(os.sched_getaffinity(0))),
           "rounds": args.rounds, "duration_s": args.duration,
           "worst_degradation_pct": worst, "overall_pass": overall,
           "samples": results,
           "note": "Umbral re-pre-registrado antes de medir (D-007); condición de G2."}
    Path(args.out).write_text(json.dumps(out, indent=2) + "\n")
    print(f"RESULTADO: {'PASS' if overall else 'FAIL'} (peor degradación {worst:.2f} %, umbral {THRESHOLD_PCT} %)")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
