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
 ("D2","surge clamp",37,90,16,5,"power"), ("D1","polarity",54,90.5,13,4,"power"), ("C1","bulk",61.5,95.2,10,10,"power"),
 ("F1","fuse",37,96,23,9,"power"), ("J1","trunk",8,93,27,12,"conn"),
 ("U2","5 V",20,82.5,11.6,8.5,"power"), ("D3","",33,85,13,4,"power"), ("D4","",47,85,13,4,"power"),
 ("U3","3.3 V",17,75,10.5,5,"power"), ("U4","CAN",9,84,8,7,"proc"), ("CAN","",9,79,4,4,"ui"), ("JP1","term.",9,74,6,3.5,"conn"),
 ("U1","ESP32-S3",9,38,18,25.5,"proc"), ("S1","boot",9,66,6,6,"ui"), ("S2","reset",16,66,6,6,"ui"), ("T1","temp",23,67,5,4,"proc"),
 ("Pump","heartbeat",29,37.5,14,12,"out"), ("U5","compare",29.5,51,8,7,"out"),
 ("U6","expander",29.5,60,13,11,"proc"), ("SW1","address",29.5,73,12,9.5,"ui"),
 ("U7-14","8 isolators",44,37,9.5,47,"inp"), ("R","+ LEDs",54,37,5.5,47,"inp"), ("J3","inputs",60,37,12,47,"conn"),
 ("J5","USB-C",71.5,86,8.5,9,"conn"),
]
for i, n in enumerate(("master", "OUT1", "OUT2", "OUT3", "OUT4")):
    P += [(f"Q{i+1}", n, 8.5 + 12.7*i, 17, 10.5, 5, "out"), ("control", n, 8 + 12.7*i, 23.3, 12, 12, "out")]

bad = 0
for i, a in enumerate(P):
    if a[0] != "J5" and not (UX0 <= a[2] and a[2]+a[4] <= UX1 and UY0 <= a[3] and a[3]+a[5] <= UY1):
        bad += 1; print("outside the clear area:", a[:2])
    for b in P[i+1:]:
        if a[2] < b[2]+b[4] and b[2] < a[2]+a[4] and a[3] < b[3]+b[5] and b[3] < a[3]+a[5]:
            bad += 1; print("overlap:", a[:2], b[:2])
used = sum(p[4]*p[5] for p in P if p[0] != "J5"); room = (UX1-UX0)*(UY1-UY0)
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
lx = X(0)
for k, t in (("conn","Connectors"),("power","Power"),("out","Outputs, fail-safe"),("proc","Processor, CAN"),("inp","Isolated inputs"),("ui","Lights, buttons")):
    o.append(f'<rect x="{lx}" y="{Y(H)+22}" width="14" height="14" fill="{C[k]}" stroke="#555"/><text x="{lx+19}" y="{Y(H)+34}" font-size="13">{t}</text>'); lx += 34 + 7.2*len(t)
o.append(f'<text x="{X(0)}" y="{Y(H)+66}" font-size="13">Dashed line: area estimated to be clear of the carrier, to be measured. The rail runs left to right behind the board.</text></svg>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "placement.svg"), "w").write("\n".join(o))
raise SystemExit(bool(bad))
