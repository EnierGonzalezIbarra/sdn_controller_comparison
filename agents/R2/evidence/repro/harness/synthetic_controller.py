"""synthetic_controller.py — Controlador OpenFlow 1.3 sintético con retardo conocido (X4).

La validación del arnés (plan v2, X4 «Validación») exige un controlador que responde con un
retardo CONOCIDO: el arnés debe recuperar ese retardo y reportar el error de medición con IC.

Protocolo real OF1.3 sobre TCP (cabeceras de 8 bytes), suficiente para el handshake
HELLO/FEATURES y el par PACKET_IN→FLOW_MOD por xid, de modo que en el testbed la misma
validación puede capturarse con tshark (RB-05) y en cualquier máquina con Python puro.

Uso:  python3 synthetic_controller.py --port 6653 --delay-ms 50 --jitter-ms 5 --seed 20261210
"""
from __future__ import annotations

import argparse
import socket
import socketserver
import struct
import threading
import time

OFPT_HELLO, OFPT_ERROR, OFPT_FEATURES_REPLY, OFPT_PACKET_IN, OFPT_PACKET_OUT, OFPT_FLOW_MOD = \
    0, 1, 6, 10, 13, 14
OPENFLOW13 = 0x04


def header(msg_type: int, length: int, xid: int) -> bytes:
    return struct.pack("!BBHI", OPENFLOW13, msg_type, length, xid)


def empty_oxm_match() -> bytes:
    """Match vacío OF1.3: OXM header (class=0, field=0, length=8) + 8 bytes a cero... no:
    el match vacío estándar es type=1(OXM), len=8, y 8 bytes de payload nulo (padded).
    """
    return struct.pack("!HH", 1, 8) + b"\x00" * 8


def build_hello(xid: int) -> bytes:
    return header(OFPT_HELLO, 8, xid)


def build_features_reply(xid: int, dp_id: int = 1) -> bytes:
    body = struct.pack("!QBB", dp_id, 0, 0) + b"\x00" * 40   # features + puertos mínimos
    return header(OFPT_FEATURES_REPLY, 8 + len(body), xid) + body


def build_flow_mod(xid: int) -> bytes:
    body = (struct.pack("!QQ", 0, 0)          # cookie, cookie_mask
            + struct.pack("!B", 0)            # table_id
            + struct.pack("!H", 0)            # command = OFPFC_ADD
            + struct.pack("!HHH", 0, 0, 1)    # idle, hard, priority=1
            + struct.pack("!III", 0xFFFFFFFF, 0, 0)  # buffer_id=NONE, out_port, out_group
            + struct.pack("!I", 0)            # flags
            + empty_oxm_match()
            + struct.pack("!HH", 0, 0))       # instructions vacías (type, len)
    return header(OFPT_FLOW_MOD, 8 + len(body), xid) + body


def parse_stream(buf: bytes) -> list[tuple[int, int, bytes]]:
    """Extrae mensajes OF completos (type, xid, payload) de un búfer TCP."""
    msgs, off = [], 0
    while len(buf) - off >= 8:
        ver, mtype, length, xid = struct.unpack("!BBHI", buf[off:off + 8])
        if length < 8 or len(buf) - off < length:
            break
        msgs.append((mtype, xid, buf[off + 8:off + length]))
        off += length
    return msgs, buf[off:] if False else buf[off:]  # noqa: kept simple


class SyntheticController:
    """Por conexión: HELLO, FEATURES_REPLY, y FLOW_MOD tras un retardo determinista."""

    def __init__(self, delay_ms: float, jitter_ms: float, seed: int) -> None:
        import random
        self.rng = random.Random(seed)      # semilla documentada: reproducible
        self.delay_ms, self.jitter_ms = delay_ms, jitter_ms
        self.sent: list[float] = []          # retardo aplicado por respuesta (verdad de referencia)

    def _next_delay_s(self) -> float:
        d = self.delay_ms + (self.rng.uniform(0, self.jitter_ms) if self.jitter_ms else 0.0)
        self.sent.append(d)
        return d / 1000.0

    def handle(self, sock: socket.socket) -> None:
        buf = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                return
            buf += chunk
            msgs, buf = parse_stream(buf)
            for mtype, xid, _payload in msgs:
                if mtype == OFPT_HELLO:
                    sock.sendall(build_hello(xid))
                elif mtype == 5:            # FEATURES_REQUEST
                    sock.sendall(build_features_reply(xid))
                elif mtype == OFPT_PACKET_IN:
                    time.sleep(self._next_delay_s())
                    sock.sendall(build_flow_mod(xid))


class ThreadedHandler(socketserver.BaseRequestHandler):
    def handle(self) -> None:
        self.server.controller.handle(self.request)


class ThreadedServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def serve(port: int, delay_ms: float, jitter_ms: float, seed: int) -> ThreadedServer:
    ctrl = SyntheticController(delay_ms, jitter_ms, seed)
    srv = ThreadedServer(("127.0.0.1", port), ThreadedHandler)
    srv.controller = ctrl
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=6653)
    ap.add_argument("--delay-ms", type=float, default=50.0)
    ap.add_argument("--jitter-ms", type=float, default=5.0)
    ap.add_argument("--seed", type=int, default=20261210)
    args = ap.parse_args()
    srv = serve(args.port, args.delay_ms, args.jitter_ms, args.seed)
    print(f"sintético en 127.0.0.1:{args.port} retardo={args.delay_ms}ms ±{args.jitter_ms}ms seed={args.seed}")
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        srv.shutdown()
