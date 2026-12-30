#!/usr/bin/env python3
"""Draws the inside of the single-circuit box to scale, with every wire: images/box-240v.svg, box-240v-neutral.svg (range or dryer) and box-120v.svg. Run: python3 make_box.py
Box NBF-32226: 374 x 274 mm inside. Steel back plate NBX-32926: 362 x 265 mm. All positions are in mm from the top left inside corner."""
import math, os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
V240 = sys.argv[1:] != ["120"]; NTR = sys.argv[1:] == ["neutral"]; F = -12 if NTR else 0; NEU = "#757575"
S = 5.4; OX, OY = 60, 165; o = []; RED, PUR, GRN, SIG, GND_, ORG, BRN, TEA = "#d32f2f", "#7b1fa2", "#388e3c", "#0277bd", "#37474f", "#ef6c00", "#8d3b00", "#00897b"
X = lambda x: OX+x*S; Y = lambda y: OY+y*S
def t(x, y, s, size=16, a="start", w="normal", c="#222", rot=0): o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{a}" font-weight="{w}" fill="{c}"' + (f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else "") + f'>{s}</text>')
def box(x, y, w, h, f, c="#333", e=""): o.append(f'<rect x="{X(x):.1f}" y="{Y(y):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" fill="{f}" stroke="{c}" stroke-width="1.6" {e}/>')
def wire(c, *q, w=3, n=None, at=None):
    p = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in q)
    o.append(f'<polyline points="{p}" fill="none" stroke="#fff" stroke-width="{w+3}" stroke-linejoin="round"/><polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
    if n: tags.append((n, c, *at))
def dot(x, y, c): dots.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="5.5" fill="{c}"/>')
def screw(x, y, c=ORG): o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="9" fill="#fff" stroke="{c}" stroke-width="3"/><path d="M{X(x)-5:.1f} {Y(y):.1f}h10M{X(x):.1f} {Y(y)-5:.1f}v10" stroke="{c}" stroke-width="2.5"/>')
tags, dots = [], []
t(OX, 45, f"Inside the single-circuit box: one {'240 V range or dryer circuit with a neutral, up to 60 A,' if NTR else '240 V circuit up to 60 A' if V240 else '120 V circuit up to 20 A'} with metering, to scale", 28, w="bold"); t(OX, 76, "Bud NBF-32226, door open, covers off. The original cable is cut once and the box goes in line with it. Heavy wires are drawn thinner than they are. Dot = joined. Lines that cross without a dot are not joined. Orange screws hold each part to the steel plate.", 17)
t(X(80), 130, "LINE-VOLTAGE SIDE", 18, "middle", "bold", RED); t(X(315), 130, "LOW-VOLTAGE SIDE", 18, "middle", "bold", GRN)
box(0, 0, 374, 274, "#fafafa", "#222", 'rx="14"'); box(6, 4.5, 362, 265, "#e4e8ea", "#90a4ae"); C = 118
for x, y in ((10, 9), (364, 9), (10, 265), (364, 265)): screw(x, y, "#607d8b")
def part(x, w, h, f, *s, rot=False, y=C):
    box(x, y-h/2, w, h, f)
    for k, q in enumerate(s): t(X(x+w/2)+(5 if rot else 0), Y(y)+(0 if rot else 20*k-6), q, 15 if k == 0 else 13, "middle", "bold" if k == 0 else "normal", rot=-90 if rot else 0)
for x, w in ((63+F, 85-F) if V240 else (76.5, 79.5), (239, 18.5)): box(x, C-17.5, w, 35, "#cfd8dc", "#78909c")
if V240:
    part(68+F, 9.5, 56, "#d7d7d7", "End bracket", rot=True); part(77.5+F, 35, 78, "#ffcdd2", "Fuses", "2-pole"); part(112.5+F, 9, 85, "#ffe0b2", "Override switch", rot=True); part(121.5+F, 12, 55, "#c5e1a5", "Ground terminal", rot=True); NTR and part(121.5, 12, 55, "#e0e0e0", "Neutral terminal", rot=True); part(133.5, 9.5, 56, "#d7d7d7", "End bracket", rot=True)
else:
    part(81.5, 9.5, 56, "#d7d7d7", "End bracket", rot=True); part(91, 17.5, 78, "#ffcdd2", "Fuse", "1-pole"); part(108.5, 9, 85, "#ffe0b2", "Override switch", rot=True); part(117.5, 12, 55, "#c5e1a5", "Ground terminal", rot=True); part(129.5, 12, 55, "#e0e0e0", "Neutral terminal", rot=True); part(141.5, 9.5, 56, "#d7d7d7", "End bracket", rot=True)
part(241, 9.5, 56, "#d7d7d7", "End bracket", rot=True); part(251, 6.2, 80, "#b2dfdb", "Relay", rot=True)
part(*((155, 70, 95.8) if V240 else (164.7, 60.3, 92)), "#fff3c4", "Contactor", *(("ABB DP60C3P-2", "(middle pole not used)") if V240 else ("ABB DP30C3P-1", "(only the right pole is used)"))); part(225, 13, 60, "#fff9c4", "Feedback contact", rot=True)
YT = (74, 162) if V240 else (76, 160)
for x in (167, 190, 213) if V240 else (175, 194, 213):
    for y in YT: box(x-5.8, y-5, 11.6, 10, "#cfb26b"); box(x-5, y+(-10.5 if y < C else 5), 3, 5.5, "#b0603a"); box(x+2, y+(-10.5 if y < C else 5), 3, 5.5, "#b0603a")
CO = 175 if V240 else 181.6
box(CO, YT[0]-9.4, 2.5, 6, "#b0bec5"); box(CO+(4.5 if V240 else 3.4), YT[0]-9.4, 2.5, 6, "#b0bec5"); t(X(CO+3.2), Y(YT[0]+(1 if V240 else 9)), "coil", 13, "middle")
box(258, 4.5, 2, 265, "#616161"); t(X(259), Y(0)-6, "partition", 14, "middle")
SX, SY = 198, 215; box(SX, SY, 56.6, 46.5, "#c5cae9"); t(X(SX+28.3), Y(SY+22), "Voltage sensor", 15, "middle", "bold"); t(X(SX+28.3), Y(SY+26), "Magnelab SPT-0375-300", 13, "middle")
box(262, 57.75, 104, 35, "#cfd8dc", "#78909c")
BX, BY = 267, 14; k = 86/1353; o.append(f'<clipPath id="cb"><rect x="{X(BX):.1f}" y="{Y(BY):.1f}" width="{86*S}" height="{122.5*S:.1f}"/></clipPath><image href="board-top.png" x="{X(BX-67*k):.1f}" y="{Y(BY-32*k):.1f}" width="{1488*k*S:.1f}" height="{1992*k*S:.1f}" clip-path="url(#cb)"/>')
MX, MY = 302, 178; m = 32/949; o.append(f'<clipPath id="mb"><rect x="{X(MX):.1f}" y="{Y(MY):.1f}" width="{32*S}" height="{52*S}"/></clipPath><image href="metering-top.png" x="{X(MX-17*m):.1f}" y="{Y(MY-13*m):.1f}" width="{984*m*S:.1f}" height="{1568*m*S:.1f}" clip-path="url(#mb)"/>')
part(354, 9.5, 56, "#d7d7d7", "End bracket", rot=True, y=75)
P = lambda px, py: (BX+(px-67)*k, BY+(py-32)*k); M = lambda px, py: (MX+(px-17)*m, MY+(py-13)*m)
# main power, straight through: in at the top, out at the bottom, on the line of the original cable (x = 180).
# L1 is on the pole next to the partition, so the current sensor's leads leave without crossing anything
CUT = {"L1": [[(185, 0), (185, 22), (213, 47), (213, 76)], [(213, 160), (213, 192), (185, 214), (185, 274)]],
       "L2": [[(175, 0), (175, 22), (167, 38), (167, 76)], [(167, 160), (167, 205), (175, 217), (175, 274)]],
       "Ground": [[(180, 0), (180, 10), (125, 70), (125, 92)], [(130, 143), (130, 165), (180, 235), (180, 274)]]}
if not V240:
    CUT["Ground"] = [[(180, 0), (180, 5), (121, 75), (121, 92)], [(126, 143), (126, 155), (180, 240), (180, 274)]]; del CUT["L2"]
    CUT["Neutral"] = [[(175, 0), (175, 24), (135.5, 70), (135.5, 92)], [(133.5, 143), (133.5, 150), (175, 205), (175, 274)]]
if NTR:  # ground, neutral, L2, L1 from left to right, so the big wires never cross
    CUT = {"L1": [[(187, 0), (187, 22), (213, 47), (213, 76)], [(213, 160), (213, 192), (187, 214), (187, 274)]],
           "L2": [[(181, 0), (181, 22), (167, 38), (167, 76)], [(167, 160), (167, 205), (181, 222), (181, 274)]],
           "Neutral": [[(176, 0), (176, 20), (127.5, 70), (127.5, 92)], [(125.5, 143), (125.5, 165), (176, 235), (176, 274)]],
           "Ground": [[(171, 0), (171, 5), (113, 75), (113, 92)], [(118, 143), (118, 165), (171, 245), (171, 274)]]}
LEN = {n: sum(math.dist(a, b) for q in v for a, b in zip(q, q[1:])) for n, v in CUT.items()}
assert max(LEN.values()) <= 274, LEN  # each wire must reach with no more cable than the 274 mm that crossed this space before the cut
for x in (180,):
    for y in (-7, 274): box(x-11, y, 22, 7, "#9e9e9e")
if V240:
    wire(GRN, *CUT["Ground"][0], w=6, n="3", at=(142, 40) if NTR else (150, 42.7)); wire(GRN, *CUT["Ground"][1], w=6, n="3", at=(141.2, 200) if NTR else (150, 193))
    wire(RED, *CUT["L1"][0], w=9, n="1", at=(199, 34.5)); wire(PUR, *CUT["L2"][0], w=9, n="1", at=(174, 30) if NTR else (171, 30))
    wire(RED, *CUT["L1"][1], w=9, n="2", at=(187, 226) if NTR else (185, 226)); wire(PUR, *CUT["L2"][1], w=9, n="2", at=(181, 234) if NTR else (175, 232))
    wire(GRN, (125+F, 143), (125+F, 225), w=3); screw(125+F, 225, GRN)
    if NTR: wire(NEU, *CUT["Neutral"][0], w=9, n="1", at=(151.75, 45)); wire(NEU, *CUT["Neutral"][1], w=9, n="2", at=(152.2, 202))
    # taps on the push-on tabs
    wire(RED, (209.5, 66), (209.5, 55), (86.2+F, 55), (86.2+F, 81), n="4", at=(100+F, 55)); wire(PUR, (163.5, 66), (163.5, 60), (103.7+F, 60), (103.7+F, 81), n="4", at=(110+F, 60))
    # fused wires
    wire(RED, (86.2+F, 155), (86.2+F, 172), (117+F, 172), (117+F, 158)); wire(RED, (86.2+F, 172), (86.2+F, 252), (198, 252), n="5", at=(110, 252)); dot(86.2+F, 172, RED)
    wire(PUR, (103.7+F, 155), (103.7+F, 242), (198, 242), n="5", at=(118, 242)); wire(PUR, (103.7+F, 165), (146, 165), (146, 64), (176.2, 64), (176.2, 68), n="7", at=(146, 100)); dot(103.7+F, 165, PUR)
    wire(RED, (117+F, 172), (150.5, 172), (150.5, 44), (252.5, 44), (252.5, 80), n="6", at=(150.5, 125)); dot(117+F, 172, RED)
    wire(BRN, (255.7, 80), (255.7, 50), (117+F, 50), (117+F, 78), n="8", at=(236, 50)); wire(BRN, (180.7, 50), (180.7, 68)); dot(180.7, 50, BRN)
else:
    wire(GRN, *CUT["Ground"][0], w=6, n="3", at=(150, 40.6)); wire(GRN, *CUT["Ground"][1], w=6, n="3", at=(141, 178.6))
    wire(RED, *CUT["L1"][0], w=6, n="1", at=(199, 34.5)); wire(NEU, *CUT["Neutral"][0], w=6, n="1", at=(164.3, 36.5))
    wire(RED, *CUT["L1"][1], w=6, n="2", at=(185, 226)); wire(NEU, *CUT["Neutral"][1], w=6, n="2", at=(163, 189))
    wire(GRN, (121, 143), (121, 225), w=3); screw(121, 225, GRN)
    # tap on the push-on tab, and the thin neutral from the neutral terminal
    wire(RED, (209.5, 68), (209.5, 55), (99.75, 55), (99.75, 81), n="4", at=(110, 55))
    wire(RED, (99.75, 155), (99.75, 172), (113, 172), (113, 158)); wire(RED, (99.75, 172), (99.75, 252), (198, 252), n="5", at=(120, 252)); dot(99.75, 172, RED)
    wire(NEU, (138.5, 143), (138.5, 242), (198, 242), n="5", at=(138.5, 226)); wire(NEU, (138.5, 164), (154.5, 164), (154.5, 63), (182.8, 63), (182.8, 69), n="7", at=(154.5, 100)); dot(138.5, 164, NEU)
    wire(RED, (113, 172), (159, 172), (159, 44), (252.5, 44), (252.5, 80), n="6", at=(159, 130)); dot(113, 172, RED)
    wire(BRN, (255.7, 80), (255.7, 50), (113, 50), (113, 78), n="8", at=(236, 50)); wire(BRN, (186.3, 50), (186.3, 69)); dot(186.3, 50, BRN)
# low-voltage wires: all leave straight through the partition, bottom right of the contactor
a = [P(px, 1860) for px in (190, 251, 310, 370)]
wire(GND_, (252.5, 156), (252.5, 147), (a[0][0], 147), a[0], n="9", at=(264.5, 147)); wire(GND_, (255.7, 156), (255.7, 152), (a[1][0], 152), a[1], n="9", at=(268.5, 152))
wire(SIG, (228.5, 146), (228.5, 169), (a[2][0], 169), a[2], n="10", at=(245, 169)); wire(SIG, (234.5, 146), (234.5, 163), (a[3][0], 163), a[3], n="10", at=(250, 163))
q = [M(px, 175) for px in (322, 435, 548, 661)]
o.append(f'<ellipse cx="{X(213)}" cy="{Y(183)}" rx="46" ry="18" fill="none" stroke="#263238" stroke-width="13"/>'); wire(RED, (213, 178), (213, 182.6), w=9 if V240 else 6); t(X(203), Y(183)+5, "Sensor 1, arrow down" if NTR else "Current sensor", 14, "end", "bold")
if NTR:  # second sensor on L2, facing the other way, its leads joined to the first one's
    o.append(f'<ellipse cx="{X(167)}" cy="{Y(197)}" rx="46" ry="18" fill="none" stroke="#263238" stroke-width="13"/>'); wire(PUR, (167, 192), (167, 196.6), w=9); t(X(177), Y(191), "Sensor 2, arrow up", 14, "start", "bold")
    wire(TEA, (173, 195), (230, 195), (230, 181)); wire(TEA, (173, 199), (225, 199), (225, 185)); dot(225, 185, TEA); dot(230, 181, TEA)
wire(TEA, (219, 181), (284, 181), (284, 170), (q[2][0], 170), q[2], n="12", at=(245, 181)); wire(TEA, (219, 185), (287, 185), (287, 173), (q[3][0], 173), q[3], n="12", at=(251, 185))
wire(SIG, (254.6, 232), (291, 232), (291, 176), (q[0][0], 176), q[0], n="11", at=(270, 232)); wire(SIG, (254.6, 238), (295, 238), (295, 178.5), (q[1][0], 178.5), q[1], n="11", at=(276, 238))
j6 = P(978, 60); l = M(945, 550); wire("#111", j6, (j6[0], 10.5), (358.5, 10.5), (358.5, l[1]), l, w=5, n="13", at=(358.5, 150))
j = [P(px, 143) for px in (255, 375)]; jx = (j[0][0]+j[1][0])/2; wire("#111", (345, 274), (345, 255), (365, 255), (365, 6.8), (jx, 6.8), (jx, j[0][1]), w=8, n="14", at=(365, 200))
for x in ((65.5+F, 145.5) if V240 else (79, 153.5)) + (264.5, 364): screw(x, C if x < 200 else 75)
for u, v in ((-22.225, 17.145), (22.225, -17.145)): screw(SX+28.3+u, SY+23.25+v)
for u in (3, 29):
    for v in (3, 49): screw(MX+u, MY+v)
o += dots
for n, c, x, y in tags: o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="13" fill="#fff" stroke="{c}" stroke-width="3"/>'); t(X(x), Y(y)+5.5, n, 15, "middle", "bold")
t(X(194), Y(0)-10, "from the breaker", 16, "start", "bold"); t(X(194), Y(274)+30, "to the load", 16, "start", "bold"); [o.append(f'<rect x="{X(173):.1f}" y="{y}" width="{14*S}" height="24" fill="#eceff1" stroke="#555"/>') for y in (Y(-7)-24, Y(281))]; t(X(340), Y(274)+24, "trunk cable socket (M12)", 15, "middle")
# wire list
y0 = Y(274)+105; t(OX, y0, "Wires", 22, w="bold")
for i, (n, s) in enumerate((("1", "From the breaker: L1 (red) and L2 (purple) to the contactor, neutral (grey) to its terminal" if NTR else "Breaker to contactor: L1 (red) and L2 (purple), full circuit size" if V240 else "From the breaker: L1 (red) to the contactor, neutral (grey) to its terminal"), ("2", "To the load: L1 and L2 from the contactor, neutral from its terminal. A current sensor on each hot" if NTR else "Contactor to load, full circuit size. The current sensor clamps around L1 only" if V240 else "To the load: L1 from the contactor, neutral from its terminal. The current sensor is on L1"), ("3", "Ground: supply, load and steel panel all land on the ground terminal"), ("4", "Taps: thin wires pushed onto the contactor's tabs, to the top of each fuse" if V240 else "Tap: thin wire pushed onto the contactor's L1 tab, to the top of the fuse"), ("5", "Fuse outputs to the voltage sensor: L1 to brown, L2 to blue" if V240 else "To the voltage sensor: fused L1 to brown, neutral to blue"), ("6", "Fused L1 to the override switch and to relay contact 11"), ("7", "Fused L2 to contactor coil A2" if V240 else "Neutral to contactor coil A2"),
    ("8", "Switched L1: relay contact 14 and override switch to coil A1"), ("9", "Relay coil A1 and A2 to CHANNEL 1: OUT and GND"), ("10", "Feedback contact to CHANNEL 1: COM and FB"), ("11", "Voltage sensor white and black to VOLTAGE + and −"), ("12", "Both current sensors to CURRENT + and −, joined in parallel. The one on L2 faces the other way" if NTR else "Current sensor to CURRENT + and −"), ("13", "Qwiic cable, J6 to the metering board's LINK"), ("14", "Trunk cable to J1"))):
    x, y = OX+(i//7)*980, y0+34+(i%7)*29; t(x, y, n, 17, w="bold"); t(x+34, y, s, 17)
# fixings, seen from the side
y1 = y0+285; t(OX, y1, "How each part is held (side views, not to scale)", 22, w="bold")
def pane(i, title, lines):
    x = OX+i*408; o.append(f'<rect x="{x}" y="{y1+20}" width="396" height="375" fill="#fff" stroke="#999"/>'); t(x+14, y1+48, title, 18, w="bold")
    for k_, s in enumerate(lines): t(x+14, y1+262+k_*24, s, 14.5)
    o.append(f'<rect x="{x+60}" y="{y1+70}" width="10" height="160" fill="#90a4ae" stroke="#455a64"/>'); return x, y1
R = lambda x, y, w, h, f, c="#333": o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="{c}" stroke-width="1.5"/>')
x, y = pane(0, "Rail and rail parts", ("Three short rails, held with M5 screws, nuts and lock", "washers. Fuses, switch, relay, ground terminal and", "control board clip on. End brackets stop them sliding.", "The plate itself has four screws into the box.")); R(x+70, y+115, 16, 14, "#cfd8dc"); R(x+70, y+171, 16, 14, "#cfd8dc"); R(x+70, y+115, 6, 70, "#cfd8dc"); R(x+86, y+85, 170, 130, "#fff3c4"); t(x+171, y+155, "fuses, relay...", 16, "middle"); R(x+44, y+144, 40, 12, ORG)
x, y = pane(2, "Voltage sensor (490 g)", ("Flat against the panel. Two #8-32 screws with lock", "washers go in from behind the panel, into the sensor's", "own threaded holes. Measure how deep the holes are", "first, so the screws don't bottom out.")); R(x+70, y+85, 150, 130, "#c5cae9"); t(x+155, y+155, "sensor", 16, "middle"); R(x+44, y+102, 60, 11, ORG); R(x+44, y+187, 60, 11, ORG); R(x+44, y+97, 10, 21, ORG); R(x+44, y+182, 10, 21, ORG)
x, y = pane(3, "Metering board", ("Four M3 standoffs, 10 mm tall, screwed to the panel.", "The board screws onto them through its four corner", "holes. Use nylon washers under the screw heads.", "")); [R(x+70, y+q_, 60, 12, "#ffcc80") for q_ in (90, 198)]; R(x+130, y+78, 10, 144, "#1b5e20"); [R(x+140, y+q_, 12, 16, ORG) for q_ in (88, 196)]; R(x+140, y+120, 34, 40, "#74e08f"); t(x+190, y+155, "board", 16)
x, y = pane(4, "Wires", ("Tie bundles to screw-down mounts, within 50 mm of", "each end. Glands hold the power cables. Tie the", "current sensor so it can't slide. Thin wires on tabs", "get insulated crimp connectors.")); R(x+70, y+128, 26, 40, "#eeeeee"); o.append(f'<circle cx="{x+118}" cy="{y+148}" r="24" fill="none" stroke="#111" stroke-width="5"/>'); [o.append(f'<circle cx="{x+118+dx}" cy="{y+148+dy}" r="7" fill="{c}"/>') for dx, dy, c in ((-8, -8, RED), (8, -8, PUR), (0, 8, ORG))]; t(x+160, y+153, "tie mount", 16)
x, y = pane(1, "Contactor", ("Its own metal base screws flat to the plate, with four", "screws, nuts and lock washers. It is not on a rail.", "Feedback contact snaps onto its side. Fit a clear", "cover over the terminals: they are live and exposed.")); R(x+70, y+80, 6, 140, "#90a4ae"); R(x+76, y+95, 130, 110, "#fff3c4"); t(x+141, y+155, "contactor", 16, "middle"); [R(x+44, y+q_, 44, 9, ORG) for q_ in (84, 207)]
W, H = 2140, int(y1+430); open(f"box-{240 if V240 else 120}v{'-neutral' if NTR else ''}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>'+"\n".join(o)+"</svg>\n"); print(W, H); print({n: round(v) for n, v in LEN.items()}, "mm of the 274 mm available", file=sys.stderr)
if len(sys.argv) < 2: [subprocess.run([sys.executable, "make_box.py", a], check=True) for a in ("120", "neutral")]
