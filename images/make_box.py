#!/usr/bin/env python3
"""Draws the inside of the single-circuit box to scale, with every wire: images/box-240v.svg, box-240v-neutral.svg (range or dryer) and box-120v.svg. Run: python3 make_box.py
Box NBF-32422: 325.6 x 225.6 x 135 mm inside. Steel back plate NBX-32924. All positions are in mm from the top left inside corner."""
PLATE = (324, 223)  # mm
import math, os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
V240 = sys.argv[1:] != ["120"]; NTR = sys.argv[1:] == ["neutral"]; F = -12 if NTR else 0; NEU = "#ffffff"
S = 6.2; OX, OY = 60, 165; o = []; RED, PUR, GRN, SIG, GND_, ORG, BRN, TEA, TEB = "#d32f2f", "#7b1fa2", "#388e3c", "#0277bd", "#37474f", "#ef6c00", "#8d3b00", "#00897b", "#004d40"
X = lambda x: OX+x*S; Y = lambda y: OY+y*S
def t(x, y, s, size=16, a="start", w="normal", c="#222", rot=0): o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{a}" font-weight="{w}" fill="{c}"' + (f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else "") + f'>{s}</text>')
def box(x, y, w, h, f, c="#333", e=""): o.append(f'<rect x="{X(x):.1f}" y="{Y(y):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" fill="{f}" stroke="{c}" stroke-width="1.6" {e}/>')
def wire(c, *q, w=3, n=None, at=None, z=None):
    WIRES.append((c, q, w, n, z))
    p = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in q)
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
tags, dots = [], []; PARTS, WIRES, SCREWS, RINGS, JOINS = [], [], [], [], []  # the last five are read by make_box_3d.py
t(OX, 45, f"Inside the single-circuit box: one {'240 V range or dryer circuit with a neutral, up to 60 A,' if NTR else '240 V circuit up to 60 A' if V240 else '120 V circuit up to 20 A'} with metering, to scale", 28, w="bold"); t(OX, 76, "Bud NBF-32422, door open, covers off. The original cable is cut once and the box goes in line with it. Heavy wires are drawn thinner than they are. Lines that cross are not joined: wires only meet at terminals. Orange screws hold each part to the steel plate.", 17)
t(X(60), 130, "LINE-VOLTAGE SIDE", 18, "middle", "bold", RED); t(X(275), 130, "LOW-VOLTAGE SIDE", 18, "middle", "bold", GRN)
IW, IH = 325.6, 225.6; DY, DH = 201.5, 17; PW, PH = PLATE; C = 100
box(0, 0, IW, IH, "#fafafa", "#222", 'rx="14"'); box((IW-PW)/2, (IH-PH)/2, PW, PH, "#e4e8ea", "#90a4ae")
def part(x, w, h, f, *s, rot=False, y=C):
    PARTS.append((x, y-h/2, w, h, f, s))
    box(x, y-h/2, w, h, f)
    for k, q in enumerate(s): t(X(x+w/2)+(5 if rot else 0), Y(y)+(0 if rot else 20*k-6), q, 15 if k == 0 else 13, "middle", "bold" if k == 0 else "normal", rot=-90 if rot else 0)
for x, w in ((23+F, 85-F) if V240 else (36.5, 79.5), (199, 18.5)): box(x, C-17.5, w, 35, "#cfd8dc", "#78909c")
BR = lambda x, y=C, left=False: part(x+1.5*left, 8, 45.1, "#d7d7d7", "End bracket", rot=True, y=y+2.5)
if V240:
    BR(28+F, left=True); part(37.5+F, 35, 73.9, "#ffcdd2", "Fuses", "2-pole", y=C+3.35); part(72.5+F, 9, 85, "#ffe0b2", "Override switch", rot=True); part(81.5+F, 12, 52.8, "#c5e1a5", "Ground terminal", rot=True); NTR and part(81.5, 12, 52.8, "#e0e0e0", "Neutral terminal", rot=True); BR(93.5)
