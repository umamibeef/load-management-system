"""A pretend SolarEdge inverter for inverter.sh. It takes one connection at a time, as the real one does. Its manners change with each connection."""
import socket, struct, sys, time
s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("127.0.0.1", 0)); s.listen(1); print(s.getsockname()[1], flush=True)
def whole(c, n):
    b = b""
    while len(b) < n:
        d = c.recv(n-len(b))
        if not d: raise ConnectionError
        b += d
    return b
for turn, way in enumerate(("good", "pieces", "refuses", "silent", "hangs up", "rubbish", "good")):
    c, _ = s.accept(); count = 0
    try:
        while True:
            q = whole(c, 12); i, p, n, unit, fn, at, many = struct.unpack(">HHHBBHH", q); count += 1
            assert (p, n, unit, fn) == (0, 6, 1, 3), q   # anything but a read is a mistake
            if way == "silent": continue
            if way == "hangs up" and count > 2: break
            r = [0]*many
            if at == 40069: r[0], r[14], r[15] = 102, 4321, 0
            elif at == 57732: r = list(struct.unpack(">HH", struct.pack(">f", 64.0)))[::-1]
            else: assert at == 40113, at
            a = struct.pack(">HHHBBB", i, 0, 3+2*many, unit, 3, 2*many)+struct.pack(f">{many}H", *r)
            if way == "refuses" and at != 40069: a = struct.pack(">HHHBBB", i, 0, 3, unit, 0x83, 2)
            if way == "rubbish": a = b"HTTP/1.1 400 Bad Request\r\n\r\n"
            for k in range(0, len(a), 5 if way == "pieces" else 999): c.sendall(a[k:k+(5 if way == "pieces" else 999)]); way == "pieces" and time.sleep(.002)
            if count >= 12 and turn < 6: break
    except ConnectionError: pass
    c.close(); print("connection ended:", way, count, file=sys.stderr, flush=True)
