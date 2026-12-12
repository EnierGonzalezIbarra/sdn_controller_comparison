#!/usr/bin/env python3
"""agentctl.py — utilidad de M0 para los archivos de control del plan v2 §4.

Uso (siempre desde la raíz del repo):
  python3 shared/tools/agentctl.py init X4 "Arnés de medición"
  python3 shared/tools/agentctl.py manifest X4
  python3 shared/tools/agentctl.py status X4 SUBMITTED        # solo M0
  python3 shared/tools/agentctl.py input X4 X3 agents/X3/evidence/env.json
  python3 shared/tools/agentctl.py log X4 "pytest -q" 0

No modifica contenido de entregables: solo crea/actualiza los archivos de control.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED_DIRS = ("scripts", "data/raw", "data/processed", "figures", "evidence/logs",
                 "evidence/captures", "evidence/sources")


def utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def agent_dir(aid: str) -> Path:
    d = ROOT / "agents" / aid
    if not d.is_dir():
        sys.exit(f"directorio no existe: agents/{aid}")
    return d


def cmd_init(args):
    d = ROOT / "agents" / args.aid
    d.mkdir(parents=True, exist_ok=True)
    for sub in REQUIRED_DIRS:
        (d / sub).mkdir(parents=True, exist_ok=True)
    (d / "STATUS.json").write_text(json.dumps({
        "agent": args.aid, "state": "PENDING", "version": args.version,
        "updated": utc(), "blockers": [], "mode": args.mode,
    }, indent=2, ensure_ascii=False) + "\n")
    (d / "inputs.json").write_text("[]\n")
    (d / "claims.csv").write_text("id,statement,type,evidence_path,reference_key,confidence,status\n")
    (d / "references.bib").write_text("")
    (d / "commands.log").write_text("")
    sections = ["Resumen", "Objetivo y alcance", "Entradas", "Método", "Resultados",
                "Evidencia", "Desviaciones y limitaciones", "Afirmaciones y referencias",
                "Estado y siguientes pasos", "Reproducción"]
    (d / "report.md").write_text(
        f"# Informe {args.aid}: {args.title}\n\n" +
        "\n\n".join(f"## {i}. {s}\n\n(pendiente)" for i, s in enumerate(sections, 1)) + "\n")
    cmd_manifest(argparse.Namespace(aid=args.aid, desc=None))


def cmd_manifest(args):
    d = agent_dir(args.aid)
    skip = {"manifest.json", "STATUS.json"}
    files = []
    for p in sorted(d.rglob("*")):
        if p.is_file() and p.relative_to(d).as_posix() not in skip:
            files.append({"path": p.relative_to(d).as_posix(), "sha256": sha(p),
                          "bytes": p.stat().st_size,
                          "description": args.desc or p.name})
    (d / "manifest.json").write_text(json.dumps({"files": files}, indent=2, ensure_ascii=False) + "\n")
    print(f"manifest: {len(files)} archivos")


def cmd_status(args):
    d = agent_dir(args.aid)
    p = d / "STATUS.json"
    data = json.loads(p.read_text())
    data["state"] = args.state
    data["updated"] = utc()
    if args.version:
        data["version"] = args.version
    if args.blocker:
        data.setdefault("blockers", []).append(args.blocker)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"{args.aid}: {data['state']}")


def cmd_input(args):
    d = agent_dir(args.aid)
    src = ROOT / args.path
    if not src.is_file():
        sys.exit(f"no existe: {args.path}")
    entries = json.loads((d / "inputs.json").read_text())
    entries = [e for e in entries if not (e.get("from") == args.aux and e.get("path") == args.path)]
    entries.append({"from": args.aux, "path": args.path, "sha256": sha(src)})
    (d / "inputs.json").write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n")


def cmd_log(args):
    d = agent_dir(args.aid)
    with (d / "commands.log").open("a", encoding="utf-8") as f:
        f.write(f"{utc()}\t{args.cmd}\t{args.rc}\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("aid"); p.add_argument("title")
    p.add_argument("--version", default="1.0"); p.add_argument("--mode", default="EXPLORATORY")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("manifest"); p.add_argument("aid"); p.add_argument("--desc")
    p.set_defaults(fn=cmd_manifest)
    p = sub.add_parser("status"); p.add_argument("aid"); p.add_argument("state")
    p.add_argument("--version"); p.add_argument("--blocker")
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser("input"); p.add_argument("aid"); p.add_argument("aux"); p.add_argument("path")
    p.set_defaults(fn=cmd_input)
    p = sub.add_parser("log"); p.add_argument("aid"); p.add_argument("cmd"); p.add_argument("rc", type=int)
    p.set_defaults(fn=cmd_log)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
