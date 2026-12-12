"""pairing.py — Criterio de emparejamiento PACKET_IN → FLOW_MOD/PACKET_OUT por xid (X4).

NOTA DE ALCANCE (contrato agents/X7/schema_expected.md): «La latencia packet-in→flow-mod la
calcula X7 … X4 NO la pre-calcula». Este módulo NO emite latencias ni agregados: solo devuelve
los pares (fila PACKET_IN, fila FLOW_MOD) y contadores de QA para el validation_report de X4,
y documenta el criterio:

- Clave de emparejamiento: el `xid` de OpenFlow dentro de la MISMA corrida (run_id).
- Un PACKET_IN se empareja con el primer FLOW_MOD posterior con el mismo xid (los mensajes
  PACKET_OUT con el mismo xid se cuentan como «respuesta alternativa» para QA, no para la
  métrica: el contrato define la latencia solo contra FLOW_MOD).
- PACKET_IN sin respuesta: se cuentan (`unmatched`) y quedan listados por frame_no en el
  resultado; NO se imputan ni descartan — es insumo del validation_report y X7 los reporta
  (schema_expected.md validación 3: «xids repetidos se reportan, no se silencian»).
- xid repetido (dos FLOW_MOD con el mismo xid tras un PACKET_IN): se marca `ambiguous` y el par
  NO se emite.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PairingQA:
    packet_in: int
    flow_mod: int
    packet_out: int
    matched: int
    unmatched: list[int]      # frame_no de PACKET_IN sin FLOW_MOD
    ambiguous: int            # pares descartados por xid repetido
    out_of_order: int         # FLOW_MOD antes del PACKET_IN correspondiente (reloj/marcas)


def pair(events: list[dict]) -> tuple[list[tuple[dict, dict]], PairingQA]:
    """events: filas de of_events.csv (dicts con ts, frame_no, msg_type, xid).

    Devuelve (pares, QA) donde cada par es (packet_in, flow_mod) con la MISMA clave del
    contrato. No calcula latencias (X7 lo hace sobre ts de ambas filas).
    """
    pi = sorted((e for e in events if e["msg_type"] == "PACKET_IN" and e["xid"] != ""),
                key=lambda e: (e["ts"], e["frame_no"]))
    fm: dict[int, list[dict]] = {}
    po_xids: set[int] = set()
    for e in events:
        if e["msg_type"] == "FLOW_MOD" and e["xid"] != "":
            fm.setdefault(e["xid"], []).append(e)
        elif e["msg_type"] == "PACKET_OUT" and e["xid"] != "":
            po_xids.add(e["xid"])

    pares: list[tuple[dict, dict]] = []
    unmatched: list[int] = []
    ambiguous = out_of_order = 0
    used_fm: set[int] = set()          # id() de la fila FLOW_MOD ya usada

    for p in pi:
        cands = [f for f in fm.get(p["xid"], []) if id(f) not in used_fm]
        if not cands:
            unmatched.append(p["frame_no"])
            continue
        after = [f for f in cands if (f["ts"], f["frame_no"]) >= (p["ts"], p["frame_no"])]
        if len(after) != len(cands):
            out_of_order += len(cands) - len(after)
        if not after:
            unmatched.append(p["frame_no"])
            continue
        if len(after) > 1:
            ambiguous += 1             # xid repetido: se reporta (validación 3 del contrato)
            continue
        f = after[0]
        used_fm.add(id(f))
        pares.append((p, f))

    qa = PairingQA(packet_in=len(pi), flow_mod=sum(len(v) for v in fm.values()),
                   packet_out=len(po_xids), matched=len(pares), unmatched=unmatched,
                   ambiguous=ambiguous, out_of_order=out_of_order)
    return pares, qa
