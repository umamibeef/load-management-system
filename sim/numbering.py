#!/usr/bin/env python3
"""How the metering modules get their numbers, and what happens when one is missing or a contact fails. Run: python3 numbering.py
Each module reads two wires, N0 and N1, from the one before it and sends the next pair on: next N0 = not N1, next N1 = N0. The controller sends 0, 0 to the first.
With nothing connected, a module's own resistors make both wires 0. (An earlier version pulled N1 up. This script showed that a loose contact could then renumber all four modules unnoticed.)
The firmware's rule: with n circuits set up, exactly the modules 0 to n-1 must answer. Otherwise every output stays off and the fault is reported."""
import itertools
CODE = {(0, 0): 0, (1, 0): 1, (1, 1): 2, (0, 1): 3}
def number(slots, fault=None):
    """slots: True where a module is plugged in. fault: (slot, wire, value). Returns the number each fitted module takes, by slot"""
    out = {}; n0, n1 = 0, 0
    for i, fitted in enumerate(slots):
        if not fitted: n0, n1 = 0, 0; continue          # nothing passes an empty slot, so the next module sees its own resistors
        if fault and fault[0] == i:
            if fault[1] == "N0": n0 = fault[2]
            if fault[1] == "N1": n1 = fault[2]
        out[i] = CODE[n0, n1]; a, b = int(not n1), n0
        if fault and fault[0] == i and fault[1] == "next N0": a = fault[2]
        if fault and fault[0] == i and fault[1] == "next N1": b = fault[2]
        n0, n1 = a, b
    return out
def judge(got, n): return "ok" if list(got.values()) == list(range(n)) else "caught" if sorted(set(got.values())) != list(range(n)) else "MISSED"   # ok: numbered 0, 1, 2 in order from the top
bad = 0; rows = []
def row(kind, what, slots, n, fault=None):
    global bad; got = number(slots, fault); v = judge(got, n); bad += v == "MISSED" and kind in ("gap", "missing", "loose contact") or (kind == "normal" and v != "ok"); rows.append((kind, v)); print(f"{kind} | {what} | {n} | {', '.join(f'position {k+1}: {x}' for k, x in got.items()) or 'none'} | {v}")
for n in range(1, 5): row("normal", f"{n} module{'s' if n > 1 else ''}, no gaps", (True,)*n, n)
for slots in itertools.product((True, False), repeat=4):
    n = sum(slots)
    if n and slots != tuple(sorted(slots, reverse=True)): row("gap", "fitted in positions "+", ".join(str(i+1) for i, f in enumerate(slots) if f), slots, n)
for n in range(1, 5):
    for m in range(n): row("missing", f"position {m+1} taken out", tuple(i != m for i in range(n)), n)
    for i in range(n):
        for w in ("N0", "N1"):
            for x, kind in ((0, "loose contact"), (1, "shorted to 3.3 V")):
                if number((True,)*n, (i, w, x)) != number((True,)*n): row(kind, f"position {i+1}, {w}", (True,)*n, n, (i, w, x))
row("too many", "five modules, four set up", (True,)*5, 4)
n = lambda k, v: sum(a in k and b == v for a, b in rows); F = ('gap', 'missing', 'loose contact')
print(f"{n(F, 'caught')} gaps, missing modules and loose contacts are caught, {n(F, 'ok')} change nothing, {n(F, 'MISSED')} are missed"); raise SystemExit(bool(bad))
