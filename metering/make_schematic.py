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
dev("TVS_43", "D_TVS", "Diode_SMD:D_SOD-123F", mpn="SMF4L43CA", value="SMF4L43CA"); dev("TVS_5", "D_Zener", "Diode_SMD:D_SOD-123F", mpn="SMF5.0A", value="SMF5.0A")
dev("LED_G", "LED", "LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder", mpn="XL-2012SYGC", value="yellow-green")
dev("Crystal_8M", "Crystal", "Crystal:Crystal_SMD_HC49-SD", mpn="ECS-81.92-18-5PLX-AGN-TR", value="8.192 MHz")
# the terminals of the BC 17,8 case. R sits at the left end of the board and L at the right end, seen from the parts
for n, m in (("Terminal_R", "2854092"), ("Terminal_L", "2854102")): add(n, std("Connector", "Screw_Terminal_01x03", n), mpn=m); pr.lib[n] = setprop(pr.lib[n], "Footprint", "LS-parts:Phoenix_MKDSO_2.5_3_"+n[-1])
add("Rail_Pins", std("Connector_Generic", "Conn_02x09_Odd_Even", "Rail_Pins"), "Connector_PinHeader_2.54mm:PinHeader_2x09_P2.54mm_Horizontal", mpn="TSW-109-08-G-D-RA")
for n in ("GND", "+3V3", "PWR_FLAG"): add(n, std("power", n))
add("ATM90E26", std("Sensor_Energy", "ATM90E26-YU", "ATM90E26"), "Package_SO:SSOP-28_5.3x10.2mm_P0.65mm", mpn="ATM90E26-YU-R")
L, R = -12.7, 12.7
add("SC18IS602B", custom("SC18IS602B", "U", 10.16, 12.7, [("12","VDD","power_in",0,15.24,270), ("4","VSS","power_in",0,-15.24,90), ("7","SDA","bidirectional",L,10.16,0), ("8","SCL","input",L,7.62,0), ("3","~{RESET}","input",L,2.54,0), ("14","A0","input",L,-2.54,0), ("15","A1","input",L,-5.08,0), ("16","A2","input",L,-7.62,0),
    ("1","~{SS0}","output",R,10.16,180), ("2","~{SS1}","output",R,7.62,180), ("11","SPICLK","output",R,5.08,180), ("6","MOSI","output",R,2.54,180), ("5","MISO","input",R,0,180), ("9","~{INT}","open_collector",R,-5.08,180), ("10","SS2","output",R,-7.62,180), ("13","SS3","output",R,-10.16,180)]),
    "Package_SO:TSSOP-16_4.4x5mm_P0.65mm", mpn="SC18IS602BIPW,128")
add("Channel_Dial", std("Switch", "SW_Coded_SH-7010", "Channel_Dial"), mpn="94HAB10RAT", value="Channel")
pr.lib["Channel_Dial"] = setprop(pr.lib["Channel_Dial"], "Footprint", "LS-parts:Grayhill_94H_RA")
def two(s, sym, ref, x, y, a, b, val=None, rot=0, q=()): s.place(ref, sym, x, y, {"1": a, "2": b}, rot=rot, val=val, quiet=q)

