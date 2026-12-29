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
 # top edge: outputs and inputs. bottom edge: trunk, display, metering
 ("J2","outputs",8.2,3,21,9.5,"conn"), ("J3","inputs",35.8,3,36,9.5,"conn"),
 ("J1","trunk",8.2,95,21,9.5,"conn"), ("J4","display",34,98,11,6.5,"conn"), ("J6","metering",50,98,16,6.5,"conn"),
 ("R","input resistors",35.8,13.3,36,3.8,"inp"), ("U7-14","8 isolators",35.8,17.6,36,8,"inp"), ("","filters and lights",35.8,26.1,36,5,"inp"), ("F3","",65.6,32,6,4,"inp"),
 ("U1","ESP32-S3",37,33,18,25.5,"proc"), ("D6","",41,59.4,4,3.5,"proc"), ("J5","USB-C",38,63.3,10,7.3,"conn"), ("S1","boot",57,45,6,6,"ui"), ("S2","reset",64,45,6,6,"ui"),
 ("RGB","",57,36.5,6,6,"ui"), ("PWR","",65.6,38.5,3.8,2.4,"ui"),
 ("U5","watchdog",8.3,45,11,7.5,"out"), ("C5","",20.2,45.3,3.8,2.4,"out"), ("C6","",20.2,49,3.8,2.4,"out"),
 ("U6","expander",8.3,54.5,13,11,"proc"), ("SW1","address",23,55.2,12,9.5,"ui"),
 ("U4","CAN",8.3,76.2,9,7,"proc"), ("CAN","",17.7,78.5,3.8,2.4,"ui"), ("JP1","",8.3,83.6,6,3.4,"conn"), ("R1","",14.8,83.8,3.6,3,"proc"), ("D5","",8.6,87.4,4.4,7,"proc"), ("D9","",13.6,87.4,4.4,7,"proc"),
 ("F1","fuse",22.4,88.1,10.5,6,"power"), ("D2","",33.6,89,7,4.2,"power"), ("D1","",41.3,87.7,3,6.5,"power"),
 ("C1","bulk",42.4,79.4,8,8,"power"), ("D3","",39,79.9,3,6.5,"power"), ("C2","",34.4,80.6,4.2,4,"power"), ("U2","3.3 V",28.6,79.9,5.4,5,"power"), ("L1","coil",22.2,79.7,6,6,"power"),
 ("C4","",22.3,75.7,4.2,3.6,"power"), ("D7","",27,76.2,4.8,2.6,"power"), ("D8","",43.8,71.9,4.5,2.5,"power"), ("F2","",37.3,71.4,6,4,"power"), ("D4","",30.2,71.8,6.5,3,"power"), ("C3","",33,76.4,3.4,2.2,"power"),
 ("F4","",52,92.6,6,4,"power"),
]
for i, n in enumerate(("master", "OUT1", "OUT2", "OUT3", "OUT4")):
    x = 8.2 + 5.42*i
    P += [(f"Q{i+1}", n, x, 13.5, 5, 4.4, "out"), ("", "", x, 18.3, 5, 25, "out")]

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
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W*S+300} {H*S+230}" font-family="Helvetica,Arial,sans-serif" fill="#222">',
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
    o.append(f'<text x="{X(W)+76}" y="{yy}" text-anchor="middle" font-size="13">No connectors</text><text x="{X(W)+76}" y="{yy+18}" text-anchor="middle" font-size="13">on either side</text>')
# power path, from the trunk to the 3.3 V rail, and from USB
at = {p[0]: (p[2]+p[4]/2, p[3]+p[5]/2) for p in P}
fy = at["F1"][1]; d1 = at["D1"][0]; row = 82.6
path = [(25, fy), (d1, fy), (d1, row), (25.2, row)]
usb = [(at["J5"][0]+3, 70.6), (46, 73.4), (31.3, 73.4), (31.3, 79.6)]
o.append(f'<rect x="{X(21.9)}" y="{Y(71)}" width="{28.9*S}" height="{23.6*S}" fill="none" stroke="#c2410c" stroke-width="2" stroke-dasharray="3 4"/>')
o.append('<defs><marker id="a" markerWidth="7" markerHeight="7" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#c2410c"/></marker></defs>')
for line in (path, usb):
    o.append('<polyline points="' + " ".join(f"{X(a):.0f},{Y(b):.0f}" for a, b in line) + '" fill="none" stroke="#c2410c" stroke-width="2.5" stroke-opacity="0.75" marker-end="url(#a)"/>')
lx = X(0)
for k, t in (("conn","Connectors"),("power","Power"),("out","Outputs, fail-safe"),("proc","Processor, CAN"),("inp","Isolated inputs"),("ui","Lights, buttons")):
    o.append(f'<rect x="{lx}" y="{Y(H)+22}" width="14" height="14" fill="{C[k]}" stroke="#555"/><text x="{lx+19}" y="{Y(H)+34}" font-size="13">{t}</text>'); lx += 34 + 7.2*len(t)
o.append(f'<text x="{X(0)}" y="{Y(H)+66}" font-size="13">Dashed line: usable area, from Phoenix’s catalogue figures for this carrier. The rail runs left to right behind the board.</text>'
         f'<text x="{X(0)}" y="{Y(H)+86}" font-size="13">Orange: trunk J1, fuse F1, surge clamp D2, polarity diode D1, capacitor C1, D3, 3.3 V converter U2 with coil L1. USB J5 joins through D8, F2 and D4.</text>'
         f'<text x="{X(0)}" y="{Y(H)+106}" font-size="13">C2 to C4: converter capacitors. JP1, R1: 120 ohm termination. Blank red: small parts for each output. F3, F4: resettable fuses.</text>'
         f'<text x="{X(0)}" y="{Y(H)+126}" font-size="13">D5, D9: CAN surge clamps. D6: USB protection. C5, C6: watchdog timing. D7, D8: over-voltage clamps.</text></svg>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "placement.svg"), "w").write("\n".join(o))
raise SystemExit(bool(bad))
