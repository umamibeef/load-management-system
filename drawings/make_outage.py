#!/usr/bin/env python3
"""Draws why the system exists, as four pictures of a house: docs/images/why.svg"""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../docs/images/why.svg")
INK, SUN, LIVE, DEAD, RED, GREEN = "#17191a", "#ffc915", "#f08a00", "#7f8b93", "#d62f1f", "#2e8b57"
W, TOP, GND, END = 890, 112, 470, 660   # one scene: width, top of the sky, ground level, bottom of the soil
o = []
def add(s): o.append(s)
def text(x, y, s, size=14, fill=INK, weight="normal", anchor="start"): add(f'<text class="item" data-n="{s}" x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>')
def item(name, dx=0, dy=0): add(f'<g class="item" data-n="{name}" transform="translate({dx} {dy})">')
def done(): add("</g>")
def plain(*a, **k): text(*a, **k); o[-1] = o[-1].replace(' class="item"', "")   # text that belongs inside an object
def rect(x, y, w, h, fill, stroke=INK, sw=2, r=0): add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw}"' if stroke else "")+"/>")
def path(d, stroke=INK, sw=2, fill="none", more=""): add(f'<path d="{d}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"' if stroke else "")+f' {more}/>')
def dot(x, y, r, fill, stroke=None, sw=2): add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{sw}"' if stroke else "")+"/>")
runs = []
def wire(d, on): runs.append((d, on))
def lay():
    """Draws the wires collected so far. Outlines go first, so joined wires read as one; dead ones are grey, live ones on top."""
    line = lambda d, c, sw: add(f'<path class="wire" d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linejoin="round"/>')
    for d, on in runs:
        if not on: line(d, "#2f383d", 6.6)
    for d, on in sorted(runs, key=lambda q: q[1]): line(d, LIVE if on else "#96a2a9", 4.5 if on else 3.4)
    runs.clear()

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
    near, back = hang(92, 478, .95), hang(20, 462, .42); tower(20, 462, .42, far, 1)
    for (x1, y1), (x2, y2) in zip(back, near): path(f"M{x1:.1f} {y1:.1f}Q{(x1+x2)/2:.1f} {(y1+y2)/2+16:.1f} {x2:.1f} {y2:.1f}", line, 1.4)
    tower(92, 478, .95, ink, 1.7); x, y = near[3]
    if on: path(f"M{x} {y}Q170 362 218 362", LIVE, 3.5)
    else:   # the line has snapped
        path(f"M{x} {y}Q129 340 128 372", line, 3); path("M218 362Q202 372 203 398", line, 3); path("M154 340l24 24m0-24l-24 24", RED, 6)

# --- the house
def pick(on, a, b): return a if on else b
WHITE, GREY, DARK = "#fff", "#8b979f", "#4e5b64"
def roof(l, r, top, eave, inset, storm):
    """A roof seen from the front: even rows, a ridge cap and a gutter."""
    base, line = ("#53626e", "#434f59") if storm else ("#6d7d89", "#5a6975"); rows = 7 if eave-top > 60 else 4; h = (eave-top)/rows
    edge = lambda y: inset*(eave-y)/(eave-top); path(f"M{l} {eave}L{l+inset} {top}H{r-inset}L{r} {eave}z", None, fill=base)
    path("".join(f"M{l+edge(top+h*i):.1f} {top+h*i:.1f}H{r-edge(top+h*i):.1f}" for i in range(1, rows)), line, 1.4)
    path(f"M{l} {eave}L{l+inset} {top}H{r-inset}L{r} {eave}z", INK, 2.5); rect(l+inset-5, top-5, r-l-2*inset+10, 8, line, r=3); rect(l-6, eave-3, r-l+12, 9, WHITE, r=2)
def chimney(x, top, foot, storm):
    """Brick, standing on the front slope of the roof."""
    brick, joint, cap = ("#7d4d40", "#643b31", "#59626a") if storm else ("#b0644e", "#8f4c3a", "#8d979e")
    item("chimney"); rect(x, top, 28, foot-top, brick)
    d = ""
    for i, y in enumerate(range(top+14, foot-3, 8)): d += f"M{x+1.5} {y}H{x+26.5}"+"".join(f"M{x+a} {y}v{min(8, foot-3-y)}" for a in ((9, 19) if i % 2 else (14,)))
    path(d, joint, 1.1); rect(x-4, top, 36, 7, cap, r=1.5); rect(x-3, foot-4, 34, 5, cap, sw=1.6, r=1); done()
