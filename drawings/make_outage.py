#!/usr/bin/env python3
"""Draws why the system exists, as four pictures of a house: docs/images/why.svg"""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../docs/images/why.svg")
INK, SUN, LIVE, DEAD, RED, GREEN = "#17191a", "#ffc915", "#f08a00", "#7f8b93", "#d62f1f", "#2e8b57"
W, TOP, GND, END = 704, 92, 402, 548   # one scene: width, top of the sky, ground level, bottom of the soil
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
def grid(on, storm):
    ink = "#c3ced5" if storm else "#37434b"; far = "#77868f" if storm else "#93a5b0"; line = LIVE if on else "#8b99a3"
    near, back, last = hang(64, 418, .95), hang(24, 406, .5), hang(4, 402, .27)
    tower(4, 402, .27, far, .7); tower(24, 406, .5, far, 1)
    for a, b, sw in ((last, back, .8), (back, near, 1.4)):
        for (x1, y1), (x2, y2) in zip(a, b): path(f"M{x1:.1f} {y1:.1f}Q{(x1+x2)/2:.1f} {(y1+y2)/2+13*sw:.1f} {x2:.1f} {y2:.1f}", line, sw)
    tower(64, 418, .95, ink, 1.7); x, y = near[3]
    if on: path(f"M{x} {y}Q122 292 168 300", LIVE, 3.5)
    else:   # the line has snapped
        path(f"M{x} {y}Q99 290 97 326", line, 3); path("M168 300Q152 312 154 338", line, 3); path("M113 270l24 24m0-24l-24 24", RED, 6)

# --- the house
def pick(on, a, b): return a if on else b
WHITE, GREY, DARK = "#fff", "#8b979f", "#4e5b64"
def roof(l, r, top, eave, inset, storm):
    """A shingled roof seen from the front."""
    n = round((eave-top)/11); line = "#46545f" if storm else "#5a6a75"; rows = ""
    path(f"M{l} {eave}L{l+inset} {top}H{r-inset}L{r} {eave}z", INK, 2.5, "#5b6b78" if storm else "#73838f")
    for i in range(1, n+1):
        y = top+(eave-top)*i/n; k = inset*(eave-y)/(eave-top); rows += f"M{l+k:.0f} {y:.0f}H{r-k:.0f}" if i < n else ""; x = l+k+8+(i % 2)*8
        while x < r-k-5: rows += f"M{x:.0f} {y:.0f}v-{(eave-top)/n:.0f}"; x += 16
    path(rows, line, 1.1); rect(l+inset-4, top-4, r-l-2*inset+8, 7, line, r=2); rect(l-4, eave-2, r-l+8, 8, WHITE)
def solar(storm):
    for row in range(2):
        for k in range(6):
            x, y = 222+31*k, 143+30*row; rect(x, y, 29, 28, "#1f4e79" if not storm else "#24405a", "#dfe7ec", 1.6)
            path(f"M{x+9.7} {y}v28M{x+19.3} {y}v28M{x} {y+9.3}h29M{x} {y+18.6}h29", "#5f8fbd", .8)
            if not storm: path(f"M{x+4} {y+22}L{x+20} {y+4}", "#9cc4e6", 2, more='opacity=".7"')
def window(x, y, storm, c="#c96f4a"):
    rect(x, y, 36, 32, "#5d6f7e" if storm else "#bfe3f5"); path(f"M{x+18} {y}v32M{x} {y+16}h36", WHITE, 2.2); rect(x, y, 36, 32, "none")
    for a, b in ((x-4, 1), (x+40, -1)): path(f"M{a} {y-3}h{10*b}q{-1*b} 22 {-8*b} 39h{-2*b}z", INK, 1.4, c)
    path(f"M{x-7} {y-4}h50", INK, 2.6)
def lamp(x, y, on, reach):
    """A ceiling light, hung from height y."""
    if on: path(f"M{x-8} {y+22}L{x-17} {reach}H{x+17}L{x+8} {y+22}z", None, fill="#fff8d8", more='opacity=".75"')
    path(f"M{x} {y}v7M{x-14} {y+22}q1-15 14-15q13 0 14 15z", INK, 2, pick(on, SUN, "#65737d"))
