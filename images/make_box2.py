#!/usr/bin/env python3
"""Draws two-circuit boxes to scale, with every wire: images/box-two-240.svg (two 240 V circuits),
box-two-120.svg (two 120 V circuits) and box-two-mixed.svg (one of each).
Run: python3 make_box2.py. Each cable is cut once and runs straight through. The 240 V circuits are drawn with a neutral, for a range and a dryer.
Box NBF-32428: 418.8 x 319 x 145.5 mm inside. Steel back plate NBX-32928. Positions are in mm from the top left inside corner.
make_box_3d.py reads the same parts and wires. z is a wire's distance from the back wall in the 3D view."""
import math, os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
KIND = (sys.argv[1:] or ["240"])[0]; V = {"240": (True, True), "120": (False, False), "mixed": (True, False)}[KIND]; VOLT = ["240 V" if v else "120 V" for v in V]  # which half of the box is 240 V
S = 5; OX, OY = 60, 175; o = []; RED, PUR, GRN, SIG, GND_, ORG, BRN, TEA, TEB, NEU = "#d32f2f", "#7b1fa2", "#388e3c", "#0277bd", "#37474f", "#ef6c00", "#8d3b00", "#00897b", "#004d40", "#ffffff"
IW, IH, DEEP = 418.8, 319.0, 145.5; DY, DH = 202, 17
X = lambda x: OX+x*S; Y = lambda y: OY+y*S
tags, dots = [], []; PARTS, WIRES, SCREWS, RINGS, JOINS = [], [], [], [], []
def t(x, y, s, size=16, a="start", w="normal", c="#222", rot=0): o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{a}" font-weight="{w}" fill="{c}"' + (f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else "") + f'>{s}</text>')
def box(x, y, w, h, f, c="#333", e=""): o.append(f'<rect x="{X(x):.1f}" y="{Y(y):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" fill="{f}" stroke="{c}" stroke-width="1.6" {e}/>')
def wire(c, *q, n, z=None, w=3, at=None):
    WIRES.append((c, q, w, n, z)); p = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in q)
    hc, hw = ("#555", 2) if c == NEU else ("#fff", 3)  # white wires get a dark edge
    o.append(f'<polyline points="{p}" fill="none" stroke="{hc}" stroke-width="{w+hw}" stroke-linejoin="round"/><polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
    for p_ in ((at,) if at and not isinstance(at[0], tuple) else at or ()): tags.append((n, c, *p_))
def join(x, y, s):  # 3-way lever connector, wires enter at the top
    JOINS.append((x, y, 18.7, 18.6, s)); box(x, y, 18.7, 18.6, "#ffe0b2", "#e65100"); box(x+1, y+7, 16.7, 8, "#fb8c00", "#e65100"); t(X(x+9.35), Y(y+13.6), s, 22, "middle", "bold", "#fff")
def dot(x, y, c): c = "#555" if c == NEU else c; dots.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="5.5" fill="{c}"/>')
def lv(c, n, src, lane, layer, *dst, z=22, at=()):  # one low-voltage wire: into the duct, along it through the partition, and out on the other side
    y, q = DY+3.2+3.6*lane, 9+4*layer; a = [*src, (src[-1][0], y)]; b = [(dst[0][0], y), *dst]
    wire(c, *a, *b, n=n, z=[q]*(len(a)-1)+[q, q]+[z]*(len(b)-2))
    for p in at: tags.append((n, c, *p))
def duct(x0, x1, mid):  # drawn over the wires inside it, then the mains wires that cross the lid are drawn again
    box(x0, DY, x1-x0, DH, "#b0bec5", "#546e7a", 'fill-opacity="0.72"')
    for i, (c, q, w, n, z) in enumerate(WIRES):
        if n and int(n) >= 9: continue
        for a, b in zip(q, q[1:]):
            lo, hi = min(a[1], b[1]), max(a[1], b[1])
            if hi < DY-1 or lo > DY+DH+1 or max(a[0], b[0]) < x0 or min(a[0], b[0]) > x1: continue
            e = (a, b) if lo == hi else [(a[0]+(b[0]-a[0])*(yy-a[1])/(b[1]-a[1]), yy) for yy in (max(lo, DY-1), min(hi, DY+DH+1))]
            for cc, ww in (("#555" if c == NEU else "#fff", w+(2 if c == NEU else 3)), (c, w)): o.append(f'<path d="M{X(e[0][0]):.1f} {Y(e[0][1]):.1f}L{X(e[1][0]):.1f} {Y(e[1][1]):.1f}" stroke="{cc}" stroke-width="{ww}"/>')
    t(X(mid), Y(DY+DH/2)+5, "wiring duct", 15, "middle", "bold", "#263238")
def screw(x, y, c=ORG): SCREWS.append((x, y)); o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="9" fill="#fff" stroke="{c}" stroke-width="3"/><path d="M{X(x)-5:.1f} {Y(y):.1f}h10M{X(x):.1f} {Y(y)-5:.1f}v10" stroke="{c}" stroke-width="2.5"/>')
def part(x, w, h, f, *s, y, rot=True):
    PARTS.append((x, y-h/2, w, h, f, s)); box(x, y-h/2, w, h, f)
    for k, q in enumerate(s): t(X(x+w/2)+(5 if rot else 0), Y(y)+(0 if rot else 20*k-6), q, 14 if k == 0 else 13, "middle", "bold" if k == 0 else "normal", rot=-90 if rot else 0)
t(OX, 45, {"240": "Two 240 V circuits in one box, such as a range and a dryer", "120": "Two 120 V circuits in one box", "mixed": "One 240 V circuit, such as a range or dryer, and one 120 V circuit in one box"}[KIND] + ", with metering, to scale", 28, w="bold")
t(OX, 76, "Bud NBF-32428, door open, covers off. Each cable is cut once and the box goes over both cuts. Heavy wires are drawn thinner than they are. Lines that cross are not joined: wires only meet at terminals.", 17)
box(0, 0, IW, IH, "#fafafa", "#222", 'rx="14"'); box(0.4, 6, 418, 307, "#e4e8ea", "#90a4ae")
C1, C2 = 104, 262  # centre lines: contactors, terminals and relays above, fuses and switches below
RAILS = [(102, 71, C1), (278.5, 25, C1), (6, 67 if V[0] else 49.5, C2), (182, 67 if V[1] else 49.5, C2), (311.5, 100, 73.25)]
for x, w, y in RAILS[:4]: box(x, y-17.5, w, 35, "#cfd8dc", "#78909c")
box(311.5, 55.75, 100, 35, "#cfd8dc", "#78909c")
BR = lambda x, y: part(x, 9.5, 56, "#d7d7d7", "End bracket", y=y)
# contactors, each with its feedback contact
CONT = [(15, 70, 95.8, True, ("Contactor 1", "ABB DP60C3P-2", VOLT[0]+" circuit 1"), (27, 50, 73), (36.2, 40.7)) if V[0] else (24.7, 60.3, 92, False, ("Contactor 1", "ABB DP30C3P-1", VOLT[0]+" circuit 1"), (35, 54, 73), (42.8, 46.3)),
        (185, 70, 95.8, True, ("Contactor 2", "ABB DP60C3P-2", VOLT[1]+" circuit 2"), (197, 220, 243), (206.2, 210.7)) if V[1] else (185, 60.3, 92, False, ("Contactor 2", "ABB DP30C3P-1", VOLT[1]+" circuit 2"), (195.3, 214.3, 233.3), (203.1, 206.6))]
for x, w, h, big, s, poles, coil in CONT:
    part(x, w, h, "#fff3c4", *s, y=C1, rot=False); part(x+w, 13, 60, "#fff9c4", "Feedback contact", y=C1)
    for p in poles:
        for y, k in ((C1-(44 if big else 42), -10.5), (C1+(44 if big else 42), 5)): box(p-5.8, y-5, 11.6, 10, "#cfb26b"); box(p-5, y+k, 3, 5.5, "#b0603a"); box(p+2, y+k, 3, 5.5, "#b0603a")
    for q in coil: box(q-1.2, C1-h/2-3.4, 2.4, 6, "#b0bec5")
    t(X(sum(coil)/2), Y(C1-h/2)+(23 if big else 60), "coil", 13, "middle")
BR(104, C1); part(113.5, 12, 55, "#e0e0e0", "Neutral 1", y=C1); part(125.5, 12, 55, "#c5e1a5", "Ground 1", y=C1); part(137.5, 12, 55, "#c5e1a5", "Ground 2", y=C1); part(149.5, 12, 55, "#e0e0e0", "Neutral 2", y=C1); BR(161.5, C1)
RX = 289.5; BR(280, C1); part(RX, 6.2, 80, "#b2dfdb", "Relay 1", y=C1); part(RX+6.2, 6.2, 80, "#b2dfdb", "Relay 2", y=C1)
FW = [35 if v else 17.5 for v in V]; FX = (8, 184)
for i, x in enumerate(FX): f = FW[i]; BR(x, C2); part(x+9.5, f, 78, "#ffcdd2", f"{'Fuses' if V[i] else 'Fuse'} {i+1}", "2-pole" if V[i] else "1-pole", y=C2, rot=False); part(x+9.5+f, 9, 85, "#ffe0b2", f"Override switch {i+1}", y=C2); BR(x+18.5+f, C2)
PX = 308; box(PX, 3.5, 2, 312, "#616161"); t(X(PX+1), Y(0)-6, "partition", 14, "middle")
SENS = [(107, 236, 46.5, 56.6), (258.5, 236, 46.5, 56.6)]
for i, (x, y, w, h) in enumerate(SENS): box(x, y, w, h, "#c5cae9"); t(X(x+w/2), Y(y+h/2)-6, f"Voltage sensor {i+1}", 14, "middle", "bold"); t(X(x+w/2), Y(y+h/2)+14, "SPT-0375-300", 13, "middle")
BX, BY = 314, 12; k = 86/1353; o.append(f'<clipPath id="cb"><rect x="{X(BX):.1f}" y="{Y(BY):.1f}" width="{86*S}" height="{122.5*S:.1f}"/></clipPath><image href="board-top.png" x="{X(BX-67*k):.1f}" y="{Y(BY-32*k):.1f}" width="{1488*k*S:.1f}" height="{1992*k*S:.1f}" clip-path="url(#cb)"/>')
MET = [(322, 234), (366, 234)]; m = 32/949
for i, (x, y) in enumerate(MET): o.append(f'<clipPath id="m{i}"><rect x="{X(x):.1f}" y="{Y(y):.1f}" width="{32*S}" height="{52*S}"/></clipPath><image href="metering-top.png" x="{X(x-17*m):.1f}" y="{Y(y-13*m):.1f}" width="{984*m*S:.1f}" height="{1568*m*S:.1f}" clip-path="url(#m{i})"/>'); t(X(x+16), Y(y+52)+20, f"Metering {i+1}, dial at {i+1}", 14, "middle", "bold")
BR(401, 73.25)
P = lambda px, py: (BX+(px-67)*k, BY+(py-32)*k); M = lambda i, px, py: (MET[i][0]+(px-17)*m, MET[i][1]+(py-13)*m)
# the two cables: in at the top, out at the bottom. Ground is in the middle, so no big wires cross
for i, x in enumerate((27, 197)):
    if V[i]: join(x+3.5, 183, "+"); join(x+23.5, 183, "−")
GL = [(87, True) if V[0] else (90, False), (170, True) if V[1] else (167, False)]
def run(x, top, y1, bot, y2, a=8, b=36, c=184, d=214): return [[(x, 0), (x, a), (top, b), (top, y1)], [(bot, y2), (bot, c), (x, d), (x, IH)]]
big = [(9, 60, 148) if v else (6, 62, 146) for v in V]; PL = (73, CONT[1][5][0])  # L1 is on the pole nearest the cable
CUT = {("L1", 1): (RED, big[0][0], run(84, 73, big[0][1], 73, big[0][2])), ("Neutral", 1): (NEU, big[0][0], run(90, 119.5, 78, 119.5, 130, b=62, c=160, d=206)), ("Ground", 1): (GRN, 6, run(96, 130, 78, 130, 130, b=62, c=160, d=212)),
       ("Ground", 2): (GRN, 6, run(161, 145, 78, 145, 130, b=62, c=160, d=212)), ("Neutral", 2): (NEU, big[1][0], run(166.3, 154.5, 78, 154.5, 130, b=62, c=160, d=206)), ("L1", 2): (RED, big[1][0], run(172.6, PL[1], big[1][1], PL[1], big[1][2], d=203))}
if V[0]: CUT = {("L2", 1): (PUR, 9, run(78, 27, 60, 27, 148)), **CUT}
if V[1]: CUT = {**CUT, ("L2", 2): (PUR, 9, run(179, 243, 60, 243, 148, b=48, d=226))}
LEN = {f"{n} {i}": round(sum(math.dist(a, b) for q in v[2] for a, b in zip(q, q[1:]))) for (n, i), v in CUT.items()}
assert max(LEN.values()) <= IH, LEN  # no added cable
for x, _ in GL:
    for y in (-7, IH): box(x-12, y, 24, 7, "#9e9e9e")
for (n, i), (c, w, q) in CUT.items():
    f = {"Ground": .3, "Neutral": .55}.get(n, .5)
    for g in (0, 1): u, v = q[g][1:3]; wire(c, *q[g], w=w, n="3" if n == "Ground" else "12"[g], at=(u[0]+(v[0]-u[0])*f, u[1]+(v[1]-u[1])*f) if g == 0 or n != "L1" and n != "L2" else (q[g][3][0], 224 if n == "L1" else 232))
wire(GRN, (137.5, 131.5), (137.5, 193), n="3", w=3); screw(137.5, 193, GRN)
ft, fb, st, sb = C2-37, C2+37, C2-40.5, C2+40.5; F = [x+18.25 for x in FX]; G = [x+35.75 for x in FX]; SW = [x+14+f for x, f in zip(FX, FW)]; TY = [50 if v else 52 for v in V]; ry, rz = 66, 142
r11, r14 = (RX+1.5, RX+7.7), (RX+4.7, RX+10.9); a1, a2 = CONT[0][6], CONT[1][6]
# thin mains wires: each one runs from terminal to terminal. Where three meet, two wires share a screw
# circuit 1
wire(RED, (69.5, TY[0]), (69.5, 40), (4.5, 40), (4.5, 216.5), (F[0], 216.5), (F[0], ft), n="4", z=12, at=(4.5, 130))
wire(RED, (F[0]+1.4, fb), (F[0]+1.4, 306), (SW[0]-1.4, 306), (SW[0]-1.4, sb), n="6", z=12, at=(F[0]+10, 306)); wire(RED, (F[0]-1.4, fb), (F[0]-1.4, 308.7), (116, 308.7), (116, 292.6), n="5", z=16, at=(116, 301))
wire(RED, (SW[0]+1.4, sb), (SW[0]+1.4, 316.3), (250.5, 316.3), (250.5, 191), (270.5, 191), (270.5, 28), (r11[0], 28), (r11[0], ry), n="6", z=28, at=(250.5, 280))
if V[0]:
    wire(PUR, (23.5, 50), (23.5, 44), (8.5, 44), (8.5, 212.5), (G[0], 212.5), (G[0], ft), n="4", z=16, at=(8.5, 142))
    wire(PUR, (G[0]-1.4, fb), (G[0]-1.4, 311.3), (127, 311.3), (127, 292.6), n="5", z=20, at=(127, 302)); wire(PUR, (G[0]+1.4, fb), (G[0]+1.4, 313.8), (100, 313.8), (100, 47), (a1[0], 47), (a1[0], 53), n="7", z=24, at=(100, 238))
else:  # the coil and the voltage sensor use the circuit's own neutral, each on its own wire
    wire(NEU, (114.6, 131), (114.6, 142.5), (97.3, 142.5), (97.3, 311.3), (127, 311.3), (127, 292.6), n="5", z=20, at=(127, 302)); wire(NEU, (117.4, 131), (117.4, 139.3), (100, 139.3), (100, 47), (a1[0], 47), (a1[0], 55), n="7", z=24, at=(100, 90))
wire(BRN, (r14[0], ry), (r14[0], 34), (105.6, 34), (105.6, 218), (SW[0]+1.4, 218), (SW[0]+1.4, st), n="8", z=20, at=((226, 34), (105.6, 196))); wire(BRN, (SW[0]-1.4, st), (SW[0]-1.4, 215.3), (103, 215.3), (103, 36.6), (a1[1], 36.6), (a1[1], TY[0]+3), n="8", z=20, at=(84, 36.6))
# circuit 2
wire(RED, (PL[1]-3.5, TY[1]), (PL[1]-3.5, 42), (176.4, 42), (176.4, 187.5), (F[1], 187.5), (F[1], ft), n="4", z=16, at=(176.4, 120))
wire(RED, (F[1]+1.4, fb), (F[1]+1.4, 306), (SW[1]-1.4, 306), (SW[1]-1.4, sb), n="6", z=12, at=(F[1]+(10 if V[1] else 7), 306)); wire(RED, (F[1]-1.4, fb), (F[1]-1.4, 308.7), (267, 308.7), (267, 292.6), n="5", z=16, at=(267, 300))
wire(RED, (SW[1]+1.4, sb), (SW[1]+1.4, 306), (253.5, 306), (253.5, 194.5), (273.5, 194.5), (273.5, 31), (r11[1], 31), (r11[1], ry), n="6", z=32, at=(273.5, 176))
if V[1]:
    wire(PUR, (239.5, 50), (239.5, 45.3), (178.8, 45.3), (178.8, 184), (G[1], 184), (G[1], ft), n="4", z=32, at=(178.8, 134))
    wire(PUR, (G[1]-1.4, fb), (G[1]-1.4, 311.3), (280, 311.3), (280, 292.6), n="5", z=20, at=(280, 302)); wire(PUR, (G[1]+1.4, fb), (G[1]+1.4, 313.8), (256.3, 313.8), (256.3, 198), (276.5, 198), (276.5, 48), (a2[0], 48), (a2[0], 53), n="7", z=24, at=(276.5, 188))
else:
    wire(NEU, (159.7, 131), (159.7, 141.5), (173.6, 141.5), (173.6, 47), (a2[0], 47), (a2[0], 55), n="7", z=32, at=(173.6, 90)); wire(NEU, (156.9, 131), (156.9, 145), (173.6, 145), (173.6, 198), (280, 198), (280, 236), n="5", z=36, at=(280, 227))
wire(BRN, (r14[1], ry), (r14[1], 37), (181.2, 37), (181.2, 193.8), (SW[1]+1.4, 193.8), (SW[1]+1.4, st), n="8", z=24, at=((240, 37), (181.2, 172))); wire(BRN, (SW[1]-1.4, st), (SW[1]-1.4, 190.8), (183.6, 190.8), (183.6, 39.5), (a2[1], 39.5), (a2[1], TY[1]+3), n="8", z=20, at=(SW[1]-1.4, 208))
# current sensors, just below the contactors
def ring(x, *label):
    RINGS.append((x, 168)); box(x-15.25, 156.4, 30.5, 23.2, "#263238")
    for k_, l_ in enumerate(label): t(X(x), Y(168)+5+(k_-(len(label)-1)/2)*18, l_, 13 if k_ == 0 else 12, "middle", "bold" if k_ == 0 else "normal", "#fff")
ring(73, "Current sensor 1", "label side up"); ring(PL[1], "Current sensor 2", "label side up")
if V[0]: ring(27, "Current sensor 1b", "label side down")
if V[1]: ring(243, "Current sensor 2b", "label side down")
# low-voltage wires: all of them go into the duct and through the partition inside it
def pair(x):  # two sensors in parallel: x is the left one. Leads meet in two lever connectors, one per polarity
    for c, *w in ((TEA, (x+15.25, 173), (x+18.7, 173), (x+18.7, 185)), (TEB, (x+15.25, 166), (x+27, 166), (x+27, 185)), (TEA, (x+30.75, 162), (x+22.4, 162), (x+22.4, 182), (x+12.8, 182), (x+12.8, 185)), (TEB, (x+30.75, 173), (x+29.1, 173), (x+29.1, 182), (x+32.8, 182), (x+32.8, 185))): wire(c, *w, n="12", z=12)
    return [(x+7, 185), (x+7, 181.2), (x+1, 181.2)], [(x+38.7, 185), (x+38.7, 181.2), (x+44.5, 181.2)]
q1, q2 = [M(0, px, 175) for px in (322, 435, 548, 661)], [M(1, px, 175) for px in (322, 435, 548, 661)]; CH = 307*k; fx = CONT[1][0]+CONT[1][1]+3.5
a = [P(px, 1860) for px in (190, 251, 310, 370)]; b = [(x+CH, y) for x, y in a]
S1 = pair(27) if V[0] else ([(57.75, 166), (51, 166)], [(57.75, 171), (54.5, 171)]); S2 = pair(197) if V[1] else ([(PL[1]+15.25, 166), (PL[1]+29.5, 166)], [(PL[1]+15.25, 171), (PL[1]+26, 171)])
for j_, (c, n, p, r_) in enumerate(((GND_, "9", (r11[0], 142), (r11[1], 142)), (GND_, "9", (r14[0], 142), (r14[1], 142)), (SIG, "10", (88.5, 132), (fx, 132)), (SIG, "10", (94.5, 132), (fx+6, 132)))):
    lv(c, n, [p], j_, 0, (a[j_][0], 198), a[j_], z=48, at=[(p[0], 172 if j_ == 0 else 150), (a[j_][0], 150 if j_ == 0 else 162)] if j_ in (0, 2) else ()); lv(c, n, [r_], j_, 1, (b[j_][0], 198), b[j_], z=48, at=[(r_[0], 185 if j_ == 0 else 150), (b[j_][0], 150 if j_ == 0 else 162)] if j_ in (0, 2) else ())
for j_ in (0, 1):
    lv((TEA, TEB)[j_], "12", S1[j_], j_, 2, (q1[2+j_][0], 223), q1[2+j_], at=[(q1[3][0], 227)] if j_ == 0 else ()); lv((TEA, TEB)[j_], "12", S2[j_], j_, 3, (q2[2+j_][0], 223), q2[2+j_], at=[(q2[3][0], 227)] if j_ == 0 else ())
    lv(SIG, "11", [(153.5, (246, 251)[j_]), ((156, 159.5)[j_], (246, 251)[j_])], 2+j_, 2, (q1[j_][0], 223), q1[j_], at=[(159.5, 232), (q1[1][0], 227)] if j_ else ()); lv(SIG, "11", [((290, 294)[j_], 238)], 2+j_, 3, (q2[j_][0], 223), q2[j_], at=[(290, 228), (q2[1][0], 227)] if j_ == 0 else ())
DUCT = (26, DY, 370, DH); duct(26, 396, 125)
j6 = P(978, 60); r2, l2, r1 = M(1, 945, 550), M(1, 60, 550), M(0, 945, 550); wire("#111", j6, (j6[0], 9), (405.5, 9), (405.5, r2[1]), r2, n="13", z=54, w=5, at=(405.5, 190)); wire("#111", l2, r1, n="13", z=22, w=5)
j = [P(px, 143) for px in (255, 375)]; jx = (j[0][0]+j[1][0])/2; wire("#111", (384, IH), (384, 306), (412, 306), (412, 5.6), (jx, 5.6), (jx, j[0][1]), n="14", z=66, w=8, at=(412, 160))
for x, w, y in RAILS[:4]: screw(x+1.2, y); x < 270 and screw(x+w-1.2, y)
for x, y, w, h in SENS:
    for s in (-1, 1): u, v = (17.145, 22.225*s) if h > w else (22.225, 17.145*s); screw(x+w/2+(u*s if h > w else u*s), y+h/2+v*(1 if h > w else -1))
for x, y in MET:
    for u in (3, 29):
        for v in (3, 49): screw(x+u, y+v)
o += dots
for n, c, x, y in tags: c = "#757575" if c == NEU else c; o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="12" fill="#fff" stroke="{c}" stroke-width="3"/>'); t(X(x), Y(y)+5, n, 14, "middle", "bold")
for (x, big), s in zip(GL, (f"{VOLT[0]} circuit 1", f"{VOLT[1]} circuit 2")):
    for y in (Y(-7)-24, Y(IH+7)): o.append(f'<rect x="{X(x-7):.1f}" y="{y}" width="{14*S}" height="24" fill="#eceff1" stroke="#555"/>')
    t(X(x+13), Y(0)-28, s, 16, w="bold"); t(X(x+13), Y(0)-9, "from the breaker", 15); t(X(x+13), Y(IH)+20, s, 16, w="bold"); t(X(x+13), Y(IH)+40, "to the load", 15)
t(X(384), Y(IH)+24, "trunk cable socket (M12)", 15, "middle"); t(X(362), Y(0)-9, "LOW-VOLTAGE SIDE", 18, "middle", "bold", GRN); t(X(20), Y(0)-9, "LINE-VOLTAGE SIDE", 18, "start", "bold", RED)
COVERS = [[(19, 32), (90, 54), (19, 192), (82, 185)] if V[0] else [(14, 50), (88, 54), (13, 156), (82, 185)], [(169, 45), (260, 55), (169, 166), (283, 152)] if V[1] else [(167, 54), (253, 51), (166, 160), (262, 156)]]  # cover posts, in spots that clear every part and wire
def hop(z): return 30+(z-12)*.75  # thin mains wires step over the duct's lid
for i, (c, q, w, n, z) in enumerate(WIRES):
    if int(n) < 9 and w < 5 and z is not None and n != "3":
        Q, Z = [q[0]], []
        for p, r_ in zip(q, q[1:]):
            lo, hi = DY-4, DY+DH+3; ys = [yy for yy in ((lo, hi) if r_[1] > p[1] else (hi, lo)) if min(p[1], r_[1]) < yy < max(p[1], r_[1])] if p[0] == r_[0] and p[0] > 20 else []
            for e in [(p[0], yy) for yy in ys]+[r_]: m_ = (Q[-1][1]+e[1])/2; over = lo < m_ < hi and max(Q[-1][0], e[0]) > 20; Z.append(hop(z) if over else z); Q.append(e)
        WIRES[i] = (c, tuple(Q), w, n, Z)
SCENE = dict(name="Bud NBF-32428", w=IW, h=IH, deep=DEEP, plate=(418, 307), cont=[(x, C1-h/2, w, h, big, s, p, q) for x, w, h, big, s, p, q in CONT], rails=RAILS, glands=GL, m12=384, px=PX, sens=SENS, met=MET, ctrl=(BX, BY), covers=COVERS, joins=JOINS, duct=DUCT)
y0 = Y(IH)+95; t(OX, y0, "Wires", 22, w="bold"); t(OX+110, y0, "5 to 8 are 14 AWG. 9 and 10 need 600 V insulation, because they start beside mains.", 17)
LIST = (("1", "From each breaker: hots to the contactor, neutral (white) to its own terminal"), ("2", "To each load: hots from the contactor, neutral from its own terminal"), ("3", "Grounds: both cables and the steel plate, all joined"), ("4", "Taps: 12 AWG wires pushed onto the contactor's tabs, to the fuses"), ("5", "To the voltage sensors: fused L1, and " + {"240": "fused L2", "120": "the circuit's own neutral", "mixed": "fused L2 (240 V) or the circuit's own neutral (120 V)"}[KIND]), ("6", "Fused L1 to the override switch and to the relay's contact 11"), ("7", {"240": "Fused L2", "120": "The circuit's own neutral", "mixed": "Fused L2 (240 V) or the circuit's own neutral (120 V)"}[KIND] + " to the contactor's coil A2"),
    ("8", "Switched L1: relay contact 14 and override switch to coil A1"), ("9", "Relay coils: relay 1 to CHANNEL 1, relay 2 to CHANNEL 2, OUT and GND"), ("10", "Feedback contacts: 1 to CHANNEL 1, 2 to CHANNEL 2, COM and FB"), ("11", "Voltage sensors to their metering board, VOLTAGE + and −"), ("12", "Current sensors to their metering board, CURRENT + and −" + {"240": ". Each circuit's two sensors join in the orange connectors", "120": "", "mixed": ". 240 V: both sensors join in the orange connectors first"}[KIND]), ("13", "Qwiic cables: J6 to one metering board, then on to the other"), ("14", "Trunk cable to J1"))
for i, (n, s) in enumerate(LIST): x, y = OX+(i//7)*1000, y0+34+(i%7)*29; t(x, y, n, 17, w="bold"); t(x+34, y, s, 17)
t(OX, y0+260, "The wiring duct has a lid: only low-voltage wires go inside, mains wires cross over it. Never join the two neutrals. Each goes back to its own breaker's cable. " + ("For a 240 V load without a neutral, leave out its neutral terminal and its second current sensor. " if V[0] else "") + "", 17)
W, H = 2220, int(y0+290); open(f"box-two-{KIND}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>'+"\n".join(o)+"</svg>\n"); print(W, H); print(LEN, f"mm of the {IH:.0f} mm available", file=sys.stderr)
if len(sys.argv) < 2: [subprocess.run([sys.executable, "make_box2.py", a], check=True) for a in ("120", "mixed")]
