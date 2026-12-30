#!/usr/bin/env python3
"""Draws four-circuit boxes to scale, with every wire: images/box-four-240.svg, box-four-120.svg and box-four-mixed.svg (two of each).
Run: python3 make_box4.py. Every circuit is the same column of parts, repeated four times. Each cable is cut once and runs straight through.
Box NBF-32440: 592.6 x 492.5 x 160.5 mm inside. Steel back plate NBX-32940. Positions are in mm from the top left inside corner.
make_box_3d.py reads the same parts and wires. z is a wire's distance from the back wall, one number or one per straight piece."""
import math, os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
KIND = (sys.argv[1:] or ["240"])[0]; V = {"240": [True]*4, "120": [False]*4, "mixed": [True, True, False, False]}[KIND]
S = 4.4; OX, OY = 60, 175; o = []; RED, PUR, GRN, SIG, GND_, ORG, BRN, TEA, TEB, NEU = "#d32f2f", "#7b1fa2", "#388e3c", "#0277bd", "#37474f", "#ef6c00", "#8d3b00", "#00897b", "#004d40", "#ffffff"
IW, IH, DEEP = 592.6, 492.5, 160.5
X = lambda x: OX+x*S; Y = lambda y: OY+y*S
tags, dots = [], []; PARTS, WIRES, SCREWS, RINGS, JOINS = [], [], [], [], []
def t(x, y, s, size=16, a="start", w="normal", c="#222", rot=0): o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{a}" font-weight="{w}" fill="{c}"' + (f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else "") + f'>{s}</text>')
def box(x, y, w, h, f, c="#333", e=""): o.append(f'<rect x="{X(x):.1f}" y="{Y(y):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" fill="{f}" stroke="{c}" stroke-width="1.6" {e}/>')
def wire(c, *q, n, z=None, w=3, at=()):
    WIRES.append((c, q, w, n, z)); p = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in q); assert not isinstance(z, list) or len(z) == len(q)-1, (n, q, z)
    hc, hw = ("#555", 2) if c == NEU else ("#fff", 2.5)  # white wires get a dark edge
    o.append(f'<polyline points="{p}" fill="none" stroke="{hc}" stroke-width="{w+hw}" stroke-linejoin="round"/><polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
    for a in (at if at and isinstance(at[0], tuple) else [at] if at else []): tags.append((n, c, *a))
def dot(x, y, c): c = "#555" if c == NEU else c; dots.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="5" fill="{c}"/>')
def screw(x, y, c=ORG): SCREWS.append((x, y)); o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="8" fill="#fff" stroke="{c}" stroke-width="3"/><path d="M{X(x)-4:.1f} {Y(y):.1f}h8M{X(x):.1f} {Y(y)-4:.1f}v8" stroke="{c}" stroke-width="2.5"/>')
def part(x, w, h, f, *s, y, rot=True):
    PARTS.append((x, y-h/2, w, h, f, s)); box(x, y-h/2, w, h, f)
    for k, q in enumerate(s): t(X(x+w/2)+(5 if rot else 0), Y(y)+(0 if rot else 20*k-6), q, 13 if rot else 14 if k == 0 else 13, "middle", "bold" if k == 0 else "normal", rot=-90 if rot else 0)
t(OX, 45, {"240": "Four 240 V circuits in one box", "120": "Four 120 V circuits in one box", "mixed": "Two 240 V and two 120 V circuits in one box"}[KIND] + ", with metering, to scale", 30, w="bold")
t(OX, 78, "Bud NBF-32440, door open, covers off. Each cable is cut once and the box goes over the cuts. Every circuit is the same column of parts. Heavy wires are drawn thinner than they are. Lines that cross are not joined: wires only meet at terminals.", 17)
box(0, 0, IW, IH, "#fafafa", "#222", 'rx="14"'); box(8.75, 13.7, 575.1, 465.1, "#e4e8ea", "#90a4ae")
C1, RY, JY, DY, SYT, RC = 108, 172, 190, 212, 244, 370.5  # contactors, current sensors, joining connectors, duct, voltage sensors, rail
U = [9+118*i for i in range(4)]; PX = 482; RAILS = [(u+8.5, 109.5, RC) for u in U] + [(PX+3.5, 100, 73.25)]
for x, w, y in RAILS: box(x, y-17.5, w, 35, "#cfd8dc", "#78909c")
BR = lambda x, y, left=False: part(x+1.5*left, 8, 45.1, "#d7d7d7", "End bracket", y=y+2.5)
CONT = [(u+15.5, 70, 95.8, True, (f"Contactor {i+1}", "ABB DP60C3P-2", f"240 V circuit {i+1}"), (u+29.5, u+50.5, u+71.5), (u+40, u+61)) if v else (u+22.5, 60.3, 92, False, (f"Contactor {i+1}", "ABB DP30C3P-1", f"120 V circuit {i+1}"), (u+33.8, u+52.65, u+71.5), (u+42.45, u+62.85)) for i, (u, v) in enumerate(zip(U, V))]
for i, (u, v) in enumerate(zip(U, V)):
    x, w, h, big, s, poles, coil = CONT[i]; part(x, w, h, "#fff3c4", *s, y=C1, rot=False); part(x+w, 12.7, 52.6, "#fff9c4", "Feedback contact", y=C1); ys, tb, tip = (32, 4.3, 49.6) if big else (26.2, 3, 41.5)
    for p in poles:
        for k in (-1, 1): box(p-5.6, C1+k*ys-6, 11.2, 12, "#cfb26b"); [box(p+q-.4, C1+(-tip if k < 0 else ys+6), .8, tip-ys-6, "#b0603a") for q in (-tb, tb)]
    for q, s_ in zip(coil, ("A2", "A1")): box(q-3.15, C1-(47 if big else 39.5), 6.3, 7, "#b0bec5"); t(X(q), Y(C1-(35.5 if big else 29)), s_, 12, "middle")
    f, e = (35, 0) if v else (17.5, 17.5); g = u+53; BR(u+8.5+e, RC, True); part(u+18+e, f, 73.9, "#ffcdd2", f"{'Fuses' if v else 'Fuse'} {i+1}", "2-pole" if v else "1-pole", y=RC+3.35, rot=False); part(g, 9, 85, "#ffe0b2", f"Override switch {i+1}", y=RC); part(g+9, 6.2, 80, "#b2dfdb", f"Relay {i+1}", y=RC); BR(g+15.7, RC)
    part(u+(84.5 if v else 90.3), 12 if v else 6.2, 52.8 if v else 93.2, "#e0e0e0", f"Neutral {i+1}", y=RC); part(u+96.5, 12, 52.8, "#c5e1a5", f"Ground {i+1}", y=RC); BR(u+108.5, RC)
SENS = [(u+13, SYT, 46.5, 56.6) for u in U]
for i, (x, y, w, h) in enumerate(SENS): box(x, y, w, h, "#c5cae9"); t(X(x+w/2), Y(y+h/2)-6, f"Voltage sensor {i+1}", 14, "middle", "bold"); t(X(x+w/2), Y(y+h/2)+14, "SPT-0375-300", 13, "middle")
box(PX, 3.5, 2.4, 485.5, "#616161"); t(X(PX+1), Y(0)-6, "partition", 14, "middle")
BX, BY = PX+6, 12; k = 86/1353; o.append(f'<clipPath id="cb"><rect x="{X(BX):.1f}" y="{Y(BY):.1f}" width="{86*S}" height="{122.5*S:.1f}"/></clipPath><image href="board-top.png" x="{X(BX-67*k):.1f}" y="{Y(BY-32*k):.1f}" width="{1488*k*S:.1f}" height="{1992*k*S:.1f}" clip-path="url(#cb)"/>')
MET = [(493, 247), (545, 247), (493, 336), (545, 336)]; m = 32/949
for i, (x, y) in enumerate(MET): o.append(f'<clipPath id="m{i}"><rect x="{X(x):.1f}" y="{Y(y):.1f}" width="{32*S}" height="{52*S}"/></clipPath><image href="metering-top.png" x="{X(x-17*m):.1f}" y="{Y(y-13*m):.1f}" width="{984*m*S:.1f}" height="{1568*m*S:.1f}" clip-path="url(#m{i})"/>'); t(X(x+16), Y(y+52)+17, f"Metering {i+1}, dial {i+1}", 13, "middle", "bold")
BR(PX+93, 73.25)
P = lambda px, py: (BX+(px-67)*k, BY+(py-32)*k); M = lambda i, px, py: (MET[i][0]+(px-17)*m, MET[i][1]+(py-13)*m)
def join(x, y, s):  # 3-way lever connector, wires enter at the top
    JOINS.append((x, y, 18.7, 18.6, s)); box(x, y, 18.7, 18.6, "#ffe0b2", "#e65100"); box(x+1, y+7, 16.7, 8, "#fb8c00", "#e65100"); t(X(x+9.35), Y(y+13.6), s, 22, "middle", "bold", "#fff")
def ring(x, *label):
    RINGS.append((x, RY)); late.append(lambda: ring_(x, label))
def ring_(x, label):
    box(x-15.25, RY-11.6, 30.5, 23.2, "#263238")
    for k_, l_ in enumerate(label): t(X(x), Y(RY)+5+(k_-(len(label)-1)/2)*18, l_, 13 if k_ == 0 else 12, "middle", "bold" if k_ == 0 else "normal", "#fff")
GL = [(u+88, v) for u, v in zip(U, V)]; LEN = {}; late = []
for i, (u, v) in enumerate(zip(U, V)):
    if v: join(u+33, JY, "+"); join(u+53, JY, "−")
    hw, ct, cb = (8, C1-36, C1+36) if v else (5.5, C1-28, C1+28); nx, ne = (90.5, 23) if v else (93.4, 39)
    heavy = [("L1", RED, hw, 84.4, [(71.5, 44), (71.5, ct)], [(71.5, cb), (71.5, 192), (80, 240), (80, 430)]), ("Neutral", NEU, hw, 91.2, [(103.5, 50), (103.5, 200), (nx, 290), (nx, RC-ne)], [(nx, RC+ne), (nx, 432)]), ("Ground", GRN, 5.5, 96.5, [(109.5, 50), (109.5, 200), (102.5, 290), (102.5, RC-23)], [(102.5, RC+23), (102.5, 438)])]
    if v: heavy.append(("L2", PUR, hw, 77.6, [(29.5, 44), (29.5, ct)], [(29.5, cb), (29.5, 192), (73, 240), (73, 430)]))
    for name, c, w, gx, a, b in heavy:
        a = [(u+gx, 0), (u+gx, 8)] + [(u+p, q) for p, q in a]; b = [(u+p, q) for p, q in b] + [(u+gx, 468), (u+gx, IH)]; LEN[f"{name} {i+1}"] = round(sum(math.dist(p, q) for r in (a, b) for p, q in zip(r, r[1:])))
        f = .3 if name in ("L1", "Ground") else .55; pa = (a[1][0]+(a[2][0]-a[1][0])*f, a[1][1]+(a[2][1]-a[1][1])*f)
        wire(c, *a, w=w, n="3" if name == "Ground" else "1", at=pa); wire(c, *b, w=w, n="3" if name == "Ground" else "2", at=(b[-2][0], {"L2": 484, "L1": 474, "Neutral": 484, "Ground": 474}[name]))
    # thin mains wires: up and down in lanes left of the contactor, over the duct. Each one runs from terminal to terminal. Where three meet, two wires share a screw
    F1, F2, SW, r11, r14 = u+(26.75 if v else 44.25), u+44.25, u+57.5, u+63.5, u+66.7; L = [u+q for q in (1.4, 3.5, 5.4, 7.2, 9.2, 11)]; ty, yc, tb = (C1-47, C1-44, 4.3) if v else (C1-39, C1-37, 3); a2, a1 = CONT[i][6]; ft, fb, st, sb, rt, rb = RC-30, RC+37, RC-40.5, RC+40.5, RC-38, RC+38; PC = PUR if v else NEU
    wire(RED, (u+70.8-tb, ty), (u+70.8-tb, 42), (L[4], 42), (L[4], 154), (L[4], 323.5), (F1, 323.5), (F1, ft), n="4", z=[12, 12, 12, 35.5, 35.5, 35.5], at=(L[4], 120))
    if v: wire(PUR, (u+24.5, ty), (u+24.5, 47), (L[5], 47), (L[5], 150), (L[5], 319), (F2, 319), (F2, ft), n="4", z=[24, 24, 24, 38.5, 38.5, 38.5], at=(L[5], 100))
    wire(RED, (F1+1.4, fb), (F1+1.4, 415), (SW-1.4, 415), (SW-1.4, sb), n="6", z=45, at=(F1+(8.7 if v else 5.5), 415)); wire(RED, (SW+1.4, sb), (SW+1.4, 415), (r11, 415), (r11, rb), n="6", z=45)
    wire(RED, (F1-1.4, fb), (F1-1.4, 418), (L[3], 418), (L[3], 309), (u+36, 309), (u+36, SYT+55), n="5", z=41.5, at=(L[3], 345))
    n1, n2 = ([(F2-1.4, fb), (F2-1.4, 421)], [(F2+1.4, fb), (F2+1.4, 424)]) if v else ([(u+nx, RC+22.3), (u+82, RC+22.3), (u+82, 421)], [(u+nx, RC-22.3), (u+85, RC-22.3), (u+85, 424)])
    wire(PC, *n1, (L[2], 421), (L[2], 304.5), (u+25, 304.5), (u+25, SYT+55), n="5", z=[44]*5 if v else [48]+[39]*5, at=(u+18, 304.5)); wire(PC, *n2, (L[1], 424), (L[1], 150), (L[1], 37.5), (a2, 37.5), (a2, yc), n="7", z=([] if v else [48, 39])+[41.5 if v else 39]*(2 if v else 1)+[41.5, 16, 16, 16], at=(L[1], 180))
    wire(BRN, (r14, rb), (r14, 427), (L[0], 427), (L[0], 314.8), (SW-1.4, 314.8), (SW-1.4, st), n="8", z=47, at=(u+52, 427)); wire(BRN, (SW+1.4, st), (SW+1.4, 311.8), (L[0], 311.8), (L[0], 144), (L[0], 33), (a1, 33), (a1, yc), n="8", z=[49, 49, 49, 20, 20, 20], at=(L[0], 215))
    ring(u+71.5, f"Current sensor {i+1}", "label side up"); v and ring(u+29.5, f"Current sensor {i+1}b", "label side down")
# low-voltage wires: into the duct, through the partition inside it, and out on the other side
CH = 307*k; GX = [527.6+2.2*j for j in range(8)]
for i, (u, v) in enumerate(zip(U, V)):
    y = [DY+2.5+3*j for j in range(8)]; z = 10+6*i; r = u+62; ax = CONT[i][0]+CONT[i][1]+6.35; plug = [(P(px, 1860)[0]+i*CH, P(px, 1860)[1]) for px in (190, 251, 310, 370)]; q = [M(i, px, 175) for px in (322, 435, 548, 661)]
    src = [(GND_, "9", [(r+1.5, RC-38)]), (GND_, "9", [(r+4.7, RC-38)]), (SIG, "10", [(ax-3, C1+32)]+([] if v else [(ax-3, 148), (u+89, 148)])), (SIG, "10", [(ax+3, C1+32)]+([] if v else [(ax+3, 144.5), (u+93, 144.5)])), (SIG, "11", [(u+27, SYT+2)]), (SIG, "11", [(u+32, SYT+2)])]
    if v:
        for c, *w in ((TEA, (u+31.5, 176), (u+48.2, 176), (u+48.2, JY+2)), (TEB, (u+31.5, 170), (u+56.5, 170), (u+56.5, JY+2)), (TEA, (u+69.5, 166), (u+51.9, 166), (u+51.9, 186.6), (u+42.3, 186.6), (u+42.3, JY+2)), (TEB, (u+69.5, 176), (u+58.6, 176), (u+58.6, 186.6), (u+62.3, 186.6), (u+62.3, JY+2))): wire(c, *w, n="12", z=12)
        src += [(TEA, "12", [(u+36.5, JY+2), (u+36.5, 186.6), (u+28.5, 186.6)]), (TEB, "12", [(u+68.2, JY+2), (u+68.2, 186.6), (u+74.5, 186.6)])]
    else: src += [(TEA, "12", [(u+69.5, 170), (u+53.5, 170)]), (TEB, "12", [(u+69.5, 175), (u+56.6, 175)])]
    for j, (c, n, s) in enumerate(src):
        a = [*s, (s[-1][0], y[j])]; mid = {0: (a[-1][0], 318), 2: (a[-1][0], 200), 4: (a[-1][0], 241), 6: (a[-1][0], 206)}.get(j)
        if j < 4: b = [(plug[j][0], y[j]), (plug[j][0], 196), plug[j]]; zb = [z, z, 45]; e = (plug[j][0], 150+11*(j//2))
        elif i < 2: b = [(q[j-4][0], y[j]), (q[j-4][0], 240.5), q[j-4]]; zb = [z, z, 22]; e = (q[j-4][0], 242)
        else: g = (j-4)+4*(i-2); h = 318+2.2*(g if i == 2 else 7-g); b = [(GX[g], y[j]), (GX[g], 240.5), (GX[g], h), (q[j-4][0], h), q[j-4]]; zb = [z, z, 40, 40, 40]; e = (GX[g], 262+13*(g//2))
        wire(c, *a, *b, n=n, z=[z]*(len(a)-1)+zb, at=[mid, e] if j % 2 == 0 else ())
[f() for f in late]; DUCT = (17, DY, 560, 26); box(*DUCT, "#b0bec5", "#546e7a", 'fill-opacity="0.72"'); [t(X(u+14), Y(DY+13)+5, "wiring duct", 16, "start", "bold", "#263238") for u in U]
for i, u in enumerate(U):  # mains wires go over the duct, so draw them again on top of it
    for c, q, w, n, z in WIRES:
        if int(n) < 9:
            for a, b in zip(q, q[1:]):
                if u <= a[0] < u+118 and min(a[1], b[1]) < DY+26 and max(a[1], b[1]) > DY:
                    c0, c1 = [(a[0]+(b[0]-a[0])*(yy-a[1])/(b[1]-a[1]), yy) for yy in (max(min(a[1], b[1]), DY-1), min(max(a[1], b[1]), DY+27))]
                    for cc, ww in (("#555" if c == NEU else "#fff", w+(2 if c == NEU else 2.5)), (c, w)): o.append(f'<path d="M{X(c0[0]):.1f} {Y(c0[1]):.1f}L{X(c1[0]):.1f} {Y(c1[1]):.1f}" stroke="{cc}" stroke-width="{ww}"/>')
j6 = P(978, 60); r = [M(i, 945, 550) for i in range(4)]; l = [M(i, 60, 550) for i in range(4)]
wire("#111", j6, (j6[0], 9), (580.5, 9), (580.5, r[1][1]), r[1], n="13", z=54, w=5, at=(580.5, 180)); wire("#111", l[1], r[0], n="13", z=22, w=5); wire("#111", l[0], (487.5, l[0][1]), (487.5, l[2][1]), l[2], n="13", z=26, w=5, at=(487.5, 312)); wire("#111", r[2], l[3], n="13", z=22, w=5)
jx = (P(255, 143)[0]+P(375, 143)[0])/2; wire("#111", (558, IH), (558, 478), (587, 478), (587, 5.6), (jx, 5.6), (jx, P(255, 143)[1]), n="14", z=66, w=8, at=(587, 160))
for x, w, y in RAILS[:4]: screw(x+w/2+8, y)
for x, y, w, h in SENS:
    for s in (-1, 1): screw(x+w/2+17.145*s, y+h/2+22.225*s)
for x, y in MET:
    for a in (3, 29):
        for b in (3, 49): screw(x+a, y+b)
o += dots
for n, c, x, y in tags: c = "#757575" if c == NEU else c; o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="11" fill="#fff" stroke="{c}" stroke-width="3"/>'); t(X(x), Y(y)+5, n, 13, "middle", "bold")
for i, (x, v) in enumerate(GL):
    for y in (-7, IH): box(x-12, y, 24, 7, "#9e9e9e")
    for y in (Y(-7)-24, Y(IH+7)): o.append(f'<rect x="{X(x-7):.1f}" y="{y}" width="{14*S}" height="24" fill="#eceff1" stroke="#555"/>')
    s = f"{240 if v else 120} V circuit {i+1}"; t(X(x-14), Y(0)-28, s, 15, "end", "bold"); t(X(x-14), Y(0)-9, "from the breaker", 14, "end"); t(X(x-14), Y(IH)+20, s, 15, "end", "bold"); t(X(x-14), Y(IH)+39, "to the load", 14, "end")
t(X(558), Y(IH)+24, "trunk cable socket (M12)", 15, "middle"); t(X(540), Y(0)-9, "LOW-VOLTAGE SIDE", 18, "middle", "bold", GRN)
assert max(LEN.values()) <= IH, LEN  # no added cable
y0 = Y(IH)+90; t(OX, y0, "Wires", 22, w="bold"); t(OX+110, y0, "5 to 8 are 14 AWG. 9 and 10 need 600 V insulation, because they start beside mains.", 17); some = KIND == "mixed"
LIST = (("1", "From each breaker: hots to the contactor, neutral (white) to its own terminal"), ("2", "To each load: hots from the contactor, neutral from its own terminal"), ("3", "Grounds: supply and load on each circuit's terminal. Its metal foot connects them to the rail and the steel plate"), ("4", "Taps: 12 AWG wires pushed onto the contactor's tabs, to the fuses"), ("5", "To the voltage sensors: fused L1, and " + {"240": "fused L2", "120": "the circuit's own neutral", "mixed": "fused L2 (240 V) or the circuit's own neutral (120 V)"}[KIND]), ("6", "Fused L1 to the override switch and to the relay's contact 11"), ("7", {"240": "Fused L2", "120": "The circuit's own neutral", "mixed": "Fused L2 (240 V) or the circuit's own neutral (120 V)"}[KIND] + " to the contactor's coil A2"),
    ("8", "Switched L1: relay contact 14 and override switch to coil A1"), ("9", "Relay coils: to OUT and GND of the channel with the same number"), ("10", "Feedback contacts: to COM and FB of the channel with the same number"), ("11", "Voltage sensors: to VOLTAGE + and − of the metering board with the same number"), ("12", "Current sensors: to CURRENT + and − of the metering board" + ("" if KIND == "120" else ". 240 V: both sensors join in the orange connectors first")), ("13", "Qwiic cables: J6 to a metering board, then from board to board"), ("14", "Trunk cable to J1"))
for i, (n, s) in enumerate(LIST): x, y = OX+(i//7)*1250, y0+34+(i%7)*29; t(x, y, n, 17, w="bold"); t(x+34, y, s, 17)
t(OX, y0+260, "The wiring duct has a lid. Only low-voltage wires go inside it, and mains wires cross over the lid. Never join the neutrals: each goes back to its own breaker's cable." + (" For a 240 V load without a neutral, leave out its neutral terminal, its second current sensor (b) and the connectors." if True in V else ""), 17)
COVERS = [[(u+x, y) for x, y in (((9, 25), (93, 58), (19, 190), (81, 189)) if V[i] else ((19, 51), (92, 55), (23, 161), (81, 197)))] for i, u in enumerate(U)]  # cover posts, in spots that clear every part and wire
SCENE = dict(name="Bud NBF-32440", w=IW, h=IH, deep=DEEP, plate=(575.1, 465.1), cont=[(x, C1-h/2, w, h, big, s, p, q) for x, w, h, big, s, p, q in CONT], rails=RAILS, glands=GL, m12=558, px=PX, sens=SENS, met=MET, ctrl=(BX, BY), covers=COVERS, joins=JOINS, duct=DUCT)
W, H = int(X(IW)+60), int(y0+290); open(f"box-four-{KIND}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>'+"\n".join(o)+"</svg>\n"); print(W, H); print(LEN, f"mm of the {IH:.0f} mm available", file=sys.stderr)
if len(sys.argv) < 2: [subprocess.run([sys.executable, "make_box4.py", a], check=True) for a in ("120", "mixed")]
