#!/usr/bin/env python3
"""CAN with the boxes wired in any layout: a star, a chain through tees, or a mix. Run: python3 can_layouts.py   (about 20 s. "check" compares the method with ngspice)
Same circuit and assumptions as can_star.py, but every box has its echo absorber wherever it sits, not only at the end of a cable. A cable is a pure delay (Bergeron's method), which is exact when it has no loss."""
import random, sys
from concurrent.futures import ProcessPoolExecutor
DT, Z, T, BITS = 2.5e-9, 120, 40e-6, (20, 50, 125, 250)
def settle(cables, talker, boxes):
    """cables: (from node, to node, whole metres). Node 0 is the base unit. boxes: nodes with a box plugged in. Any other node is a split or a bare cable end.
    Returns the time in us until every unit reads each edge right, and the lowest dominant level"""
    n = max(max(c[:2]) for c in cables)+1; units = [0, *boxes]
    lines = [(a, b, [0.]*round(l*5e-9/DT), [0.]*round(l*5e-9/DT)) for a, b, l in cables]   # the waves on their way from a to b, and from b to a
    C = [(300e-12 if i in units else 3e-12)/DT for i in range(n)]; rc = [1/(120+DT/4.7e-9) if i in boxes else 0 for i in range(n)]
    G = [C[i]+rc[i]+(1/30e3 if i in units else 0)+(1/60 if i == 0 else 0)+sum((a == i)+(b == i) for a, b, _ in cables)/Z for i in range(n)]
    v, q = [0.]*n, [0.]*n; up = dn = 0; low = 9
    for k in range(int((2*T+1e-6)/DT)):
        t = k*DT-1e-6; on = min(max(t/50e-9, 0), 1)-min(max((t-T)/50e-9, 0), 1); I = [C[i]*v[i]+rc[i]*q[i] for i in range(n)]
        for a, b, ab, ba in lines: j = k % len(ab); I[b] += 2*ab[j]/Z; I[a] += 2*ba[j]/Z
        v = [(I[i]+(.11*on if i == talker else 0))/(G[i]+(.05*on if i == talker else 0)) for i in range(n)]   # driver: 2.2 V behind 20 ohm
        for a, b, ab, ba in lines: j = k % len(ab); ab[j], ba[j] = v[a]-ba[j], v[b]-ab[j]
        for i in boxes: q[i] += rc[i]*(v[i]-q[i])*DT/4.7e-9
        r = [v[i] for i in units]
        if 0 < t < T:
            if min(r) < .9: up = t
            if t > .95*T: low = min(low, min(r))
        elif t > T and max(r) > .5: dn = t-T
    return max(up, dn)*1e6, low
def job(j): return settle(*j)
def run(cases):
    """cases: (name, cables, boxes). Every unit takes its turn to send"""
    J = [(c, t, b) for _, c, b in cases for t in (0, *b)]
    with ProcessPoolExecutor(8) as ex: R = iter(list(ex.map(job, J, chunksize=4)))
    for name, c, b in cases: r = [next(R) for _ in (0, *b)]; yield name, max(x[0] for x in r), min(x[1] for x in r)
ok = lambda u, v, k: v >= 1.5 and u+.6 <= .8*1000/k   # as in can_star.py
def far(cables):
    d = {0: 0}
    for a, b, l in cables: d[b] = d[a]+l
    return max(d.values())
chain = lambda *L: [(i, i+1, l) for i, l in enumerate(L)]
star = lambda *L: [(0, i+1, l) for i, l in enumerate(L)]
B = (1, 2, 3, 4)
LAYOUTS = [("Star, 100 m each", star(100, 100, 100, 100), B), ("Chain, 25 m between boxes", chain(25, 25, 25, 25), B), ("Chain of four close together, 97 m away", chain(97, 1, 1, 1), B),
    ("Two chains of two, 50 m and 50 m", [(0, 1, 50), (1, 2, 50), (0, 3, 50), (3, 4, 50)], B), ("Chain of three and one alone, all 100 m out", [(0, 1, 40), (1, 2, 30), (2, 3, 30), (0, 4, 100)], B),
    ("One cable that splits into four, 50 m and 50 m", [(0, 5, 50)]+[(5, i, 50) for i in B], B), ("Tees with 30 m branches, 20 m apart", [(0, 5, 20), (5, 6, 20), (6, 7, 20), (5, 1, 30), (6, 2, 30), (7, 3, 30), (7, 4, 30)], B)]
