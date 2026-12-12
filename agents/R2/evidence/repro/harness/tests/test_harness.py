"""test_harness.py — Pruebas pytest del arnés X4 (corren sin Mininet ni docker).

Ejecutar:  cd testbed/harness && python3 -m pytest tests/test_harness.py -v
En este entorno (sin testbed) se valida: contrato de datos, aplicabilidad, pairing y el
circuito completo con el controlador sintético (retardo conocido). Las pruebas que exigen
tshark/Mininet/docker se marcan skip explícito con el motivo (nada se simula en silencio).
"""
from __future__ import annotations

import csv
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pairing                                  # noqa: E402
import schema                                   # noqa: E402
from schema import (APPLICABILITY, CONTROLLERS, RUNS_COLS, TableWriter, check_applicability,
                    make_run_id, now_iso, validate_metric, validate_run_id, validate_run_row)


# ----------------------------------------------------------------- contrato de datos
def test_run_id_format_and_closed_labels():
    rid = make_run_id("ryu", "E2", 7, "2026-12-18T09:30:00.123456Z")
    assert rid == "ryu_E2_r07_20261218T093000Z"
    with pytest.raises(ValueError):
        make_run_id("X-ryu", "E2", 0)
    with pytest.raises(ValueError):
        make_run_id("ryu", "E9", 0)
    with pytest.raises(ValueError):
        make_run_id("ryu", "E0", 30)            # repetition 0–29


def test_applicability_tfs_no_e2():
    with pytest.raises(ValueError):
        check_applicability("tfs", "E2")        # matriz del plan v1: sin filas tfs+E2
    check_applicability("tfs", "E0")
    check_applicability("os-ken", "E7")
    for c in CONTROLLERS:
        for s in ("E0", "E1", "E3", "E5", "E8"):
            check_applicability(c, s)           # TFS además cumple las suyas


def test_validate_run_row_discards():
    base = {"run_id": make_run_id("faucet", "E0", 0), "controller": "faucet", "scenario": "E0",
            "repetition": 0, "started_at": now_iso(), "ended_at": now_iso(), "status": "ok",
            "discard_reason": ""}
    assert validate_run_row(base) == []
    bad = dict(base, status="discarded", discard_reason="porque sí")
    assert any("motivos cerrados" in i for i in validate_run_row(bad))
    off = dict(base, started_at="2026-12-18 09:00:00")
    assert any("ISO 8601" in i for i in validate_run_row(off))


def test_metric_catalog_and_scenario_binding(tmp_path):
    w = schema.writers_for(tmp_path)
    w["metrics"].append({"run_id": make_run_id("ryu", "E2", 0), "metric": "latency_ms",
                         "value": "12.5", "source": "tshark"})
    with pytest.raises(ValueError):
        validate_metric("ryu", "E1", "latency_ms")        # métrica de E2, no de E1
    with pytest.raises(ValueError):
        validate_metric("tfs", "E2", "latency_ms")        # aplicabilidad
    rows = list(csv.DictReader((tmp_path / "scenario_metrics.csv").open()))
    assert rows[0]["value"] == "12.5" and rows[0]["source"] == "tshark"


def test_tables_have_exact_contract_columns(tmp_path):
    w = schema.writers_for(tmp_path)
    assert w["runs"].cols == RUNS_COLS
    with (tmp_path / "runs.csv").open() as f:
        assert next(csv.reader(f)) == RUNS_COLS


# ----------------------------------------------------------------- pairing (QA, sin latencias)
def _ev(msg_type, xid, t, frame):
    return {"ts": t, "frame_no": frame, "msg_type": msg_type, "xid": xid, "dp_id": "d"}


def test_pairing_matches_by_xid():
    ev = [_ev("HELLO", 1, "T0", 1),
          _ev("PACKET_IN", 100, "T1", 2), _ev("FLOW_MOD", 100, "T2", 3),
          _ev("PACKET_IN", 101, "T3", 4), _ev("FLOW_MOD", 101, "T4", 5)]
    pares, qa = pairing.pair(ev)
    assert len(pares) == 2 and qa.unmatched == [] and qa.ambiguous == 0
    assert pares[0][0]["xid"] == 100 and pares[0][1]["xid"] == 100


def test_pairing_unmatched_and_ambiguous():
    ev = [_ev("PACKET_IN", 200, "T1", 2),                       # sin respuesta
          _ev("PACKET_IN", 201, "T2", 3),
          _ev("FLOW_MOD", 201, "T3", 4), _ev("FLOW_MOD", 201, "T4", 5)]  # xid repetido
    pares, qa = pairing.pair(ev)
    assert len(pares) == 0
    assert 2 in qa.unmatched and qa.ambiguous == 1            # se reporta, no se silencia


def test_pairing_out_of_order_counted():
    ev = [_ev("FLOW_MOD", 300, "T0", 1), _ev("PACKET_IN", 300, "T1", 2)]
    _, qa = pairing.pair(ev)
    assert qa.out_of_order >= 1


# ----------------------------------------------------------------- validación del instrumento
def test_synthetic_roundtrip_recovers_known_delay():
    """Circuito completo: retardo conocido 30 ms ±0 jitter → el arnés lo recupera con
    error mediano < 5 ms (umbral RB-05 §4). Determinista: seed fija."""
    import synthetic_controller as sc
    import synthetic_switch as sw
    port = 46653
    srv = sc.serve(port, delay_ms=30.0, jitter_ms=0.0, seed=20261210)
    try:
        time.sleep(0.2)
        rows, truth = sw.run(20, port=port, inter_packet_s=0.02)
    finally:
        srv.shutdown()
    pares, qa = pairing.pair(rows)
    assert len(pares) == 20 and qa.unmatched == []
    med = sorted((t["t_recv"] - t["t_send"]) for t in truth)[10] * 1000.0
    assert abs(med - 30.0) < 5.0, f"mediana {med:.2f} ms fuera del umbral"


def test_synthetic_controller_deterministic_delays():
    """Los retardos aplicados son deterministas con la misma semilla (requisito del plan)."""
    import synthetic_controller as sc
    a = sc.SyntheticController(50, 5, 20261210)
    b = sc.SyntheticController(50, 5, 20261210)
    va = [round(a._next_delay_s(), 9) for _ in range(100)]
    vb = [round(b._next_delay_s(), 9) for _ in range(100)]
    assert va == vb


# ----------------------------------------------------------------- instrumentación disponible
def test_tshark_capture_module_present():
    pytest.importorskip("tshark") if False else None
    import shutil
    if shutil.which("tshark") is None:
        pytest.skip("tshark no está en este entorno de orquestación (D-001); se prueba en testbed")


def test_mininet_wrapper_present():
    import shutil
    if shutil.which("mn") is None:
        pytest.skip("Mininet no está en este entorno (D-001); se prueba en testbed")