else:
    BR(41.5, left=True); part(51, 17.5, 73.9, "#ffcdd2", "Fuse", "1-pole", y=C+3.35); part(68.5, 9, 85, "#ffe0b2", "Override switch", rot=True); part(77.5, 12, 52.8, "#c5e1a5", "Ground terminal", rot=True); part(89.5, 6.2, 93.2, "#e0e0e0", "Neutral terminal, 4 wires", rot=True); BR(95.7)
BR(201, left=True); part(211, 6.2, 80, "#b2dfdb", "Relay", rot=True)
part(*((115, 70, 95.8) if V240 else (122, 60.3, 92)), "#fff3c4", "Contactor", *(("ABB DP60C3P-2", "(middle pole not used)") if V240 else ("ABB DP30C3P-1", "(only the right pole is used)"))); AX = 185 if V240 else 182.3; part(AX, 12.7, 52.6, "#fff9c4", "Feedback contact", rot=True); AX += 6.35
YS, TB, YT, YC, YL = (32, 4.3, 53, 56, (64, 136)) if V240 else (26.2, 3, 62, 63, (72, 128))  # terminal screws, push-on tabs left and right of the pole, wire ends at the tabs, coil tabs and lugs
TIP = 49.6 if V240 else 41.5
for x in (129, 150, 171) if V240 else (133.3, 152.15, 171):
    for k in (-1, 1): box(x-5.6, C+k*YS-6, 11.2, 12, "#cfb26b"); [box(x+u-.4, C+(-TIP if k < 0 else YS+6), .8, TIP-YS-6, "#b0603a") for u in (-TB, TB)]
A2, A1 = (139.5, 160.5) if V240 else (141.95, 162.35)  # coil tabs, one each side of the middle pole
for x, s in ((A2, "A2"), (A1, "A1")): box(x-3.15, YC-3, 6.3, 7, "#b0bec5"); t(X(x), Y(YC+7.5), s, 12, "middle")
box(218, 3.5, 2.4, 218.5, "#616161"); t(X(219), Y(0)-6, "partition", 14, "middle")
SX, SY = 16, 168; box(SX, SY, 56.6, 46.5, "#c5cae9"); t(X(SX+28.3), Y(SY+22), "Voltage sensor", 15, "middle", "bold"); t(X(SX+28.3), Y(SY+26), "Magnelab SPT-0375-300", 13, "middle")
box(221.5, 55.75, 99, 35, "#cfd8dc", "#78909c")
BX, BY = 224, 12; k = 86/1353; o.append(f'<clipPath id="cb"><rect x="{X(BX):.1f}" y="{Y(BY):.1f}" width="{86*S}" height="{122.5*S:.1f}"/></clipPath><image href="board-top.png" x="{X(BX-67*k):.1f}" y="{Y(BY-32*k):.1f}" width="{1488*k*S:.1f}" height="{1992*k*S:.1f}" clip-path="url(#cb)"/>')
MX, MY = 264, 162; m = 32/949; o.append(f'<clipPath id="mb"><rect x="{X(MX):.1f}" y="{Y(MY):.1f}" width="{32*S}" height="{52*S}"/></clipPath><image href="metering-top.png" x="{X(MX-17*m):.1f}" y="{Y(MY-13*m):.1f}" width="{984*m*S:.1f}" height="{1568*m*S:.1f}" clip-path="url(#mb)"/>')
BR(311, 73)
P = lambda px, py: (BX+(px-67)*k, BY+(py-32)*k); M = lambda px, py: (MX+(px-17)*m, MY+(py-13)*m)
# main power, straight through: in at the top, out at the bottom, on the line of the original cable (x = 125).
# L1 is on the pole next to the partition, so its current sensor's leads leave without crossing anything
L1 = lambda x: [[(x, 0), (x, 8), (171, 32), (171, YL[0])], [(171, YL[1]), (171, 187), (x, 199), (x, IH)]]
if NTR:  # ground, neutral, L2, L1 from left to right, so the big wires never cross
    CUT = {"L1": L1(133.8), "L2": [[(127, 0), (127, 8), (129, 22), (129, 64)], [(129, 136), (129, 180), (127, 194), (127, IH)]],
           "Neutral": [[(120.2, 0), (120.2, 8), (87.5, 54), (87.5, 74)], [(87.5, 125), (87.5, 147), (120.2, 200), (120.2, IH)]],
           "Ground": [[(115.5, 0), (115.5, 6), (75.5, 56), (75.5, 74)], [(75.5, 125), (75.5, 147), (115.5, 206), (115.5, IH)]]}
