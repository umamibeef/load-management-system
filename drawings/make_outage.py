#!/usr/bin/env python3
"""Draws why the system exists, as four pictures of a house: docs/images/why.svg"""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../docs/images/why.svg")
INK, SUN, LIVE, DEAD, RED, GREEN = "#17191a", "#ffc915", "#f08a00", "#7f8b93", "#d62f1f", "#2e8b57"
W, TOP, END = 640, 92, 504   # one scene: width, top of the sky, bottom of the ground
o = []
def add(s): o.append(s)
def text(x, y, s, size=14, fill=INK, weight="normal", anchor="start"): add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>')
def rect(x, y, w, h, fill, stroke=INK, sw=2, r=0): add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw}"' if stroke else "")+"/>")
def path(d, stroke=INK, sw=2, fill="none", more=""): add(f'<path d="{d}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"' if stroke else "")+f' {more}/>')
def dot(x, y, r, fill, stroke=None, sw=2): add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw}"' if stroke else "")+"/>")
def wire(d, on): path(d, LIVE if on else DEAD, 4.5, more="" if on else 'stroke-dasharray="2 8"')

# --- the grid
ARMS = ((0, 25), (24, 32), (48, 25))   # below the top arm, and how far each one reaches
def tower(x, foot, s, ink, sw):
    """A lattice tower: legs that spread below the waist, bracing, three pairs of arms with insulators."""
    P = lambda a, b: f"{x+a*s:.1f} {foot-b*s:.1f}"
    half = lambda b: 5 if b > 150 else 5+(150-b)*.115
    d = f"M{P(-half(0), 0)}L{P(-5, 150)}V{foot-226*s:.1f}L{P(0, 244)}L{P(5, 226)}L{P(5, 150)}L{P(half(0), 0)}"
    levels = [0, 34, 64, 91, 114, 134, 150, 164, 178, 190, 202, 214, 226]
    for a, b in zip(levels, levels[1:]): d += f"M{P(-half(a), a)}L{P(half(b), b)}M{P(half(a), a)}L{P(-half(b), b)}M{P(-half(b), b)}L{P(half(b), b)}"
    for dy, reach in ARMS:
        for e in (-1, 1): d += f"M{P(5*e, 226-dy)}L{P(reach*e, 218-dy)}L{P(5*e, 214-dy)}"
    path(d, ink, sw)
    for dy, reach in ARMS:
        for e in (-1, 1): path(f"M{P(reach*e, 218-dy)}L{P(reach*e, 207-dy)}", ink, sw*2, more=f'stroke-dasharray="{.1} {2.6*s+.6:.1f}"' if s > .6 else "")
def hang(x, foot, s): return [(x+e*r*s, foot-(206-dy)*s) for dy, r in ARMS for e in (-1, 1)]
def grid(on, night):
    ink = "#a9b6bf" if night else "#37434b"; far = "#5d6d79" if night else "#93a5b0"; line = LIVE if on else (DEAD if not night else "#7b8a95")
    near, back, last = hang(74, 472, 1), hang(27, 460, .5), hang(5, 454, .27)
    tower(5, 454, .27, far, .7); tower(27, 460, .5, far, 1)
    for a, b, sw in ((last, back, .8), (back, near, 1.4)):
        for (x1, y1), (x2, y2) in zip(a, b): path(f"M{x1:.1f} {y1:.1f}Q{(x1+x2)/2:.1f} {(y1+y2)/2+13*sw:.1f} {x2:.1f} {y2:.1f}", line, sw)
    tower(74, 472, 1, ink, 1.7)
    x, y = near[3]
    if on: path(f"M{x} {y}Q128 300 157 284", LIVE, 3.5)
    else:   # the line has snapped
        path(f"M{x} {y}Q108 318 104 356", line, 3); path("M157 284Q146 300 148 330", line, 3)
        path("M112 282l22 22m0-22l-22 22", RED, 6)

