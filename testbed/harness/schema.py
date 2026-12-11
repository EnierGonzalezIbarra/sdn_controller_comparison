"""schema.py — Contrato de datos del arnés (X4) con X7 (agents/X7/schema_expected.md, v1.1).

Implementa los validadores y escritores de las 4 tablas CSV del contrato. El arnés NO calcula
agregados (ni medias, ni percentiles, ni latencias): eso es exclusivo de X7 (analysis_plan.md).

Todas las marcas de tiempo: UTC ISO 8601 con microsegundos y sufijo Z.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

# ----------------------------------------------------------------- Rótulos cerrados
CONTROLLERS = ("ryu", "os-ken", "faucet", "onos", "opendaylight", "tfs")
SCENARIOS = tuple(f"E{i}" for i in range(9))
REPETITIONS = range(0, 30)
DISCARD_REASONS = ("throttling", "foreign_load", "incomplete_capture", "uninduced_crash", "off_protocol")
STATUSES = ("ok", "discarded", "crashed")

# Matriz de aplicabilidad del plan v1 (TFS solo E0, E1, E3-servicio, E5, E8)
APPLICABILITY = {
    "ryu": SCENARIOS,
    "os-ken": SCENARIOS,
    "faucet": SCENARIOS,
    "onos": SCENARIOS,
    "opendaylight": SCENARIOS,
    "tfs": ("E0", "E1", "E3", "E5", "E8"),
}

# Métricas cerradas de la tabla 4 (schema_expected.md) con su escenario y fuente
METRICS = {
    "t_ready_s": ("E0", "time"), "rss_rest_mb": ("E0", "psutil"),
    "install_steps": ("E0", "logs"), "install_success": ("E0", "logs"),
    "t_all_switches_s": ("E1", "tshark"), "latency_ms": ("E2", "tshark"),
    "pkt_in_rate_pkt_s": ("E2", "tshark"), "flow_mod_rate_flps": ("E3", "tshark"),
    "t_total_s": ("E3", "tshark"), "flow_count_ratio": ("E3", "ovs-ofctl"),
    "t_reconverge_ms": ("E4", "ping"), "pkts_lost_reconverge": ("E4", "ping"),
    "t_restore_ms": ("E5", "ping"), "pkts_lost": ("E5", "ping"),
    "throughput_tcp_mbps": ("E6", "iperf3"), "throughput_udp_mbps": ("E6", "iperf3"),
    "rtt_first_ms": ("E6", "ping"),
    "log_errors_warning": ("E7", "logs"), "log_errors_error": ("E7", "logs"),
    "log_errors_critical": ("E7", "logs"),
    "rest_p50_ms": ("E8", "wrk"), "rest_p95_ms": ("E8", "wrk"),
    "rest_p99_ms": ("E8", "wrk"), "rest_err_pct": ("E8", "wrk"),
}

# ----------------------------------------------------------------- Columnas exactas del contrato
RUNS_COLS = ["run_id", "controller", "scenario", "repetition", "param_n_switches",
             "param_n_flows", "param_mode", "param_extra", "started_at", "ended_at",
             "warmup_s", "status", "discard_reason", "env_fingerprint"]
RES_COLS = ["run_id", "ts", "rss_mb", "cpu_pct", "threads", "fds"]
OF_COLS = ["run_id", "ts", "frame_no", "msg_type", "xid", "dp_id"]
MET_COLS = ["run_id", "metric", "value", "source"]

# Tipos de mensaje OF1.3 que el contrato espera en of_events.csv (códigos del dissector tshark)
OF_MSG_TYPES = {0: "HELLO", 1: "ERROR", 6: "FEATURES_REPLY",
                10: "PACKET_IN", 13: "PACKET_OUT", 14: "FLOW_MOD"}

_RUN_ID_RE = re.compile(
    r"^(?P<controller>[a-z\-]+)_(?P<scenario>E[0-8])_r(?P<rep>\d{2})_"
    r"(?P<ts>\d{8}T\d{6}Z)$")

_ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")


# ----------------------------------------------------------------- Tiempo
def now_iso() -> str:
    """UTC ISO 8601 con microsegundos y Z (convención del contrato)."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"


