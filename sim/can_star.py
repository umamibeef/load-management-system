#!/usr/bin/env python3
"""CAN with one cable from the base unit to each box (a star), or any branching. Run: python3 can_star.py   (needs ngspice, about 20 s)
How long after a bit changes does every unit read it correctly, echoes included? That sets the fastest speed that works.
Two 120 ohm resistors sit side by side at the base unit (60 ohm). Each box has 120 ohm in series with 4.7 nF, which absorbs echoes and draws nothing once the voltage is steady.
ASSUMED: cable 120 ohm, 5 ns/m and no loss, which makes echoes last longer than in a real cable. Each unit adds 300 pF across the pair: two surge clamps of 390 pF to GND in series, plus the chip and connector.
Driver: 2.2 V behind 20 ohm when dominant, off when recessive, 50 ns edges. A receiver reads dominant above 0.9 V and recessive below 0.5 V (ISO 11898-2)."""
import itertools, os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
def settle(cables, talker, rt=60, cap=4.7e-9, rs=120, plain=(), boxes=None):
    """cables: (from node, to node, metres). Node 0 is the base unit. plain: nodes with an ordinary 120 ohm resistor. boxes: nodes with a box, if they are not simply the cable ends. Returns the time in us until every unit reads each edge right, and the lowest dominant level"""
    n = max(max(a, b) for a, b, _ in cables)+1; T = 40e-6; far = sum(l for *_, l in cables)*5e-9
    s = "* CAN\n"+"".join(f"T{i} n{a} 0 n{b} 0 Z0=120 TD={l*5e-9:.4g}\n" for i, (a, b, l) in enumerate(cables))+f"Rt n0 0 {rt}\n"+"".join(f"C{i} n{i} 0 300p\nRl{i} n{i} 0 30k\n" for i in range(n))
    if cap: s += "".join(f"Ra{i} n{i} a{i} {rs}\nCa{i} a{i} 0 {cap}\n" for i in (boxes or [i for i in range(1, n) if sum(i in q[:2] for q in cables) == 1]))   # in each box, at the end of its cable
    s += "".join(f"Rp{i} n{i} 0 120\n" for i in plain)
    s += f"Vd d 0 2.2\nS1 d e c 0 sw\nRd e n{talker} 20\nVc c 0 PULSE(0 1 1u 50n 50n {T:g} 1)\n.model sw SW(VT=.5 VH=.3 RON=.1 ROFF=1e7)\n"
    with tempfile.TemporaryDirectory() as d:
        s += f".tran 10n {2*T+1e-6:g} 0 10n\n.control\nset wr_vecnames\nset wr_singlescale\nrun\nwrdata {d}/w "+" ".join(f"n{i}" for i in range(n))+"\n.endc\n.end\n"
        open(d+"/a.cir", "w").write(s); subprocess.run(["ngspice", "-b", d+"/a.cir"], capture_output=True); W = [list(map(float, l.split())) for l in open(d+"/w").readlines()[1:]]
    up = max((r[0]-1e-6 for r in W if 1e-6 < r[0] < 1e-6+T and min(r[1:]) < .9), default=0); dn = max((r[0]-1e-6-T for r in W if r[0] > 1e-6+T and max(r[1:]) > .5), default=0)
    return up*1e6, dn*1e6, min(min(r[1:]) for r in W if T*.95 < r[0] < T)
random.seed(1); star = lambda *L: [(0, i+1, l) for i, l in enumerate(L)]
CASES = [("1 box, 100 m", star(100)), ("2 boxes, 100 m and 100 m", star(100, 100)), ("4 boxes, 100 m each", star(100, 100, 100, 100)), ("4 boxes, 10, 30, 60 and 100 m", star(10, 30, 60, 100)), ("4 boxes, 5, 5, 5 and 100 m", star(5, 5, 5, 100)),
         ("4 boxes, 25 m each", star(25, 25, 25, 25)), ("4 boxes, one cable of 50 m that splits into four of 50 m", [(0, 1, 50)]+[(1, i, 50) for i in range(2, 6)]), ("8 boxes, 100 m each", star(*[100]*8))]
CASES += [(f"{len(L)} boxes, "+", ".join(map(str, L))+" m", star(*L)) for L in ([random.randint(3, 100) for _ in range(random.choice((3, 4)))] for _ in range(6))]
BITS = (20, 50, 125, 250)
def verdict(up, dn, c, k):   # a bit is read 80 % of the way through. The sender must also hear itself answered: twice the longest path plus 0.6 us in the two chips
    return max(up, dn)+.6 <= .8*1000/k
line = lambda *L: [(i, i+1, l) for i, l in enumerate(L)]
spurs = lambda run, spur: [(i, i+1, run) for i in range(4)]+[(i, i+4, spur) for i in range(1, 4)]   # the last box ends the line, the others hang off it
# the same four boxes wired in different ways: name, cables, resistors at the base unit, absorbers, boxes with an ordinary resistor
WAYS = [("Line from box to box, 50 m each", line(50, 50, 50, 50), 120, None, (4,)), ("Line with short branches: 50 m between, 2 m branches", spurs(50, 2), 120, None, (4,)), ("Line with long branches: 50 m between, 30 m branches", spurs(50, 30), 120, None, (4,)),
        ("Star, 60 ohm at the base unit only", star(100, 100, 100, 100), 60, None, ()), ("Star, 120 ohm in every box", star(100, 100, 100, 100), 60, None, (1, 2, 3, 4)), ("Star with an echo absorber in every box", star(100, 100, 100, 100), 60, 4.7e-9, ()),
        ("Out and back: one line that visits each box over its own 100 m cable", line(100, 200, 200, 200), 120, None, (4,))]
def ways():
    J = [(w, t) for w in WAYS for t in range(max(max(a, b) for a, b, _ in w[1])+1)]
    with ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda j: settle(j[0][1], j[1], j[0][2], j[0][3], plain=j[0][4]), J))
    for w in WAYS:
        R = [r for j, r in zip(J, res) if j[0] is w]; v = min(r[2] for r in R); u = max(max(r[:2]) for r in R)
        yield w[0], f"{u:.1f}" if u < 39 else "never", f"{v:.2f}", *("ok" if v >= 1.5 and verdict(u, 0, w[1], b) else "no" for b in BITS)   # ISO 11898-2: a driver must reach 1.5 V
if __name__ == "__main__":
    if sys.argv[1:] == ["ways"]:
        for w in ways(): print(" | ".join(w))
        raise SystemExit
    jobs = [(name, c, t) for name, c in CASES for t in sorted({0, max(c, key=lambda q: q[2])[1], min(c, key=lambda q: q[2])[1]})]
    with ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda j: settle(j[1], j[2]), jobs))
    bad = 0; print("cables | longest time to settle, us | lowest dominant level, V | "+" | ".join(f"{b} kbit/s" for b in BITS))
    for name, c in CASES:
        R = [r for j, r in zip(jobs, res) if j[0] == name]; u, d = max(r[0] for r in R), max(r[1] for r in R); ok = [verdict(u, d, c, b) for b in BITS]; bad += not ok[1]
        print(f"{name} | {max(u, d):.1f} | {min(r[2] for r in R):.2f} | "+" | ".join("ok" if x else "too fast" for x in ok))
    print("50 kbit/s: "+("ALL PASS" if not bad else f"{bad} FAILED")); raise SystemExit(bool(bad))