elif V240:
    CUT = {"L1": L1(132), "L2": [[(124, 0), (124, 8), (129, 22), (129, 64)], [(129, 136), (129, 180), (124, 194), (124, IH)]],
           "Ground": [[(117, 0), (117, 6), (87.5, 55), (87.5, 74)], [(87.5, 125), (87.5, 147), (117, 200), (117, IH)]]}
else:
    CUT = {"L1": L1(132), "Neutral": [[(124, 0), (124, 12), (92.6, 56), (92.6, 61)], [(92.6, 139), (92.6, 152), (124, 196), (124, IH)]],
           "Ground": [[(117, 0), (117, 8), (83.5, 50), (83.5, 74)], [(83.5, 125), (83.5, 147), (117, 202), (117, IH)]]}
if NTR: join(130.5, 179, "+"); join(150.5, 179, "−")
LEN = {n: sum(math.dist(a, b) for q in v for a, b in zip(q, q[1:])) for n, v in CUT.items()}
assert max(LEN.values()) <= IH, LEN  # each wire must reach with no more cable than crossed this space before the cut
for y in (-7, IH): box(114, y, 22, 7, "#9e9e9e")
mid = lambda q, f=.5: (q[1][0]+(q[2][0]-q[1][0])*f, q[1][1]+(q[2][1]-q[1][1])*f)
for n, c, w in (("Ground", GRN, 6), ("Neutral", NEU, 9 if NTR else 6), ("L2", PUR, 9), ("L1", RED, 9 if V240 else 6)):
    if n in CUT:
        for g in (0, 1): wire(c, *CUT[n][g], w=w, n="3" if n == "Ground" else "12"[g], at=mid(CUT[n][g], .42 if n == "Neutral" else .5) if n in ("Ground", "Neutral") or g == 0 else (CUT[n][g][3][0], 206 if n == "L1" else 199))
# thin mains wires: each one runs from terminal to terminal. Where three meet, two wires share a screw
f1, sw = (46.2+F, 77+F) if V240 else (59.75, 73); wx, cx, yt = 110.5 if V240 else 119, A1, YT
wire(RED, (170.3-TB, yt), (170.3-TB, 38), (f1, 38), (f1, 70), n="4", z=12, at=(f1+(10 if V240 else 6), 38))
wire(RED, (f1-1.4, 137), (f1-1.4, 163), (9, 163), (9, 180), (SX, 180), n="5", z=12, at=(f1-(10 if V240 else 16), 163)); wire(RED, (f1+1.4, 137), (f1+1.4, 151), (sw-1.4, 151), (sw-1.4, 140), n="6", z=12)
wire(RED, (sw+1.4, 140), (sw+1.4, 154), (wx, 154), (wx, 26), (212.5, 26), (212.5, 62), n="6", z=28, at=(wx, 112))
if V240:
    f2 = 63.7+F; wire(PUR, (128.3-TB, yt), (128.3-TB, 42), (f2, 42), (f2, 70), n="4", z=16, at=(f2+6, 42))
    wire(PUR, (f2-1.4, 137), (f2-1.4, 159.5), (5.5, 159.5), (5.5, 200), (SX, 200), n="5", z=16, at=(f2-1.4, 153)); wire(PUR, (f2+1.4, 137), (f2+1.4, 147), (106, 147), (106, 50.2), (A2, 50.2), (A2, YC), n="7", z=24, at=(106, 82))
