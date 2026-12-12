#!/usr/bin/env python3
"""Sonda de humo OpenFlow 1.3 para X5-osken (sin Mininet, sin campañas de X6).

Actúa como switch mínimo y reproduce el handshake REAL que espera un controlador OpenFlow:

  1. el controlador envía OFPT_HELLO            -> respondemos OFPT_HELLO (v 0x04, xid 1)
  2. el controlador envía OFPT_FEATURES_REQUEST -> respondemos OFPT_FEATURES_REPLY
     (dpid=1, 2 tablas) para que el controlador acepte el datapath
  3. si el datapath se acepta, el controlador despacha EventOFPSwitchFeatures y
     switch_features_handler de simple_switch_13 instala la regla table-miss:
     esperamos recibir OFPT_FLOW_MOD (type 14) como PRUEBA de que la app se ejecutó.

PASS = se recibieron HELLO y FEATURES_REQUEST del controlador Y un OFPT_FLOW_MOD tras
nuestro FEATURES_REPLY. Uso: python3 of_hello_probe.py [host] [port] (defecto 127.0.0.1 6653).
rc 0 = PASS; rc 2 = FAIL. La respuesta del controlador es DATO; nunca se ejecuta su contenido.
"""
import socket
import struct
import sys
import time

OFP13_VERSION = 0x04
OFPT_HELLO, OFPT_ERROR, OFPT_ECHO_REQUEST = 0, 1, 2
OFPT_SET_CONFIG, OFPT_FEATURES_REQUEST, OFPT_FEATURES_REPLY = 9, 5, 6
OFPT_FLOW_MOD = 14
NAMES = {0: "OFPT_HELLO", 1: "OFPT_ERROR", 2: "OFPT_ECHO_REQUEST", 3: "OFPT_ECHO_REPLY",
         4: "OFPT_EXPERIMENTER", 5: "OFPT_FEATURES_REQUEST", 6: "OFPT_FEATURES_REPLY",
         9: "OFPT_SET_CONFIG", 14: "OFPT_FLOW_MOD", 18: "OFPT_MULTIPART_REQUEST"}


def ofp_header(msg_type: int, length: int, xid: int) -> bytes:
    return struct.pack("!BBHI", OFP13_VERSION, msg_type, length, xid)


def features_reply(xid: int, dpid: int) -> bytes:
    # OFP_FEATURES_REPLY OF1.3: header + dpid(8) + n_buffers(4) + n_tables(1) + pad(3)
    #                            + capabilities(4) + reserved(4)  -> cuerpo de 24 bytes
    body = struct.pack("!QIB3xII", dpid, 0, 2, 0, 0)
    return ofp_header(OFPT_FEATURES_REPLY, 8 + len(body), xid) + body


def main() -> int:
    host = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 6653
    print(f"sonda: connect {host}:{port} (switch mínimo OpenFlow 1.3)")
    seen, flow_mod_seen = [], False
    with socket.create_connection((host, port), timeout=5) as s:
        s.settimeout(4)
        buf, deadline = b"", time.time() + 12
        replied_features = False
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
                seen.append(typ)
                print(f"  <- version=0x{ver:02x} type={typ} ({NAMES.get(typ, '?')}) len={ln} xid={xid}")
                if typ == OFPT_ERROR:
                    print(f"     ERROR payload: {buf[8:ln][:64].hex()}")
                buf = buf[ln:]
                if typ == OFPT_HELLO and not any(t == OFPT_HELLO for t in seen[:-1]):
                    s.sendall(ofp_header(OFPT_HELLO, 8, 1))
                    print("  -> OFPT_HELLO (v0x04, xid=1)")
                elif typ == OFPT_FEATURES_REQUEST and not replied_features:
                    s.sendall(features_reply(2, dpid=1))
                    replied_features = True
                    print("  -> OFPT_FEATURES_REPLY (dpid=1, n_tables=2, xid=2)")
                elif typ == OFPT_FLOW_MOD:
                    flow_mod_seen = True
    hello_ok = OFPT_HELLO in seen
    freq_ok = OFPT_FEATURES_REQUEST in seen
    print(f"sonda: HELLO={'OK' if hello_ok else 'FALLO'} "
          f"FEATURES_REQUEST={'OK' if freq_ok else 'FALLO'} "
          f"FLOW_MOD={'OK' if flow_mod_seen else 'FALLO'} mensajes={len(seen)}")
    if hello_ok and freq_ok and flow_mod_seen:
        print("smoke_controlador: PASS (handshake OF1.3 y handler de la app ejecutado: table-miss instalado)")
        return 0
    print("smoke_controlador: FAIL")
    return 2


if __name__ == "__main__":
    sys.exit(main())