def solar(storm):
    for row in range(2):
        for k in range(6):
            x, y = 331+31*k, 149+30*row; rect(x, y, 29, 28, "#1f4e79" if not storm else "#24405a", "#dfe7ec", 1.6)
            path(f"M{x+10} {y+2}v24M{x+19} {y+2}v24M{x+2} {y+10}h25M{x+2} {y+18}h25", "#4c7dab", .8)
            if not storm: path(f"M{x+5} {y+15}L{x+14} {y+5}", "#a9cdea", 1.8, more='opacity=".8"')
def window(x, y, storm, c="#c96f4a"):
    rect(x, y, 36, 32, "#5d6f7e" if storm else "#bfe3f5"); path(f"M{x+18} {y}v32M{x} {y+16}h36", WHITE, 2.2); rect(x, y, 36, 32, "none")
    for a, b in ((x-4, 1), (x+40, -1)): path(f"M{a} {y-3}h{10*b}q{-1*b} 22 {-8*b} 39h{-2*b}z", INK, 1.4, c)
    path(f"M{x-7} {y-4}h50", INK, 2.6)
def lamp(x, y, on):
    """A ceiling light, hung from height y."""
    item("lamp"); path(f"M{x} {y}v7M{x-14} {y+22}q1-15 14-15q13 0 14 15z", INK, 2, pick(on, SUN, "#65737d")); done()
def bedrooms(on, storm):
    wood = pick(on, "#b98555", "#4d443c"); sheet = pick(on, "#fff", "#88949c")
    item("window", 92, 32); window(208, 232, storm); done()
    item("bed", 90, 44); rect(238, 258, 8, 38, wood); rect(246, 276, 74, 14, sheet, r=3); path("M264 276H314Q320 276 320 282V290H262z", INK, 2, pick(on, "#5a7fb8", "#44525f")); rect(247, 269, 18, 9, sheet, r=4); rect(314, 268, 6, 28, wood); done()
    item("nightstand", 82, 44); rect(207, 278, 22, 18, wood); path("M207 287H229M216 282.500h4M216 291.500h4", INK, 1.3); done()
    item("window", 126, 32); window(348, 232, storm, "#6aa58c"); done()
    item("bed", 122, 44); rect(336, 262, 7, 34, wood); rect(343, 278, 48, 12, sheet, r=3); path("M358 278H386Q391 278 391 283V290H356z", INK, 2, pick(on, "#e08a5b", "#5a4c46")); rect(344, 271, 15, 9, sheet, r=4); rect(388, 272, 5, 24, wood); done()
    item("desk", 134, 44); path("M414 277V295M454 277V295", INK, 3); rect(410, 272, 48, 5, wood); path("M424 270l3-15h22l-3 15z", INK, 1.6, pick(on, "#6cb7e6", "#2b3740")); path("M420 271H446", INK, 2.4); done()
def living(on):
    a, b, wood = pick(on, "#3f7f8c", "#36454f"), pick(on, "#5a9dab", "#40515c"), pick(on, "#b98555", "#4d443c")
    item("sofa", 80, 64); rect(210, 363, 50, 20, a, r=6); rect(204, 370, 12, 21, b, r=5); rect(254, 370, 12, 21, b, r=5); rect(216, 375, 38, 13, b, r=3); path("M235 375v13M211 391v3M259 391v3"); done()
    item("television", 104, 63); rect(272, 352, 42, 27, "#1f2930", r=2); rect(275, 355, 36, 21, pick(on, "#6cb7e6", "#2b3740"), None)
    if on: path("M275 376l10-11 7 6 7-8 12 13z", None, fill="#3d8f63"); dot(305, 360, 2.6, SUN)
    path("M293 379v4"); rect(269, 383, 48, 12, wood); path("M293 383v12", INK, 1.2); done()
    item("picture", 80, 60); rect(216, 334, 30, 20, pick(on, "#f4d9a6", "#5b6871"), sw=1.6); path("M218 352l8-10 6 6 5-7 7 11z", None, fill=pick(on, "#7fa8a0", "#46545f")); done()
