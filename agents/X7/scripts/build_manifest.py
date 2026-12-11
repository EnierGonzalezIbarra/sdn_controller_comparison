#!/usr/bin/env python3
"""Construye manifest.json del agente X7 con SHA-256 y tamaño reales.

Excluye el propio manifest.json y STATUS.json (convención del plan v2 §4).
Uso: python3 scripts/build_manifest.py   (desde agents/X7/)
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {"manifest.json", "STATUS.json"}

DESCRIPTIONS = {
    "analysis_plan.md": "Pre-registro del análisis, firmado con sha256 en línea 1",
    "schema_expected.md": "Contrato de esquema de datos esperado de X6/X4",
    "report.md": "Informe del agente (10 secciones del plan v2 §4)",
    "claims.csv": "Afirmaciones C-X7-nnn con evidencia",
    "references.bib": "Fuentes verificadas localmente (sin citas no comprobadas)",
    "inputs.json": "Hashes de las entradas de solo lectura usadas",
    "commands.log": "Bitácora de comandos con fecha y código de salida",
    "scripts/stats.py": "Funciones puras: bootstrap_ci, kruskal_dunn, cliffs_delta, fit_curve",
    "scripts/figures.py": "Figuras por RQ desde DataFrames del esquema",
    "scripts/test_stats.py": "20 tests pytest con semilla fija",
    "scripts/requirements.txt": "Versiones fijadas; dependencias opcionales como comentario",
    "evidence/logs/pytest_output.txt": "Salida de pytest: 20 passed",
    "evidence/logs/validator_output.txt": "Salida del validador del directorio: OK",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    files = sorted(p for p in ROOT.rglob("*")
                   if p.is_file() and p.name not in SKIP and "__pycache__" not in p.parts)
    manifest = {"agent": "X7", "generated": "2026-12-11T00:36:00Z", "files": []}
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        manifest["files"].append({
            "path": rel,
            "sha256": sha256(p),
            "bytes": p.stat().st_size,
            "description": DESCRIPTIONS.get(rel, ""),
        })
    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"manifest.json: {len(manifest['files'])} archivos listados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
