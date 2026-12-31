#!/usr/bin/env python3
"""Draws how the system works in a power outage: docs/images/power-outage.svg. Same drawing twice, so the differences stand out."""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../docs/images/power-outage.svg")
INK, BLUE, LIVE, OFF, TINT = "#1f2933", "#0b6a8f", "#c0392b", "#66737c", "#eef2f4"
o = []
def text(x, y, s, size=14, weight="normal", fill=INK, anchor="start"): o.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>')
def box(x, y, w, h, title, *lines, fill="#fff", ink=INK, dash=False):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{ink}" stroke-width="2"{" stroke-dasharray=" + chr(34) + "6 5" + chr(34) if dash else ""}/>')
    text(x+14, y+26, title, 16, "bold", ink)
    for i, s in enumerate(lines): text(x+14, y+48+20*i, s, 14, fill=ink)
def wire(d, live): o.append(f'<path d="{d}" fill="none" stroke="{LIVE if live else OFF}" stroke-width="6"{"" if live else " stroke-dasharray=" + chr(34) + "10 7" + chr(34)}/>')
def signal(d, dash=False): o.append(f'<path d="{d}" fill="none" stroke="{BLUE}" stroke-width="3" marker-end="url(#a)"{" stroke-dasharray=" + chr(34) + "7 5" + chr(34) if dash else ""}/>')
def panel(y, out):
    """One state of the house. Power along the top, the signal along the bottom."""
    t = lambda normal, outage: outage if out else normal
    o.append(f'<g transform="translate(0 {y})">'); text(30, 30, t("Grid on", "Power outage"), 24, "bold"); text(30, 54, t("Everything runs.", "The battery carries the house. The large loads are off."), 15)
    wire("M150 148H210", not out); wire("M400 148H470", True); wire("M620 148H846", True); wire("M902 148H1050", not out); wire("M545 110V60H1050", True)
    o.append(f'<rect x="770" y="92" width="220" height="222" fill="{TINT}" stroke="{INK}" stroke-width="2"/>'); text(784, 118, "Remote unit", 16, "bold")
    wire("M768 148H846", True); wire("M902 148H992", not out)
    tip = "M846 148L894 120" if out else "M846 148H902"
    o.append(f'<path d="{tip}" stroke="{INK}" stroke-width="6" stroke-linecap="round"/><circle cx="846" cy="148" r="6" fill="{INK}"/><circle cx="902" cy="148" r="6" fill="{INK}"/>')
    text(784, 178, t("Contactor closed", "Contactor open"), 14, "bold")
    signal("M880 236V188"); text(784, 258, "Controller and", 14); text(784, 278, "metering modules", 14); text(784, 300, t("read volts and amps", "check that it opened"), 14)
    box(30, 110, 120, 76, "Grid", t("On", "Down"), ink=OFF if out else INK, dash=out)
    if out: o.append(f'<path d="M168 136l24 24m0 -24l-24 24" stroke="{INK}" stroke-width="4"/>')
    box(210, 110, 190, 76, "SolarEdge inverter", t("Battery on standby", "Runs on the battery"))
    box(470, 110, 150, 76, "Breaker panel", "Has power")
    box(1050, 30, 210, 60, "Lights, fridge, outlets", "On")
    box(1050, 110, 210, 76, "Range or dryer", t("On", "Off until the grid is back"), ink=OFF if out else INK, dash=out)
    signal("M305 186V236", True); text(318, 216, "radio", 14, fill=BLUE)
    box(210, 238, 190, 76, "Home Load Controller", t("Contact closed", "Contact open: shed")); box(470, 238, 150, 76, "Base unit", t("Permits all on", "Permits all off"), fill=TINT)
    signal("M400 276H467"); signal("M620 276H767"); text(694, 266, t("Permit: on", "Permit: off"), 14, "bold", BLUE, "middle"); text(694, 298, "CAN cable", 14, fill=BLUE, anchor="middle"); o.append("</g>")
panel(0, False); o.append(f'<path d="M30 344H1260" stroke="{OFF}"/>'); panel(362, True); o.append(f'<path d="M30 706H1260" stroke="{OFF}"/>')
text(30, 750, "Grid back", 24, "bold")
for i, (a, b, c) in enumerate((("Contact closes", "SolarEdge sees the", "grid return"), ("60 seconds", "It must stay closed", "that long"), ("First circuit on", "The base unit permits", "one circuit"), ("5 seconds", "Then the next one,", "until all are on"))):
    x = 30+324*i; box(x, 772, 258, 88, a, b+" "+c if len(b+c) < 30 else b, *([] if len(b+c) < 30 else [c]), fill=TINT if i == 2 else "#fff")
    if i < 3: signal(f"M{x+258} 816H{x+321}")
for x, c, s in ((30, LIVE, "Power"), (150, BLUE, "Signal")): o.append(f'<path d="M{x} 896h34" stroke="{c}" stroke-width="{6 if c == LIVE else 3}"/>'); text(x+44, 901, s)
text(290, 901, "A remote unit that gets no permit for 3 seconds opens all its circuits, for example when its cable is cut or the base unit stops.", 14)
with open(OUT, "w") as f: f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1290 924" font-family="Helvetica,Arial,sans-serif"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="{BLUE}"/></marker></defs><rect width="1290" height="924" fill="#fff"/>\n'+"\n".join(o)+"\n</svg>\n")
