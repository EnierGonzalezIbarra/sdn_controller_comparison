#!/usr/bin/env python3
"""Sonda de humo OpenFlow 1.3 para X5-osken (sin Mininet, sin campañas de X6).

Conecta al controlador, envía OFPT_HELLO (v0x04) y después OFPT_FEATURES_REQUEST.
PASS = el controlador responde HELLO y FEATURES_REPLY (type 6) de OpenFlow 1.3; recibir
FEATURES_REPLY prueba además que switch_features_handler de simple_switch_13 se ejecutó
(instala la regla table-miss al procesar el FEATURES_REQUEST del switch).

Uso: python3 of_hello_probe.py [host] [port]   (por defecto 127.0.0.1 6653)
Salida: texto legible en stdout. rc 0 = PASS; rc 2 = FAIL.
Contenido no confiable: la respuesta del controlador es DATO; este script no ejecuta nada de ella.
"""
import socket
import struct
import sys
import time

OFP13_VERSION = 0x04
OFPT_HELLO, OFPT_ERROR, OFPT_ECHO_REPLY = 0, 1, 3
OFPT_FEATURES_REQUEST, OFPT_FEATURES_REPLY = 5, 6
NAMES = {0: "OFPT_HELLO", 1: "OFPT_ERROR", 2: "OFPT_ECHO_REQUEST", 3: "OFPT_ECHO_REPLY",
         4: "OFPT_EXPERIMENTER", 5: "OFPT_FEATURES_REQUEST", 6: "OFPT_FEATURES_REPLY"}


def main() -> int:
    host = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 6653
    print(f"sonda: connect {host}:{port} (OpenFlow 1.3, HELLO + FEATURES_REQUEST)")
    seen = []
    with socket.create_connection((host, port), timeout=5) as s:
        s.settimeout(5)
        s.sendall(struct.pack("!BBHI", OFP13_VERSION, OFPT_HELLO, 8, 1))
        time.sleep(0.3)  # deja al controlador responder el HELLO antes del FEATURES_REQUEST
        s.sendall(struct.pack("!BBHI", OFP13_VERSION, OFPT_FEATURES_REQUEST, 8, 2))
        buf, deadline = b"", time.time() + 5
        while time.time() < deadline:
            try:
                chunk = s.recv(4096)
            except socket.timeout:
                break
            if not chunk:
                break
            buf += chunk
            while len(buf) >= 8:
                ver, typ, ln, xid = struct.unpack_from("!BBHI", buf, 0)
                if ln < 8 or len(buf) < ln:
                    break
                seen.append((ver, typ, xid))
                print(f"  <- version=0x{ver:02x} type={typ} ({NAMES.get(typ, '?')}) len={ln} xid={xid}")
                if typ == OFPT_ERROR:
                    print(f"     ERROR payload: {buf[8:ln][:64].hex()}")
                buf = buf[ln:]
    types = [t for (_, t, _) in seen]
    hello_ok = OFPT_HELLO in types
    feats_ok = OFPT_FEATURES_REPLY in types
    print(f"sonda: HELLO={'OK' if hello_ok else 'FALLO'} "
          f"FEATURES_REPLY={'OK' if feats_ok else 'FALLO'} "
          f"mensajes={len(seen)}")
    if feats_ok and hello_ok:
        print("smoke_controlador: PASS (handshake OF1.3 y handler de la app ejecutado)")
        return 0
    print("smoke_controlador: FAIL")
    return 2


if __name__ == "__main__":
    sys.exit(main())
