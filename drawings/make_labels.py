#!/usr/bin/env python3
"""Draws covers.svg (cutting drawing for the clear covers) and labels.svg (warning labels and nameplate). Run after make_box_3d.py: it reads the sizes from box-3d.html."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE + "/../docs/images")
D = json.JSONDecoder().raw_decode(open(HERE + "/box-3d.html").read().split("const D = ", 1)[1])[0]["versions"]
o = []
def t(x, y, s, z=20, a="start", w="normal", c="#212121"): o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{z}" text-anchor="{a}" font-weight="{w}" fill="{c}">{s}</text>')
def box(x, y, w, h, f="none", s="#212121", sw=2, e=""): o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{f}" stroke="{s}" stroke-width="{sw}" {e}/>')
def save(n, w, h): open(n, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Helvetica, Arial, sans-serif"><rect width="{w}" height="{h}" fill="#fff"/>'+"\n".join(o)+"</svg>\n"); o.clear()

t(50, 56, "Clear covers over the contactors", 32, w="bold"); t(50, 90, "3 mm clear polycarbonate, rated UL 94 V-0. Sizes in mm, seen from the front. Hole positions are from the top left corner. Four 4.5 mm holes, corners rounded.", 19)
P = (("Single-circuit box, 240 V", "neutral", 0), ("Single-circuit box, 120 V", "120", 0), ("Two-circuit box, circuit 1 at 240 V", "two240", 0), ("Two-circuit box, circuit 1 at 120 V", "two120", 0), ("Two-circuit box, circuit 2 at 240 V", "two240", 1), ("Two-circuit box, circuit 2 at 120 V", "two120", 1), ("Four-circuit box, each 240 V circuit", "four240", 0), ("Four-circuit box, each 120 V circuit", "four120", 0))
S = 2.1
for i, (name, k, c) in enumerate(P):
    X, Y = 70+i % 4*480, 160+i//4*590; x, y, w, h = D[k]["lids"][c]; t(X-20, Y, name, 21, w="bold"); Y += 60
    box(X, Y, w*S, h*S, "#e1f1fa", "#33691e", 2.5, 'rx="6"')
    t(X+w*S/2, Y-12, f"{w:g}", 19, "middle"); o.append(f'<text transform="translate({X+w*S+24:.1f} {Y+h*S/2:.1f}) rotate(-90)" font-size="19" text-anchor="middle">{h:g}</text>')
    for a, b in D[k]["covers"][c]:
        q, r = round(a-x, 1), round(b-y, 1); o.append(f'<circle cx="{X+q*S:.1f}" cy="{Y+r*S:.1f}" r="{2.25*S:.1f}" fill="#fff" stroke="#212121" stroke-width="2"/>'); rt = q > w/2; t(X+q*S+(-12 if rt else 12), Y+r*S+(24 if r < h/2 else -34 if rt else -12), f"{q:g}, {r:g}", 17, "end" if rt else "start")
t(50, 1345, "Posts: nylon M4, 95 mm from the steel plate to the cover, stacked from 50, 35 and 10 mm pieces. Nylon does not conduct, so a post beside a live terminal is not a hazard.", 19); t(50, 1375, "The cover stops hands from the front only. Its edges are open, so turn the breaker off before reaching around it.", 19)
save("covers.svg", 1980, 1410)

def warn(X, Y, rows):
    n = len(rows); h = 330+46*n; box(X, Y, 760, h, "#fff", "#212121", 3, 'rx="14"'); box(X, Y, 760, 84, "#ff8f00", "#212121", 3, 'rx="14"'); t(X+380, Y+58, "⚠ WARNING / AVERTISSEMENT", 40, "middle", "bold")
    t(X+30, Y+128, f"{n} circuits feed this box. Turn off ALL these breakers first:" if n > 1 else "Turn off this breaker before opening the box:", 25, w="bold"); t(X+30, Y+160, f"{n} circuits alimentent ce boîtier. Coupez TOUS ces disjoncteurs :" if n > 1 else "Coupez ce disjoncteur avant d'ouvrir le boîtier :", 23)
    for i in range(n): t(X+30, Y+212+46*i, f"{i+1}.  Panel ____________   Breaker ______   Load ____________________", 21)
    y = Y+212+46*n; t(X+30, y+8, "The contactors are not a disconnect. They can turn on by themselves.", 21, w="bold"); t(X+30, y+38, "Les contacteurs ne sont pas un sectionneur. Ils peuvent se fermer seuls.", 20); t(X+30, y+74, "Test for voltage before touching. / Vérifiez l'absence de tension.", 20)
t(50, 56, "Labels for the box", 32, w="bold"); t(50, 88, "Warning label: outside of the door, one version per box size. Print on outdoor label stock. The blanks are filled in at installation.", 19)
warn(50, 130, [0]); warn(50, 550, [0]*2); warn(870, 130, [0]*4)
X, Y = 870, 690; t(X, Y-14, "Nameplate: outside of the box", 21, w="bold"); box(X, Y, 760, 340, "#fff", "#212121", 3, 'rx="14"'); t(X+30, Y+52, "LOAD SHEDDER REMOTE UNIT", 32, w="bold")
for i, (a, b) in enumerate((("Maker", "______________________________"), ("Model / serial", "______________________________"), ("Supply", "____ circuits, 120 V / 240 V AC, 60 Hz"), ("Largest breaker", "____ A for each circuit"), ("Short-circuit rating", "______ kA, set by the evaluator"), ("Control supply", "24 V DC, Class 2"), ("Approval", "evaluator's mark goes here"))): t(X+30, Y+98+34*i, a, 21, w="bold"); t(X+270, Y+98+34*i, b, 21)
save("labels.svg", 1680, 1060)