def bedrooms(on, storm):
    wood = pick(on, "#b98555", "#4d443c"); sheet = pick(on, "#fff", "#88949c")
    window(208, 232, storm)
    rect(238, 258, 8, 38, wood); rect(246, 276, 74, 14, sheet, r=3); path("M264 276H314Q320 276 320 282V290H262z", INK, 2, pick(on, "#5a7fb8", "#44525f")); rect(247, 269, 18, 9, sheet, r=4); rect(314, 268, 6, 28, wood); path("M248 290V296", INK, 3)
    rect(207, 278, 22, 18, wood); path("M207 287H229M216 282.500h4M216 291.500h4", INK, 1.3)
    window(348, 232, storm, "#6aa58c")
    rect(336, 262, 7, 34, wood); rect(343, 278, 48, 12, sheet, r=3); path("M358 278H386Q391 278 391 283V290H356z", INK, 2, pick(on, "#e08a5b", "#5a4c46")); rect(344, 271, 15, 9, sheet, r=4); rect(388, 272, 5, 24, wood)
    rect(410, 272, 48, 5, wood); path("M414 277V296M454 277V296", INK, 3); path("M424 270l3-15h22l-3 15z", INK, 1.6, pick(on, "#6cb7e6", "#2b3740")); path("M420 271H446", INK, 2.4)
def living(on):
    a, b, wood = pick(on, "#3f7f8c", "#36454f"), pick(on, "#5a9dab", "#40515c"), pick(on, "#b98555", "#4d443c")
    rect(210, 363, 50, 20, a, r=6); rect(204, 370, 12, 21, b, r=5); rect(254, 370, 12, 21, b, r=5); rect(216, 375, 38, 13, b, r=3); path("M235 375v13M211 391v3M259 391v3")
    rect(272, 352, 42, 27, "#1f2930", r=2); rect(275, 355, 36, 21, pick(on, "#6cb7e6", "#2b3740"), None)
    if on: path("M275 376l10-11 7 6 7-8 12 13z", None, fill="#3d8f63"); dot(305, 360, 2.6, SUN)
    path("M293 379v4"); rect(269, 383, 48, 12, wood); path("M293 383v12", INK, 1.2)
    rect(216, 334, 30, 20, pick(on, "#f4d9a6", "#5b6871"), sw=1.6); path("M218 352l8-10 6 6 5-7 7 11z", None, fill=pick(on, "#7fa8a0", "#46545f"))
def kitchen(on, cook):
    """Fridge, sink and cupboards on the small circuits, the induction range on its own."""
    rect(328, 330, 34, 66, pick(on, WHITE, GREY), r=4); path("M328 351H362M333 336v10M333 357v16"); rect(346, 335, 11, 8, pick(on, "#e4eaed", "#7d8a92"), sw=1.2)
    front, top = pick(on, "#7fa8a0", "#55656c"), pick(on, "#e9dfcf", "#6a757c")
    rect(366, 338, 36, 17, front); path("M384 338v17M380 345v5M388 345v5", INK, 1.4); rect(366, 366, 36, 30, front); path("M384 370v26M380 377v6M388 377v6", INK, 1.4); rect(364, 361, 40, 6, top); path("M378 361v-9q0-4 4-4q4 0 4 5", INK, 2.4)
    rect(410, 361, 46, 35, pick(cook, WHITE, GREY), r=2); rect(408, 357, 50, 5, "#1b2126", r=1.5); rect(415, 374, 36, 17, pick(cook, "#ff8a3c", DARK), r=2); path("M417 369.500H449", INK, 2.2)
    if cook: path("M419 355.500h14M438 355.500h12", "#ff4fa0", 3)
    rect(417, 345, 18, 9, pick(cook, "#b9c3c9", "#6f7c85"), r=2); path("M413 348h4M435 348h4M416 345h20")
    if cook: path("M422 341q-3-4 0-8M430 341q-3-4 0-8", "#7b8790", 1.6)
def outdoor(on):
    """The heat pump's outdoor unit."""
    rect(106, 398, 48, 5, "#a7b0b5"); rect(108, 358, 44, 40, pick(on, "#f2f4f4", GREY), r=3); dot(126, 378, 15.5, pick(on, "#cfd8dc", "#69767e"), INK, 1.8); path("M146 364v28M149 364v28M143.500 364v28", INK, 1)
    for a in (0, 120, 240): path("M126 378q3-9 0-13q9 1 7 9z", INK, 1.2, pick(on, "#4b7f9c", DARK), f'transform="rotate({a} 126 378)"')
    dot(126, 378, 2.6, INK)
    if on: path("M104 368h-8M104 378h-12M104 388h-8", "#4b9cc4", 2.4)