# ---------------------------------------------------------------- the link sockets, the channel number and the I2C to SPI converter
s = Sheet(pr, "link", "Link sockets, channel number and converter", "A4")
s.text("LINK: the cable from J6 on the control board", 4, 4)
s.place("J3", "Terminal_L", 14, 10, {"1": "+3V3", "2": "", "3": "GND"}, val="LINK power", tpos=((-1, -3.6), (-1, -2.7))); s.place("J4", "Terminal_L", 14, 18, {"1": "LINK_SDA", "2": "", "3": "LINK_SCL"}, val="LINK data", tpos=((-1, -3.6), (-1, -2.7)))
s.text("RAIL: on to the next case", 28, 4); N = {3: "GND", 4: "LINK_SDA", 5: "+3V3", 6: "LINK_SCL", 7: "GND"}
s.place("J5", "Rail_Pins", 34, 13, {str(2*k-1+b): N.get(k, "") for k in range(1, 10) for b in (0, 1)}, tpos=((-1, -6.4), (-1, -5.5)))
for i, n in enumerate(("+3V3", "GND")): pr.pwr += 1; s.place(f"#FLG{pr.pwr:03d}", "PWR_FLAG", 48+6*i, 13, {"1": n}, hide=True, tpos=((-2, -2.6), (-2, -2.6)))
s.text("CHANNEL NUMBER: turn the dial to 1, 2, 3 or 4", 62, 4)
s.place("SW1", "Channel_Dial", 72, 13, {"C": "+3V3", "1": "CHANNEL_1", "2": "CHANNEL_2", "4": "CHANNEL_4", "8": "CHANNEL_8"}, tpos=((-3, -5), (-3, -4.1)))
for k, n in enumerate(("CHANNEL_1", "CHANNEL_2", "CHANNEL_4", "CHANNEL_8")): two(s, "R_0805", f"R{12+k}", 86+8*k, 14, n, "GND", "10k")
s.text("CONVERTER: I2C from the remote unit to SPI for the metering chip. Address is 0x28 plus the channel number, so 0x29 to 0x2C", 4, 24)
s.place("U1", "SC18IS602B", 20, 35, {"12": "+3V3", "4": "GND", "7": "LINK_SDA", "8": "LINK_SCL", "3": "RESET", "14": "CHANNEL_1", "15": "CHANNEL_2", "16": "CHANNEL_4", "1": "CS", "2": "", "11": "SCLK", "6": "MOSI", "5": "MISO", "9": "", "10": "", "13": "CHANNEL_8"}, tpos=((1.5, -7.2), (1.5, -6.3)))
two(s, "C_0805", "C6", 38, 35, "+3V3", "GND", "100n"); two(s, "R_0805", "R9", 46, 35, "+3V3", "RESET", "10k"); two(s, "C_0805", "C5", 54, 35, "RESET", "GND", "100n")
for k, n in enumerate(("CS", "MISO")): two(s, "R_0805", f"R{10+k}", 62+8*k, 35, "+3V3", n, "10k")
s.text("WIRING CHECK: the light is on only if the LINK power wires are right. The clamp takes reversed wires until F4 on the control board opens.", 4, 47)
two(s, "TVS_5", "D5", 14, 55, "GND", "+3V3", rot=90); two(s, "R_0805", "R16", 30, 53, "+3V3", "ON_A", "1k"); s.place("LED1", "LED_G", 38, 53, {"2": "ON_A", "1": "GND"}, rot=90, val="ON")

# ---------------------------------------------------------------- the metering chip and its two inputs
s = Sheet(pr, "meter", "Metering chip and inputs", "A3")
s.text("Chip wired as in Microchip application note 46102. The CT goes to its second current input, the one meant for CTs. The first one is not used and is tied to GND.", 4, 2, 2, False)
s.text("METERING CHIP", 72, 7); cx, cy = 92, 24
s.place("U2", "ATM90E26", cx, cy, {"28": "+3V3", "1": "+3V3", "4": "RESET", "7": "CURRENT_P", "8": "CURRENT_N", "10": "GND", "11": "GND", "12": "GND", "13": "VREF", "27": "MOSI", "26": "MISO", "25": "SCLK", "24": "CS", "23": "XO", "22": "XI", "16": "VOLTAGE_P", "15": "VOLTAGE_N",
    **{p: "" for p in ("17", "18", "19", "20", "21")}, "3": "+3V3", "5": "+3V3", "2": "GND", "9": "GND", "6": "GND", "14": "GND"}, quiet=("1", "10", "11", "5", "6", "14"), tpos=((3, -9.4), (3, -8.5)))
s.wire((cx-6, cy-6), (cx-6, cy-5)); s.wire((cx-6, cy+2), (cx-6, cy+4)); s.wire((cx-1, cy-9), (cx+1, cy-9)); s.wire((cx-1, cy+9), (cx+1, cy+9))
for j, (r, n, v) in enumerate((("C7", "+3V3", "10u 10V X7R"), ("C8", "+3V3", "100n"), ("C9", "+3V3", "100n"), ("C10", "VREF", "1u"), ("C11", "VREF", "1n"))): two(s, "C_0805", r, cx-18+9*j, 44, n, "GND", v)
s.place("Y1", "Crystal_8M", cx-10, 56, {"1": "XI", "2": "XO"}); two(s, "C_0805", "C12", cx+2, 56, "XI", "GND", "12p C0G"); two(s, "C_0805", "C13", cx+11, 56, "XO", "GND", "12p C0G")
s.text("SENSORS", 4, 7); s.place("J1", "Terminal_R", 14, 12, {"1": "VOLTAGE_A", "2": "", "3": "VOLTAGE_B"}, val="VOLTAGE", tpos=((-1, -3.6), (-1, -2.7))); s.place("J2", "Terminal_R", 34, 12, {"1": "CURRENT_A", "2": "", "3": "CURRENT_B"}, val="CURRENT", tpos=((-1, -3.6), (-1, -2.7)))
s.text("Both inputs are for sensors with a 0.333 V output, and both are protected the same way: swapped wires, swapped sensors or 24 V on any of them does no damage.", 4, 21, 1.6, False)
ox, y0 = 8, 27
for j in range(4):
    v = j < 2; y = y0+8*j; n = "VOLTAGE" if v else "CURRENT"; a = f"{n}_{'AB'[j%2]}"; o = f"{n}_{'PN'[j%2]}"
    s.label(a, ox, y, 180); s.wire((ox, y), (ox+15.5, y)); s.wire((ox+4, y), (ox+4, y+.5)); two(s, "TVS_43", f"D{j+1}", ox+4, y+2, "GND", a, rot=90, q="2")
    if not v: s.wire((ox+11, y), (ox+11, y+.5)); two(s, "R_0805", f"R{j+3}", ox+11, y+2, a, "GND", "10k", q="1")
    two(s, "R_0805", f"R{j+1 if v else j+5}", ox+17, y, a, o, "10k 1%", 90, "12"); s.wire((ox+18.5, y), (ox+35, y)); s.label(o, ox+35, y, 0)
    if v: s.wire((ox+23, y), (ox+23, y+.5)); two(s, "R_0805", f"R{j+3}", ox+23, y+2, o, "GND", "100k 1%", q="1")
    s.wire((ox+29, y), (ox+29, y+.5)); two(s, "C_0805", f"C{j+1}", ox+29, y+2, o, "GND", "3.3n C0G", q="1")

