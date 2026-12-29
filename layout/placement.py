#!/usr/bin/env python3
"""Rough part placement for the 108 x 80 mm board, to scale. Writes placement.svg.

x runs along the rail, y runs down from the top edge, in mm. Sizes are typical
body or courtyard sizes, not final footprints.
"""
import os
W, H = 80, 108
UX0, UX1, UY0, UY1 = 8, 72, 2.5, 105.5     # estimated area clear of the carrier
C = dict(conn="#cfe3d4", power="#f6d9b8", out="#f3c3bd", proc="#c9d7f0", inp="#e3d3ee", ui="#f5ebb0")
P = [  # name, note, x, y, w, h, kind
 ("J2","outputs",8,3,27,12,"conn"), ("J7","door LED",37,3,11,5,"conn"), ("J6","metering",50,3,21,5,"conn"),
 ("RGB","",37,9,6,6,"ui"), ("PWR","",44,10,4,4,"ui"), ("BEAT","",48.8,10,4,4,"ui"), ("J4","display",54,9,17,6.5,"conn"),
 ("D2","",60.7,88.5,5,16,"power"), ("D1","",67.2,85.5,4,13,"power"), ("C1","bulk",49.7,85.5,10,10,"power"),
 ("F1","fuse",36.5,96.2,23,9,"power"), ("J1","trunk",8,93,27,12,"conn"),
 ("U2","5 V",37.3,87.2,11.6,8.5,"power"), ("D3","",29.5,77,13,4,"power"), ("D4","USB",29.5,72.2,13,4,"power"),
 ("U3","3.3 V",29.2,81.8,7.5,7.2,"power"), ("U4","CAN",9,84,8,7,"proc"), ("CAN","",9,79,4,4,"ui"), ("JP1","term.",9,74,6,3.5,"conn"),
 ("U1","ESP32-S3",9,38,18,25.5,"proc"), ("S1","boot",9,66,6,6,"ui"), ("S2","reset",16,66,6,6,"ui"), ("T1","temp",23,67,5,4,"proc"),
 ("Pump","heartbeat",29,37.5,14,12,"out"), ("U5","compare",29.5,51,8,7,"out"),
 ("U6","expander",29.5,60,13,11,"proc"), ("SW1","address",18.5,80.8,9.5,12,"ui"),
 ("U7-14","8 isolators",44,37,9.5,47,"inp"), ("R","+ LEDs",54,37,5.5,47,"inp"), ("J3","inputs",60,37,12,47,"conn"),
 ("J5","USB-C",17.5,73,10,7.3,"conn"),
]
for i, n in enumerate(("master", "OUT1", "OUT2", "OUT3", "OUT4")):
    P += [(f"Q{i+1}", n, 8.5 + 12.7*i, 17, 10.5, 5, "out"), ("control", n, 8 + 12.7*i, 23.3, 12, 12, "out")]

bad = 0
for i, a in enumerate(P):
    if not (UX0 <= a[2] and a[2]+a[4] <= UX1 and UY0 <= a[3] and a[3]+a[5] <= UY1):
        bad += 1; print("outside the clear area:", a[:2])
    for b in P[i+1:]:
        if a[2] < b[2]+b[4] and b[2] < a[2]+a[4] and a[3] < b[3]+b[5] and b[3] < a[3]+a[5]:
            bad += 1; print("overlap:", a[:2], b[:2])
used = sum(p[4]*p[5] for p in P); room = (UX1-UX0)*(UY1-UY0)
print(f"{len(P)} blocks, {used:.0f} of {room:.0f} mm2 clear area used ({used/room:.0%}), {bad} problems")

S, MX, MY = 9, 150, 70
def X(v): return MX + v*S
def Y(v): return MY + v*S
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W*S+300} {H*S+190}" font-family="Helvetica,Arial,sans-serif" fill="#222">',
     '<rect width="100%" height="100%" fill="#fff"/>',
     f'<text x="{X(W/2)}" y="32" text-anchor="middle" font-size="22" font-weight="bold">Rough placement, 80 x 108 mm, to scale</text>',
     f'<rect x="{X(0)}" y="{Y(0)}" width="{W*S}" height="{H*S}" rx="6" fill="#f1f1ee" stroke="#333" stroke-width="2"/>',
     f'<rect x="{X(UX0)}" y="{Y(UY0)}" width="{(UX1-UX0)*S}" height="{(UY1-UY0)*S}" fill="#fff" stroke="#999" stroke-dasharray="6 5"/>']
