#!/usr/bin/env python3
"""R5 (revisor): recálculo independiente de los hashes del manifest.json de X8
y comprobación de que toda evidencia citada en claims.csv de X8 existe."""
import json, hashlib, os, csv
from pathlib import Path

X8 = Path("/home/z/my-project/download/workspace/agents/X8")
man = json.load(open(X8 / "manifest.json"))
ok = bad = missing = 0
for f in man['files']:
    p = X8 / f['path']
    if not p.exists():
        print("MISSING", f['path']); missing += 1; continue
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if h != f['sha256'] or p.stat().st_size != f['bytes']:
        print("MISMATCH", f['path'], h[:12], "vs", f['sha256'][:12]); bad += 1
    else:
        ok += 1
print(f"manifest X8: OK={ok} MISMATCH={bad} MISSING={missing} de {len(man['files'])} archivos")

sin = []
for r in csv.DictReader(open(X8 / "claims.csv")):
    p = r['evidence_path'].strip()
    if p and not (X8 / p).exists():
        sin.append((r['id'], p))
print("claims con evidencia inexistente:", sin if sin else "ninguna")
