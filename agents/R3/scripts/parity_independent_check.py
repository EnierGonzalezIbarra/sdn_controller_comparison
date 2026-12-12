#!/usr/bin/env python3
"""Comprobación INDEPENDIENTE de la paridad lógica entre las apps ENTREGADAS de
X5-ryu y X5-osken (revisión R3). No reutiliza scripts/parity_check.py de X5-osken:
ése compara contra la app del KIT (testbed/controllers/ryu_app) y canoniza el
import de ether_types a la forma antigua del kit, no al de la app entregada.

Normalización aplicada a AMBAS partes:
  - se eliminan comentarios (de línea completa y en línea) y docstrings de una línea;
  - se renombran las entidades del fork: os_ken -> ryu, OSKenApp -> RyuApp;
  - el import de ether_types ya queda `from ryu.lib.packet import ether_types` en
    ambos lados tras el renombrado (la app entregada de Ryu fue corregida a esa ruta).

Salida: evidence/parity_independent_check.txt. rc 0 = paridad OK, rc 2 = difiere.
"""
import difflib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RYU = ROOT / "agents/X5-ryu/reference_app/simple_switch_13.py"
OSK = ROOT / "agents/X5-osken/reference_app/simple_switch_13.py"
OUT = ROOT / "agents/R3/evidence/parity_independent_check.txt"
REPLACES = (("os_ken", "ryu"), ("OSKenApp", "RyuApp"))


def strip_inline_comment(s: str) -> str:
    quote, esc = None, False
    for i, ch in enumerate(s):
        if quote:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#":
            return s[:i]
    return s


def code_lines(p: Path) -> list[str]:
    out = []
    for ln in p.read_text(encoding="utf-8").splitlines():
        s = ln
        for a, b in REPLACES:
            s = s.replace(a, b)
        st = s.strip()
        if not st or st.startswith("#"):
            continue
        if st.startswith(('"""', "'''")) and st.endswith(('"""', "'''")) and len(st) >= 6:
            continue
        s = strip_inline_comment(s).rstrip()
        if s.strip():
            out.append(s)
    return out


def main() -> int:
    ryu, osk = code_lines(RYU), code_lines(OSK)
    lines = [
        "Paridad INDEPENDIENTE R3 entre las apps ENTREGADAS de X5-ryu y X5-osken",
        f"ryu:   {RYU}",
        f"osken: {OSK}",
        f"lineas de codigo tras normalizar: ryu={len(ryu)} osken={len(osk)}",
        "",
    ]
    diff = list(difflib.unified_diff(ryu, osk, fromfile="ryu(entregada,normalizada)",
                                     tofile="osken(entregada,normalizada)", lineterm=""))
    if diff:
        lines += ["VEREDICTO: FALLA — diferencias tras normalizar:", *diff]
        rc = 2
    else:
        lines += [f"VEREDICTO: PARIDAD OK — {len(ryu)} lineas de codigo ejecutable identicas "
                  "tras las renombraciones documentadas del fork."]
        rc = 0
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(lines[-1] if not diff else "FALLA")
    return rc


if __name__ == "__main__":
    sys.exit(main())
