#!/usr/bin/env python3
"""Draws the line-voltage side of the DIN rail to scale: images/rail-line-side.svg. Run: python3 make_rail.py"""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = 5.6; o = []; RAIL = 254
END = ("End bracket", "", 9.5, 56, "#d7d7d7"); GND = ("Ground", "terminal", 12, 55, "#c5e1a5"); SW = ("Override", "switch", 9, 85, "#ffe0b2"); PAR = ("Partition", "", 2, 104, "#616161"); REL = ("Relay", "", 6.2, 80, "#b2dfdb"); AUX = ("Feedback", "contact", 9, 85, "#fff9c4")
ROWS = (("240 V circuit, up to 60 A", [END, GND, ("Contactor", "ESB40 / ESB63", 54, 85, "#fff3c4"), AUX, ("2 fuses", "2-pole holder", 35, 78, "#ffcdd2"), SW, REL, PAR]),
        ("120 V circuit, up to 20 A", [END, GND, ("Contactor", "ESB25", 36, 85, "#fff3c4"), AUX, ("Fuse", "1-pole", 17.5, 78, "#ffcdd2"), SW, REL, PAR]))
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
t(40, 1580, "Not on the rail: the voltage sensor (SPT-0375-300, 57 x 46 x 37 mm, screwed down inside the line-voltage side) and the current sensor (clamped on the wire).", 16, "start")
W, H = int(80+RAIL*S), 1620; open("rail-line-side.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>'+"\n".join(o)+"</svg>\n"); print(W, H)
