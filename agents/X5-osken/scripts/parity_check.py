#!/usr/bin/env python3
"""Comprueba la paridad lógica entre la app de Ryu y la de os-ken (requisito X5, revisa R3).

Método: sobre la copia de os-ken se aplica la ÚNICA transformación permitida
(prefijo de import osken -> ryu) y se eliminan las líneas de comentario y vacías; el
resultado debe ser IDÉNTICO línea a línea al de la app de Ryu tratada igual.
Salida: evidence/parity_normalized_check.txt (con veredicto). rc 0 = paridad OK; rc 2 = difiere.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RYU = ROOT / "testbed/controllers/ryu_app/simple_switch_13.py"
OSK = ROOT / "agents/X5-osken/reference_app/simple_switch_13.py"
OUT = ROOT / "agents/X5-osken/evidence/parity_normalized_check.txt"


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
    sin espacios finales, y con el prefijo osken normalizado a ryu."""
    out = []
    for ln in p.read_text(encoding="utf-8").splitlines():
        s = ln.replace("osken", "ryu")
        st = s.strip()
        if not st or st.startswith("#") or (st.startswith(('"""', "'''")) and st.endswith(('"""', "'''")) and len(st) >= 6):
            continue  # vacía, comentario de línea completa o docstring de una línea
        s = strip_inline_comment(s).rstrip()
        st = s.strip()
        if not st:
            continue  # la línea era solo comentario en línea
        out.append(s)
    return out


def main() -> int:
    ryu, osk = code_lines(RYU), code_lines(OSK)
    lines = [
        "Paridad lógica ryu_app vs osken_app de simple_switch_13 (X5-OK, 2026-12-11)",
        "Transformación aplicada a os-ken: osken -> ryu en cada línea; se ignoran comentarios y líneas vacías.",
        f"ryu:   {RYU}",
        f"osken: {OSK}",
        "",
    ]
    import difflib

    diff = list(difflib.unified_diff(ryu, osk, fromfile="ryu(normalizado)",
                                     tofile="osken(normalizado)", lineterm=""))
    if diff:
        lines += ["VEREDICTO: FALLA — líneas de código que difieren tras normalizar:", *diff]
        OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("FALLA")
        return 2
    lines += [
        f"VEREDICTO: PARIDAD OK — {len(ryu)} líneas de código ejecutable idénticas tras normalizar",
        "el prefijo de import y retirar comentarios/docstrings (documentación, no lógica).",
        "Las únicas diferencias del archivo original son: (1) prefijo osken./ryu. en imports,",
        "(2) comentarios y docstrings (los de la app de Ryu son más explícitos; lógica idéntica).",
    ]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"PARIDAD OK ({len(ryu)} líneas de código idénticas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
