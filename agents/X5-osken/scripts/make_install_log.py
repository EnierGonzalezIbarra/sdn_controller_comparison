#!/usr/bin/env python3
"""Genera install_log.md a partir de evidence/install_log.tsv (requisito o-1 de R4).

Formato fijado por M0 y NO cambiable tras G3: una línea por comando
`<UTC ISO 8601 con Z>\t<comando>\t<código de salida>`, con fila final `LISTO`.
La cuenta de filas de comando es `install_steps` y la fila LISTO activa
`install_success=1` (contrato schema_expected tabla 4).

Uso: python3 agents/X5-osken/scripts/make_install_log.py
- Valida cada fila del TSV (3 campos, marca UTC, rc entero); aborta si algo no cumple.
- Copia normalizada a install_log.md y añade la fila final `LISTO` (marca UTC del cierre).
- Si el TSV ya tuviera filas LISTO previas, las omite y deja exactamente una al final.
"""
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

D = Path(__file__).resolve().parents[1]
TSV = D / "evidence" / "install_log.tsv"
OUT = D / "install_log.md"
TS_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
RC_RE = re.compile(r"-?\d+")


def main() -> int:
    rows = TSV.read_text(encoding="utf-8").splitlines()
    clean, n = [], 0
    for i, line in enumerate(rows, 1):
        parts = line.split("\t")
        if not all(parts) or len(parts) != 3:
            sys.exit(f"FILA {i} MAL FORMADA (se esperaban 3 campos con tabulador): {line!r}")
        ts, cmd, rc = parts
        if not TS_RE.fullmatch(ts):
            sys.exit(f"FILA {i}: marca no es UTC ISO 8601 con Z: {ts!r}")
        if not RC_RE.fullmatch(rc):
            sys.exit(f"FILA {i}: rc no entero: {rc!r}")
        if cmd == "LISTO":
            continue
        clean.append(line)
        n += 1
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    clean.append(f"{now}\tLISTO\t0")
    OUT.write_text("\n".join(clean) + "\n", encoding="utf-8")
    print(f"install_log.md escrito: install_steps={n} comandos + fila LISTO")
    return 0


if __name__ == "__main__":
    sys.exit(main())
