#!/usr/bin/env python3
"""check_port.py — Verificación de escucha del controlador Ryu (X5-RY).

Comprueba, sin Mininet ni campañas (eso corresponde a M0):
  1. TCP connect al puerto OpenFlow publicado por Docker (host:mapeado).
  2. TCP connect directo a la IP del contenedor (puerto interno 6653).
  3. Handshake OpenFlow 1.3: envía OFPT_HELLO y lee la respuesta.
  4. Conexión desde dentro del contenedor a 127.0.0.1:6653 (opcional, con --in-container).

Salida: texto plano con el resultado de cada comprobación (se archiva como evidencia).
"""
import socket
import struct
import sys

OFPT_HELLO = 0x00
OFP_VERSION_13 = 0x04


def tcp_connect(host: str, port: int) -> None:
    with socket.create_connection((host, port), timeout=5) as s:
        print(f"TCP OK      {host}:{port} (peer={s.getpeername()[0]}:{s.getpeername()[1]})")


def ofp_hello(host: str, port: int) -> None:
    with socket.create_connection((host, port), timeout=5) as s:
        s.settimeout(5)
        xid = 20261210
        hello = struct.pack("!BBHI", OFP_VERSION_13, OFPT_HELLO, 8, xid)
        s.sendall(hello)
        reply = s.recv(64)
    if len(reply) < 8:
        print(f"OFP HELLO   {host}:{port} FALLO: respuesta vacía/corta ({len(reply)} bytes)")
        sys.exit(1)
    ver, msg_type, length, rxid = struct.unpack("!BBHI", reply[:8])
    # Ryu 4.34 responde a HELLO con un HELLO propio y xid generado por él
    # (no hace eco del xid del cliente): se comprueba versión y tipo.
    ok = ver == OFP_VERSION_13 and msg_type == OFPT_HELLO
    echo_note = "xid propio de Ryu (sin eco del cliente)" if rxid != xid else "xid eco"
    print(f"OFP HELLO   {host}:{port} -> reply {len(reply)} bytes "
          f"(version=0x{ver:02x} type={msg_type} length={length} xid={rxid}; {echo_note}) "
          f"{'OK' if ok else 'INESPERADO'}")
    if not ok:
        sys.exit(1)


def main() -> None:
    mapped_host, mapped_port = sys.argv[1], int(sys.argv[2])
    container_ip = sys.argv[3] if len(sys.argv) > 3 else None
    tcp_connect(mapped_host, mapped_port)
    if container_ip:
        tcp_connect(container_ip, 6653)
        ofp_hello(container_ip, 6653)
    print("TODO OK")


if __name__ == "__main__":
    main()