def basement_loads(water, air):
    rect(312, 434, 34, 66, pick(water, "#eef1f2", GREY), r=8); path("M312 447H346M312 488H346", INK, 1.3); path("M320 434v-8M338 434v-8", INK, 4); path("M320 433v-7", "#d9483b", 2); path("M338 433v-7", "#3b82b8", 2)
    path("M329 455q8 11 8 16a8 8 0 0 1-16 0q0-5 8-16z", INK, 1.5, pick(water, "#4b9cc4", DARK)); rect(322, 490, 14, 6, pick(water, SUN, "#69767e"), sw=1.2)
    rect(366, 430, 42, 70, pick(air, "#e6ebee", GREY), r=2); path("M366 452H408M366 478H408", INK, 1.5); path("M371 474l8-18 8 18 8-18 8 18", pick(air, "#e0643c", DARK), 2.4); dot(387, 441, 8, pick(air, "#cfd8dc", "#69767e"), INK, 1.6); path("M387 441l5-5M387 441l-7 1M387 441l2 7", INK, 1.8); path("M372 484h30M372 489h30M372 494h30", INK, 1)
def car(x, on, small, paint, flip):
    """An electric car on its charger, drawn with its nose at the charger."""
    side = -1 if flip else 1; add(f'<g transform="translate({x} 0) scale({side} 1)">')
    rect(0, 322, 17, 26, pick(on, WHITE, GREY), r=3.5); dot(8.5, 330, 2.8, pick(on, GREEN, DARK), INK, 1.3); path("M8.500 348Q8 376 17 376Q25 375 25 371", INK, 2.8)
    path("M18 392V380Q18 373 28 371L38 356Q41 352 47 352H71Q77 352 81 356L92 370Q102 372 103 380V392z", INK, 2.1, paint if small else "#3c5566")
    path("M36 370L44 357.500H57V370zM61 357.500H71Q75 357.500 78 361L85 370H61z", INK, 1.5, pick(small, "#d6eefa", "#2b3943")); path("M59 370V390M65 376h5", INK, 1.4)
    for a in (35, 86): dot(a, 392, 8.5, "#23292d", INK); dot(a, 392, 3.8, "#c9d1d5", INK, 1.2)
    dot(26, 376, 2.8, pick(on, SUN, GREY), INK, 1.3); rect(99, 375, 4, 6, "#d9483b", sw=1.1)
    rect(42, 326, 36, 15, pick(small, WHITE, GREY), r=3); rect(78, 330, 3.5, 7, INK, None); rect(44.5, 328.5, 22 if on else 9, 10, pick(on, GREEN, "#7f8b93"), None)
    if on: path("M61 326.500l-6 8h5l-2 6 8-9h-5z", INK, 1.1, SUN)
    add("</g>")
def lms_box(x, y, states):
    rect(x, y, 36, 42, SUN, r=4, sw=2.2); text(x+18, y+13, "LMS", 12.5, weight="bold", anchor="middle")
    for k, on in enumerate(states): b = y+21+7.5*k; path(f"M{x+4} {b}h8"+("h12" if on else "l11-5")+f"M{x+24} {b}h8", INK, 2.1)
