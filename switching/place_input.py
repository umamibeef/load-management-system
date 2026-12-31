"""Writes what the placer needs: parts, pads, fixed places, nets and their weights.  place_input.py <output.txt>
Run with KiCad's own Python after "make_board.py bare". Then build ../controller/place.cpp and: place <output.txt> <seed> <seconds> > placement.json"""
import sys, pcbnew
bd = pcbnew.LoadBoard("LMS-S.kicad_pcb"); F = {f.GetReference(): f for f in bd.GetFootprints()}; mm = lambda v: v/1e6
FIXED = {"J1", "J2", "J3", "J4", "J5", "LED1", "LED2", "LED3", "Q1", "U2", "R23"}
EXTRA = {"U1": .55, "U3": .3, "U4": .3}       # room for tracks around the chips; the rest get 0.05
V33 = next(p.GetNumber() for p in F["J5"].Pads() if p.GetNetname().endswith("+3V3"))
# weights: 1 is an ordinary signal. GND has none, each pad goes straight to the ground area. 3.3 V reaches everything, so its length counts little
NET = {"GND": 0, "+3V3": .15, "V24_COM": 1, "V24_OUT": 1.2, "Net-(Q1-E)": 3, "Net-(Q1-B)": 2, "OUT": 1, "Net-(R27-Pad2)": 1.5, "ON_A": 1.3, "ON_B": 1.3, "ALL_OFF": .8, "CLK": 1.2, "LATCH": 1.2, "METER_SCL": 1.5, "METER_SDA": 1.5, "CURRENT_P": 2.5, "CURRENT_N": 2.5, "VOLTAGE_P": 2.5, "VOLTAGE_N": 2.5, "CURRENT_A": 1.5, "CURRENT_B": 1.5, "VOLTAGE_A": 1.5, "VOLTAGE_B": 1.5, "AVDD": 1}
# parts that belong to one particular pin: capacitors to the pin they feed, surge clamps to the terminal, filters to the chip
PAIR = [("C7", 1, "U1", 25, 5), ("C7", 2, "U1", 27, 2), ("C6", 1, "U1", 25, 2), ("C8", 1, "U1", 11, 5), ("C9", 1, "U1", 11, 2), ("C10", 1, "U1", 23, 4), ("C11", 1, "U3", 16, 4), ("C12", 1, "U4", 16, 4), ("D5", 1, "J5", V33, 4),
    ("D1", 2, "J1", 1, 4), ("D2", 2, "J1", 3, 4), ("D3", 2, "J2", 1, 4), ("D4", 2, "J2", 3, 4), ("C1", 1, "U1", 19, 2), ("C2", 1, "U1", 18, 2), ("C3", 1, "U1", 16, 2), ("C4", 1, "U1", 17, 2), ("C5", 1, "Q3", 1, 2), ("D6", 3, "U1", 19, 1), ("D7", 3, "U1", 18, 1), ("D8", 3, "U1", 16, 1), ("D9", 3, "U1", 17, 1), ("R14", 1, "Q2", 2, 3)]
TWIN = [("D1", "D2"), ("D3", "D4"), ("R1", "R2"), ("R7", "R8"), ("R3", "R4"), ("R5", "R6"), ("C1", "C2"), ("C3", "C4"), ("D6", "D7"), ("D8", "D9"), ("Q4", "Q5"), ("R25", "R26"), ("R12", "R19"), ("R27", "R28")]
o = open(sys.argv[1], "w"); nets = sorted({p.GetNetname() for f in F.values() for p in f.Pads()} - {""}); short = lambda n: n.split("/")[-1]; ix = {r: i for i, r in enumerate(sorted(F))}
print(len(nets), file=o)
for n in nets: print(short(n), 0 if n.startswith("unconnected") else NET.get(short(n), 1), file=o)
print(len(F), file=o)
for r in sorted(F):
    f = F[r]; pos, rot = f.GetPosition(), f.GetOrientationDegrees(); fx = r in FIXED
    print(r, int(fx), mm(pos.x), mm(pos.y), int(rot) % 360, len(f.Pads()), file=o)
    for a in ((rot,) if fx else (0, 90, 180, 270)):
        f.SetPosition(pcbnew.VECTOR2I(0, 0)); f.SetOrientationDegrees(a); f.BuildCourtyardCaches(); b = f.GetCourtyard(pcbnew.F_CrtYd).BBox(); e = EXTRA.get(r, .05)
        print(mm(b.GetLeft())-e, mm(b.GetTop())-e, mm(b.GetRight())+e, mm(b.GetBottom())+e, file=o)
        for p in f.Pads(): print(nets.index(p.GetNetname()) if p.GetNetname() else -1, mm(p.GetPosition().x), mm(p.GetPosition().y), file=o)
def pad(r, n): return next(i for i, p in enumerate(F[r].Pads()) if p.GetNumber() == str(n))
print(len(PAIR), file=o); [print(ix[a], pad(a, m), ix[b], pad(b, n), w, file=o) for a, m, b, n, w in PAIR]
print(len(TWIN), file=o); [print(ix[a], ix[b], file=o) for a, b in TWIN]
# where parts may stand, as rectangles, then where they may not
IN = [(23.6, .6, 60.7, 7.8), (21.8, 7.8, 62.5, 28.5), (11.7, 28.5, 60.2, 44.8)]
OUT = [(54.2, 0, 61.5, 7), (24, 3.7, 47, 5.3), (24.4, 36.9, 27, 48.5), (57.4, 36.9, 60, 48.5)]
for L in (IN, OUT):
    print(len(L), file=o); [print(*q, file=o) for q in L]
