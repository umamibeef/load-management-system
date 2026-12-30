#!/usr/bin/env python3
"""Writes the KiCad schematic, project library and footprints for the metering board, LS-RU-METER.
Uses the same helper as the control board, ../hardware/kisch.py. Stop running it once the schematic is edited by hand: it overwrites."""
import os, re, shutil, subprocess, sys, tempfile
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "../hardware")
from kisch import *

pr = Project("LS-RU-METER"); pr.unfitted = set(); FPD = {}
def add(new, body, fp=None, mpn=None, value=None):
    if fp: l, n = fp.split(":"); FPD[n] = f"{FPS}{l}.pretty/{n}.kicad_mod"; body = setprop(body, "Footprint", "LS-parts:" + n)
    body = setprop(body, "Value", value or new)
    if mpn: body = setprop(body, "MPN", mpn)
    pr.lib[new] = body
dev = lambda new, base, fp, **k: add(new, std("Device", base, new), fp, **k)
dev("R_0805", "R", "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder", value="R"); dev("C_0805", "C", "Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder", value="C")
add("KK_4", std("Connector_Generic", "Conn_01x04", "KK_4"), "Connector_Molex:Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical", mpn="22-23-2041")
add("Phoenix_8", std("Connector_Generic", "Conn_01x08", "Phoenix_8"), "Connector_Phoenix_MC:PhoenixContact_MCV_1,5_8-G-3.81_1x08_P3.81mm_Vertical", mpn="1803484")
for n in ("GND", "+3V3", "PWR_FLAG"): add(n, std("power", n))
L, R = -12.7, 12.7
add("BL0942", custom("BL0942", "U", 10.16, 25.4, [("1","VDD","power_in",0,27.94,270),("5","GND","power_in",0,-27.94,90),("2","IP","input",L,12.7,0),("3","IN","input",L,7.62,0),("4","VP","input",L,-7.62,0),("10","CF1","output",L,-15.24,0),("9","ZX","output",L,-17.78,0),("8","CF2","output",L,-20.32,0),
    ("14","TX","tri_state",R,22.86,180),("13","RX","input",R,20.32,180),("12","BPS","input",R,10.16,180),("11","SEL","input",R,5.08,180),("6","A1","input",R,-7.62,180),("7","A2","input",R,-17.78,180)]),
    "Package_SO:TSSOP-14_4.4x5mm_P0.65mm", mpn="BL0942-TSSOP14L", value="BL0942")
def two(s, sym, ref, x, y, a, b, val=None, rot=0, q=()): s.place(ref, sym, x, y, {"1": a, "2": b}, rot=rot, val=val, quiet=q)

# ---------------------------------------------------------------- what the four circuits share
s = Sheet(pr, "shared", "Controller plug, power and sensor plug", "A4")
s.text("CONTROLLER: 3.3 V, GND and serial at 9600 baud. The four chips share the two data wires", 4, 4)
s.place("J1", "KK_4", 14, 13, {"1": "+3V3", "2": "GND", "3": "METER_TX", "4": "METER_RX"}, val="Controller", tpos=((-1, -3.6), (-1, -2.7)), quiet="2"); s.wire((12, 13), (8, 13), (8, 16)); s.pw("GND", 8, 16)
two(s, "C_0805", "C1", 26, 14, "+3V3", "GND", "10u 10V X7R"); two(s, "R_0805", "R1", 34, 13, "+3V3", "METER_TX", "4.7k"); two(s, "R_0805", "R2", 42, 13, "+3V3", "METER_RX", "10k")
for i, n in enumerate(("+3V3", "GND")): pr.pwr += 1; s.place(f"#FLG{pr.pwr:03d}", "PWR_FLAG", 50+6*i, 13, {"1": n}, hide=True, tpos=((-2, -2.6), (-2, -2.6)))
s.text("SENSORS: each circuit has its own CT (0.333 V) and its own Class 2 transformer (24 V AC)", 4, 26)
s.place("J2", "Phoenix_8", 14, 37, {str(2*k+1+m): ("GND" if m else f"CT{k+1}") for k in range(4) for m in (0, 1)}, val="Current sensors", tpos=((-1, -5.6), (-1, -4.7)))
s.place("J3", "Phoenix_8", 34, 37, {str(8-2*k-m): ("GND" if m else f"VT{k+1}") for k in range(4) for m in (0, 1)}, val="24 V AC from transformers", tpos=((-1, -5.6), (-1, -4.7)))

