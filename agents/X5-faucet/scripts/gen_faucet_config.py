#!/usr/bin/env python3
"""gen_faucet_config.py — genera configuraciones faucet.yaml con un dp_id por switch.

Cumple el comentario del kit de M0 (testbed/controllers/faucet/faucet.yaml):
«X5-FA genera un dp_id por switch (script de preparación)» — necesario para E1,
donde Mininet crea switches dp1..dpN con distintos DPID.

Determinista y sin dependencias externas: replica el bloque `dps` de la config de
referencia una vez por switch, con nombre `dpN` y `dp_id: 0x…000N` (hex de 16 dígitos,
como usa el kit), dejando intacta la VLAN única.

Uso:
  python3 gen_faucet_config.py --n 5 --out ../data/processed
  python3 gen_faucet_config.py --n 2 --out ../data/processed --verify
"""
import argparse
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "reference_app" / "faucet.yaml"


def dp_config(dp_num: int, ref_yaml: str) -> str:
    """Config faucet.yaml para el switch dp<dp_num>, con dp_id 0x…000<dp_num>."""
    head = [l for l in ref_yaml.splitlines() if not l.startswith("dps:")]
    # corta la sección dps del original (todo lo que la sigue pertenece a switch-ref)
    while head and not head[-1].strip():
        head.pop()
    body = "\n".join(head).rstrip()
    dp_id = f"0x{dp_num:016x}"
    return (
        f"{body}\n\n"
        f"dps:\n"
        f"    dp{dp_num}:                     # switch {dp_num} de Mininet (escenario E1)\n"
        f"        dp_id: {dp_id}\n"
        f"        hardware: \"Open vSwitch\"\n"
        f"        interfaces:\n"
        f"            1:\n"
        f"                name: h1-link\n"
        f"                native_vlan: vlan-ref\n"
        f"            2:\n"
        f"                name: h2-link\n"
        f"                native_vlan: vlan-ref\n"
        f"            3:\n"
        f"                name: h3-link\n"
        f"                native_vlan: vlan-ref\n"
        f"            4:\n"
        f"                name: h4-link\n"
        f"                native_vlan: vlan-ref\n"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n", type=int, required=True, help="número de switches (>=1)")
    ap.add_argument("--out", type=Path, default=HERE.parent / "data" / "processed")
    ap.add_argument("--verify", action="store_true", help="imprime sha256 de cada archivo")
    args = ap.parse_args()
    if args.n < 1:
        sys.exit("n debe ser >= 1")
    ref = REFERENCE.read_text(encoding="utf-8")
    args.out.mkdir(parents=True, exist_ok=True)
    for i in range(1, args.n + 1):
        text = dp_config(i, ref)
        path = args.out / f"faucet_dp{i}.yaml"
        path.write_text(text, encoding="utf-8")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(f"{path} sha256={digest}" if args.verify else str(path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