for n, t, x, y, w, h, k in P:
    o.append(f'<rect x="{X(x)}" y="{Y(y)}" width="{w*S}" height="{h*S}" rx="3" fill="{C[k]}" stroke="#555"/>')
    cx, cy = X(x+w/2), Y(y+h/2)
    fs = min(15, w*S/max(len(n), 1)*1.5); two = t and h*S >= 40
    if two:
        ft = min(13, w*S/len(t)*1.75)
        o.append(f'<text x="{cx}" y="{cy-3}" text-anchor="middle" font-size="{fs:.1f}" font-weight="bold">{n}</text>')
        o.append(f'<text x="{cx}" y="{cy+13}" text-anchor="middle" font-size="{ft:.1f}">{t}</text>')
    else:
        lab = f"{n} {t}" if t and w*S > 90 else n
        o.append(f'<text x="{cx}" y="{cy+4}" text-anchor="middle" font-size="{min(12, fs):.1f}" font-weight="bold">{lab}</text>')
for yy, a, b in ((Y(H/2), "Interface relays", "this side"),):
    o.append(f'<text x="{X(0)-75}" y="{yy}" text-anchor="middle" font-size="14">{a}</text><text x="{X(0)-75}" y="{yy+18}" text-anchor="middle" font-size="14">{b}</text>')
    o.append(f'<text x="{X(W)+76}" y="{yy}" text-anchor="middle" font-size="13">Lid buttons and</text><text x="{X(W)+76}" y="{yy+18}" text-anchor="middle" font-size="13">contactor feedback</text>')
# power path, from the trunk to the 3.3 V rail
at = {p[0]: (p[2]+p[4]/2, p[3]+p[5]/2) for p in P}
fx, fy = at["F1"]; d2, _ = at["D2"]; d1, _ = at["D1"]; cx1, cy1 = at["C1"]; ux, uy = at["U2"]; d3, dy3 = at["D3"]; u3, uy3 = at["U3"]
path = [(31, fy+3), (d2, fy+3), (d2, 103), (d1, 103), (d1, 87), (cx1, 87), (cx1, uy+2.5), (39.5, uy+2.5), (39.5, dy3), (u3, dy3), (u3, uy3-1)]
group = [(28.6, 71.6), (43.7, 71.6), (43.7, 84.8), (71.8, 84.8), (71.8, 105.4), (35.7, 105.4), (35.7, 91), (28.6, 91)]
o.append('<polygon points="' + " ".join(f"{X(a):.0f},{Y(b):.0f}" for a, b in group) + '" fill="none" stroke="#c2410c" stroke-width="2" stroke-dasharray="3 4"/>')
o.append('<defs><marker id="a" markerWidth="7" markerHeight="7" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#c2410c"/></marker></defs>')
o.append('<polyline points="' + " ".join(f"{X(a):.0f},{Y(b):.0f}" for a, b in path) + '" fill="none" stroke="#c2410c" stroke-width="2.5" stroke-opacity="0.75" marker-end="url(#a)"/>')
lx = X(0)
for k, t in (("conn","Connectors"),("power","Power"),("out","Outputs, fail-safe"),("proc","Processor, CAN"),("inp","Isolated inputs"),("ui","Lights, buttons")):
    o.append(f'<rect x="{lx}" y="{Y(H)+22}" width="14" height="14" fill="{C[k]}" stroke="#555"/><text x="{lx+19}" y="{Y(H)+34}" font-size="13">{t}</text>'); lx += 34 + 7.2*len(t)
o.append(f'<text x="{X(0)}" y="{Y(H)+66}" font-size="13">Dashed line: area estimated to be clear of the carrier, to be measured. The rail runs left to right behind the board.</text>'
         f'<text x="{X(0)}" y="{Y(H)+86}" font-size="13">Dotted outline, power group. Orange line, power path: J1 trunk, F1 fuse, D2 surge clamp, D1 polarity diode, C1 capacitor, U2 5 V, D3, U3 3.3 V.</text></svg>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "placement.svg"), "w").write("\n".join(o))
raise SystemExit(bool(bad))