# --- the house
def dormer(x, on, night):
    path(f"M{x-35} 234V190L{x} 160L{x+35} 190V234z", INK, 2, "#f3efe6"); path(f"M{x-43} 197L{x} 158L{x+43} 197", INK, 6); path(f"M{x-42} 196L{x} 158L{x+42} 196", "#8c4a36", 3)
    rect(x-17, 192, 34, 34, "#ffe48a" if on and night else "#26323c" if night else "#a9d4ec"); path(f"M{x} 192V226M{x-17} 209H{x+17}", INK, 1.6); rect(x-21, 226, 42, 5, "#fff", sw=1.5)
def roof(l, r, top, eave, inset, night):
    """A shingled roof seen from the front."""
    n = round((eave-top)/11); line = "#46545f" if night else "#5a6a75"; rows = ""
    path(f"M{l} {eave}L{l+inset} {top}H{r-inset}L{r} {eave}z", INK, 2.5, "#5b6b78" if night else "#73838f")
    for i in range(1, n+1):
        y = top+(eave-top)*i/n; k = inset*(eave-y)/(eave-top); rows += f"M{l+k:.0f} {y:.0f}H{r-k:.0f}" if i < n else ""; x = l+k+8+(i % 2)*8
        while x < r-k-5: rows += f"M{x:.0f} {y:.0f}v-{(eave-top)/n:.0f}"; x += 16
    path(rows, line, 1.1); rect(l+inset-4, top-4, r-l-2*inset+8, 7, line, r=2); rect(l-4, eave-2, r-l+8, 8, "#fff")
def chimney():
    path("M402 158V118H430V158", INK, 2, "#9c5a48"); rect(397, 111, 38, 9, "#7d4538"); path("M402 131H430M402 143H430M416 120V131M409 131V143M423 131V143M416 143V152", "#7d4538", 1.2)
def window(x, y, night):
    rect(x, y, 46, 42, "#1c2935" if night else "#bfe3f5"); path(f"M{x+23} {y}V{y+42}M{x} {y+21}H{x+46}", "#fff", 2.5); rect(x, y, 46, 42, "none")
    for a, b in ((x-5, 1), (x+51, -1)): path(f"M{a} {y-3}h{13*b}q{-2*b} 28 {-11*b} 49h{-2*b}z", INK, 1.5, "#c96f4a")
    path(f"M{x-9} {y-4}H{x+55}", INK, 3)
def lamp(on):
    if on: path("M322 280L319 342H355L340 280z", None, fill="#fff8d8", more='opacity=".8"')
    path("M330 255V264"); path("M313 281Q314 264 330 264Q346 264 347 281z", INK, 2, SUN if on else "#65737d")
def living(on):
    a, b = ("#3f7f8c", "#5a9dab") if on else ("#36454f", "#40515c"); rect(247, 308, 62, 22, a, r=6); rect(241, 316, 13, 22, b, r=5); rect(302, 316, 13, 22, b, r=5); rect(254, 321, 48, 14, b, r=3); path("M278 321V335M249 338V342M307 338V342")
    rect(362, 296, 50, 30, "#1f2930", r=2); rect(365, 299, 44, 24, "#6cb7e6" if on else "#2b3740", None)
    if on: path("M365 323l12-13 9 8 8-10 15 15z", None, fill="#3d8f63"); dot(401, 305, 3, SUN)
    wood = "#b98555" if on else "#4d443c"; path("M387 326V330"); rect(358, 330, 58, 12, wood); path("M387 330V342", INK, 1.2)
    rect(428, 276, 32, 66, wood); path("M428 298H460M428 320H460")
    for k, (x, y, h) in enumerate(((432, 298, 15), (437, 298, 17), (442, 298, 14), (450, 298, 16), (432, 320, 14), (440, 320, 17), (445, 320, 15), (450, 320, 16), (434, 342, 16), (439, 342, 14), (449, 342, 17))): rect(x, y-h, 4.5, h-1, (("#c0562f", "#2f6f9a", "#e0b23c", "#3d8f63")[k % 4]) if on else "#65737d", None)