def kitchen(on, cook):
    """Fridge, sink and cupboards on the small circuits, the induction range on its own."""
    item("fridge", 126, 62); rect(328, 330, 34, 66, pick(on, WHITE, GREY), r=4); path("M328 351H362M333 336v10M333 357v16"); rect(346, 335, 11, 8, pick(on, "#e4eaed", "#7d8a92"), sw=1.2); done()
    front, top = pick(on, "#7fa8a0", "#55656c"), pick(on, "#e9dfcf", "#6a757c")
    item("sink", 130, 62); rect(366, 366, 36, 30, front); path("M384 370v26M380 377v6M388 377v6", INK, 1.4); rect(364, 361, 40, 6, top); path("M378 361v-9q0-4 4-4q4 0 4 5", INK, 2.4); done()
    item("range", 146, 62); rect(410, 361, 46, 35, pick(cook, WHITE, GREY), r=2); rect(408, 357, 50, 5, "#1b2126", r=1.5); rect(415, 374, 36, 17, pick(cook, "#ff8a3c", DARK), r=2); path("M417 369.500H449", INK, 2.2)
    if cook: path("M419 355.500h14M438 355.500h12", "#ff4fa0", 3)
    rect(417, 345, 18, 9, pick(cook, "#b9c3c9", "#6f7c85"), r=2); path("M413 348h4M435 348h4M416 345h20")
    if cook: path("M422 341q-3-4 0-8M430 341q-3-4 0-8", "#7b8790", 1.6)
    done()
def outdoor(on):
    """The heat pump's outdoor unit."""
    item("outdoor unit", 50, 65); rect(106, 398, 48, 5, "#a7b0b5"); rect(108, 358, 44, 40, pick(on, "#f2f4f4", GREY), r=3); dot(126, 378, 15.5, pick(on, "#cfd8dc", "#69767e"), INK, 1.8); path("M146 364v28M149 364v28M143.500 364v28", INK, 1)
    for a in (0, 120, 240): path("M126 378q3-9 0-13q9 1 7 9z", INK, 1.2, pick(on, "#4b7f9c", DARK), f'transform="rotate({a} 126 378)"')
    dot(126, 378, 2.6, INK)
    if on: path("M104 368h-8M104 378h-12M104 388h-8", "#4b9cc4", 2.4)
    done()
def basement_loads(water, air):
    item("hot water tank", 82, 98); rect(312, 434, 34, 66, pick(water, "#eef1f2", GREY), r=8); path("M312 447H346M312 488H346", INK, 1.3); path("M320 434v-8M338 434v-8", INK, 4); path("M320 433v-7", "#d9483b", 2); path("M338 433v-7", "#3b82b8", 2)
    path("M329 455q8 11 8 16a8 8 0 0 1-16 0q0-5 8-16z", INK, 1.5, pick(water, "#4b9cc4", DARK)); rect(322, 490, 14, 6, pick(water, SUN, "#69767e"), sw=1.2); done()
    item("air handler", 116, 98); rect(366, 430, 42, 70, pick(air, "#e6ebee", GREY), r=2); path("M366 452H408M366 478H408", INK, 1.5); path("M371 474l8-18 8 18 8-18 8 18", pick(air, "#e0643c", DARK), 2.4); dot(387, 441, 8, pick(air, "#cfd8dc", "#69767e"), INK, 1.6); path("M387 441l5-5M387 441l-7 1M387 441l2 7", INK, 1.8); path("M372 484h30M372 489h30M372 494h30", INK, 1); done()
def car(x, on, small, paint, flip):
    """An electric car on its charger, drawn with its nose at the charger."""
    side = -1 if flip else 1; add(f'<g class="item" data-n="car and charger" transform="translate({x} 65) scale({side} 1)">')
    rect(0, 322, 17, 26, pick(on, WHITE, GREY), r=3.5); dot(8.5, 330, 2.8, pick(on, GREEN, DARK), INK, 1.3); path("M12 348V372Q12 384 22 384", INK, 2.8)
    path("M18 392V380Q18 373 28 371L38 356Q41 352 47 352H71Q77 352 81 356L92 370Q102 372 103 380V392z", INK, 2.1, paint if small else "#3c5566")
    path("M36 370L44 357.500H57V370zM61 357.500H71Q75 357.500 78 361L85 370H61z", INK, 1.5, pick(small, "#d6eefa", "#2b3943")); path("M59 370V390M65 376h5", INK, 1.4)
    for a in (35, 86): dot(a, 392, 8.5, "#23292d", INK); dot(a, 392, 3.8, "#c9d1d5", INK, 1.2)
    dot(27, 378.5, 2.8, pick(on, SUN, GREY), INK, 1.3); rect(96.5, 376, 4.5, 6, "#d9483b", sw=1.1)
    rect(42, 326, 36, 15, pick(small, WHITE, GREY), r=3); rect(78, 330, 3.5, 7, INK, None); rect(44.5, 328.5, 22 if on else 9, 10, pick(on, GREEN, "#7f8b93"), None)
    if on: path("M61 326.500l-6 8h5l-2 6 8-9h-5z", INK, 1.1, SUN)
    add("</g>")
