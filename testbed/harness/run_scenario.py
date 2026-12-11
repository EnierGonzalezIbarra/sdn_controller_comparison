#!/usr/bin/env python3
"""run_scenario.py — CLI de UNA corrida (X4). Ejemplo:

    python3 run_scenario.py --controller ryu --scenario E1 --repetition 0 \
        --param n_switches=10 --data-dir data --container ryu

Los parámetros de cada escenario están documentados en scenarios.py; la matriz completa la
ejecuta campaign_runner.py (RB-07), no esta CLI (que sirve para humo y depuración).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from orchestrator import run_one            # noqa: E402
from scenarios import REGISTRY              # noqa: E402
from schema import APPLICABILITY, SCENARIOS  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--controller", required=True, choices=APPLICABILITY)
    ap.add_argument("--scenario", required=True, choices=SCENARIOS)
    ap.add_argument("--repetition", type=int, required=True, choices=range(30))
    ap.add_argument("--param", action="append", default=[],
                    help="clave=valor (repetible); n_switches, n_flows, mode, container_name…")
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--warmup-s", type=int, default=30)
    ap.add_argument("--no-warmup", action="store_true", help="solo para humo (fuera de campaña)")
    args = ap.parse_args()

    params: dict = {}
    for kv in args.param:
        k, _, v = kv.partition("=")
        try:
            v = int(v)
        except ValueError:
            try:
                v = float(v)
            except ValueError:
                pass
        params[k] = v
    params["warmup"] = not args.no_warmup

    if args.scenario not in APPLICABILITY[args.controller]:
        ap.error(f"aplicabilidad: {args.controller} no se mide en {args.scenario} (plan v1)")

    row = run_one(REGISTRY[args.scenario], args.controller, args.scenario, args.repetition,
                  params, Path(args.data_dir), container_name=params.get("container_name"),
                  warmup_s=args.warmup_s)
    print(json.dumps(row, indent=2, ensure_ascii=False))
    return 0 if row["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