# ---------------------------------------------------------------- one block per circuit, all the same apart from the chip's address
s = Sheet(pr, "circuits", "Metering, one block per circuit", "A3")
s.text("Fit only the blocks needed. Block 1 first. CT inputs take 0.333 V, voltage inputs take 24 V AC from a Class 2 transformer. 24 V DC on a CT input does no harm.", 4, 2, 2, False)
for i in range(4):
    n = i+1; ox, oy = 4 + 74*(i % 2), 12 + 38*(i//2); I, VT, IP, VP = f"CT{n}", f"VT{n}", f"IP{n}", f"VP{n}"; r, c = 10*n, 10*n
    s.text(f"CIRCUIT {n}", ox, oy-3)
    y1, y2 = oy+7, oy+15                      # the current line and the voltage line, straight into the chip
    s.wire((ox+8, y1), (ox+11.5, y1)); s.label(I, ox+8, y1, 180); s.wire((ox+8, y2), (ox+11.5, y2)); s.label(VT, ox+8, y2, 180)
    two(s, "R_0805", f"R{r+1}", ox+13, y1, I, IP, "10k 1%", 90, "12"); two(s, "R_0805", f"R{r+3}", ox+13, y2, VT, VP, "1.2M 1%", 90, "12")
    s.wire((ox+14.5, y1), (ox+34, y1)); s.wire((ox+14.5, y2), (ox+34, y2)); s.label(IP, ox+17, y1, 90); s.label(VP, ox+17, y2, 90)
    for y, rr, cc, a, vr, vc in ((y1, r+2, c+1, IP, "750 1%", "39n X7R"), (y2, r+4, c+2, VP, "2.2k 1%", "12n X7R")):
        two(s, "R_0805", f"R{rr}", ox+20, y+2, a, "GND", vr, q="1"); two(s, "C_0805", f"C{cc}", ox+26, y+2, a, "GND", vc, q="1"); s.wire((ox+20, y), (ox+20, y+.5)); s.wire((ox+26, y), (ox+26, y+.5))
    s.place(f"U{10+n}", "BL0942", ox+39, oy+12, {"1": "+3V3", "5": "GND", "2": IP, "3": "GND", "4": VP, "6": "+3V3" if i & 1 else "GND", "7": "+3V3" if i & 2 else "GND", "14": "METER_TX", "13": "METER_RX", "12": "+3V3", "11": "GND", "10": "", "9": "", "8": ""}, tpos=((1.5, -12.6), (1.5, -11.7)), quiet="24")
    two(s, "C_0805", f"C{c+3}", ox+56, oy+12, "+3V3", "GND", "100n")

for n, src in FPD.items(): shutil.copy(src, f"LS-parts.pretty/{n}.kicad_mod")
for n in ("MountingHole_3.2mm_M3",): shutil.copy(f"{FPS}MountingHole.pretty/{n}.kicad_mod", f"LS-parts.pretty/{n}.kicad_mod")
for n, b in pr.lib.items():
    q = re.search(r'"Footprint" "LS-parts:([^"]*)"', b)
    if not q: continue
    pads = set(re.findall(r'\(pad "([^"]+)"', open(f"LS-parts.pretty/{q[1]}.kicad_mod").read())); ps = {k for u in pins(b).values() for k in u}
    if ps ^ pads: print("PIN AND PAD MISMATCH", n, ps ^ pads)
write(pr, "Load Shedder remote unit: metering board")
if not os.path.exists("LS-RU-METER.kicad_pro"): open("LS-RU-METER.kicad_pro", "w").write('{"meta": {"filename": "LS-RU-METER.kicad_pro", "version": 1}}\n')

# ---------------------------------------------------------------- check KiCad reads the same circuit that was intended
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
with tempfile.TemporaryDirectory() as d:
    r = subprocess.run([CLI, "sch", "export", "netlist", "-o", d+"/n.net", "LS-RU-METER.kicad_sch"], capture_output=True, text=True)
    if r.returncode: sys.exit(r.stdout + r.stderr)
    t = open(d+"/n.net").read()
got = {}
for m in re.finditer(r'\(net\s+\(code "?\d+"?\)\s+\(name "([^"]*)"\)', t):
    for a, b in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', block(t, m.start())): got[(a, b)] = m[1]
want = {k: v for k, v in pr.truth.items() if k[0][0] != "#"}
def groups(d):
    g = {}
    for k, v in d.items(): g.setdefault(v, set()).add(k)
    return g
A, G = groups({k: v for k, v in want.items() if v}), groups({k: v for k, v in got.items() if not v.startswith("unconnected")})
bad = [(n, sorted(p)) for n, p in A.items() if p not in G.values()] + [(n, sorted(p)) for n, p in G.items() if p not in A.values()]
print(f"{len({k[0] for k in want})} parts, {len(want)} pins, {len(A)} nets, {len(bad)} connections differ from what was intended")
for b in bad[:20]: print("  ", b)
sys.exit(bool(bad))
