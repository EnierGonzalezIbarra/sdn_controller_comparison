#!/usr/bin/env python3
"""Comprueba la paridad lógica entre la app de Ryu y la de os-ken (requisito X5, revisa R3).

Método: sobre la copia de os-ken se aplican ÚNICAMENTE las renombraciones upstream
documentadas de os-ken 5.0.0 (verificadas empíricamente contra el wheel; ver report.md §7):

  1. paquete:     os_ken   -> ryu      (el kit decía `osken`; el paquete real es `os_ken`)
  2. clase base:  OSKenApp -> RyuApp  (app_manager renombró la clase en el fork)
  3. ether_types: os_ken.lib.packet.ether_types -> ryu.lib.ether_types
     (en el fork el módulo se movió a lib/packet; se canoniza a la forma de Ryu)

y se eliminan las líneas de comentario, docstrings y vacías; el resultado debe ser IDÉNTICO
línea a línea al de la app de Ryu tratada igual (sin transformación en el lado Ryu).
Salida: evidence/parity_normalized_check.txt (con veredicto). rc 0 = paridad OK; rc 2 = difiere.
"""
import difflib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RYU = ROOT / "testbed/controllers/ryu_app/simple_switch_13.py"
OSK = ROOT / "agents/X5-osken/reference_app/simple_switch_13.py"
OUT = ROOT / "agents/X5-osken/evidence/parity_normalized_check.txt"

REPLACES = (("os_ken", "ryu"), ("OSKenApp", "RyuApp"))
LINE_REWRITES = {
    # canonización del módulo reubicado upstream a la ruta que usa la app de Ryu
    "from ryu.lib.packet import ether_types": "from ryu.lib import ether_types",
}


def strip_inline_comment(s: str) -> str:
    """Elimina un comentario en línea '#' que NO esté dentro de una cadena (estado simple)."""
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


def code_lines(p: Path):
    """Líneas ejecutables: sin comentarios (línea completa o en línea), sin docstrings,
    sin espacios finales, y con las renombraciones de os-ken canonizadas a la forma de Ryu."""
    out = []
    for ln in p.read_text(encoding="utf-8").splitlines():
        s = ln
        for a, b in REPLACES:
            s = s.replace(a, b)
        st = s.strip()
        if not st or st.startswith("#") or (st.startswith(('"""', "'''")) and st.endswith(('"""', "'''")) and len(st) >= 6):
            continue  # vacía, comentario de línea completa o docstring de una línea
        s = strip_inline_comment(s).rstrip()
        st = s.strip()
        if not st:
            continue  # la línea era solo comentario en línea
        out.append(LINE_REWRITES.get(st, s))
    return out


def main() -> int:
    ryu, osk = code_lines(RYU), code_lines(OSK)
    lines = [
        "Paridad lógica ryu_app vs osken_app de simple_switch_13 (X5-OK, 2026-12-11)",
        "Transformaciones aplicadas SOLO al lado os-ken (renombraciones upstream 5.0.0,",
        "documentadas): os_ken->ryu, OSKenApp->RyuApp, canonización de la importación de",
        "ether_types a la forma de dos líneas de Ryu. Se ignoran comentarios y líneas vacías.",
        f"ryu:   {RYU}",
        f"osken: {OSK}",
        "",
    ]
    diff = list(difflib.unified_diff(ryu, osk, fromfile="ryu(normalizado)",
                                     tofile="osken(normalizado)", lineterm=""))
    if diff:
        lines += ["VEREDICTO: FALLA — líneas de código que difieren tras normalizar:", *diff]
        OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("FALLA")
        return 2
    lines += [
        f"VEREDICTO: PARIDAD OK — {len(ryu)} líneas de código ejecutable idénticas tras aplicar",
        "las renombraciones documentadas. Diferencias reales del archivo original: (1) prefijo",
        "de import os_ken. (paquete real del fork), (2) clase base OSKenApp (renombrada),",
        "(3) ether_types bajo os_ken.lib.packet (módulo reubicado upstream),",
        "(4) comentarios y docstrings (los de la app de Ryu son más explícitos; lógica idéntica).",
    ]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"PARIDAD OK ({len(ryu)} líneas de código idénticas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