def epoch_to_iso(epoch_us: float) -> str:
    dt = datetime.fromtimestamp(epoch_us, tz=timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"


# ----------------------------------------------------------------- Validadores
def validate_run_id(run_id: str) -> None:
    m = _RUN_ID_RE.match(run_id)
    if not m:
        raise ValueError(f"run_id fuera de formato: {run_id!r}")
    if m["controller"] not in CONTROLLERS:
        raise ValueError(f"controller fuera del rótulo cerrado: {m['controller']}")
    if int(m["rep"]) not in REPETITIONS:
        raise ValueError(f"repetition fuera de 0–29: {m['rep']}")


def make_run_id(controller: str, scenario: str, repetition: int, ts_iso: str | None = None) -> str:
    if controller not in CONTROLLERS:
        raise ValueError(f"controller fuera del rótulo cerrado: {controller}")
    if scenario not in SCENARIOS:
        raise ValueError(f"scenario fuera del rótulo cerrado: {scenario}")
    if repetition not in REPETITIONS:
        raise ValueError(f"repetition fuera de 0–29: {repetition}")
    ts_iso = ts_iso or now_iso()
    stamp = ts_iso.replace("-", "").replace(":", "").replace(".", "")[:15] + "Z"  # yyyymmddThhmmssZ
    return f"{controller}_{scenario}_r{repetition:02d}_{stamp}"


def check_applicability(controller: str, scenario: str) -> None:
    """Matriz del plan v1: NO debe existir una fila fuera de ella (p. ej. tfs+E2)."""
    if scenario not in APPLICABILITY[controller]:
        raise ValueError(f"Aplicabilidad: {controller} no se mide en {scenario} por diseño (plan v1)")


def validate_run_row(row: dict) -> list[str]:
    """Valida una fila de runs.csv; devuelve la lista de problemas (vacía si todo bien)."""
    issues: list[str] = []
    try:
        validate_run_id(row["run_id"])
    except ValueError as e:
        issues.append(str(e))
    if row.get("status") not in STATUSES:
        issues.append(f"status inválido: {row.get('status')!r}")
    if row["status"] == "ok" and row.get("discard_reason"):
        issues.append("fila ok con discard_reason no vacío")
    if row["status"] == "discarded" and row.get("discard_reason") not in DISCARD_REASONS:
        issues.append(f"discard_reason fuera de los motivos cerrados: {row.get('discard_reason')!r}")
    for k in ("started_at", "ended_at"):
        if row.get(k) and not _ISO_RE.match(row[k]):
            issues.append(f"{k} no es ISO 8601 UTC con Z: {row[k]!r}")
    if row.get("started_at") and row.get("ended_at") and row["started_at"] > row["ended_at"]:
        issues.append("monotonía temporal violada: started_at > ended_at")
    return issues


def validate_metric(controller: str, scenario: str, metric: str) -> None:
    if metric not in METRICS:
        raise ValueError(f"métrica fuera del catálogo cerrado: {metric}")
    esc, _src = METRICS[metric]
    if esc != scenario:
        raise ValueError(f"métrica {metric} pertenece a {esc}, no a {scenario}")
    check_applicability(controller, scenario)


# ----------------------------------------------------------------- Escritores
@dataclass
class TableWriter:
    """Escritor CSV UTF-8 por contrato: celda vacía para faltantes, nunca centinelas."""
    path: Path
    cols: list[str]

    def __post_init__(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            with self.path.open("w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(self.cols)

    def append(self, row: dict) -> None:
        missing = set(self.cols) - set(row)
        if missing:
            raise ValueError(f"faltan columnas en la fila: {sorted(missing)}")
        with self.path.open("a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([row.get(c, "") for c in self.cols])


def writers_for(run_dir: Path) -> dict[str, TableWriter]:
    """Cuatro tablas del contrato; los agregados NO van aquí (los calcula X7)."""
    return {
        "runs": TableWriter(run_dir / "runs.csv", RUNS_COLS),
        "resources": TableWriter(run_dir / "resource_samples.csv", RES_COLS),
        "of_events": TableWriter(run_dir / "of_events.csv", OF_COLS),
        "metrics": TableWriter(run_dir / "scenario_metrics.csv", MET_COLS),
    }
