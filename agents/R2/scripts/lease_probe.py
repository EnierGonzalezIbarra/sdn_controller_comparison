#!/usr/bin/env python3
"""R2 — sonda de refutación del guardián de hw.lease en orchestrator.run_one.

Corre sobre una COPIA del arnés de X4 en agents/R2/evidence/repro/ (no toca X4).
Casos: lease inexistente, lease caducado (>2 h), lease sin titular, lease vigente.
El escenario passed a run_one es una función que lanza AssertionError si llega a
ejecutarse: si el guardián falla, la sonda falla ruidosamente.
"""
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPRO = HERE / "evidence" / "repro"
sys.path.insert(0, str(REPRO / "harness"))

import orchestrator as orch  # noqa: E402

TMP = REPRO / "lease_probe"
TMP.mkdir(parents=True, exist_ok=True)
data_dir = TMP / "data"
data_dir.mkdir(exist_ok=True)


def must_not_run(ctx):
    raise AssertionError("EL ESCENARIO SE EJECUTÓ: el guardián de lease NO bloqueó")


def probe(name, lease_path, label):
    print(f"--- {name}: {label} ---")
    print(f"  lease_path = {lease_path}")
    held = orch.lease_is_held(lease_path)
    print(f"  lease_is_held() = {held}")
    try:
        row = orch.run_one(must_not_run, "ryu", "E0", 0, {}, data_dir,
                           lease_path=lease_path, warmup_s=0)
        print(f"  run_one() = {row}  <<< SIN LANZAR ERROR (refutación)")
        return "FALLO"
    except RuntimeError as exc:
        print(f"  run_one() -> RuntimeError: {exc}")
        return "OK" if "sin lease vigente" in str(exc) else "FALLO"
    except AssertionError as exc:
        print(f"  run_one() -> AssertionError: {exc}  <<< ESCENARIO EJECUTADO")
        return "FALLO"


results = {}
missing = TMP / "no_such_hw.lease"
results["inexistente"] = probe("inexistente", missing, "archivo que no existe")

stale = TMP / "stale.lease"
stale.write_text("TITULAR: X2-fake\n")
old = time.time() - 3 * 3600
os.utime(stale, (old, old))
results["caducado"] = probe("caducado", stale, "mtime con 3 h de antigüedad")

empty = TMP / "empty.lease"
empty.write_text("sin titular\n")
results["sin_titular"] = probe("sin_titular", empty, "contenido 'sin titular'")

valid = TMP / "valid.lease"
valid.write_text("TITULAR: R2-sonda\n")
print(f"--- DEFAULT_LEASE del módulo copiado: {orch.DEFAULT_LEASE} ---")
print(f"--- DEFAULT_LEASE existe en la copia: {orch.DEFAULT_LEASE.exists()} ---")

run_dirs = list((data_dir / "raw").glob("*")) if (data_dir / "raw").exists() else []
print(f"--- directorios de corrida creados: {run_dirs} ---")
print("RESUMEN:", results)
assert all(v == "OK" for v in results.values()), results
assert not run_dirs, run_dirs
print("VEREDICTO R2: guardián de lease CONFIRMADO (bloquea antes de cualquier medición)")