def lms_box(x, y, on):
    """on: whether its loads have power, shown as one closed or open switch."""
    item("LMS"); rect(x, y, 36, 42, SUN, r=4, sw=2.2); plain(x+18, y+15, "LMS", 13, weight="bold", anchor="middle")
    path(f"M{x+9} {y+31}"+("H" if on else "L")+(f"{x+27}" if on else f"{x+25} {y+21}"), INK, 2.6)
    for a in (9, 27): dot(x+a, y+31, 3, WHITE, INK, 1.8)
    done()
def scene(x, y, title, lines, grid_on, small, big, load, says, lms, steps=False):
    """One house. small: the ordinary circuits have power. big: the same for range, hot water, heat pump and EV chargers. load: how full the bar is, where .7 is the most the inverter can supply."""
    storm = not grid_on; over = load > .9; label = WHITE if storm else INK; cook, water, heat, charge = big
    add(f'<g class="scene" transform="translate({x} {y})">'); text(0, 34, title, 32, weight="bold")
    for i, t in enumerate(lines): text(0, 70+30*i, t, 23)
    add(f'<svg x="0" y="{TOP}" width="{W}" height="{END-TOP}" viewBox="0 {TOP} {W} {END-TOP}">'); rect(0, TOP, W, END-TOP, "url(#storm)" if storm else "url(#day)", None)
    cloud = lambda a, b, k, c: path(f"M{a-24*k} {b}a{9*k} {9*k} 0 0 1 {8*k}-{15*k}a{14*k} {14*k} 0 0 1 {26*k}-{3*k}a{10*k} {10*k} 0 0 1 {12*k} {18*k}z", None, fill=c)
    if storm:
        path("".join(f"M{a+(k % 2)*13} {b}l-5 14" for k, b in enumerate(range(196, 330, 34)) for a in range(660, 880, 36)), "#8fa3b1", 1.3, more='opacity=".7"')
        path("M172 180l-15 34h13l-9 32 26-42h-14l11-24z", "#fff3b0", 1.5, SUN)
        for a, b, k in ((60, 172, 1.7), (168, 186, 1.6), (692, 178, 2), (814, 170, 1.8)): cloud(a, b, k, "#5d6d78")
    else:
        dot(56, 180, 34, "#ffe9a0"); dot(56, 180, 22, SUN)
        for a, b, k in ((158, 178, 1.2), (700, 190, 1.6), (820, 250, 1.2)): cloud(a, b, k, WHITE)
    path(f"M0 448Q60 418 130 444T330 434T{W} 418V{GND}H0z", None, fill="#3c4d47" if storm else "#b4d3a5")
    soil, deep = ("#4a3a30", "#3d2f27") if storm else ("#8f6b4e", "#7d5c44"); rect(0, GND, W, END-GND, soil, None); path(f"M0 586Q220 570 440 590T{W} 580V{END}H0z", None, fill=deep); rect(0, GND, W, 9, "#33473a" if storm else "#79a86b", None)
    grid(grid_on, storm)
    # walls, floors and rooms
    wall = "#8d99a1" if storm else "#efe7d8"; warm = pick(small, "#ffe48a" if storm else "#fff1c4", "#46545f"); wood = pick(small, "#b98555", "#39454e"); wash = pick(small, "#e4def0" if not storm else "#f3dd9d", "#4b5662")
    rect(620, 366, 254, 104, wall, sw=2.5); rect(630, 372, 234, 94, pick(small, "#e3e7e4", "#56646e"), sw=1.6)
    rect(218, 216, 402, 262, wall, sw=2.5)
    for a, b, c in ((274, 234, warm), (446, 234, wash), (274, 352, warm), (446, 352, pick(small, "#dcecf0" if not storm else "#f6e6a8", "#4e5d68"))): rect(a, b, 164, 108, c, None); rect(a, b+103, 164, 5, wood, None); rect(a, b, 164, 108, "none", sw=1.8)
    rect(212, 478, 414, 142, "#a3abaf" if not storm else "#77828a", sw=2.5); rect(240, 484, 372, 114, pick(small, "#d5dadc", "#5d6870"), sw=1.6); rect(614, 468, 268, 10, "#8f9aa0", sw=1.8)
    # wires: grid and solar come down the left wall, and one cable goes up it to the lights
    wire("M223 362H229V518H246", grid_on); wire("M252 214V492", small)
    # one cable out of the inverter feeds the rooms and both LMS boxes. The battery link is always live
    wire("M310 504H324V474M545 474H266V226H543V235M377 226V235M266 346H377V352M377 346H471V352M397 474V458M471 474V458M356 474V500M544 474H545V518H563", small); wire("M278 544V558", True)
    # the large loads, through the LMS
    if lms: wire("M348 542V610H200V468", heat); wire("M374 530H384V562H394", water); wire("M364 542V610H503V598", heat); wire("M579 500V458", cook); wire("M595 516H645V411", charge); wire("M595 532H849V411", charge)
    else: wire("M356 474V610H200V468M356 562H394M356 610H503V598M561 518H645V411M579 458V532H849V411", False)
    lay()
    for a, b in ((377, 234), (543, 234), (377, 352), (471, 352)): lamp(a, b, small)
    bedrooms(small, storm); living(small); kitchen(small, cook); outdoor(heat); basement_loads(water, heat); car(641, charge, small, "#3b82b8", False); car(853, charge, small, "#c9543d", True)
    item("inverter"); rect(246, 492, 64, 52, WHITE, r=5); path("M279 496l-9 15h8l-3 13 14-18h-9l4-10z", INK, 1.4, RED if over else SUN); plain(278, 539, "Inverter", 14, anchor="middle"); done()
    item("battery"); rect(246, 562, 64, 36, WHITE, r=4); rect(268, 557, 20, 5, INK, None)
    for i in range(4): rect(252+13.5*i, 566, 11, 12, GREEN, None)
    plain(278, 593, "Battery", 14, anchor="middle"); done()
    item("meter"); dot(218, 362, 7.5, WHITE, INK, 1.8); path("M218 362l3.5-3.5", INK, 1.5); done()
    if lms: lms_box(338, 500, heat and water); lms_box(561, 500, cook and charge)
    if over: path("M316 515l10-4M316 525h11M316 535l10 4", RED, 4)
    roof(628, 876, 322, 364, 24, storm); roof(204, 634, 138, 218, 48, storm); chimney(540, 118, 178, storm); wire("M334 193H252V216", small); lay(); item("solar panels"); solar(storm); done()
    # names, with the order they come back in
    def name(a, b, t, wide, n=0, on=True, ink=WHITE):
        """wide: how wide the words are, for placing the number in front of them."""
        if not (n and steps): text(a, b, t, 18, ink, anchor="middle"); return
        text(a+13, b, t, 18, ink, anchor="middle"); item(f"number {n}"); dot(a+13-wide/2-16, b-6, 10, pick(on, GREEN, WHITE), INK, 1.5); plain(a+13-wide/2-16, b-1, n, 14, pick(on, WHITE, INK), "bold", "middle"); done()
    name(92, 502, "Grid", 36); name(148-13*steps, 534, "Heat pump", 88, 2, heat); name(396, 645, "Hot water", 78, 1, water); name(518, 645, "Air handler", 90, 2, heat); name(747, 562, "EV chargers", 100, 4, charge)
    if steps: name(565, 384, "Range", 52, 3, cook, INK if small else WHITE)
    else: text(604, 384, "Induction range", 16, INK if small else WHITE, anchor="end")
    add("</svg>"); color = RED if over else GREEN; b = END+36
    text(0, b, "Load on the inverter", 22, weight="bold"); text(W, b, says, 22, color, "bold", "end")
    rect(0, b+12, W, 24, "#e6ebee", None); rect(0, b+12, round(W*load), 24, color, None); path(f"M{W*.7:.0f} {b+7}v36", INK, 3); text(round(W*.7), b+66, "the most it can supply", 20, anchor="middle"); add("</g>")
ON, OFF = (True,)*4, (False,)*4
scene(15, 0, "Grid on", ("The grid and the solar panels power everything.", ""), True, True, ON, .12, "Light", True)
scene(955, 0, "Outage, without the LMS", ("Everything runs from the inverter at once.", "It overloads, and the whole house can go dark."), False, False, OFF, 1, "Overloaded", False)
scene(15, 830, "Outage, with the LMS", ("The LMS turns the large loads off.", "Solar and the battery run the rest of the house."), False, True, OFF, .36, "Fine", True)
scene(955, 830, "Grid back", ("The LMS turns the large loads on again, one at a time.", "Here the range is next, then the EV chargers."), True, True, (False, True, True, False), .12, "Light", True, True)
sky = "".join(f'<linearGradient id="{n}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>' for n, a, b in (("day", "#a9d8f2", "#eaf6fb"), ("storm", "#2b3945", "#64757f")))
with open(OUT, "w") as f: f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1860 1610" font-family="Helvetica,Arial,sans-serif"><defs>{sky}</defs><rect width="1860" height="1610" fill="#fff"/>\n'+"\n".join(o)+"\n</svg>\n")
