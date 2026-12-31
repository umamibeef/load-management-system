#!/usr/bin/env python3
"""Writes the KiCad schematic, project library and footprints for the circuit module, LS-RU-METER.
Uses the same helper as the controller, ../hardware/kisch.py. Stop running it once the schematic is edited by hand: it overwrites."""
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
# the sensor terminals of the BC 17,8 case, at the left end of the board seen from the parts. Power and data come through the rail
for n, m in (("Terminal_R", "2854092"), ("Terminal_L", "2854102")): add(n, std("Connector", "Screw_Terminal_01x03", n), mpn=m); pr.lib[n] = setprop(pr.lib[n], "Footprint", "LS-parts:Phoenix_MKDSO_2.5_3_"+n[-1])
add("Rail_Pins", std("Connector_Generic", "Conn_02x09_Odd_Even", "Rail_Pins"), "Connector_PinHeader_2.54mm:PinHeader_2x09_P2.54mm_Horizontal", mpn="TSW-109-08-G-D-RA")
for n in ("GND", "+3V3", "PWR_FLAG"): add(n, std("power", n))
add("ATM90E26", std("Sensor_Energy", "ATM90E26-YU", "ATM90E26"), "Package_SO:SSOP-28_5.3x10.2mm_P0.65mm", mpn="ATM90E26-YU-R")
L, R = -12.7, 12.7
add("SC18IS602B", custom("SC18IS602B", "U", 10.16, 12.7, [("12","VDD","power_in",0,15.24,270), ("4","VSS","power_in",0,-15.24,90), ("7","SDA","bidirectional",L,10.16,0), ("8","SCL","input",L,7.62,0), ("3","~{RESET}","input",L,2.54,0), ("14","A0","input",L,-2.54,0), ("15","A1","input",L,-5.08,0), ("16","A2","input",L,-7.62,0),
    ("1","~{SS0}","output",R,10.16,180), ("2","~{SS1}","output",R,7.62,180), ("11","SPICLK","output",R,5.08,180), ("6","MOSI","output",R,2.54,180), ("5","MISO","input",R,0,180), ("9","~{INT}","open_collector",R,-5.08,180), ("10","SS2","output",R,-7.62,180), ("13","SS3","output",R,-10.16,180)]),
    "Package_SO:TSSOP-16_4.4x5mm_P0.65mm", mpn="SC18IS602BIPW,128")
S89, S23 = "Package_TO_SOT_SMD:SOT-89-3_Handsoldering", "Package_TO_SOT_SMD:SOT-23_Handsoldering"
add("BCX53-16", std("Transistor_BJT", "BCX53", "BCX53-16"), S89, mpn="BCX53-16"); add("MMBT5551", std("Transistor_BJT", "MMBT5551L", "MMBT5551"), S23, mpn="MMBT5551LT1G"); add("MMBT5401", std("Transistor_BJT", "MMBT3906", "MMBT5401"), S23, mpn="MMBT5401")
add("LTV-354T-A", std("Isolator", "LTV-354T", "LTV-354T-A"), "Package_SO:SO-4_4.4x3.6mm_P2.54mm", mpn="LTV-354T-A")
dev("R_3k3_1210", "R", "Resistor_SMD:R_1210_3225Metric_Pad1.30x2.65mm_HandSolder", mpn="RC1210FR-073K3L", value="3.3k 0.5W")
add("74HC4052", custom("74HC4052", "U", 10.16, 15.24, [("16","VCC","power_in",-2.54,17.78,270), ("8","GND","power_in",2.54,-17.78,90), ("7","VEE","power_in",-2.54,-17.78,90), ("13","X","passive",R,10.16,180), ("3","Y","passive",R,-2.54,180), ("10","A","input",L,-7.62,0), ("9","B","input",L,-10.16,0), ("6","~{E}","input",L,-12.7,0),
    ("12","X0","passive",L,12.7,0), ("14","X1","passive",L,10.16,0), ("15","X2","passive",L,7.62,0), ("11","X3","passive",L,5.08,0), ("1","Y0","passive",L,2.54,0), ("5","Y1","passive",L,0,0), ("2","Y2","passive",L,-2.54,0), ("4","Y3","passive",L,-5.08,0)]), "Package_SO:TSSOP-16_4.4x5mm_P0.65mm", mpn="74HC4052PW")
add("74LVC1G04", custom("74LVC1G04", "U", 5.08, 5.08, [("5","VCC","power_in",0,7.62,270), ("3","GND","power_in",0,-7.62,90), ("2","A","input",-7.62,0,0), ("4","Y","output",7.62,0,180), ("1","NC","no_connect",-7.62,-2.54,0)]), "Package_TO_SOT_SMD:SOT-23-5_HandSoldering", mpn="74LVC1G04GV")
def two(s, sym, ref, x, y, a, b, val=None, rot=0, q=()): s.place(ref, sym, x, y, {"1": a, "2": b}, rot=rot, val=val, quiet=q)

