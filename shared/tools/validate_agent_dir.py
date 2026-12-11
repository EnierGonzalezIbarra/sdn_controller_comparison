#!/usr/bin/env python3
"""Valida el directorio de un agente. Uso: python -I validate_agent_dir.py agents/X4"""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

REQUIRED = ["report.md", "STATUS.json", "manifest.json", "claims.csv",
            "references.bib", "inputs.json", "commands.log"]
STATES = {"PENDING", "RUNNING", "SUBMITTED", "IN_REVIEW", "CHANGES_REQUESTED",
          "APPROVED", "BLOCKED", "ESCALATED"}
SECTIONS = ["Resumen", "Objetivo", "Entradas", "Método", "Resultados", "Evidencia",
            "Desviaciones", "Afirmaciones", "Estado", "Reproducción"]
SKIP = {"manifest.json", "STATUS.json"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def validate(d: Path) -> list[str]:
    errs = [f"falta {n}" for n in REQUIRED if not (d / n).is_file()]
    if errs:
        return errs
    state = json.loads((d / "STATUS.json").read_text()).get("state")
    if state not in STATES:
        errs.append(f"STATUS.state inválido: {state}")
    listed = {e["path"]: e["sha256"]
              for e in json.loads((d / "manifest.json").read_text()).get("files", [])}
    for rel, digest in listed.items():
        p = d / rel
        if not p.is_file():
            errs.append(f"manifest: no existe {rel}")
        elif sha256(p) != digest:
            errs.append(f"manifest: hash distinto en {rel}")
    on_disk = {p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file()} - SKIP
    errs += [f"sin listar en manifest: {r}" for r in sorted(on_disk - set(listed))]
    text = (d / "report.md").read_text()
    for s in SECTIONS:
        if not re.search(rf"^#+\s*\d*\.?\s*{s}", text, re.M | re.I):
            errs.append(f"report.md sin sección «{s}»")
    keys = set(re.findall(r"@\w+\{([^,\s]+),", (d / "references.bib").read_text()))
    with (d / "claims.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["type"] not in {"fact", "measurement"}:
                continue
            ev, refs = row.get("evidence_path", ""), [k for k in row.get("reference_key", "").split(";") if k]
            if not ev and not refs:
                errs.append(f"{row['id']}: sin evidencia ni referencia")
            if ev and not (d / ev).exists():
                errs.append(f"{row['id']}: evidencia inexistente {ev}")
            errs += [f"{row['id']}: clave {k} ausente de references.bib" for k in refs if k not in keys]
    return errs


if __name__ == "__main__":
    problems = validate(Path(sys.argv[1]))
    print("\n".join(problems) if problems else "OK")
    sys.exit(1 if problems else 0)