def scene(x, y, title, lines, grid_on, small, big, load, says, lms, steps=False):
    """One house. small: the ordinary circuits have power. big: the same for range, hot water, heat pump and EV chargers. load: how full the bar is, where .7 is the most the inverter can supply."""
    storm = not grid_on; over = load > .9; label = WHITE if storm else INK; cook, water, heat, charge = big
    add(f'<g transform="translate({x} {y})">'); text(0, 30, title, 26, weight="bold")
    for i, t in enumerate(lines): text(0, 57+22*i, t, 18)
    add(f'<svg x="0" y="{TOP}" width="{W}" height="{END-TOP}" viewBox="0 {TOP} {W} {END-TOP}">'); rect(0, TOP, W, END-TOP, "url(#storm)" if storm else "url(#day)", None)
    dot(52, 134, 31, "#ffe9a0" if not storm else "#8a8f8c"); dot(52, 134, 20, SUN if not storm else "#d9c98a")
    cloud = lambda a, b, k, c: path(f"M{a-24*k} {b}a{9*k} {9*k} 0 0 1 {8*k}-{15*k}a{14*k} {14*k} 0 0 1 {26*k}-{3*k}a{10*k} {10*k} 0 0 1 {12*k} {18*k}z", None, fill=c)
    if storm:
        path("".join(f"M{(37*k) % W} {110+(83*k) % 285}l-5 15" for k in range(74)), "#8fa3b1", 1.2, more='opacity=".75"')
        for a, b, k, c in ((26, 128, 2, "#596873"), (100, 152, 1.9, "#4b5a65"), (170, 120, 1.7, "#5d6d78"), (520, 136, 2.3, "#4b5a65"), (600, 160, 2, "#5d6d78"), (672, 128, 2.1, "#4b5a65")): cloud(a, b, k, c)
        path("M124 154l-15 34h13l-9 32 26-42h-14l11-24z", "#fff3b0", 1.5, SUN)
    else:
        for a, b, k in ((118, 134, 1), (560, 142, 1.35), (640, 206, .9)): cloud(a, b, k, WHITE)
    path(f"M0 380Q60 350 130 376T330 366T704 350V{GND}H0z", None, fill="#3c4d47" if storm else "#b4d3a5")
    soil, deep = ("#4a3a30", "#3d2f27") if storm else ("#9a7455", "#87634a"); rect(0, GND, W, END-GND, soil, None); path(f"M0 484Q180 468 360 488T704 478V{END}H0z", None, fill=deep); rect(0, GND, W, 9, "#33473a" if storm else "#79a86b", None)
    for a, b, c in ((30, 474, 5), (84, 508, 7), (498, 468, 6), (560, 500, 8), (640, 470, 5), (676, 516, 7), (22, 528, 6), (606, 528, 5)): path(f"M{a-c} {b}q{c*.3}-{c} {c}-{c}q{c} 0 {c} {c*.6:.1f}q-{c*.4:.1f} {c*.6:.1f}-{c} {c*.5:.1f}z", None, fill="#6b584a" if storm else "#b8967a")
    grid(grid_on, storm)
    # walls and rooms
    wall = "#8d99a1" if storm else "#efe7d8"; warm = pick(small, "#ffe48a" if storm else "#fff1c4", "#46545f"); wood = pick(small, "#b98555", "#39454e"); wash = pick(small, "#e4def0" if not storm else "#f3dd9d", "#4b5662")
    rect(474, 304, 216, 98, wall, sw=2.5); rect(481, 310, 202, 88, pick(small, "#e3e7e4", "#56646e"), sw=1.6)
    rect(168, 206, 306, 200, wall, sw=2.5)
    rect(200, 212, 126, 86, warm, sw=1.6); rect(331, 212, 136, 86, wash, sw=1.6); rect(200, 304, 120, 94, warm, sw=1.6); rect(325, 304, 142, 94, pick(small, "#dcecf0" if not storm else "#f6e6a8", "#4e5d68"), sw=1.6)
    path("M202 296H324M333 296H465M202 396H318M327 396H465", wood, 4); path("".join(f"M467 {b}h7" for b in range(218, 304, 9))+"".join(f"M683 {b}h7" for b in range(314, 402, 9)), INK, .8)
    rect(160, 406, 322, 110, "#a3abaf" if not storm else "#77828a", sw=2.5); rect(174, 412, 294, 88, pick(small, "#d5dadc", "#5d6870"), sw=1.6); rect(480, 400, 214, 9, "#8f9aa0", sw=1.8)
    path("".join(f"M{a} {b}h11" for b in range(424, 500, 26) for a in range(256, 460, 40))+"".join(f"M{a+20} {b}h11" for b in range(437, 500, 26) for a in range(256, 440, 40)), "#b4bcc0" if small else "#525d65", 1.4)
    bedrooms(small, storm); living(small)
    # wires: grid and solar come down the left wall, the small circuits go up beside them
    wire("M174 304V452H198", grid_on); wire("M222 190H184V432H198", small)
    wire("M214 420V410H193V217H262V218", small); wire("M193 217H398V219", small); wire("M193 309H242V311M242 309H316V366H314M316 309H345V330", small)
    # the large loads, through the LMS
    wire("M242 432H254V416H286V426", small); wire("M286 416H418V438H426", small)
    wire("M274 466V508H138V404", heat); wire("M302 446H314", water); wire("M294 466V508H387V500", heat); wire("M444 426V397", cook); wire("M462 442H490V348", charge); wire("M462 452H675V348", charge)
    lamp(262, 217, small, 292); lamp(398, 217, small, 292); lamp(242, 309, small, 392)
    kitchen(small, cook); outdoor(heat); basement_loads(water, heat); car(482, charge, small, "#3b82b8", False); car(682, charge, small, "#c9543d", True)
    rect(196, 418, 48, 44, WHITE, r=5); path("M221 421l-8 13h7l-3 11 12-15h-8l4-9z", INK, 1.3, RED if over else SUN); text(220, 458, "Inverter", 11, anchor="middle")
    rect(196, 468, 48, 31, WHITE, r=4); rect(212, 464, 16, 4, INK, None); wire("M249 484H251V446H246", small)
    for i in range(4): rect(201+10*i, 472, 8, 11, GREEN, None)
    text(220, 495, "Battery", 11, anchor="middle"); dot(168, 304, 6.5, WHITE, INK, 1.8); path("M168 304l3-3", INK, 1.4)
    if lms: lms_box(268, 426, (heat, water, heat)); lms_box(426, 426, (cook, charge, charge))
    else: wire("M286 426V446H302M274 466V440M294 466V446M426 438H462M444 426V452H462", small)
    if over: path("M247 420l9-7M249 432l12-1M190 420l-6-6", RED, 4)
    roof(462, 700, 266, 304, 24, storm); path("M412 132V104H436V132", INK, 2, "#9c5a48"); rect(408, 98, 32, 8, "#7d4538"); path("M412 116H436M424 106v10M418 116v10M430 116v10", "#7d4538", 1.2)
    roof(154, 488, 132, 206, 44, storm); solar(storm); wire("M222 188H184V208", small); dot(222, 188, 3.5, WHITE, INK, 1.5)
    for a, b, t in ((301, 229, "Bedroom"), (440, 229, "Bedroom"), (288, 327, "Living room"), (440, 317, "Kitchen"), (582, 322, "Garage"), (438, 490, "Basement")): text(a, b, t, 11, "#6b5f4c" if small else "#c3ccd2", anchor="middle")
    # names, with the order they come back in
    def name(a, b, t, n=0, on=True, ink=WHITE):
        if n and steps: k = 3.4*len(t)+17; text(a+9, b, t, 14, ink, anchor="middle"); dot(a+9-k, b-5, 8.5, pick(on, GREEN, WHITE), INK, 1.5); text(a+9-k, b-.7, n, 12, pick(on, WHITE, INK), "bold", "middle")
        else: text(a, b, t, 14, ink, anchor="middle")
    name(40, 432, "Grid"); name(78, 462, "Heat pump", 3, heat); name(326-20*steps, 536, "Hot water", 2, water); name(412+16*steps, 536, "Air handler", 3, heat); name(582, 484, "EV chargers", 4, charge); name(414, 332, "Induction range" if not steps else "Range", 1, cook, INK if small else WHITE); text(312, 122, "Solar panels", 14, label, anchor="middle")
    add("</svg>"); color = RED if over else GREEN; b = END+30
    text(0, b, "Load on the inverter", 17, weight="bold"); text(W, b, says, 17, color, "bold", "end")
    rect(0, b+10, W, 20, "#e6ebee", None); rect(0, b+10, round(W*load), 20, color, None); path(f"M{W*.7:.0f} {b+4}v32", INK, 3); text(round(W*.7), b+53, "the most it can supply", 16, anchor="middle"); add("</g>")
ON, OFF = (True,)*4, (False,)*4
scene(15, 0, "Grid on", ("The grid and the solar panels power everything.", ""), True, True, ON, .12, "Light", True)
scene(751, 0, "Outage, without the LMS", ("Everything runs from the inverter at once.", "It overloads, and the whole house can go dark."), False, False, OFF, 1, "Overloaded", False)
scene(15, 690, "Outage, with the LMS", ("The LMS turns the large loads off.", "Solar and the battery run the rest of the house."), False, True, OFF, .36, "Fine", True)
scene(751, 690, "Grid back", ("The LMS turns the large loads on again, one at a time.", "Here the heat pump is next, then the EV chargers."), True, True, (True, True, False, False), .12, "Light", True, True)
sky = "".join(f'<linearGradient id="{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>' for n, a, b in (("day", "#a9d8f2", "#eaf6fb"), ("storm", "#2b3945", "#64757f")))
with open(OUT, "w") as f: f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1470 1340" font-family="Helvetica,Arial,sans-serif"><defs>{sky}</defs><rect width="1470" height="1340" fill="#fff"/>\n'+"\n".join(o)+"\n</svg>\n")
