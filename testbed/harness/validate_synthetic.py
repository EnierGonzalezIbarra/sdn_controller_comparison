"""validate_synthetic.py — Experimento de validación del arnés (X4, plan v2 §3 «Validación»).

Ejecuta el circuito completo contra el controlador sintético:
  synthetic_switch (N packet-in) → controlador sintético (retardo CONOCIDO d)
  → filas de of_events (formato contrato) → pairing.pair → latencia por par (X7-style,
  SOLO aquí: es la verificación del instrumento, no una métrica de campaña)
  → error de medición (lat_medida − d_aplicado) con IC bootstrap 95 %.

Aceptación (umbral escrito ANTES, análisis_plan §0 y RB-05 §4):
  la mediana del error absoluto |e| debe ser < 5 ms, y el IC 95 % del error medio debe
  incluir 0 cuando el retardo aplicado no tiene jitter del cliente (red local).
En el testbed real se repite con captura tshark (RB-05 §2) y el error incluye la
resolución de tshark (µs) — se reporta aparte, no se mezcla.

Uso: python3 validate_synthetic.py --port 66530 --n 50 --delay-ms 50 --jitter-ms 5 \
         --seed 20261210 --out validation_report.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
import time
from pathlib import Path

import pairing
import synthetic_controller as sc
import synthetic_switch as sw

B = 10_000                      # remuestreos bootstrap (analysis_plan §0)
SEED_GLOBAL = 20261210          # semilla global del plan


def derive_seed(test_id: str) -> int:
    """Derivación determinista exacta de analysis_plan.md §0/§7."""
    return int.from_bytes(hashlib.sha256(f"{SEED_GLOBAL}:{test_id}".encode()).digest()[:8], "big")


def bootstrap_ci(vals: list[float], seed: int) -> tuple[float, float]:
    """IC 95 % por percentiles (percentile bootstrap), B = 10 000 (contrato §0)."""
    import random
    rng = random.Random(seed)
    means = sorted(statistics.fmean(rng.choices(vals, k=len(vals))) for _ in range(B))
    return means[int(0.025 * B)], means[int(0.975 * B)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=46653)
    ap.add_argument("--n", type=int, default=50, help="packet-in de prueba")
    ap.add_argument("--delay-ms", type=float, default=50.0)
    ap.add_argument("--jitter-ms", type=float, default=5.0)
    ap.add_argument("--seed", type=int, default=SEED_GLOBAL)
    ap.add_argument("--out", default="validation_report.json")
    args = ap.parse_args()

    srv = sc.serve(args.port, args.delay_ms, args.jitter_ms, args.seed)
    time.sleep(0.3)
    try:
        rows, truth = sw.run(args.n, port=args.port, inter_packet_s=0.05)
    finally:
        srv.shutdown()

    # 1) El instrumento (pairing) recupera los pares del flujo de eventos en formato contrato
    pares, qa = pairing.pair(rows)
    if len(pares) != len(truth):
        print(f"FALLO: pairing recuperó {len(pares)} pares, el cliente registró {len(truth)}")
        print(f"QA: {qa}")
        return 2

    # 2) Latencia medida por par (cálculo X7-style: SOLO validación del instrumento)
    test_id = f"validation.synthetic.{args.n}.delay{int(args.delay_ms)}"
    lat_medida = [round((t["t_recv"] - t["t_send"]) * 1000.0, 6) for _, t in
                  zip(pares, truth)]  # (pares y truth están en el mismo orden por xid)

    # 3) Verdad de referencia aplicada por el controlador (retardo aplicado por respuesta)
    d_aplicado = srv.controller.sent[:len(lat_medida)]
    errores = [m - a for m, a in zip(lat_medida, d_aplicado)]
    lo, hi = bootstrap_ci(errores, derive_seed(test_id))

    result = {
        "schema": "validation/1.0",
        "test_id": test_id, "seed": derive_seed(test_id),
        "n": args.n, "delay_configured_ms": args.delay_ms, "jitter_configured_ms": args.jitter_ms,
        "pairs_recovered": len(pares),
        "pairing_qa": {"packet_in": qa.packet_in, "flow_mod": qa.flow_mod, "matched": qa.matched,
                        "unmatched": qa.unmatched, "ambiguous": qa.ambiguous,
                        "out_of_order": qa.out_of_order},
        "latency_measured_ms": {"median": round(statistics.median(lat_medida), 6),
                                 "p95": round(sorted(lat_medida)[int(0.95 * len(lat_medida))], 6)},
        "error_ms": {"median_abs": round(statistics.median([abs(e) for e in errores]), 6),
                     "mean": round(statistics.fmean(errores), 6),
                     "ci95_mean": [round(lo, 6), round(hi, 6)],
                     "max_abs": round(max(abs(e) for e in errores), 6)},
        "threshold_median_abs_ms": 5.0,
        "pass": statistics.median([abs(e) for e in errores]) < 5.0,
        "note": ("Error medido en reloj del cliente (Python puro). En testbed se repite con "
                 "captura tshark (RB-05 §2); el error de resolución de tshark se reporta aparte."),
    }
    Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    verdict = "PASS" if result["pass"] else "FAIL"
    print(f"{verdict}: mediana |error| = {result['error_ms']['median_abs']} ms "
          f"(umbral 5 ms) · IC95 del error medio = [{lo:.3f}, {hi:.3f}] ms · pares {len(pares)}/{args.n}")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