def kitchen(on, cook):
    """Fridge, sink and cupboards on the small circuits, the range on its own."""
    c = "#fff" if on else "#8b979f"; rect(240, 382, 42, 78, c, r=4); path("M240 408H282M246 389V402M246 414V434"); rect(262, 388, 13, 9, "#e4eaed" if on else "#7d8a92", sw=1.2)
    front, top = ("#7fa8a0", "#e9dfcf") if on else ("#55656c", "#6a757c")
    rect(286, 380, 40, 24, front); path("M306 380V404M302 390V395M310 390V395", INK, 1.5); rect(286, 426, 40, 34, front); path("M306 430V460M302 438V445M310 438V445", INK, 1.5); rect(284, 421, 44, 6, top); path("M300 421V411Q300 407 305 407Q309 407 309 412", INK, 2.6)
    body = "#fff" if cook else "#8b979f"; path("M340 380H366L376 391H330z", INK, 2, "#cfd6da" if on else "#77838b")
    rect(330, 412, 46, 48, body, r=2); rect(330, 405, 46, 8, "#d5dbde" if cook else "#77838b", r=2); path("M330 421H376", INK, 1.6)
    for x in (337, 346, 360, 369): dot(x, 417, 1.8, INK)
    rect(337, 430, 32, 21, "#ff8a3c" if cook else "#4e5b64", r=2); path("M339 426H367", INK, 2.4)
    if cook: path("M343 447q3-9 6-2q3-11 7-1q3-7 6 3", "#ffd84d", 2.5)
    rect(343, 396, 18, 9, "#b9c3c9" if cook else "#6f7c85", r=2); path("M339 398.500H343M361 398.500H365")
def laundry(on, small):
    body = "#fff" if on else "#8b979f"; wood = "#b98555" if small else "#4d443c"; rect(404, 404, 48, 56, body, r=3); path("M404 416H452", INK, 1.6); rect(409, 407.5, 14, 5, "#7fd1a0" if on else "#2b3740", sw=1); dot(444, 410, 2.6, INK)
    dot(428, 438, 17, "#dfe5e8" if on else "#77838b", INK); dot(428, 438, 12, "#ffd9b8" if on else "#4e5b64", INK, 1.6)
    if on: path("M420 440q4-9 8-3t8-4M422 445q5-3 11 0", "#c0562f", 2)
    rect(434, 394, 14, 10, "#6cb7e6" if small else "#5b6871", sw=1.5); path("M438 394v-3h6v3", INK, 1.5)
def car(on, small):
    """An electric car on its charger."""
    rect(490, 388, 20, 30, "#fff" if on else "#8b979f", r=4); dot(500, 397, 3.2, GREEN if on else "#4e5b64", INK, 1.4); path("M500 418Q500 446 512 444Q522 442 524 432", INK, 3.2)
    paint = "#3b82b8" if small else "#3c5566"
    path("M514 450V436Q514 427 526 425L538 407Q541 403 548 403H578Q585 403 590 408L603 424Q616 426 617 436V450z", INK, 2.2, paint)
    glass = "#d6eefa" if small else "#2b3943"; path("M535 424L545 409H560V424zM565 409H578Q582 409 585 413L594 424H565z", INK, 1.6, glass); path("M562.500 424V448M569 431H576", INK, 1.5)
    for x in (535, 597): dot(x, 450, 10, "#23292d", INK); dot(x, 450, 4.5, "#c9d1d5", INK, 1.4)
    dot(524, 432, 3.4, SUN if on else "#8b979f", INK, 1.5); rect(612, 430, 5, 7, "#d9483b", sw=1.2)
    # how the charge is going
    rect(541, 376, 42, 18, "#fff" if small else "#8b979f", r=3); rect(583, 381, 4, 8, INK, None); rect(544, 379, 26 if on else 12, 12, GREEN if on else "#7f8b93", None)
    if on: path("M564 377l-7 9h6l-2 7 9-11h-6z", INK, 1.2, SUN)