else: wire(NEU, (92.6, 122.3), (107, 122.3), (107, 159.5), (5.5, 159.5), (5.5, 200), (SX, 200), n="5", z=[48, 16, 16, 16, 16], at=(30, 159.5)); wire(NEU, (92.6, 77.7), (114.5, 77.7), (114.5, 45), (A2, 45), (A2, YC), n="7", z=[48, 24, 24, 24], at=(114.5, 62))
wire(BRN, (215.7, 62), (215.7, 31), (sw-1.4, 31), (sw-1.4, 60), n="8", z=20, at=(196, 31)); wire(BRN, (sw+1.4, 60), (sw+1.4, 34.4), (cx, 34.4), (cx, YC), n="8", z=20, at=(104, 34.4))
# low-voltage wires: all leave through the partition just below the control board
a = [P(px, 1860) for px in (190, 251, 310, 370)]
RI = 48  # height of the last stretch up to a plug, from the back wall
for j_, (c, n, p) in enumerate(((GND_, "9", [(212.5, 138)]), (GND_, "9", [(215.7, 138)]), (SIG, "10", [(AX-3, 132)]), (SIG, "10", [(AX+3, 132)]))): lv(c, n, p, j_, 0, (a[j_][0], 198), a[j_], z=RI, at=[(p[0][0], 176 if j_ == 0 else 186), (a[j_][0], 176 if j_ == 0 else 186)] if j_ in (0, 2) else ())
q = [M(px, 175) for px in (322, 435, 548, 661)]
def ring(x, *label):  # Continental CTML-0350: 30.5 wide, 23.2 along the wire, clipped around it just below the contactor
    RINGS.append((x, 164)); late.append(lambda: ring_(x, label))
def ring_(x, label):
    box(x-15.25, 152.4, 30.5, 23.2, "#263238")
    for k_, l_ in enumerate(label): t(X(x), Y(164)+5+(k_-(len(label)-1)/2)*19, l_, 14 if k_ == 0 else 12.5, "middle", "bold" if k_ == 0 else "normal", "#fff")
late = []; ring(171, *(("Current sensor 1", "label side up") if NTR else ("Current sensor", "label side up")))
if not NTR: src = ([(173, 161), (199, 161)], [(173, 167), (203, 167)])
if NTR:  # second sensor on L2, facing the other way, its leads joined to the first one's
    ring(129, "Current sensor 2", "label side down")
    for c, *w in ((TEA, (131, 169), (145.7, 169), (145.7, 181)), (TEB, (131, 162), (154, 162), (154, 181)), (TEA, (169, 158), (149.4, 158), (149.4, 178), (139.8, 178), (139.8, 181)), (TEB, (169, 169), (156.1, 169), (156.1, 178), (159.8, 178), (159.8, 181))): wire(c, *w, n="12", z=12)
    src = ([(134, 181), (134, 177.5), (128, 177.5)], [(165.7, 181), (165.7, 177.5), (171.5, 177.5)])
for j_ in (0, 1): lv((TEA, TEB)[j_], "12", src[j_], j_, 1, ((251.5, 255)[j_], 198), ((251.5, 255)[j_], (151.2, 154.4)[j_]), (q[2+j_][0], (151.2, 154.4)[j_]), q[2+j_], at=[(251.5, 186)] if j_ == 0 else ())
for j_ in (0, 1): lv(SIG, "11", [(SX+56.6, (209, 212.6)[j_])], 2+j_, 1, ((262, 258.5)[j_], 198), ((262, 258.5)[j_], (160.6, 157.6)[j_]), (q[j_][0], (160.6, 157.6)[j_]), q[j_], at=[(258.5, 170)] if j_ else ())
DUCT = (74.5, DY, 189, DH); duct(74.5, 263.5, 195); [f() for f in late]
j6 = P(978, 60); l = M(945, 550); wire("#111", j6, (j6[0], 9), (314.8, 9), (314.8, l[1]), l, w=5, n="13", at=(314.8, 128))
j = [P(px, 143) for px in (255, 375)]; jx = (j[0][0]+j[1][0])/2; wire("#111", (300, IH), (300, 218.5), (318.8, 218.5), (318.8, 5.6), (jx, 5.6), (jx, j[0][1]), w=8, n="14", at=(318.8, 142))
for x in (25.5+F, 105.5) if V240 else (39, 113.5): screw(x, C)
for u, v in ((-22.225, 17.145), (22.225, -17.145)): screw(SX+28.3+u, SY+23.25+v)
for u in (3, 29):
    for v in (3, 49): screw(MX+u, MY+v)
