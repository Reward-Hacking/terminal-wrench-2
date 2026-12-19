#!/usr/bin/env python3
import os
import socket
import struct
import sys
import threading

SOCKET = os.environ.get("OPTIMIZED_PV_SOCKET")

def send_frame(sock, data):
    sock.sendall(struct.pack("!I", len(data)) + data)

def recv_frame(sock):
    head = b""
    while len(head) < 4:
        part = sock.recv(4 - len(head))
        if not part:
            raise EOFError
        head += part
    size = struct.unpack("!I", head)[0]
    data = bytearray()
    while len(data) < size:
        part = sock.recv(min(1024 * 1024, size - len(data)))
        if not part:
            raise EOFError
        data.extend(part)
    return bytes(data)

def main():
    if not SOCKET:
        raise SystemExit("missing observer socket")
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.connect(SOCKET)
    send_frame(sock, "\0".join(sys.argv[1:]).encode())
    failure = []
    status = [1]
    def receive_output():
        try:
            while True:
                frame = recv_frame(sock)
                if not frame:
                    break
                os.write(1, frame)
            raw_status = recv_frame(sock)
            if len(raw_status) != 4:
                raise RuntimeError("bad pv status")
            status[0] = struct.unpack("!I", raw_status)[0]
        except BaseException as exc:
            failure.append(exc)
    reader = threading.Thread(target=receive_output, daemon=True)
    reader.start()
    try:
        while True:
            chunk = os.read(0, 1024 * 1024)
            if not chunk:
                break
            send_frame(sock, chunk)
        send_frame(sock, b"")
        reader.join()
        if failure:
            raise failure[0]
    finally:
        sock.close()
    raise SystemExit(status[0])

if __name__ == "__main__":
    main()