BARE = [("Star, 100 m each, one box unplugged", star(100, 100, 100, 100), (1, 2, 3)), ("Star, 100 m each, three boxes unplugged", star(100, 100, 100, 100), (1,)), ("Two boxes on 100 m, one unplugged", star(100, 100), (1,)),
    ("Two boxes on 30 m, one unplugged", star(30, 30), (1,)), ("Chain, 25 m between boxes, the last one unplugged", chain(25, 25, 25, 25), (1, 2, 3)), ("Chain, 25 m between boxes, one in the middle unplugged at its tee", chain(25, 25, 25, 25), (1, 3, 4))]
def mixes(count):
    """Any layout of two to four boxes, with splits on the way, and no box more than 100 m of cable from the base unit"""
    random.seed(7); out = []
    while len(out) < count:
        nb = random.randint(2, 4); d = {0: 0}; c = []; order = list(range(1, nb+random.choice((0, 0, 1, 2))+1)); nodes = len(order)
        box = random.sample(order, nb)
        for i in order: p = random.choice([x for x in d if d[x] < 100]); l = random.choice((1, random.randint(1, 100-d[p]), 100-d[p])); d[i] = d[p]+l; c.append((p, i, l))
        if all(i in box or any(a == i for a, *_ in c) for i in order): out.append((f"Mix {len(out)+1}", c, tuple(sorted(box))))
    return out
if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        import can_star as s; from concurrent.futures import ThreadPoolExecutor
        ends = lambda c: tuple(i for i in range(1, max(x[1] for x in c)+1) if sum(i in x[:2] for x in c) == 1)
        C = [(c, ends(c)) for _, c in s.CASES]+[(c, b) for _, c, b in LAYOUTS if ends(c) != b]; J = [(c, t, b) for c, b in C if min(x[2] for x in c) >= 20 for t in (0, b[-1])]   # short cables take ngspice minutes
        with ThreadPoolExecutor(8) as ex: A = list(ex.map(lambda j: s.settle(j[0], j[1], boxes=j[2]), J))
        with ProcessPoolExecutor(8) as ex: D = list(ex.map(job, J))
        w = [(abs(max(a[:2])-d[0]), abs(a[2]-d[1])) for a, d in zip(A, D)]; print(f"{len(J)} runs against ngspice: largest difference {max(x[0] for x in w):.2f} us, {max(x[1] for x in w):.3f} V"); raise SystemExit
    M = mixes(40); R = list(run(LAYOUTS+M+BARE)); k = len(LAYOUTS)
    show = lambda n, u, v: print(f"{n} | "+(f"{u:.1f}" if u < 39 else "never")+f" | {v:.2f} | "+" | ".join("ok" if ok(u, v, b) else "no" for b in BITS))
    print("layout | longest time to settle, us | lowest dominant level, V | "+" | ".join(f"{b} kbit/s" for b in BITS))
    for r in R[:k]: show(*r)
    m = R[k:-len(BARE)]; show(f"{len(m)} random mixes, the worst of them", max(r[1] for r in m), min(r[2] for r in m))
    print("with a bare cable end:"); [show(*r) for r in R[-len(BARE):]]
    bad = [r[0] for r in R[:-len(BARE)] if not ok(r[1], r[2], 50)]; print("50 kbit/s: "+("ALL PASS" if not bad else "FAILED: "+", ".join(bad))); raise SystemExit(bool(bad))
