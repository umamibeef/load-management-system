#!/usr/bin/env python3
"""Draws how two current sensors measure one 240 V range or dryer circuit: docs/images/two-current-sensors.svg. Run: python3 make_sensors.py"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE + "/../docs/images")
o = []; RED, PUR, NEU = "#d32f2f", "#7b1fa2", "#757575"
def t(x, y, s, size=19, a="start", w="normal", c="#222"): o.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{a}" font-weight="{w}" fill="{c}">{s}</text>')
def line(c, w, *q): p = " ".join(f"{x},{y}" for x, y in q); o.append(f'<polyline points="{p}" fill="none" stroke="#333" stroke-width="{w+2}"/><polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}"/>' if c == "#fff" else f'<polyline points="{p}" fill="none" stroke="#fff" stroke-width="{w+5}"/><polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}"/>')
def rect(x, y, w, h, f, c="#333"): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{f}" stroke="{c}" stroke-width="2"/>')
t(40, 50, "How the two current sensors work on a range or dryer", 30, w="bold")
rect(60, 90, 420, 60, "#eceff1"); t(270, 128, "from the breaker", 22, "middle", "bold"); rect(60, 640, 420, 60, "#eceff1"); t(270, 678, "to the range or dryer", 22, "middle", "bold")
for x, c, n in ((130, PUR, "L2"), (310, RED, "L1"), (445, NEU, "neutral")): line(c, 12, (x, 150), (x, 640)); t(x+14, 185, n, 20, w="bold", c=c)
# at the instant drawn, L1 flows down while L2 flows up
def arrow(x, y, up, c): o.append(f'<path d="M{x-16} {y}h32l-16 {-26 if up else 26}z" fill="{c}"/>')
for y in (235, 600): arrow(310, y, False, RED); arrow(130, y, True, PUR)
for x, a, up in ((130, "Sensor 2", False), (310, "Sensor 1", True)):
    rect(x-62, 330, 124, 130, "#263238"); t(x, 400, a, 20, "middle", "bold", "#fff"); rect(x-52, 336 if up else 430, 104, 24, "#fff"); t(x, 353 if up else 447, "label side", 16, "middle", "bold")
for x, s, f in ((640, "+", "#fff"), (780, "−", "#111")): rect(x, 470, 110, 70, "#fb8c00", "#e65100"); t(x+55, 520, s, 40, "middle", "bold", "#fff")
line("#fff", 5, (372, 370), (695, 370), (695, 470)); line("#111", 5, (372, 400), (835, 400), (835, 470))
line("#fff", 5, (192, 440), (205, 440), (205, 560), (600, 560), (600, 440), (665, 440), (665, 470)); line("#111", 5, (192, 415), (222, 415), (222, 585), (930, 585), (930, 440), (865, 440), (865, 470))
rect(660, 640, 210, 70, "#25e20"); t(765, 668, "switching module", 18, "middle", "bold", "#fff"); t(765, 694, "CURRENT  +   −", 18, "middle", "bold", "#fff")
line("#fff", 5, (725, 540), (725, 612), (757, 612), (757, 640)); line("#111", 5, (805, 540), (805, 612), (787, 612), (787, 640))
t(500, 360, "white leads", 17); t(500, 425, "black leads", 17); t(950, 512, "two lever connectors", 18); o.append('<path d="M892 505h52" stroke="#333" stroke-width="2"/>')
y = 752
for s in ("L1 and L2 always flow in opposite directions: when one flows toward the load, the other flows back. Turning sensor 2 around makes both sensors read the same way.",
          "White joins white and black joins black, so the switching module gets the average of the two currents. Average current x 240 V = total power.",
          "Two sensors are needed because the neutral also carries current (lights, controls, dryer motor), so L1 and L2 are not equal.", "With no neutral, L1 and L2 are equal and one sensor is enough."): t(40, y, s, 18); y += 30
o = "\n".join(o); open("two-current-sensors.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 870" width="1400" height="870" font-family="Helvetica, Arial, sans-serif"><rect width="1400" height="870" fill="#fff"/>{o}</svg>\n')
