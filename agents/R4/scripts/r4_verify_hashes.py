#!/usr/bin/env python3
"""Verificación de hashes por R4 (reproduce, no confíe).

1. Firma de agents/X7/analysis_plan.md: SHA-256 del contenido excluyendo la
   línea 1 (regla declarada en la propia línea 1 del documento), contra el
   hash declarado.
2. manifest.json de X7: recalcula SHA-256 y bytes de cada entrada.
3. Consistencia del inventario: archivos presentes vs. listados.
Salida: stdout (teed a evidence/logs/hash_verification.txt).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

WS = Path("/home/z/my-project/download/workspace")
X7 = WS / "agents" / "X7"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> None:
    print("== 1. Firma del analysis_plan.md ==")
    raw = (X7 / "analysis_plan.md").read_bytes()
    lines = raw.splitlines(keepends=True)
    import re
    m = re.match(r"<!-- sha256: ([0-9a-f]{64}) -->", lines[0].decode().strip())
    declared = m.group(1)
    body = b"".join(lines[1:])
    calc = sha256_bytes(body)
    print(f"regla declarada      : sha256 del contenido EXCLUYENDO línea 1")
    print(f"hash declarado       : {declared}")
    print(f"hash recalculado (R4): {calc}")
    print(f"COINCIDE             : {declared == calc}")
    print(f"(archivo completo    : {sha256_bytes(raw)} — usado por manifest.json)")

    print("\n== 2. manifest.json de X7 (recalculado por R4) ==")
    man = json.loads((X7 / "manifest.json").read_text())
    bad = []
    for f in man["files"]:
        p = X7 / f["path"]
        h = sha256_bytes(p.read_bytes())
        ok = (h == f["sha256"]) and (p.stat().st_size == f["bytes"])
        print(f"{'OK ' if ok else 'MAL'} {f['path']}")
        if not ok:
            bad.append(f["path"])
    print(f"entradas: {len(man['files'])}; discrepancias: {bad or 'ninguna'}")

    print("\n== 3. Inventario completo ==")
    listed = {f["path"] for f in man["files"]} | {"manifest.json", "STATUS.json"}
    actual = {str(p.relative_to(X7)) for p in X7.rglob("*") if p.is_file()}
    print("en dir, fuera del manifest:", sorted(actual - listed) or "ninguno")
    print("en manifest, sin archivo  :", sorted(listed - actual - {"STATUS.json"}) or "ninguno")


if __name__ == "__main__":
    main()