def scene(x, y, title, lines, grid_on, small, big, load, says, lms, steps=False):
    """One house. small: the ordinary circuits have power. big: the same for range, dryer and EV charger. load: how full the bar is, where .7 is the most the inverter can supply."""
    night = not grid_on; over = load > .9; label = "#fff" if night else INK; cook, dry, charge = big
    add(f'<g transform="translate({x} {y})">'); text(0, 30, title, 25, weight="bold")
    for i, t in enumerate(lines): text(0, 57+22*i, t, 17)
    add(f'<svg x="0" y="{TOP}" width="{W}" height="{END-TOP}" viewBox="0 {TOP} {W} {END-TOP}">')
    rect(0, TOP, W, END-TOP, "url(#night)" if night else "url(#day)", None)
    if night:
        path("M52 112a21 21 0 1 0 23 31a18 18 0 0 1-23-31z", None, fill="#f4eecb")
        for a, b, c in ((118, 120, 1.6), (150, 168, 1.2), (20, 172, 1.4), (228, 112, 1.5), (326, 118, 1.1), (478, 128, 1.7), (520, 172, 1.2), (110, 196, 1.2), (172, 118, 1), (18, 108, 1.2), (566, 116, 1.4), (612, 156, 1.6), (590, 214, 1.1), (536, 232, 1.4)): dot(a, b, c, "#fff")
    else:
        dot(52, 136, 32, "#ffe9a0"); dot(52, 136, 21, SUN)
        for a, b, k in ((116, 134, 1), (540, 142, 1.25), (596, 208, .8)): path(f"M{a-24*k} {b}a{9*k} {9*k} 0 0 1 {8*k}-{15*k}a{14*k} {14*k} 0 0 1 {26*k}-{3*k}a{10*k} {10*k} 0 0 1 {12*k} {18*k}z", None, fill="#fff")
    path(f"M0 428Q60 396 130 424T330 410T640 398V{END}H0z", None, fill="#1b2a30" if night else "#b4d3a5"); path(f"M0 454Q80 440 170 458H640V{END}H0z", None, fill="#15211f" if night else "#8fbb80")
    rect(0, 472, W, END-472, "#101917" if night else "#79a86b", None)
    grid(grid_on, night)
    # walls and rooms
    wall = "#8d99a1" if night else "#efe7d8"; room = ("#ffe48a" if night else "#fff1c4") if small else "#46545f"; bare = "#cdd6db" if small else "#8794a0"; wood = "#b98555" if small else "#39454e"
    rect(472, 344, 158, 116, wall, sw=2.5); rect(480, 350, 142, 110, "#e3e7e4" if small else "#56646e", sw=1.6)
    rect(156, 242, 324, 218, wall, sw=2.5); rect(164, 248, 64, 212, bare, sw=1.6); rect(232, 248, 240, 94, room, sw=1.6); rect(232, 349, 154, 111, room, sw=1.6); rect(390, 349, 82, 111, "#dcecf0" if small else "#4e5d68", sw=1.6)
    path("M235 339.500H469M235 457.500H383", wood, 4.5); path("".join(f"M156 {b}H163M{a} {b}h7" for a, z in ((473, 344),) for b in range(254, 460, 9) if b < z or a), INK, .8); path("".join(f"M623 {b}h7" for b in range(356, 460, 9)), INK, .8)
    rect(150, 460, 486, 12, "#8f9aa0"); path("".join(f"M{a} 460v12" for a in range(178, 634, 28)), "#6b767c", 1)
    window(252, 268, night); living(small)
    # wires: the small circuits straight from the inverter, the large ones through the LMS
    wire("M172 418V304", grid_on or not over); wire("M222 268H237V255H387V296", small); wire("M182 304V397H240", small); wire("M207 304V338", small)
    for d, on in (("H500V388", charge), ("H428V404", dry), ("H353V404", cook)): wire(f"M224 {dict(H5=356, H4=364, H3=372)[d[:2]]}"+d, on)
    lamp(small); kitchen(small, cook); laundry(dry, small); car(charge, small)
    rect(168, 252, 54, 54, "#fff", r=5); path("M197 257l-10 16h8l-3 13 14-19h-9l5-10z", INK, 1.4, RED if over else SUN); text(195, 300, "Inverter", 12, anchor="middle")
    dot(158, 284, 6.5, "#fff", INK, 1.8); path("M158 284l3-3", INK, 1.4)
    rect(168, 417, 54, 41, "#fff", r=5); rect(186, 412, 18, 5, INK, None)
    for i in range(4): rect(174+11*i, 423, 9, 15, GREEN, None)
    text(195, 452, "Battery", 12, anchor="middle")
    if lms:
        rect(188, 334, 38, 48, SUN, r=4, sw=2.2); text(207, 348, "LMS", 13, weight="bold", anchor="middle")
        for b, on in ((356, charge), (364, dry), (372, cook)): path(f"M192 {b}H200"+("H213" if on else f"L211 {b-5.5}")+f"M213 {b}H222", INK, 2.2)
    else: wire("M207 338V372H224", small)
    if over: path("M228 262l11-5M229 278l12 1M226 294l10 6", RED, 4)
    roof(466, 634, 306, 346, 22, night); chimney(); roof(142, 494, 150, 238, 48, night); dormer(262, small, night); dormer(374, small, night)
    for i, (a, t) in enumerate(((74, "Grid"), (261, "Fridge"), (353, "Range"), (428, "Dryer"), (562, "EV charger"))):
        text(a+(10 if steps and i > 1 else 0), 493, t, 14.5, label, anchor="middle")
        if steps and i > 1: b = a+10-(54 if i == 4 else 34); on = big[i-2]; dot(b, 488, 9, GREEN if on else "#fff", INK, 1.6); text(b, 492.5, i-1, 12.5, "#fff" if on else INK, "bold", "middle")
    add("</svg>"); color = RED if over else GREEN
    text(0, 532, "Load on the inverter", 16, weight="bold"); text(W, 532, says, 16, color, "bold", "end")
    rect(0, 542, W, 20, "#e6ebee", None); rect(0, 542, round(W*load), 20, color, None); path(f"M{W*.7:.0f} 536V568", INK, 3); text(round(W*.7), 585, "the most it can supply", 15, anchor="middle"); add("</g>")
ON, OFF = (True,)*3, (False,)*3
scene(15, 0, "Grid on", ("The grid powers everything.", ""), True, True, ON, .03, "Resting", True)
scene(695, 0, "Outage, without the LMS", ("Everything runs from the inverter at once.", "It overloads, and the whole house can go dark."), False, False, OFF, 1, "Overloaded", False)
scene(15, 640, "Outage, with the LMS", ("The LMS turns the range, dryer and EV charger off.", "The rest of the house stays on."), False, True, OFF, .36, "Fine", True)
scene(695, 640, "Grid back", ("The LMS turns them on again, one at a time.", "Here the EV charger is still waiting for its turn."), True, True, (True, True, False), .03, "Resting", True, True)
sky = "".join(f'<linearGradient id="{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>' for n, a, b in (("day", "#a9d8f2", "#eaf6fb"), ("night", "#131f2e", "#34495c")))
with open(OUT, "w") as f: f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1350 1240" font-family="Helvetica,Arial,sans-serif"><defs>{sky}</defs><rect width="1350" height="1240" fill="#fff"/>\n'+"\n".join(o)+"\n</svg>\n")
