#!/usr/bin/env python3
"""Sonda OpenFlow 1.3 mínima para la prueba de humo de X5-OD.

Sin Mininet y sin campañas (M0 las serializa): abre un socket TCP al puerto
OpenFlow (6653), envía OFPT_HELLO (OF 1.3, xid=1) y lee la respuesta del
controlador con timeout corto. Registra en JSON:
  - conexión TCP OK/NO,
  - bytes de HELLO recibidos (cabecera OF: version, type=0, length, xid),
  - versión OpenFlow negociable declarada por el controlador.

Uso: python3 of13_hello_probe.py --host 127.0.0.1 --port 6653 --out salida.json
"""
import argparse
import json
import socket
import struct
from datetime import datetime, timezone


def utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=6653)
    ap.add_argument("--timeout", type=float, default=10.0)
    ap.add_argument("--out", default="of13_hello.json")
    args = ap.parse_args()

    result = {
        "timestamp_utc": utc(),
        "host": args.host,
        "port": args.port,
        "tcp_connect": None,
        "hello_sent_hex": None,
        "hello_received_hex": None,
        "of_header_received": None,
        "of_version_received": None,
        "interpretation": None,
    }
    # OFPT_HELLO OF1.3: version=0x04, type=0x00, length=8, xid=1
    hello = struct.pack("!BBHI", 0x04, 0x00, 8, 1)
    result["hello_sent_hex"] = hello.hex()

    try:
        with socket.create_connection((args.host, args.port), timeout=args.timeout) as s:
            result["tcp_connect"] = "OK"
            s.settimeout(args.timeout)
            s.sendall(hello)
            resp = s.recv(1024)
        result["hello_received_hex"] = resp.hex() if resp else None
        if len(resp) >= 8:
            version, msg_type, length, xid = struct.unpack("!BBHI", resp[:8])
            result["of_header_received"] = {
                "version": version, "type": msg_type, "length": length, "xid": xid,
            }
            result["of_version_received"] = f"0x{version:02x}"
            if msg_type == 0:
                result["interpretation"] = (
                    f"OFPT_HELLO recibido del controlador (OF versión 0x{version:02x}); "
                    "el listener 6653 habla OpenFlow")
            else:
                result["interpretation"] = (
                    f"respuesta no-HELLO (type={msg_type}); revisar manualmente")
        elif resp:
            result["interpretation"] = "respuesta más corta que una cabecera OF"
        else:
            result["interpretation"] = "sin respuesta al HELLO (socket abierto y cerrado)"
    except OSError as exc:
        result["tcp_connect"] = f"FALLO: {exc}"
        result["interpretation"] = "no se pudo conectar al puerto OpenFlow"

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
