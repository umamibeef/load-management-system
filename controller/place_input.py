"""Writes what the placer needs for the controller: parts, pads, fixed places, nets and their weights.  place_input.py <output.txt>
Run with KiCad's own Python after "make_board.py bare". Then build place.cpp and: place <output.txt> <seed> <seconds> > placement.json"""
import sys, pcbnew, route_board as rb
bd = pcbnew.LoadBoard("LS-RU-CTRL.kicad_pcb"); F = {f.GetReference(): f for f in bd.GetFootprints()}; mm = lambda v: v/1e6; W, H = rb.W, rb.H
# plugs, processor, what a person presses or looks at, and the parts under the hand-drawn copper: USB, trunk power and the 3.3 V converter
FIXED = set("J1 J2 J3 J4 J5 J7 U1 S1 S2 LED1 LED2 LED3 D6 D8 R8 R9 F1 F2 D1 D2 D3 D4 D7 C1 C2 C3 C4 C7 C8 C9 C10 L1 U2 R2 R3 R4".split())
ROW = {"ROWS": [r for i in range(4) for r in (f"R{72+4*i}", f"U{11+i}", f"R{73+4*i}", f"R{75+4*i}", f"C{26+i}", f"R{74+4*i}", f"LED{4+i}")]}      # the four button inputs move as one block, so they stay alike and evenly spaced
inrow = {r for v in ROW.values() for r in v}
EXTRA = {"U5": .6, "U4": .5, "Q1": .4, "U1": .8, "J2": .5}      # room for tracks; the rest get 0.14
NET = {"GND": 0, "+3V3": .15, "+24V": .6, "MASTER": 1.5, "IN_COM": 1, "CANH": 3, "CANL": 3, "Net-(U5A-Cext)": 3, "Net-(U5A-RCext)": 3, "Net-(U5B-Cext)": 3, "Net-(U5B-RCext)": 3, "WD_OK": 1.5, "MASTER_SENSE": 1.5, "Net-(R19-Pad2)": 1.5, "Net-(C32-Pad2)": 2, "EN": 1.5, "LID_3V3": 1, "SDA": 1.2, "SCL": 1.2}
PAIR = [("C12", 1, "U1", 2, 5), ("C11", 1, "U1", 2, 3), ("C13", 1, "U1", 3, 2), ("C15", 1, "U4", 3, 5), ("C14", 1, "U4", 3, 2), ("C21", 1, "U5", 16, 5), ("C31", 1, "D10", 5, 2), ("D10", 1, "J4", 3, 2), ("D10", 3, "J4", 4, 2), ("D5", 1, "J1", 4, 4), ("D9", 1, "J1", 5, 4),
    ("C16", 1, "U1", 18, 2), ("C17", 1, "U1", 7, 1), ("C18", 1, "U1", 8, 1), ("C19", 1, "U1", 9, 1), ("C20", 1, "U1", 10, 1), ("R15", 1, "Q1", 3, 1.5), ("D11", 1, "U5", 16, 1)]
TWIN = [(f"R{a}", f"R{a+1}") for a in (21, 22, 23, 25, 26, 27, 10, 11, 53, 90)] + [(f"C{a}", f"C{a+1}") for a in (17, 18, 19)] + [("C5", "C6"), ("D5", "D9")]
short = lambda n: n.split("/")[-1]; nets = sorted({p.GetNetname() for f in F.values() for p in f.Pads()} - {""}); o = open(sys.argv[1], "w"); names = sorted((set(F)-inrow) | set(ROW)); ix = {r: i for i, r in enumerate(names)}
def court(f): f.BuildCourtyardCaches(); b = f.GetCourtyard(pcbnew.F_CrtYd).BBox(); return [mm(v) for v in (b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom())]
def pads(f, x=0, y=0): return [(nets.index(p.GetNetname()) if p.GetNetname() else -1, mm(p.GetPosition().x)-x, mm(p.GetPosition().y)-y) for p in f.Pads()]
print(len(nets), file=o)
for n in nets: print(short(n).replace(" ", "_"), 0 if n.startswith("unconnected") else NET.get(short(n), 1), file=o)
print(len(names), file=o)
for r in names:
    if r in ROW:
        L = [F[q] for q in ROW[r]]; B = [court(f) for f in L]; x, y = min(b[0] for b in B), mm(L[1].GetPosition().y); P = [q for f in L for q in pads(f, x, y)]
        print(r, 0, x, y, 0, len(P), file=o)
        for a in range(4):      # it never turns
            print(-2.1, min(b[1] for b in B)-y-.05, max(b[2] for b in B)-x+.05, max(b[3] for b in B)-y+.05, file=o)
            for q in P: print(*q, file=o)
        continue
    f = F[r]; pos, rot = f.GetPosition(), f.GetOrientationDegrees(); x, y, fx = mm(pos.x), mm(pos.y), r in FIXED; print(r, int(fx), x, y, int(rot) % 360, len(f.Pads()), file=o)
    if r == "J2": e = EXTRA[r]; print(W/2-11.2-x-e, 3.75-y-e, W/2+11.2-x+e, 8.15-y+e, file=o); [print(*q, file=o) for q in pads(f, x, y)]; continue      # on the back: only its solder joints are in the way
    for a in ((rot,) if fx else (0, 90, 180, 270)):
        f.SetPosition(pcbnew.VECTOR2I(0, 0)); f.SetOrientationDegrees(a); b = court(f); e = EXTRA.get(r, .14); print(b[0]-e, b[1]-e, b[2]+e, b[3]+e, file=o); [print(*q, file=o) for q in pads(f)]
def pad(r, n): return next(i for i, p in enumerate(F[r].Pads()) if p.GetNumber() == str(n))
print(len(PAIR), file=o); [print(ix[a], pad(a, m), ix[b], pad(b, n), w, file=o) for a, m, b, n, w in PAIR]
print(len(TWIN), file=o); [print(ix[a], ix[b], file=o) for a, b in TWIN]
IN = [(11.86, 1.16, W-11.86, H-1.16)]
OUT = [(8.8, 40, 12.6, 58), (15.9, 1.5, 19.7, 5.7), (49, 0, 55, 7.5), (60.5, 32.7, 74, 36.5), (53.5, 34.6, 60.5, 36.5), (9, 36.8, 26, 38.7)]      # words beside the plugs and lights, the space around the antenna
for t in list(bd.GetTracks()): bd.Delete(t)
for z in list(bd.Zones()): bd.Delete(z)
rb.apply(bd, auto=False, final=False)
for t in bd.GetTracks():
    if t.IsOnLayer(rb.F) and t.GetNetname().split("/")[-1] != "GND" or t.GetClass() == "PCB_VIA": b = t.GetBoundingBox(); OUT.append(tuple(round(v, 2) for v in (mm(b.GetLeft())-.2, mm(b.GetTop())-.2, mm(b.GetRight())+.2, mm(b.GetBottom())+.2)))
for net, layer, pts, pri in rb.POURS:      # copper areas, cut into strips
    y = min(p[1] for p in pts)
    while y < max(p[1] for p in pts):
        X = [a[0]+(b[0]-a[0])*(v-a[1])/(b[1]-a[1]) for v in (y, y+.5, y+1) for a, b in zip(pts, pts[1:]+pts[:1]) if min(a[1], b[1]) <= v <= max(a[1], b[1]) and a[1] != b[1]]
        if X: OUT.append((round(min(X)-.2, 2), round(y-.2, 2), round(max(X)+.2, 2), round(y+1.2, 2)))
        y += 1
for L in (IN, OUT):
    print(len(L), file=o); [print(*q, file=o) for q in L]
