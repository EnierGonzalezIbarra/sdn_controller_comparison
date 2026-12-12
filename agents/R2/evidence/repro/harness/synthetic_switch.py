"""synthetic_switch.py — Switch sintético (compañero del controlador sintético, X4).

Se conecta al controlador bajo prueba, hace el handshake OF1.3 y envía N PACKET_IN con xid
distintos, registrando por cada uno t_send (cliente) y t_recv del FLOW_MOD con el mismo xid.
Produce exactamente las filas de of_events.csv (tabla 3 del contrato) para el experimento de
validación: en el testbed real estas filas saldrían de tshark (RB-05 §2), no del cliente.
"""
from __future__ import annotations

import socket
import struct
import time

from schema import epoch_to_iso
from synthetic_controller import OFPT_HELLO, OFPT_PACKET_IN, build_hello, header


def build_packet_in(xid: int, data: bytes = b"\xde\xad\xbe\xef" * 2) -> bytes:
    fixed = (struct.pack("!IHBB", 0xFFFFFF, len(data), 1, 0)   # buffer_id, total_len, reason, table_id
             + struct.pack("!Q", 0)                             # cookie
             + struct.pack("!HH", 1, 8) + b"\x00" * 8           # match vacío OXM
             + data)
    return header(OFPT_PACKET_IN, 8 + len(fixed), xid) + fixed


def run(n: int, port: int = 6653, host: str = "127.0.0.1", inter_packet_s: float = 0.05):
    """Devuelve (rows_of_events, ground_truth) — filas contrato + pares (xid, t_send, t_recv)."""
    rows, truth = [], []
    with socket.create_connection((host, port), timeout=10) as s:
        s.settimeout(10)
        s.sendall(build_hello(1))
        t = time.time()
        rows.append({"ts": epoch_to_iso(t), "frame_no": 0, "msg_type": "HELLO", "xid": 1, "dp_id": "synthetic"})
        _read_exact(s, 8)                                   # HELLO del controlador
        for i in range(n):
            xid = 1000 + i
            pkt = build_packet_in(xid)
            t_send = time.time()
            s.sendall(pkt)
            rows.append({"ts": epoch_to_iso(t_send), "frame_no": i + 1,
                         "msg_type": "PACKET_IN", "xid": xid, "dp_id": "synthetic"})
            # espera el FLOW_MOD con este xid (reconstruye la longitud de la cabecera primero)
            while True:
                hdr = _read_exact(s, 8)
                ver, mtype, length, rxid = struct.unpack("!BBHI", hdr)
                rest = _read_exact(s, length - 8) if length > 8 else b""
                if mtype == 14 and rxid == xid:
                    t_recv = time.time()
                    rows.append({"ts": epoch_to_iso(t_recv), "frame_no": i + 1,
                                 "msg_type": "FLOW_MOD", "xid": xid, "dp_id": "synthetic"})
                    truth.append({"xid": xid, "t_send": t_send, "t_recv": t_recv})
                    break
            time.sleep(inter_packet_s)
    return rows, truth


def _read_exact(s: socket.socket, n: int) -> bytes:
    buf = b""
    while len(buf) < n:
        chunk = s.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("el controlador cerró la conexión")
        buf += chunk
    return buf