# ---------------------------------------------------------------- the rail bus, the automatic channel number and the I2C to SPI converter
s = Sheet(pr, "link", "Rail bus, channel number and converter", "A4")
s.text("RAIL BUS: all modules share contacts 1 to 14. Contacts 15 and 16 stop here and start again.", 4, 4)
# contact numbers of the rail connector, from the BC data sheet, figure 11. Seen from the front, the left contact of each pair comes first
CONTACTS = (("2", "1"), ("4", "3"), ("5", "6"), ("7", "8"), ("10", "9"), ("12", "11"), ("14", "13"), ("15a", "15b"), ("16a", "16b"))
BUS = {"1": "V24_OUT", "2": "V24_COM", "3": "GND", "4": "CMD3", "5": "+3V3", "6": "LINK_SDA", "7": "LINK_SCL", "8": "FB0", "9": "FB1", "10": "FB2", "11": "FB3", "12": "CMD0", "13": "CMD1", "14": "CMD2", "15a": "N0", "15b": "NEXT0", "16a": "N1", "16b": "N0"}
s.place("J5", "Rail_Pins", 30, 14, {str(2*k+1+b): BUS[CONTACTS[k][1-b]] for k in range(9) for b in (0, 1)}, tpos=((-1, -6.4), (-1, -5.5)))   # odd pins are the row farther from the board, on the right seen from the front
for i, n in enumerate(("+3V3", "GND")): pr.pwr += 1; s.place(f"#FLG{pr.pwr:03d}", "PWR_FLAG", 48+6*i, 13, {"1": n}, hide=True, tpos=((-2, -2.6), (-2, -2.6)))
s.text("CHANNEL NUMBER: each module reads two wires and sends the next number on. 00, 10, 11, 01 are channels 0 to 3.", 62, 4, 1.6)
s.text("R12 and R13 pull a loose contact to 0, so the numbers repeat and the firmware sees it", 72, 21, 1.4, False)
s.place("U5", "74LVC1G04", 76, 13, {"2": "N1", "4": "NEXT0", "5": "+3V3", "3": "GND", "1": ""}, tpos=((2.5, -3.4), (2.5, -2.6))); two(s, "C_0805", "C17", 88, 13, "+3V3", "GND", "100n")
two(s, "R_0805", "R12", 98, 13, "N0", "GND", "100k"); two(s, "R_0805", "R13", 108, 13, "GND", "N1", "100k")
s.text("CONVERTER: I2C to SPI for the metering chip. Addresses for channels 0 to 3: 0x28, 0x29, 0x2B, 0x2A", 4, 26)
s.place("U1", "SC18IS602B", 20, 38, {"12": "+3V3", "4": "GND", "7": "LINK_SDA", "8": "LINK_SCL", "3": "RESET", "14": "N0", "15": "N1", "16": "GND", "1": "CS", "2": "", "11": "SCLK", "6": "MOSI", "5": "MISO", "9": "", "10": "", "13": "OUT_SENSE"}, tpos=((1.5, -7.2), (1.5, -6.3)))
two(s, "C_0805", "C6", 38, 38, "+3V3", "GND", "100n"); two(s, "R_0805", "R9", 46, 38, "+3V3", "RESET", "10k"); two(s, "C_0805", "C5", 54, 38, "RESET", "GND", "100n")
for k, n in enumerate(("CS", "MISO")): two(s, "R_0805", f"R{10+k}", 62+8*k, 38, "+3V3", n, "10k")
s.text("SELECTOR: joins this module to its own command and feedback wires", 78, 26)
s.place("U4", "74HC4052", 98, 40, {"16": "+3V3", "8": "GND", "7": "GND", "6": "GND", "10": "N0", "9": "N1", "13": "CMD", "3": "FB", "12": "CMD0", "14": "CMD1", "11": "CMD2", "15": "CMD3", "1": "FB0", "5": "FB1", "4": "FB2", "2": "FB3"}, tpos=((3, -8), (3, -7.2))); two(s, "C_0805", "C16", 114, 40, "+3V3", "GND", "100n")
s.text("ON LIGHT, and a clamp on the 3.3 V", 4, 52)
two(s, "TVS_5", "D5", 14, 60, "GND", "+3V3", rot=90); two(s, "R_0805", "R16", 30, 58, "+3V3", "ON_A", "1k"); s.place("LED1", "LED_G", 38, 58, {"2": "ON_A", "1": "GND"}, rot=90, val="ON")