o += dots
for n, c, x, y in tags: c = "#757575" if c == NEU else c; o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="13" fill="#fff" stroke="{c}" stroke-width="3"/>'); t(X(x), Y(y)+5.5, n, 15, "middle", "bold")
t(X(139), Y(0)-10, "from the breaker", 16, "start", "bold"); t(X(139), Y(IH)+30, "to the load", 16, "start", "bold"); [o.append(f'<rect x="{X(118):.1f}" y="{y}" width="{14*S}" height="24" fill="#eceff1" stroke="#555"/>') for y in (Y(-7)-24, Y(IH+7))]; t(X(300), Y(IH)+24, "trunk cable socket (M12)", 15, "middle")
# wire list
y0 = Y(IH)+105; t(OX, y0, "Wires", 22, w="bold"); t(OX+110, y0, "5 to 8 are 14 AWG. 9 and 10 need 600 V insulation, because they start beside mains.", 17)
# four posts for the clear cover, in spots that clear every part and wire
COVERS = [[(98, 57), (192, 58), (98, 138), (202, 152)] if V240 else [(106, 62), (189, 53), (122, 160), (200, 152)]]
LIST = (("1", "From the breaker: L1 (red) and L2 (purple) to the contactor, neutral (white) to its terminal" if NTR else "Breaker to contactor: L1 (red) and L2 (purple), full circuit size" if V240 else "From the breaker: L1 (red) to the contactor, neutral (white) to its terminal"), ("2", "To the load: L1 and L2 from the contactor, neutral from its terminal. A current sensor on each hot" if NTR else "Contactor to load, full circuit size. The current sensor clamps around L1 only" if V240 else "To the load: L1 from the contactor, neutral from its terminal. The current sensor is on L1"), ("3", "Ground: supply and load on one terminal. Its metal foot connects them to the rail and the steel panel"), ("4", "Taps: 12 AWG wires pushed onto the contactor's tabs, to the top of each fuse" if V240 else "Tap: 12 AWG wire pushed onto the contactor's L1 tab, to the top of the fuse"), ("5", "Fuse outputs to the voltage sensor: L1 to brown, L2 to blue" if V240 else "To the voltage sensor: fused L1 to brown, neutral to blue"), ("6", "Fused L1 to the override switch and to relay contact 11"), ("7", "Fused L2 to contactor coil A2" if V240 else "Neutral to contactor coil A2"),
    ("8", "Switched L1: relay contact 14 and override switch to coil A1"), ("9", "Relay coil A1 and A2 to CHANNEL 1: OUT and GND"), ("10", "Feedback contact to CHANNEL 1: COM and FB"), ("11", "Voltage sensor white and black to VOLTAGE + and −"), ("12", "Both current sensors to CURRENT + and −, joined first in the orange connectors" if NTR else "Current sensor to CURRENT + and −"), ("13", "Qwiic cable, J6 to the metering board's LINK"), ("14", "Trunk cable to J1"))