for n, src in FPD.items(): shutil.copy(src, f"LS-parts.pretty/{n}.kicad_mod")
# Grayhill 94H right-angle dial, from its drawing: the face is at y = 0, looking toward -y. Seen from above, the rows are 4 C 1 and 2 C 8
P = [("4", -2.54, 3.96), ("C", 0, 3.96), ("1", 2.54, 3.96), ("2", -2.54, 6.5), ("C", 0, 6.5), ("8", 2.54, 6.5)]; rc = lambda x0, y0, x1, y1, l, w: f'  (fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width {w}) (type solid)) (fill none) (layer "{l}"))\n'
open("LS-parts.pretty/Grayhill_94H_RA.kicad_mod", "w").write('(footprint "Grayhill_94H_RA" (version 20240108) (generator "make_schematic") (layer "F.Cu")\n  (descr "Grayhill 94HAB10RAT, right-angle rotary coded switch")\n  (attr through_hole)\n  (property "Reference" "REF**" (at 0 -2 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n  (property "Value" "94HAB10RAT" (at 0 10 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n'
    + rc(-5.59, 0, 5.33, 7.16, "F.Fab", .1) + rc(-5.7, .6, 5.44, 7.65, "F.SilkS", .12) + rc(-5.9, -.5, 5.7, 7.9, "F.CrtYd", .05) + "".join(f'  (pad "{n}" thru_hole circle (at {x} {y}) (size 1.6 1.6) (drill 0.9) (layers "*.Cu" "*.Mask"))\n' for n, x, y in P) + ")\n")
# the case's terminals, from the board drawing in the BC data sheet: pins 5 mm apart in a line. Pole 2 is the middle one seen from outside, but not the middle pin. The body stands outside the board edge, 2.4 mm from the pins. ASSUMED: 1.3 mm holes; check them against the terminal's own drawing
for side, sg in (("R", -1), ("L", 1)):
    a, b = sorted((sg*2.4, sg*13.4)); order = ("3", "1", "2") if sg < 0 else ("2", "1", "3")
    open(f"LS-parts.pretty/Phoenix_MKDSO_2.5_3_{side}.kicad_mod", "w").write(f'(footprint "Phoenix_MKDSO_2.5_3_{side}" (version 20240108) (generator "make_schematic") (layer "F.Cu")\n  (descr "Phoenix Contact MKDSO 2,5/3-{side}, terminal of the BC case")\n  (attr through_hole)\n  (property "Reference" "REF**" (at 0 -7 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n  (property "Value" "MKDSO 2,5/3-{side}" (at 0 7 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n'
        + rc(a, -7.4, b, 7.4, "F.Fab", .1) + rc(-1.7, -6.6, 1.7, 6.6, "F.CrtYd", .05) + "".join(f'  (pad "{n}" thru_hole circle (at 0 {5*(q-1)}) (size 2.4 2.4) (drill 1.3) (layers "*.Cu" "*.Mask"))\n' for q, n in enumerate(order)) + ")\n")
# a simple 3D shape for the dial
from make_3d import box, WHITE, BLACK
os.makedirs("3d", exist_ok=True); open("3d/Grayhill_94H_RA.wrl", "w").write("#VRML V2.0 utf8\n" + box(-.13, -3.58, .1, 10.92, 7.16, 10.16, WHITE) + box(0, 0, 2.3, 6.4, .5, 6.4, "0.2 0.35 0.6") + box(0, .15, 5.1, 4.6, .5, .8, WHITE))
f = "LS-parts.pretty/Grayhill_94H_RA.kicad_mod"; q = open(f).read().rstrip()[:-1]; open(f, "w").write(q + '  (model "${KIPRJMOD}/3d/Grayhill_94H_RA.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n')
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
