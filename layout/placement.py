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
 # top edge: outputs, display, metering. bottom edge: trunk, inputs
 ("J2","outputs",8.2,3,21,9.5,"conn"), ("F3","",30.5,96.75,4,6,"inp"), ("J3","inputs",35.8,95,36,9.5,"conn"),
 ("J1","trunk",8.2,95,21,9.5,"conn"), ("J4","display",35.8,3,11,6.5,"conn"), ("F4","",48.3,3.2,6,4,"power"), ("D10","",49.3,8,4,3.5,"proc"), ("J6","metering",55.8,3,16,6.5,"conn"),
 ("Input resistors","",35.8,90.4,36,3.8,"inp"), ("U7-14","8 isolators",35.8,81.8,36,8,"inp"), ("Filters and lights","",35.8,76.2,36,5,"inp"),
 ("U5","watchdog",58.5,41.5,12,7.5,"out"), ("C5","",58.5,50,5.5,2.4,"out"), ("C6","",65,50,5.5,2.4,"out"), ("U6","expander",58.2,54.6,13,11,"proc"),
 ("U1","ESP32-S3",35.8+0.7,13.5,18,25.5,"proc"), ("D6","",43.5,39.9,4,3.5,"proc"), ("J5","USB-C",40.5,44.3,10,7.3,"conn"),
 ("RGB","",58.5,13.5,6,6,"ui"), ("PWR","",66,13.5,4.5,2.4,"ui"), ("CAN","",66,17.1,4.5,2.4,"ui"),
 ("S1","boot",58.5,21.5,5.5,6,"ui"), ("S2","reset",65,21.5,5.5,6,"ui"), ("SW1","address",58.5,29.5,12,9.5,"ui"),
 ("U4","CAN",20.2,75.4,9,7,"proc"), ("JP1","",20.2,83.3,5.6,3,"conn"), ("R1","",26.4,83.3,3.4,3,"proc"), ("D5","",20.2,87.2,4.5,7,"proc"), ("D9","",25.3,87.2,4.5,7,"proc"),
 # power, under the drivers: trunk power enters at the bottom left, USB power at the top right
 ("F1","fuse",8.2,66.7,10.5,6,"power"), ("D2","",20.8,67.6,7,4.2,"power"), ("D1","",29.7,66.45,3,6.5,"power"), ("C1","bulk",27.2,53,8,8,"power"), ("D3","",22.8,53.75,3,6.5,"power"),
 ("D8","",30.7,44.25,4.5,2.5,"power"), ("F2","",23.8,43.5,6,4,"power"), ("C3","",25.1,48.6,3.4,2.2,"power"), ("D4","",19.4,42.25,3,6.5,"power"),
 ("U2","3.3 V",15.8,54.5,5.4,5,"power"), ("C2","",15.8,60.6,5.4,3.8,"power"), ("L1","coil",8.2,54.2,6,5.6,"power"), ("C4","",8.4,49.2,5.6,3.7,"power"), ("D7","",8.8,45.3,4.8,2.6,"power"),
]
for i, n in enumerate(("master", "OUT1", "OUT2", "OUT3", "OUT4")):
    x = 8.2 + 5.42*i
    P += [(f"Q{i+1}", n, x, 13.5, 5, 4.4, "out"), ("driver", "", x, 18.7, 5, 17, "out")]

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
ZONES = [("",7.7,2.5,27.8,54.9,"out"), ("",35.3,75.7,37,29.2,"inp"), ("",35.3,12.7,21,39.4,"proc"), ("",57.7,12.7,13.6,27,"ui"), ("",57.7,40.7,13.6,12.5,"out"),
         ("",19.7,74.8,10.7,19.7,"proc"), ("",7.7,41,28,32.5,"power")]
for _, x, y, w, h, k in ZONES[2:]:
    o.append(f'<rect x="{X(x)}" y="{Y(y)}" width="{w*S}" height="{h*S}" rx="6" fill="{C[k]}" fill-opacity="0.3"/>')
at = {p[0]: (p[2]+p[4]/2, p[3]+p[5]/2) for p in P}
o.append('<defs><marker id="a" markerWidth="7" markerHeight="7" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#c2410c"/></marker></defs>')
for line in ([(11.2, 95), (11.2, 69.7), (31.2, 69.7), (31.2, 57), (11.2, 57), (11.2, 52.9)], [(40.5, 45.5), (20.9, 45.5), (20.9, 51.6), (18.5, 51.6), (18.5, 54.5)]):
    o.append('<polyline points="' + " ".join(f"{X(a):.0f},{Y(b):.0f}" for a, b in line) + '" fill="none" stroke="#c2410c" stroke-width="3" marker-end="url(#a)"/>')
for n, t, x, y, w, h, k in P:
    o.append(f'<rect x="{X(x)}" y="{Y(y)}" width="{w*S}" height="{h*S}" rx="3" fill="{C[k]}" stroke="#555"/>')
    cx, cy = X(x+w/2), Y(y+h/2)
    fs = min(15, max(10, w*S/max(len(n), 1)*1.5)); two = t and h*S >= 40
    if two:
        ft = min(13, w*S/len(t)*1.75)
        o.append(f'<text x="{cx}" y="{cy-3}" text-anchor="middle" font-size="{fs:.1f}" font-weight="bold">{n}</text>')
        o.append(f'<text x="{cx}" y="{cy+13}" text-anchor="middle" font-size="{ft:.1f}">{t}</text>')
    else:
        lab = f"{n} {t}" if t and w*S > 90 else n
        o.append(f'<text x="{cx}" y="{cy+4}" text-anchor="middle" font-size="{min(12, fs):.1f}" font-weight="bold">{lab}</text>')
lx = X(0)
for k, t in (("conn","Connectors"),("power","Power"),("out","Outputs, fail-safe"),("proc","Processor, CAN"),("inp","Isolated inputs"),("ui","Lights, buttons")):
    o.append(f'<rect x="{lx}" y="{Y(H)+22}" width="14" height="14" fill="{C[k]}" stroke="#555"/><text x="{lx+19}" y="{Y(H)+34}" font-size="13">{t}</text>'); lx += 34 + 7.2*len(t)
o.append(f'<text x="{X(0)}" y="{Y(H)+66}" font-size="13">Dashed line: usable area, from Phoenix’s catalogue figures for this carrier. The rail runs left to right behind the board.</text>'
         f'<text x="{X(0)}" y="{Y(H)+86}" font-size="13">Orange: trunk power through F1, D2, D1, C1 and D3 to the 3.3 V converter U2 and coil L1. USB power joins through D8, F2 and D4.</text>'
         f'<text x="{X(0)}" y="{Y(H)+106}" font-size="13">C2 to C4: converter capacitors. JP1, R1: 120 ohm termination. Driver: small parts for each output. F3, F4: resettable fuses.</text>'
         f'<text x="{X(0)}" y="{Y(H)+126}" font-size="13">D5, D9: CAN surge clamps. D6, D10: USB and display protection. C5, C6: watchdog timing. D7, D8: over-voltage clamps.</text></svg>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "placement.svg"), "w").write("\n".join(o))
raise SystemExit(bool(bad))
