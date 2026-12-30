#!/usr/bin/env python3
"""Draws the line-voltage side of the DIN rail to scale: images/rail-line-side.svg. Run: python3 make_rail.py"""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = 5.6; o = []; RAIL = 254
END = ("End bracket", "", 9.5, 56, "#d7d7d7"); GND = ("Ground", "terminal", 12, 55, "#c5e1a5"); SW = ("Override", "switch", 9, 85, "#ffe0b2"); SEN = ("Voltage sensor", "SPT-0375-300", 48, 62, "#c5cae9"); PAR = ("Partition", "", 2, 104, "#616161"); REL = ("Relay", "", 6.2, 80, "#b2dfdb"); AUX = ("Feedback", "contact", 9, 85, "#fff9c4")
ROWS = (("240 V circuit, up to 60 A", [END, GND, ("Contactor", "ESB40 / ESB63", 54, 85, "#fff3c4"), AUX, ("2 fuses", "2-pole holder", 35, 78, "#ffcdd2"), SW, SEN, REL, PAR]),
        ("120 V circuit, up to 20 A", [END, GND, ("Contactor", "ESB25", 36, 85, "#fff3c4"), AUX, ("Fuse", "1-pole", 17.5, 78, "#ffcdd2"), SW, SEN, REL, PAR]))
def t(x, y, s, size=15, a="middle", w="normal", rot=0, c="#222"): o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{a}" font-weight="{w}" fill="{c}"' + (f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else "") + f'>{s}</text>')
def box(x, y, w, h, f, c="#333", d=""): o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{f}" stroke="{c}" stroke-width="1.6" {d}/>')
t(40, 40, "Line-voltage side of the DIN rail, seen from the front, to scale", 24, "start", "bold"); t(40, 66, "Widths in mm. The ground terminal width is an estimate. The rail in the single-circuit box (Bud NBF-32218) is 254 mm long.", 15, "start")
for r, (name, parts) in enumerate(ROWS):
    X = 40; cy = 450 + r*720; box(X, cy-17.5*S, RAIL*S, 35*S, "#eceff1", "#90a4ae"); t(X, cy-52*S-34, name, 20, "start", "bold"); x = X; tot = 0
    for a, b, w, h, f in parts:
        box(x, cy-h*S/2, w*S, h*S, f); m = x+w*S/2
        if w >= 17: t(m, cy-4, a, 15, w="bold"); t(m, cy+16, b, 13)
        elif w > 5: t(m+5, cy, (a+" "+b).strip(), 14, rot=-90, w="bold")
        else: t(m, cy-h*S/2-8, a, 14)
        t(m, cy+52*S+(16 if w != 6.2 and w != 2 else 36), f"{w:g}", 14); x += w*S; tot += w
    y = cy+52*S+52; o.append(f'<path d="M{X} {y-8}V{y+8}M{x:.1f} {y-8}V{y+8}M{X} {y}H{x:.1f}" stroke="#333" stroke-width="2" fill="none"/>'); t((X+x)/2, y-6, f"{tot:.0f} mm used by the line-voltage side", 16, w="bold")
    left = RAIL-tot; o.append(f'<path d="M{x:.1f} {y}H{X+RAIL*S:.1f}M{X+RAIL*S:.1f} {y-8}V{y+8}" stroke="#2e7d32" stroke-width="2" fill="none"/>'); t((x+X+RAIL*S)/2, y-6, f"{left:.0f} mm left", 16, w="bold", c="#2e7d32"); t((x+X+RAIL*S)/2, cy+5, "low-voltage side", 15, c="#2e7d32"); print(name, round(tot, 1), "left", round(left, 1))
# the plate that holds the voltage sensor
Y = 1580; t(40, Y, "Plate for the voltage sensor, twice the scale", 20, "start", "bold"); P = S*2; cx, cy = 330, Y+30+31*P; box(cx-23*P, cy-31*P, 46*P, 62*P, "#f5f5f5"); box(cx-23.24*P, cy-28.3*P, 46.48*P, 56.6*P, "none", "#5c6bc0", 'stroke-dasharray="8 6"')
for q in (-8, 8):
    box(cx+(q-5)*P, cy-20*P, 10*P, 40*P, "none", "#ef6c00", 'stroke-dasharray="4 4"')
    for v in (-14.875, 14.875): o.append(f'<circle cx="{cx+q*P:.1f}" cy="{cy+v*P:.1f}" r="{1.9*P:.1f}" fill="#fff" stroke="#ef6c00" stroke-width="2"/>')
for u, v in ((-17.145, 22.225), (17.145, -22.225)): o.append(f'<circle cx="{cx+u*P:.1f}" cy="{cy+v*P:.1f}" r="{2.25*P:.1f}" fill="#fff" stroke="#3949ab" stroke-width="2"/>')
for k, (s, c) in enumerate((("Plate: 46 x 62 mm, 3 mm fibreglass (FR-4), so no bare metal to ground", "#222"), ("Blue: sensor on the front, 57 x 46 mm, two #8-32 screws from behind.", "#3949ab"), ("Holes 34.3 mm apart across and 44.5 mm apart up and down.", "#3949ab"), ("Orange: two Hammond 1427DINCLIP on the back, the same clip as the control board.", "#ef6c00"), ("Holes 29.75 mm apart, clips 16 mm apart. Countersink the screws: they sit under the sensor.", "#ef6c00"), ("Mains wires leave at the top, the 0.333 V wires at the bottom.", "#222"), ("Which corners the sensor's two holes are in: check on the part before drilling.", "#222"))): t(660, cy-90+30*k, s, 16, "start", c=c)
W, H = int(80+RAIL*S), int(Y+60+62*P); open("rail-line-side.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>'+"\n".join(o)+"</svg>\n"); print(W, H)
