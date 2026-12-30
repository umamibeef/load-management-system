#!/usr/bin/env python3
"""Draws the inside of the single-circuit box to scale, with every wire: images/box-240v.svg. Run: python3 make_box.py
Box NBF-32218: 280 x 178 mm inside. Back panel: 267 x 170 mm. All positions are in mm from the top left inside corner."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = 7; OX, OY = 60, 130; o = []; RED, PUR, GRN, SIG, GND_, ORG, BRN, TEA = "#d32f2f", "#7b1fa2", "#388e3c", "#0277bd", "#37474f", "#ef6c00", "#8d3b00", "#00897b"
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
t(OX, 45, "Inside the single-circuit box: one 240 V circuit with metering, to scale", 28, w="bold"); t(OX, 76, "Bud NBF-32218 seen from the front, door open. Wires are drawn over the parts so you can follow them. Heavy wires are drawn thinner than they are. Dot = joined. Orange screws = what holds each part to the steel back panel.", 17)
t(X(70), 115, "LINE-VOLTAGE SIDE", 18, "middle", "bold", RED); t(X(210), 115, "LOW-VOLTAGE SIDE", 18, "middle", "bold", GRN)
box(0, 0, 280, 178, "#fafafa", "#222", 'rx="14"'); box(6.5, 4, 267, 170, "#e4e8ea", "#90a4ae"); C = 81
for x, y in ((10, 8), (270, 8), (10, 170), (270, 170)): screw(x, y, "#607d8b")
box(6.5, C-17.5, 254, 35, "#cfd8dc", "#78909c")
def part(x, w, h, f, *s, rot=False, y=C):
    box(x, y-h/2, w, h, f)
    for k, q in enumerate(s): t(X(x+w/2)+(5 if rot else 0), Y(y)+(0 if rot else 20*k-6), q, 15 if k == 0 else 13, "middle", "bold" if k == 0 else "normal", rot=-90 if rot else 0)
part(6.5, 9.5, 56, "#d7d7d7", "End bracket", rot=True); part(16, 12, 55, "#c5e1a5", "Ground terminal", rot=True); part(28, 54, 85, "#fff3c4", "Contactor", "ESB40 or ESB63"); part(82, 9, 85, "#fff9c4", "Feedback contact", rot=True); part(91, 35, 78, "#ffcdd2", "Fuses", "2-pole"); part(126, 9, 85, "#ffe0b2", "Override switch", rot=True); part(135, 6.2, 80, "#b2dfdb", "Relay", rot=True)
box(141.2, 4, 2, 170, "#616161"); t(X(142.2), Y(0)-6, "partition", 14, "middle")
SX, SY = 84, 126.4; box(SX, SY, 56.6, 46.5, "#c5cae9"); t(X(SX+28.3), Y(SY+21), "Voltage sensor", 15, "middle", "bold"); t(X(SX+28.3), Y(SY+24.5), "Magnelab SPT-0375-300", 13, "middle")
# the two boards, from their pictures
BX, BY = 146, 19.8; k = 86/1353; o.append(f'<image href="board-top.png" x="{X(BX-67*k):.1f}" y="{Y(BY-32*k):.1f}" width="{1488*k*S:.1f}" height="{1992*k*S:.1f}" style="mix-blend-mode:normal" clip-path="url(#cb)"/><clipPath id="cb"><rect x="{X(BX):.1f}" y="{Y(BY):.1f}" width="{86*S}" height="{122.5*S:.1f}"/></clipPath>')
MX, MY = 234.5, 119; m = 32/949; o.append(f'<clipPath id="mb"><rect x="{X(MX):.1f}" y="{Y(MY):.1f}" width="{32*S}" height="{52*S}"/></clipPath><image href="metering-top.png" x="{X(MX-17*m):.1f}" y="{Y(MY-13*m):.1f}" width="{984*m*S:.1f}" height="{1568*m*S:.1f}" clip-path="url(#mb)"/>')
part(232.8, 9.5, 56, "#d7d7d7", "End bracket", rot=True)
P = lambda px, py: (BX+(px-67)*k, BY+(py-32)*k); M = lambda px, py: (MX+(px-17)*m, MY+(py-13)*m)
# main power
wire(RED, (4, 178), (4, 12), (40, 12), (40, 41), w=9, n="1", at=(4, 150)); wire(PUR, (14.2, 178), (14.2, 19), (62, 19), (62, 41), w=9, n="1", at=(14.2, 160))
wire(RED, (40, 121), (40, 178), w=9, n="2", at=(40, 167)); wire(PUR, (62, 121), (62, 178), w=9, n="2", at=(62, 167))
wire(GRN, (20, 178), (20, 106), w=6, n="3", at=(20, 140)); wire(GRN, (27, 178), (27, 128), (24.5, 124), (24.5, 106), w=6, n="3", at=(27, 150)); wire(GRN, (17, 166), (22.6, 166), (22.6, 106), w=3); screw(17, 166, GRN)
# taps, fuses, coil, sensor input
wire(RED, (40, 34), (99.5, 34), (99.5, 45), n="4", at=(88, 34)); dot(40, 34, RED); wire(PUR, (62, 28), (117.5, 28), (117.5, 45), n="4", at=(105, 28)); dot(62, 28, PUR)
wire(RED, (99.5, 117), (99.5, 122.5), (130.5, 122.5), (130.5, 120)); dot(99.5, 122.5, RED); wire(RED, (99.5, 122.5), (75.5, 122.5), (75.5, 139), (84, 139), n="5", at=(75.5, 131))
wire(PUR, (117.5, 117), (117.5, 119.5), (80, 119.5), (80, 160), (84, 160), n="5", at=(80, 152)); wire(PUR, (83.4, 119.5), (83.4, 38), (78, 38), (78, 42), n="7", at=(83.4, 60)); dot(83.4, 119.5, PUR)
wire(RED, (122.5, 122.5), (122.5, 37), (136.8, 37), (136.8, 43), n="6", at=(122.5, 60)); dot(122.5, 122.5, RED)
wire(BRN, (139.6, 43), (139.6, 22), (71, 22), (71, 42), n="8", at=(95, 22)); wire(BRN, (130.5, 40), (130.5, 22)); dot(130.5, 22, BRN)
# low-voltage wires
a = [P(px, 1860) for px in (190, 251, 310, 370)]
wire(GND_, (136.8, 119), (136.8, 146), (a[0][0], 146), a[0], n="9", at=(148, 146)); wire(GND_, (139.6, 119), (139.6, 149.5), (a[1][0], 149.5), a[1], n="9", at=(149.5, 149.5))
wire(SIG, (85.4, 121), (85.4, 175.8), (a[2][0], 175.8), a[2], n="10", at=(110, 175.8)); wire(SIG, (88.8, 121), (88.8, 124.8), (138.2, 124.8), (138.2, 153), (a[3][0], 153), a[3], n="10", at=(112, 124.8))
q = [M(px, 175) for px in (322, 435, 548, 661)]
wire(SIG, (140.6, 157), (228, 157), (228, 115), (q[0][0], 115), q[0], n="11", at=(185, 157)); wire(SIG, (140.6, 161), (230.5, 161), (230.5, 112.5), (q[1][0], 112.5), q[1], n="11", at=(197, 161))
o.append(f'<ellipse cx="{X(40)}" cy="{Y(150)}" rx="50" ry="19" fill="none" stroke="#263238" stroke-width="13"/>'); wire(RED, (40, 146), (40, 149.6), w=9)
wire(TEA, (47, 149), (51, 149), (51, 169), (232, 169), (232, 110), (q[2][0], 110), q[2], n="12", at=(170, 169)); wire(TEA, (47, 151.5), (48.7, 151.5), (48.7, 172), (233.7, 172), (233.7, 107.5), (q[3][0], 107.5), q[3], n="12", at=(182, 172))
j6 = P(978, 60); l = M(945, 550); wire("#111", j6, (j6[0], 13), (274, 13), (274, l[1]), l, w=5, n="13", at=(274, 60))
j = [P(px, 143) for px in (255, 375)]; wire("#111", (225, 178), (225, 164), (144.8, 164), (144.8, 12), ((j[0][0]+j[1][0])/2, 12), ((j[0][0]+j[1][0])/2, j[0][1]), w=8, n="14", at=(144.8, 80))
# what holds the parts
for x in (14, 134, 254): screw(x, C)
for u, v in ((-22.225, 17.145), (22.225, -17.145)): screw(SX+28.3+u, SY+23.25+v)
for u in (3, 29):
    for v in (3, 49): screw(MX+u, MY+v)
o += dots
for n, c, x, y in tags: o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="13" fill="#fff" stroke="{c}" stroke-width="3"/>'); t(X(x), Y(y)+5.5, n, 15, "middle", "bold")
t(X(10), Y(178)+24, "from the breaker", 15, "middle"); t(X(46), Y(178)+24, "to the load", 15, "middle"); t(X(225), Y(178)+24, "trunk cable socket (M12)", 15, "middle")
# wire list
y0 = Y(178)+70; t(OX, y0, "Wires", 22, w="bold")
for i, (n, s) in enumerate((("1", "Breaker to contactor: L1 (red) and L2 (purple), full circuit size"), ("2", "Contactor to load, full circuit size. The current sensor clamps around L1 only"), ("3", "Ground: supply, load and steel panel all land on the ground terminal"), ("4", "Taps: from the contactor's breaker side to the top of each fuse"), ("5", "Fuse outputs to the voltage sensor: L1 to brown, L2 to blue"), ("6", "Fused L1 to the override switch and to relay contact 11"), ("7", "Fused L2 to contactor coil A2"),
    ("8", "Switched L1: relay contact 14 and override switch to coil A1"), ("9", "Relay coil A1 and A2 to CHANNEL 1: OUT and GND"), ("10", "Feedback contact to CHANNEL 1: COM and FB"), ("11", "Voltage sensor white and black to VOLTAGE + and −"), ("12", "Current sensor to CURRENT + and −"), ("13", "Qwiic cable, J6 to the metering board's LINK"), ("14", "Trunk cable to J1"))):
    x, y = OX+(i//7)*980, y0+34+(i%7)*29; t(x, y, n, 17, w="bold"); t(x+34, y, s, 17)
# fixings, seen from the side
y1 = y0+285; t(OX, y1, "How each part is held (side views, not to scale)", 22, w="bold")
def pane(i, title, lines):
    x = OX+i*490; o.append(f'<rect x="{x}" y="{y1+20}" width="470" height="375" fill="#fff" stroke="#999"/>'); t(x+14, y1+48, title, 18, w="bold")
    for k_, s in enumerate(lines): t(x+14, y1+262+k_*24, s, 16)
    o.append(f'<rect x="{x+60}" y="{y1+70}" width="10" height="160" fill="#90a4ae" stroke="#455a64"/>'); return x, y1
R = lambda x, y, w, h, f, c="#333": o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="{c}" stroke-width="1.5"/>')
x, y = pane(0, "Rail and rail parts", ("Rail: three M5 screws, nuts and lock washers through", "the steel panel. Contactor, fuses, switch, relay and the", "control board clip on. An end bracket at each end stops", "them sliding. Panel: four screws into the box's bosses.")); R(x+70, y+115, 16, 14, "#cfd8dc"); R(x+70, y+171, 16, 14, "#cfd8dc"); R(x+70, y+115, 6, 70, "#cfd8dc"); R(x+86, y+85, 170, 130, "#fff3c4"); t(x+171, y+155, "contactor", 16, "middle"); R(x+44, y+144, 40, 12, ORG)
x, y = pane(1, "Voltage sensor (490 g)", ("Flat against the panel. Two #8-32 screws with lock", "washers go in from behind the panel, into the sensor's", "own threaded holes. Measure how deep the holes are", "first, so the screws don't bottom out.")); R(x+70, y+85, 150, 130, "#c5cae9"); t(x+155, y+155, "sensor", 16, "middle"); R(x+44, y+102, 60, 11, ORG); R(x+44, y+187, 60, 11, ORG); R(x+44, y+97, 10, 21, ORG); R(x+44, y+182, 10, 21, ORG)
x, y = pane(2, "Metering board", ("Four M3 standoffs, 10 mm tall, screwed to the panel.", "The board screws onto them through its four corner", "holes. Use nylon washers under the screw heads.", "")); [R(x+70, y+q_, 60, 12, "#ffcc80") for q_ in (90, 198)]; R(x+130, y+78, 10, 144, "#1b5e20"); [R(x+140, y+q_, 12, 16, ORG) for q_ in (88, 196)]; R(x+140, y+120, 34, 40, "#74e08f"); t(x+190, y+155, "board", 16)
x, y = pane(3, "Wires", ("Tie each bundle to screw-down tie mounts on the panel,", "within 50 mm of each end. Power cables are held by", "their glands. The current sensor closes around L1; tie", "it so it can't slide. Ferrules on every stranded wire.")); R(x+70, y+128, 26, 40, "#eeeeee"); o.append(f'<circle cx="{x+118}" cy="{y+148}" r="24" fill="none" stroke="#111" stroke-width="5"/>'); [o.append(f'<circle cx="{x+118+dx}" cy="{y+148+dy}" r="7" fill="{c}"/>') for dx, dy, c in ((-8, -8, RED), (8, -8, PUR), (0, 8, ORG))]; t(x+160, y+153, "tie mount", 16)
W, H = 2080, int(y1+430); open("box-240v.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>'+"\n".join(o)+"</svg>\n"); print(W, H)