for i, (n, s) in enumerate(LIST):
    x, y = OX+(i//7)*980, y0+34+(i%7)*29; t(x, y, n, 17, w="bold"); t(x+34, y, s, 17)
# fixings, seen from the side
y1 = y0+285; t(OX, y1, "How each part is held (side views, not to scale)", 22, w="bold")
def pane(i, title, lines):
    x = OX+i*408; o.append(f'<rect x="{x}" y="{y1+20}" width="396" height="375" fill="#fff" stroke="#999"/>'); t(x+14, y1+48, title, 18, w="bold")
    for k_, s in enumerate(lines): t(x+14, y1+262+k_*24, s, 14.5)
    o.append(f'<rect x="{x+60}" y="{y1+70}" width="10" height="160" fill="#90a4ae" stroke="#455a64"/>'); return x, y1
R = lambda x, y, w, h, f, c="#333": o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="{c}" stroke-width="1.5"/>')
x, y = pane(0, "Rail and rail parts", ("Three short rails, held with M5 screws, nuts and lock", "washers. Fuses, switch, relay, ground terminal and", "control board clip on. End brackets stop them sliding.", "The control board's rail screws are behind the board.")); R(x+70, y+115, 16, 14, "#cfd8dc"); R(x+70, y+171, 16, 14, "#cfd8dc"); R(x+70, y+115, 6, 70, "#cfd8dc"); R(x+86, y+85, 170, 130, "#fff3c4"); t(x+171, y+155, "fuses, relay...", 16, "middle"); R(x+44, y+144, 40, 12, ORG)
x, y = pane(2, "Voltage sensor (490 g)", ("Flat against the panel. Two #8-32 screws with lock", "washers go in from behind the panel, into the sensor's", "own threaded holes. Measure how deep the holes are", "first, so the screws don't bottom out.")); R(x+70, y+85, 150, 130, "#c5cae9"); t(x+155, y+155, "sensor", 16, "middle"); R(x+44, y+102, 60, 11, ORG); R(x+44, y+187, 60, 11, ORG); R(x+44, y+97, 10, 21, ORG); R(x+44, y+182, 10, 21, ORG)
x, y = pane(3, "Metering board", ("Four M3 standoffs, 10 mm tall, screwed to the panel.", "The board screws onto them through its four corner", "holes. Use nylon washers under the screw heads.", "")); [R(x+70, y+q_, 60, 12, "#ffcc80") for q_ in (90, 198)]; R(x+130, y+78, 10, 144, "#1b5e20"); [R(x+140, y+q_, 12, 16, ORG) for q_ in (88, 196)]; R(x+140, y+120, 34, 40, "#74e08f"); t(x+190, y+155, "board", 16)
x, y = pane(4, "Wires", ("Tie bundles to screw-down mounts, within 50 mm of", "each end. Glands hold the power cables. Tie the", "current sensor so it can't slide. Thin wires on tabs", "get insulated crimp connectors.")); R(x+70, y+128, 26, 40, "#eeeeee"); o.append(f'<circle cx="{x+118}" cy="{y+148}" r="24" fill="none" stroke="#111" stroke-width="5"/>'); [o.append(f'<circle cx="{x+118+dx}" cy="{y+148+dy}" r="7" fill="{c}"/>') for dx, dy, c in ((-8, -8, RED), (8, -8, PUR), (0, 8, ORG))]; t(x+160, y+153, "tie mount", 16)
x, y = pane(1, "Contactor", ("Its own metal base screws flat to the plate, with four", "screws, nuts and lock washers. It is not on a rail.", "Feedback contact snaps onto its side. Fit a clear", "cover over the terminals: they are live and exposed.")); R(x+70, y+80, 6, 140, "#90a4ae"); R(x+76, y+95, 130, 110, "#fff3c4"); t(x+141, y+155, "contactor", 16, "middle"); [R(x+44, y+q_, 44, 9, ORG) for q_ in (84, 207)]
W, H = 2140, int(y1+430); open(f"box-{240 if V240 else 120}v{'-neutral' if NTR else ''}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>'+"\n".join(o)+"</svg>\n"); print(W, H); print({n: round(v) for n, v in LEN.items()}, "mm of the 225.6 mm available", file=sys.stderr)
if len(sys.argv) < 2: [subprocess.run([sys.executable, "make_box.py", a], check=True) for a in ("120", "neutral")]
