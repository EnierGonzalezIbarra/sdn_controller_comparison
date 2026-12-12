#!/usr/bin/env python3
"""R2 — reproduce la cadena pcap -> of_events.csv -> pairing desde una captura PROPIA.

Usa una copia del arnés de X4 y un pcap capturado por R2 en el puerto 46655.
Demuestra que el decode-as del Diff 2 es necesario y suficiente, y que pairing
no emite latencias (solo pares y QA), sin tocar agents/X4/.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPRO = HERE / "evidence" / "repro"
sys.path.insert(0, str(REPRO / "harness"))

from capture import Capture  # noqa: E402
from schema import writers_for  # noqa: E402
import pairing  # noqa: E402

PCAP = REPRO / "validation_R2_46655.pcap"
PORT = 46655
OUTDIR = REPRO / "data_processed_R2"
w = writers_for(OUTDIR)
cap = Capture(iface="lo", port=PORT)
cap.pcap = PCAP
qa_t = cap.extract_events("validation_R2_46655", w["of_events"])
print("extract_qa (con decode-as):", qa_t)

rows = list(csv.DictReader((OUTDIR / "of_events.csv").open(newline="")))
print("columnas of_events.csv:", ",".join(rows[0].keys()))
print("filas of_events.csv:", len(rows))
from collections import Counter
print("conteo por msg_type:", dict(Counter(r["msg_type"] for r in rows)))

pares, qa = pairing.pair([{k: r[k] for k in ("ts", "frame_no", "msg_type", "xid", "dp_id")}
                          for r in rows])
print("pares recuperados:", len(pares))
print("pairing_qa:", qa)
print("type de un par:", type(pares[0]).__name__, "claves:", list(pares[0][0].keys()))

# Refutación del Diff 2: sin -d, el disector openflow no decodifica el puerto 46655
fields = ["frame.number", "frame.time_epoch", "openflow_v4.type", "openflow_v4.xid", "eth.src"]
base = ["tshark", "-r", str(PCAP), "-Y", "openflow_v4", "-T", "fields"]
for f in fields:
    base += ["-e", f]
without = subprocess.run(base, capture_output=True, text=True, check=True)
print("tramas OF sin decode-as (puerto 46655):", len(without.stdout.splitlines()))

artifact = {
    "pcap": str(PCAP),
    "extract_qa_with_decode_as": qa_t,
    "of_events_rows": len(rows),
    "msg_type_counts": dict(Counter(r["msg_type"] for r in rows)),
    "pairs_matched": len(pares),
    "pairing_qa": {
        "packet_in": qa.packet_in, "flow_mod": qa.flow_mod, "packet_out": qa.packet_out,
        "matched": qa.matched, "unmatched": qa.unmatched,
        "ambiguous": qa.ambiguous, "out_of_order": qa.out_of_order,
    },
    "of_frames_without_decode_as": len(without.stdout.splitlines()),
    "latency_columns_emitted_by_pairing": sorted({k for pair in pares for row in pair for k in row}),
}
(REPRO / "pcap_pair_probe_R2.json").write_text(json.dumps(artifact, indent=2) + "\n")
assert qa_t["frames_openflow_kept"] == 102, qa_t
assert len(pares) == 50, qa
assert qa.unmatched == [] and qa.ambiguous == 0 and qa.out_of_order == 0, qa
assert artifact["of_frames_without_decode_as"] == 0, artifact
print("VEREDICTO R2: cadena tshark->of_events->pairing confirmada (50/50) y Diff 2 necesario")
