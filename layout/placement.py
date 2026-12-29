#!/usr/bin/env python3
"""Rough part placement for the 107.5 x 80 mm board, to scale. Writes placement.svg.

x runs along the rail, y runs down from the top edge, in mm. Sizes are typical
body or courtyard sizes, not final footprints.
"""
import os
W, H = 80, 107.5
UX0, UX1, UY0, UY1 = 8.1, 71.9, 2.8, 104.7  # Phoenix catalogue: 16.2 mm lost to the ends, 6500 mm2 usable
C = dict(conn="#cfe3d4", power="#f6d9b8", out="#f3c3bd", proc="#c9d7f0", inp="#e3d3ee", ui="#f5ebb0")
P = [  # name, note, x, y, w, h, kind
 ("J2","outputs",8.2,3,27,12,"conn"), ("J7","door LED",37,3,11,5,"conn"), ("J6","metering",50,3,21,5,"conn"),
 ("RGB","",37,9,6,6,"ui"), ("PWR","",44,10,4,4,"ui"), ("BEAT","",48.8,10,4,4,"ui"), ("J4","display",54,9,17,6.5,"conn"),
 ("J1","trunk",8.2,92.5,27,12,"conn"), ("F1","fuse",36.2,95.5,23,9,"power"), ("D2","",60.2,98,7,4.2,"power"), ("D1","",68.4,95.5,3,6.5,"power"),
 ("C1","bulk",63.4,85,8,8,"power"), ("U2","5 V",51,84.6,11.6,8.5,"power"), ("D3","",47.4,86,3,6.5,"power"), ("U3","3.3 V",39.6,85.5,7.2,7.2,"power"), ("D4","",35.9,86,3,6.5,"power"),
 ("C2","",51,93.2,5,1.9,"power"), ("C3","",39.6,92.9,3.4,2,"power"), ("C4","",43.4,92.9,3.4,2,"power"),
 ("JP1","",9,88.2,6,3.5,"conn"), ("R1","",15.8,88.4,3.6,3,"proc"), ("D5","",20.2,88.2,4,3.5,"proc"), ("U4","CAN",16,80,9,7,"proc"), ("CAN","",9.5,81.5,4,4,"ui"),
 ("D6","",12,64.5,4,3.5,"proc"),
 ("U1","ESP32-S3",9,38,18,25.5,"proc"), ("S1","boot",21,64.7,6,6,"ui"), ("S2","reset",21,71.4,6,6,"ui"), ("T1","temp",38.4,52,5,4,"proc"),
 ("U5","watchdog",29.5,38.5,11,7.5,"out"), ("C5","",29.5,47.5,7.3,4.5,"out"), ("C6","",29.5,53,7.3,4.5,"out"),
 ("U6","expander",29.5,60,13,11,"proc"), ("SW1","address",29.5,73,12,9.5,"ui"),
 ("U7-14","8 isolators",44,37,9.5,47,"inp"), ("R","+ LEDs",54,37,5.5,47,"inp"), ("J3","inputs",59.8,37,12,47,"conn"),
 ("J5","USB-C",9,69,10,7.3,"conn"),
]
for i, n in enumerate(("master", "OUT1", "OUT2", "OUT3", "OUT4")):
    P += [(f"Q{i+1}", n, 8.5 + 12.7*i, 17, 10.5, 5, "out"), ("control", n, 8.2 + 12.7*i, 23.3, 12, 12, "out")]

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
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W*S+300} {H*S+210}" font-family="Helvetica,Arial,sans-serif" fill="#222">',
     '<rect width="100%" height="100%" fill="#fff"/>',
     f'<text x="{X(W/2)}" y="32" text-anchor="middle" font-size="22" font-weight="bold">Rough placement, 80 x 107.5 mm, to scale</text>',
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
# power path, from the trunk to the 3.3 V rail, and from USB
at = {p[0]: (p[2]+p[4]/2, p[3]+p[5]/2) for p in P}
fy = at["F1"][1]+2.8; d1 = at["D1"][0]; row = at["C1"][1]+2.8; u3 = at["U3"][0]
path = [(31, fy), (d1, fy), (d1, row), (u3+1.5, row)]
usb = [(at["J5"][0], 76.3), (at["J5"][0], 78.7), (28.3, 78.7), (28.3, row), (u3-1.5, row)]
o.append(f'<rect x="{X(35.6)}" y="{Y(84.4)}" width="{36.3*S}" height="{20.3*S}" fill="none" stroke="#c2410c" stroke-width="2" stroke-dasharray="3 4"/>')
o.append('<defs><marker id="a" markerWidth="7" markerHeight="7" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#c2410c"/></marker></defs>')
for line in (path, usb):
    o.append('<polyline points="' + " ".join(f"{X(a):.0f},{Y(b):.0f}" for a, b in line) + '" fill="none" stroke="#c2410c" stroke-width="2.5" stroke-opacity="0.75" marker-end="url(#a)"/>')
lx = X(0)
for k, t in (("conn","Connectors"),("power","Power"),("out","Outputs, fail-safe"),("proc","Processor, CAN"),("inp","Isolated inputs"),("ui","Lights, buttons")):
    o.append(f'<rect x="{lx}" y="{Y(H)+22}" width="14" height="14" fill="{C[k]}" stroke="#555"/><text x="{lx+19}" y="{Y(H)+34}" font-size="13">{t}</text>'); lx += 34 + 7.2*len(t)
o.append(f'<text x="{X(0)}" y="{Y(H)+66}" font-size="13">Dashed line: usable area, from Phoenix’s catalogue figures for this carrier. The rail runs left to right behind the board.</text>'
         f'<text x="{X(0)}" y="{Y(H)+86}" font-size="13">Orange: trunk J1, fuse F1, surge clamp D2, polarity diode D1, capacitor C1, 5 V U2, D3, 3.3 V U3. USB J5 joins through D4.</text>'
         f'<text x="{X(0)}" y="{Y(H)+106}" font-size="13">C2 to C4: regulator capacitors. JP1 and R1: 120 ohm termination. D5: CAN protection. D6: USB protection. T1: temperature. C5, C6: watchdog timing.</text></svg>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "placement.svg"), "w").write("\n".join(o))
raise SystemExit(bool(bad))
