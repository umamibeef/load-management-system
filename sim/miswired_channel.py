#!/usr/bin/env python3
"""Every way to mix up the four wires from the contactor to a switching module. Run: python3 miswired_channel.py
The wires are the interface relay's A1 and A2, and the two ends of the contactor's normally closed feedback contact. They go to COIL (OUT, GND) and FEEDBACK (COM, which is 24 V, and FB).
For each of the 24 orders this works out what the relay and the contactor do with the output off and on, and whether the firmware's wiring check notices.
ASSUMED: the relay's coil side is 24 V, about 9 mA, works from 18.5 V, drops out below 4 V and conducts only from A1 to A2. The contactor follows it at once."""
import itertools
V, RC, RI, RDIV, RLIM, PULL, DROP, ILIM = 24., 2700., 3300., 115e3, 33., 18.5, 4., .030
PLUG = ("OUT", "GND", "COM", "FB"); WIRES = ("relay A1", "relay A2", "contact a", "contact b")
def solve(order, on, closed, prev):
    """order: which plug pin each wire is on. Returns the coil voltage, whether FB reads on, the voltage at OUT, and any short"""
    at = dict(zip(WIRES, order)); short = False
    join = {p: p for p in PLUG}                                     # the feedback contact joins two pins when it is closed
    if closed: a, b = at["contact a"], at["contact b"]; join = {p: (a if p == b else p) for p in PLUG}
    fixed = {}
    for p, v in (("GND", 0.), ("COM", V)):
        n = join[p]
        if n in fixed and fixed[n] != v: short = True; fixed[n] = 0. if "GND" in (p, *[q for q in PLUG if join[q] == n]) else v
        else: fixed[n] = v
    n_ = {join[p] for p in PLUG}; v = {n: fixed.get(n, 12.) for n in n_}
    for _ in range(4000):
        for n in n_-set(fixed):
            g = i = 0.
            if n == join["OUT"]: g += 1/RDIV
            if n == join["OUT"] and on: g += 1/RLIM; i += V/RLIM
            if n == join["FB"]: g += 1/RI
            A, B = join[at["relay A1"]], join[at["relay A2"]]
            if A != B and v[A] > v[B]:
                if n == A: g += 1/RC; i += v[B]/RC
                if n == B: g += 1/RC; i += v[A]/RC
            v[n] = i/g if g else 0.
    if on and join["OUT"] == join["GND"]: short = True
    coil = v[join[at["relay A1"]]]-v[join[at["relay A2"]]]
    return coil, v[join["FB"]] > 8, v[join["OUT"]], short
def settle(order, on):
    pulled = False; seen = []
    for _ in range(8):
        coil, fb, out, short = solve(order, on, not pulled, pulled); now = coil >= PULL or (pulled and coil >= DROP)
        seen.append((pulled, fb, out > 12, short))
        if now == pulled: return pulled, fb, out > 12, any(s[3] for s in seen), False
        pulled = now
    return pulled, fb, out > 12, any(s[3] for s in seen), True       # never settles: the contactor chatters
bad = 0; n = dict(ok=0, caught=0, missed=0)
print(f"{'OUT':10s} {'GND':10s} {'COM':10s} {'FB':10s} | output off                | output on                 | wiring check")
for order in itertools.permutations(PLUG):
    inv = {p: w for w, p in zip(WIRES, order)}; r = [settle(order, on) for on in (False, True)]
    good = [(False, True, False, False, False), (True, False, True, False, False)]
    # the check, before a channel is accepted: off reads FB on and OUT low; on reads FB off and OUT high, with no short and no chatter
    sees = lambda s: (s[1], s[2], s[3], s[4]); passes = all(sees(a) == sees(b) for a, b in zip(r, good)); works = r == good
    say = lambda s: ("contactor chatters" if s[4] else "contactor "+("CLOSED" if s[0] else "open  "))+(", short" if s[3] else "")
    v = "ok" if works else "MISSED" if passes else "caught"; n[v.lower()] += 1; bad += v == "MISSED"
    print(f"{inv['OUT']:10s} {inv['GND']:10s} {inv['COM']:10s} {inv['FB']:10s} | {say(r[0]):25s} | {say(r[1]):25s} | {v}" + ("  <- energises with the output off" if r[0][0] or r[0][4] else ""))
print(f"{n['ok']} work, {n['caught']} are caught, {n['missed']} are missed"); raise SystemExit(bool(bad))
