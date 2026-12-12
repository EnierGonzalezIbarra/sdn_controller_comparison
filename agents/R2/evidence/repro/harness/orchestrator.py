"""orchestrator.py — Ciclo de vida de una corrida (X4, plan v2 §3 «orchestrator.py»).

Responsabilidades:
- Verificar el hw.lease (el arnés se niega a medir sin lease vigente; regla 5 del README).
- Crear el directorio data/raw/<run_id>/ y escribir env.json ANTES y DESPUÉS (X6, tarea 2).
- Arrancar captura tshark + sampler 1 Hz, ejecutar la función del escenario, cerrar instrumentos.
- Registrar la fila de runs.csv con status y, si corresponde, discard_reason (motivos cerrados
  del analysis_plan.md §5). La fila descartada SE CONSERVA (nunca se borra).
- NO calcula agregados ni latencias (contrato con X7).

Las funciones de escenario viven en scenarios.py y reciben un RunContext.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

from schema import (APPLICABILITY, TableWriter, check_applicability, make_run_id, now_iso,
                    validate_metric, validate_run_id, validate_run_row, writers_for)

# env fingerprint reutiliza collect_env del kit de provision
_spec = importlib.util.spec_from_file_location(
    "collect_env", Path(__file__).resolve().parent.parent / "provision" / "collect_env.py")
collect_env = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(collect_env)

# En agents/X4/harness hay un nivel más que en testbed/harness: la raíz del repo son
# CUATRO padres (harness→X4→agents→raíz), no tres. Sin este ajuste el lease se buscaría
# en agents/shared/locks/ en vez de <raíz>/shared/locks/ (hallazgo R2-potencial, ver kit_diff.md).
DEFAULT_LEASE = Path(__file__).resolve().parent.parent.parent.parent / "shared" / "locks" / "hw.lease"


def lease_is_held(lease_path: Path = DEFAULT_LEASE) -> bool:
    """Lease vigente = archivo con titular y mtime < 2 h (hw_lease.sh lo refresca cada corrida)."""
    if not lease_path.exists():
        return False
    if time.time() - lease_path.stat().st_mtime > 2 * 3600:
        return False
    holder = lease_path.read_text().strip()
    return bool(holder) and "sin titular" not in holder.lower()


import time  # noqa: E402  (usado por lease_is_held; import tardío para mantenerlo junto a la función)


class RunContext:
    """Todo lo que una función de escenario necesita. NO lleva lógica de descarte: la decide
    el orchestrator con los criterios pre-escritos."""

    def __init__(self, run_id: str, controller: str, scenario: str, params: dict,
                 run_dir: Path, metrics: TableWriter) -> None:
        self.run_id = run_id
        self.controller = controller
        self.scenario = scenario
        self.params = params
        self.run_dir = run_dir
        self._metrics = metrics
        self.notes: dict = {}          # insumo para el log de campaña (no para las tablas)

    def metric(self, name: str, value, source: str) -> None:
        """Fila de scenario_metrics.csv (tabla 4). Validada contra el catálogo cerrado."""
        validate_metric(self.controller, self.scenario, name)
        self._metrics.append({"run_id": self.run_id, "metric": name, "value": value,
                              "source": source})

    def param(self, key: str, default=None):
        return self.params.get(key, default)


def run_one(scenario_fn, controller: str, scenario: str, repetition: int, params: dict,
            data_dir: Path, capture_iface: str = "lo", container_name: str | None = None,
            lease_path: Path = DEFAULT_LEASE, warmup_s: int = 30) -> dict:
    """Ejecuta UNA corrida completa y devuelve su fila de runs.csv (y efectos laterales)."""
    validate_run_id(make_run_id(controller, scenario, repetition))
    check_applicability(controller, scenario)            # sin filas fuera de la matriz
    if not lease_is_held(lease_path):
        raise RuntimeError("hw.lease sin lease vigente: el arnés no mide sin lease (regla 5)")

    run_id = make_run_id(controller, scenario, repetition)
    run_dir = data_dir / "raw" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    w = writers_for(run_dir)

    env_fp_before = collect_env.fingerprint(collect_env.collect())
    (run_dir / "env_before.json").write_text(
        json.dumps(collect_env.collect(), indent=2, ensure_ascii=False), encoding="utf-8")

    started_at = now_iso()
    status, discard_reason = "ok", ""
    errors: list[str] = []

    from capture import Capture                       # import tardío: tshark puede faltar (tests)
    from sampler import Sampler

    cap = Capture(iface=capture_iface)
    samp: Sampler | None = None
    try:
        cap.start(pcap_path=run_dir / "capture.pcap")
        if container_name:
            try:
                from sampler import controller_pid
                samp = Sampler(controller_pid(container_name), w["resources"])
                samp.start()
            except Exception as e:                    # sin muestreo: corrida incompleta
                errors.append(f"sampler: {e}")
        # Calentamiento del plan v1 (30 s) — NO dentro de la ventana de medición:
        # las funciones de escenario marcan el inicio real con ctx.notes["window"].
        time.sleep(warmup_s if params.get("warmup", True) else 0)

        ctx = RunContext(run_id, controller, scenario, params, run_dir, w["metrics"])
        scenario_fn(ctx)
    except Exception as e:                            # fallo NO inducido (§5.4) o fallo de arnés
        status = "crashed"
        discard_reason = "uninduced_crash"
        errors.append(f"{type(e).__name__}: {e}")
    finally:
        if samp:
            samp.stop()
        cap.stop()
        try:
            qa = cap.extract_events(run_id, w["of_events"])
            (run_dir / "capture_qa.json").write_text(json.dumps(qa, indent=2))
            if not cap.integrity_ok():
                status = "discarded" if status == "ok" else status
                discard_reason = discard_reason or "incomplete_capture"
        except Exception as e:
            status = "discarded" if status == "ok" else status
            discard_reason = discard_reason or "incomplete_capture"
            errors.append(f"extract: {e}")
        ended_at = now_iso()
        env_fp_after = collect_env.fingerprint(collect_env.collect())
        (run_dir / "env_after.json").write_text(
            json.dumps(collect_env.collect(), indent=2, ensure_ascii=False), encoding="utf-8")

    if samp and samp.stats.get("gap_ratio_pct", 0) > 10.0:      # §5.3 huecos > 10 %
        status = "discarded" if status == "ok" else status
        discard_reason = discard_reason or "incomplete_capture"

    if env_fp_before != env_fp_after and status == "ok":
        # El entorno cambió DURANTE la corrida (p. ej. digest de imagen): fuera de protocolo (§5.5)
        status = "discarded"
        discard_reason = "off_protocol"

    row = {
        "run_id": run_id, "controller": controller, "scenario": scenario,
        "repetition": repetition,
        "param_n_switches": params.get("n_switches", ""),
        "param_n_flows": params.get("n_flows", ""),
        "param_mode": params.get("mode", ""),
        "param_extra": "".join(f"{k}={v};" for k, v in params.get("extra", {}).items()),
        "started_at": started_at, "ended_at": ended_at, "warmup_s": warmup_s,
        "status": status, "discard_reason": discard_reason,
        "env_fingerprint": env_fp_before,
    }
    issues = validate_run_row(row)
    if issues:
        errors.extend(issues)                          # nunca se escribe una fila inválida sin nota
    w["runs"].append(row)
    if errors:
        (run_dir / "errors.log").write_text("\n".join(errors), encoding="utf-8")
    return row