# ---------------------------------------------------------------- the output and the feedback input, the same circuits as before on the controller
s = Sheet(pr, "output", "Output and feedback", "A4")
s.text("OUTPUT: 0.6 V across 33 ohm limits a short to about 20 mA. V24_OUT comes through the controller's master switch", 4, 4)
s.place("Q1", "BCX53-16", 40, 20, {"3": "OUT_E", "1": "OUT_B", "2": "OUT"}); s.place("Q2", "MMBT5401", 24, 20, {"1": "OUT_E", "2": "V24_OUT", "3": "OUT_B"}); s.place("Q3", "MMBT5551", 56, 20, {"1": "OUT_DB", "3": "OUT_D", "2": "GND"})
for k, (ref, a, b, v) in enumerate((("R20", "V24_OUT", "OUT_E", "33"), ("R21", "V24_OUT", "OUT_B", "10k"), ("R22", "OUT_B", "OUT_D", "10k"), ("R23", "CMD", "OUT_DB", "4.7k"), ("R24", "OUT_DB", "GND", "47k"), ("R28", "OUT", "OUT_L", "22k"))): two(s, "R_0805", ref, 10+12*k, 34, a, b, v)
s.place("LED2", "LED_G", 84, 34, {"2": "OUT_L", "1": "GND"}, rot=90, val="OUT")
s.text("CHECK: the converter reads whether the output is on. About 3.1 V at 24 V", 4, 44)
two(s, "R_0805", "R25", 10, 52, "OUT", "OUT_DIV", "100k"); two(s, "R_0805", "R26", 22, 52, "OUT_DIV", "GND", "15k"); two(s, "R_0805", "R27", 34, 52, "OUT_DIV", "OUT_SENSE", "10k")
s.text("FEEDBACK: low means the contactor's contact is closed", 4, 62)
two(s, "R_3k3_1210", "R30", 12, 72, "FB_WIRE", "FB_A"); s.place("U3", "LTV-354T-A", 28, 72, {"1": "FB_A", "2": "GND", "3": "GND", "4": "FB"}); two(s, "R_0805", "R32", 46, 70, "+3V3", "FB_L", "2.2k"); s.place("LED3", "LED_G", 58, 70, {"2": "FB_L", "1": "FB"}, rot=90, val="FB")
s.text("CONTACTOR", 76, 62); s.place("J3", "Terminal_L", 84, 72, {"1": "OUT", "2": "", "3": "GND"}, val="COIL", tpos=((-1, -3.6), (-1, -2.7))); s.place("J4", "Terminal_L", 104, 72, {"1": "V24_COM", "2": "", "3": "FB_WIRE"}, val="FEEDBACK", tpos=((-1, -3.6), (-1, -2.7)))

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
rc = lambda x0, y0, x1, y1, l, w: f'  (fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width {w}) (type solid)) (fill none) (layer "{l}"))\n'
# the case's terminals, from the board drawing in the BC data sheet: pins 5 mm apart in a line. Pole 2 is the middle one seen from outside, but not the middle pin. The body stands outside the board edge, 2.4 mm from the pins. ASSUMED: 1.3 mm holes; check them against the terminal's own drawing
for side, sg in (("R", -1), ("L", 1)):
    a, b = sorted((sg*2.4, sg*13.4)); order = ("3", "1", "2") if sg < 0 else ("2", "1", "3")
    open(f"LS-parts.pretty/Phoenix_MKDSO_2.5_3_{side}.kicad_mod", "w").write(f'(footprint "Phoenix_MKDSO_2.5_3_{side}" (version 20240108) (generator "make_schematic") (layer "F.Cu")\n  (descr "Phoenix Contact MKDSO 2,5/3-{side}, terminal of the BC case")\n  (attr through_hole)\n  (property "Reference" "REF**" (at 0 -7 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n  (property "Value" "MKDSO 2,5/3-{side}" (at 0 7 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n'
        + rc(a, -7.4, b, 7.4, "F.Fab", .1) + rc(-1.7, -6.6, 1.7, 6.6, "F.CrtYd", .05) + "".join(f'  (pad "{n}" thru_hole circle (at 0 {5*(q-1)}) (size 2.4 2.4) (drill 1.3) (layers "*.Cu" "*.Mask"))\n' for q, n in enumerate(order)) + ")\n")
for n, b in pr.lib.items():
    q = re.search(r'"Footprint" "LS-parts:([^"]*)"', b)
    if not q: continue
    pads = set(re.findall(r'\(pad "([^"]+)"', open(f"LS-parts.pretty/{q[1]}.kicad_mod").read())); ps = {k for u in pins(b).values() for k in u}
    if ps ^ pads: print("PIN AND PAD MISMATCH", n, ps ^ pads)
write(pr, "Load Shedder remote unit: circuit module")
if not os.path.exists("LS-RU-METER.kicad_pro"): open("LS-RU-METER.kicad_pro", "w").write('{"meta": {"filename": "LS-RU-METER.kicad_pro", "version": 1}}\n')

# ---------------------------------------------------------------- check KiCad reads the same circuit that was intended
CLI = os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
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
