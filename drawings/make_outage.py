#!/usr/bin/env python3
"""Draws why the system exists, as three houses: docs/images/why.svg"""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../docs/images/why.svg")
INK, SUN, LIVE, DEAD, RED, GREEN = "#17191a", "#ffc915", "#f08a00", "#7f8b93", "#d62f1f", "#2e8b57"
o = []
def add(s): o.append(s)
def text(x, y, s, size=14, fill=INK, weight="normal", anchor="start"): add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>')
def rect(x, y, w, h, fill, stroke=INK, sw=2.5, r=0): add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def path(d, stroke=INK, sw=2.5, fill="none", more=""): add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {more}/>')
def wire(d, on): path(d, LIVE if on else DEAD, 5, more="" if on else 'stroke-dasharray="3 9"')
BOLT = "M{0} {1}l-9 15h7l-3 13 13-18h-8l5-10z"
def pylon(up, ink):
    path("M36 400L52 218L68 400M41 345L66 375M64 345L38 375M45 300L64 345M60 300L41 345M48 262L60 300M57 262L45 300M24 262H80M30 236H74M52 218L24 262M52 218L80 262", ink, 3)
    if not up: path("M88 218l20 20m0-20l-20 20", RED, 6)
def lamp(on):
    if on: add(f'<path d="M260 236L246 290H294L280 236z" fill="#fff6cf"/>')
    path("M270 202V218", INK, 2.5); path("M252 236Q254 218 270 218Q286 218 288 236z", INK, 2.5, SUN if on else "#5b6871")
def fridge(on): rect(358, 222, 38, 67, "#fff" if on else "#8b979f", r=3); path("M358 246H396M364 232V240M364 252V264")
def tv(on): rect(302, 250, 46, 28, "#6cb7e6" if on else "#1f2930", r=2); path("M325 278V288M314 288H336")
def range_(on):
    rect(280, 344, 50, 55, "#fff" if on else "#8b979f", r=2); path("M280 357H330"); rect(288, 366, 34, 24, "#ff8a3c" if on else "#5b6871", sw=2, r=2)
    for x in (290, 300, 310, 320): add(f'<circle cx="{x}" cy="350.500" r="2" fill="{INK}"/>')
def dryer(on):
    rect(346, 344, 50, 55, "#fff" if on else "#8b979f", r=2); path("M346 357H396"); add(f'<circle cx="371" cy="378" r="15" fill="{"#ffd9b8" if on else "#5b6871"}" stroke="{INK}" stroke-width="2.5"/><circle cx="388" cy="350.500" r="2" fill="{INK}"/>')
    if on: path("M363 381q4-8 8-3t8-3", INK, 2)
def scene(x, title, lines, grid, small, large, load, says, lms):
    """One house. grid, small, large: does it have power. load: how full the bar is, where .7 is the most the inverter can supply."""
    night = not grid; label = "#fff" if night else INK
    add(f'<g transform="translate({x} 0)">'); text(0, 30, title, 22, weight="bold")
    for i, s in enumerate(lines): text(0, 56+20*i, s, 15)
    add(f'<rect x="0" y="92" width="420" height="338" fill="{"#22303d" if night else "#d8ebf6"}"/><rect x="0" y="400" width="420" height="30" fill="{"#111a22" if night else "#b9cdb4"}"/>')
    if night: add('<path d="M60 112a19 19 0 1 0 20 27a16 16 0 0 1-20-27z" fill="#f4eecb"/>'); [add(f'<circle cx="{a}" cy="{b}" r="1.800" fill="#fff"/>') for a, b in ((120, 122), (160, 150), (24, 176), (350, 112), (392, 146), (110, 172))]
    else: add(f'<circle cx="52" cy="138" r="21" fill="{SUN}"/>')
    pylon(grid, "#93a1ab" if night else INK)
    rect(120, 190, 290, 210, "#c9d3d9"); lit = "#ffe48a" if night else "#fff3c9"; dark = "#4a5863"
    rect(200, 190, 210, 100, lit if small else dark); rect(200, 290, 210, 110, lit if small else dark); path("M108 194L264 108L418 194z", INK, 3, "#8c4a36")
    wire("M80 236H132", grid); wire("M146 318V268", night and load < .9 or grid); wire("M188 218H214V203H377V222", small); path("M270 203V206", LIVE if small else DEAD, 5); wire("M325 203V248", small)
    wire("M188 252H232V300", small); wire("M256 322H371V342", large); wire("M305 322V342", large)
    lamp(small); tv(small); fridge(small); range_(large); dryer(large)
    rect(134, 206, 52, 60, "#fff", r=4); path(BOLT.format(163, 222), INK, 1.5, RED if load > .9 else SUN)
    rect(136, 320, 48, 60, "#fff", r=4); rect(150, 313, 20, 7, INK)
    for i in range(3): add(f'<rect x="143" y="{362-14*i}" width="34" height="10" fill="{GREEN}"/>')
    if lms:
        rect(208, 300, 50, 44, SUN, r=4); text(233, 339, "LMS", 13, weight="bold", anchor="middle"); path("M216 319H226"+("H240" if large else "L239 308")+"M241 319H250", INK, 3.5)
    else: wire("M232 298V322H256", small)
    text(153, 284, "Inverter", 12); text(160, 395, "Battery", 12, anchor="middle")
    for a, s in ((52, "Grid"), (305, "Range"), (371, "Dryer")): text(a, 420, s, 13, label, anchor="middle")
    if load > .9:
        path("M206 226l9-7M208 238l12 1M205 250l8 7M126 204l-7-7M160 200v-7M194 204l7-7", RED, 4)
    color = RED if load > .9 else GREEN
    text(0, 460, "Load on the inverter", 14, weight="bold"); text(420, 460, says, 14, color, "bold", "end")
    add(f'<rect x="0" y="470" width="420" height="20" fill="#e6ebee"/><rect x="0" y="470" width="{420*load:.0f}" height="20" fill="{color}"/>'); path("M294 464V496", INK, 3); text(294, 512, "the most it can supply", 13, anchor="middle"); add("</g>")
scene(20, "Grid on", ("The grid powers everything.", ""), True, True, True, .04, "Resting", True)
scene(480, "Outage, without the LMS", ("Everything runs from the inverter at once.", "It overloads, and the whole house can go dark."), False, False, False, 1, "Overloaded", False)
scene(940, "Outage, with the LMS", ("The LMS turns the large appliances off.", "The rest of the house stays on."), False, True, False, .36, "Fine", True)
path("M20 540H1360", "#b8c2c8", 1.5); text(690, 570, "When the grid is back, the LMS turns the large appliances on again, one at a time.", 17, weight="bold", anchor="middle")
with open(OUT, "w") as f: f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1380 594" font-family="Helvetica,Arial,sans-serif"><rect width="1380" height="594" fill="#fff"/>\n'+"\n".join(o)+"\n</svg>\n")
