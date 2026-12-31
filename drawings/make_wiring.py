#!/usr/bin/env python3
"""Draws how one circuit is wired: docs/images/wiring-240v.svg, wiring-240v-neutral.svg (range or dryer) and wiring-120v.svg. Run: python3 make_wiring.py"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE + "/../docs/images")
RED, BLK, BLU, LOW, INK = "#c62828", "#111111", "#1565c0", "#2e7d32", "#222222"
def draw(v240, ntr=False):
    o = []; two = "#6a1b9a" if v240 else "#8a8a8a"; Lx, Nx = 180, 300 if v240 else 70
    def t(x, y, s, size=15, anchor="start", c=INK, w="normal"): o.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{c}" font-weight="{w}">{s}</text>')
    def p(c, *q, w=3): o.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in q)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')
    def box(x, y, X, Y, fill="#ffffff", c=INK): o.append(f'<rect x="{x}" y="{y}" width="{X-x}" height="{Y-y}" rx="6" fill="{fill}" stroke="{c}" stroke-width="2"/>')
    def dot(x, y, c): o.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{c}"/>')
    o.append('<rect width="1500" height="860" fill="#ffffff"/><rect x="20" y="60" width="980" height="780" fill="#fff4f2"/><rect x="1000" y="60" width="480" height="780" fill="#f1f8f1"/><line x1="1000" y1="60" x2="1000" y2="840" stroke="#555" stroke-width="3" stroke-dasharray="12 8"/>')
    t(30, 38, f"One {'240 V range or dryer' if ntr else '240 V' if v240 else '120 V'} circuit{' with a neutral' if ntr else ''}", 24, w="bold"); t(980, 84, "LINE VOLTAGE SIDE", 15, "end", RED, "bold"); t(1020, 84, "LOW VOLTAGE SIDE", 15, c=LOW, w="bold"); t(1000, 50, "partition", 14, "middle")
    # main conductors
    p(RED, (Lx, 130), (Lx, 760), w=7); p(two, (Nx, 130), (Nx, 760), w=7)
    if ntr: p("#8a8a8a", (70, 130), (70, 760), w=7); t(80, 152, "Neutral", 15, c="#8a8a8a"); t(80, 330, "never", 13); t(80, 348, "switched", 13)
    box(40, 90, 340, 130, "#eeeeee"); t(190, 116, f"From the breaker ({'2-pole' if v240 else '1-pole'})", 16, "middle")
    t(Lx+10, 152, "L1 (hot)", 15, c=RED); t(Nx+10, 152, "L2 (hot)" if v240 else "Neutral", 15, c=two)
    box(40, 760, 340, 800, "#eeeeee"); t(190, 786, "To the load", 16, "middle")
    # taps and fuses
    dot(Lx, 190, RED); p(RED, (Lx, 190), (560, 190), (720, 190)); dot(Nx, 250, two); p(two, (Nx, 250), (720, 250))
    for y, c, on in ((190, RED, True), (250, two, v240)):
        if on: box(400, y-13, 480, y+13, "#ffffff", c); o.append(f'<line x1="400" y1="{y}" x2="480" y2="{y}" stroke="{c}" stroke-width="2"/>'); t(440, y-19, "Fuse", 14, "middle")
    for k, q in enumerate(("Taps: thin wires push onto tabs on", "the contactor's own L1 and L2 terminals") if v240 else ("L1 tap: thin wire pushes onto a tab on", "the contactor's L1 terminal. Neutral: at", "the neutral terminal")): t(318, 300+k*19, q, 13)
    # contactor
    box(120, 380, 440, 570, "#fffdf2"); t(130, 402, "Contactor", 16, w="bold")
    for x, c in ((Lx, RED),)+(((Nx, two),) if v240 else ()):
        o.append(f'<rect x="{x-8}" y="440" width="36" height="42" fill="#fffdf2"/>'); p(c, (x, 482), (x+22, 442), w=5); dot(x, 484, c); dot(x, 438, c)
    if v240: o.append('<line x1="192" y1="462" x2="312" y2="462" stroke="#555" stroke-width="2" stroke-dasharray="6 5"/>')
    t(432, 425, "A1", 14, "end"); t(432, 465, "A2", 14, "end"); t(404, 446, "coil", 13, "end")
    t(432, 515, "aux NC", 13, "end"); t(432, 545, "aux NC", 13, "end")
    # coil circuit
    dot(560, 190, RED); p(RED, (560, 190), (560, 340), (850, 340)); p(RED, (850, 420), (440, 420)); dot(640, 250, two); p(two, (640, 250), (640, 460), (440, 460))
    dot(760, 340, RED); dot(760, 420, RED); p(RED, (760, 340), (760, 360)); p(RED, (760, 420), (760, 400), (778, 364)); t(748, 385, "Override", 14, "end"); t(748, 401, "switch", 14, "end")
    box(850, 310, 1060, 450, "#ffffff"); t(955, 303, "Interface relay", 16, "middle", w="bold"); t(860, 345, "11", 14); t(860, 425, "14", 14); t(1050, 345, "A1", 14, "end"); t(1050, 425, "A2", 14, "end"); p(RED, (885, 340), (905, 340), (905, 358)); p(RED, (885, 420), (905, 420), (905, 402), (922, 364)); o.append('<rect x="1010" y="362" width="26" height="42" fill="none" stroke="#2e7d32" stroke-width="2"/>'); p(LOW, (1023, 340), (1023, 362), w=2); p(LOW, (1023, 404), (1023, 420), w=2)
    # voltage sensor
    box(720, 160, 910, 280, "#e8eaf6"); t(815, 152, "Voltage sensor", 16, "middle", w="bold"); t(730, 195, "brown", 14); t(730, 255, "blue", 14); t(900, 195, "white", 14, "end"); t(900, 255, "black", 14, "end"); t(815, 225, "SPT-0375-300", 14, "middle")
    # current sensor
    o.append(f'<ellipse cx="{Lx}" cy="650" rx="44" ry="15" fill="none" stroke="#37474f" stroke-width="9"/>'); t(330, 628, "CT around L1, its \"Label Toward Source\" side facing the breaker" if ntr else "Current sensor (CT) around L1 only, \"Label Toward Source\" side facing the breaker", 15)
    if ntr:
        o.append(f'<ellipse cx="{Nx}" cy="700" rx="44" ry="15" fill="none" stroke="#37474f" stroke-width="9"/>'); p(LOW, (344, 695), (1110, 695), (1110, 645)); p(LOW, (344, 710), (1130, 710), (1130, 660)); dot(1110, 645, LOW); dot(1130, 660, LOW)
        t(360, 740, "Second CT around L2, that side facing the load instead. Same part and rating as the first.", 15); t(360, 760, "The two are wired in parallel, so the module reads the average of L1 and L2.", 15)
    elif v240: t(330, 700, "If the load also has a neutral (most ranges and dryers),", 15); t(330, 720, "use the version with two current sensors instead.", 15)
    # low-voltage boards
    p(LOW, (910, 190), (1190, 190)); p(LOW, (910, 250), (1160, 250), (1160, 220), (1190, 220)); p(LOW, (224, 645), (1110, 645), (1110, 270), (1190, 270)); p(LOW, (224, 660), (1130, 660), (1130, 300), (1190, 300))
    box(1190, 130, 1460, 320, "#e8f5e9"); t(1325, 155, "Switching module, left end", 16, "middle", w="bold")
    for y, s in ((190, "VOLTAGE +  (white)"), (220, "VOLTAGE −  (black)"), (270, "CURRENT +"), (300, "CURRENT −")): t(1200, y+5, s, 14)
    p(LOW, (1060, 340), (1075, 340), (1075, 400), (1190, 400)); p(LOW, (1060, 420), (1075, 420), (1075, 430), (1190, 430)); p(LOW, (440, 510), (1190, 510)); p(LOW, (440, 540), (1190, 540))
    box(1190, 345, 1460, 565, "#e8f5e9"); t(1325, 370, "Switching module, right end", 16, "middle", w="bold")
    for y, s in ((400, "COIL: OUT"), (430, "COIL: GND"), (510, "FEEDBACK: COM"), (540, "FEEDBACK: FB")): t(1200, y+5, s, 14)
    dot(-20, -20, RED)
    t(1020, 745 if ntr else 695, "Current sensor + and −: follow the markings on the sensor.", 14); t(1020, 832 if ntr else 795, "The two ends are the same switching module.", 14); t(1020, 767 if ntr else 720, "Dot = joined, always at a terminal. No dot = not joined.", 14); t(1020, 789 if ntr else 745, "Fuse sizes and wiring method: confirm with the electrician.", 14); t(1020, 811 if ntr else 770, "Ground wire not shown. It runs straight through and is bonded.", 14)
    n = f"wiring-{240 if v240 else 120}v{'-neutral' if ntr else ''}.svg"; open(n, "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 860" width="1500" height="860" font-family="Helvetica, Arial, sans-serif">'+"\n".join(o)+"</svg>\n")
for v in ((True,), (True, True), (False,)): draw(*v)
