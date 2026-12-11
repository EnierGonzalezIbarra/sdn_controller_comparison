#!/usr/bin/env python3
"""Genera manifest.json y STATUS.json del agente M0."""
import hashlib
import json
import datetime
from pathlib import Path

d = Path("/home/z/my-project/download/workspace/agents/M0")
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

desc = {
    "report.md": "Informe M0 (plantilla de 10 secciones del plan v2)",
    "claims.csv": "Afirmaciones de M0 con evidencia",
    "references.bib": "Referencias de M0 (planes congelados)",
    "inputs.json": "Entradas usadas con hash",
    "commands.log": "Comandos ejecutados por M0",
}

def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

files = []
for p in sorted(d.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(d).as_posix()
    if rel in {"manifest.json", "STATUS.json"}:
        continue
    files.append({"path": rel, "sha256": sha256(p), "bytes": p.stat().st_size,
                  "description": desc.get(rel, "evidencia/logs de M0")})
(d / "manifest.json").write_text(json.dumps({"files": files}, indent=2, ensure_ascii=False))
(d / "STATUS.json").write_text(json.dumps(
    {"agent": "M0", "state": "APPROVED", "version": "1.0", "updated": now, "blockers": []},
    indent=2, ensure_ascii=False))
print(f"manifest: {len(files)} archivos; STATUS APPROVED {now}")
