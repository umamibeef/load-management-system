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
dev("TVS_43", "D_TVS", "Diode_SMD:D_SOD-123F", mpn="SMF4L43CA", value="SMF4L43CA"); dev("TVS_5", "D_TVS", "Diode_SMD:D_SOD-123F", mpn="SMF4L5.0CA", value="SMF4L5.0CA")
dev("Crystal_8M", "Crystal", "Crystal:Crystal_SMD_HC49-SD", mpn="ECS-81.92-18-5PLX-AGN-TR", value="8.192 MHz")
add("Link_Socket", std("Connector_Generic_MountingPin", "Conn_01x04_MountingPin", "Link_Socket"), "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal", mpn="SM04B-SRSS-TB(LF)(SN)")
for n in ("GND", "+3V3", "PWR_FLAG"): add(n, std("power", n))
add("ATM90E26", std("Sensor_Energy", "ATM90E26-YU", "ATM90E26"), "Package_SO:SSOP-28_5.3x10.2mm_P0.65mm", mpn="ATM90E26-YU-R")
L, R = -12.7, 12.7
add("SC18IS602B", custom("SC18IS602B", "U", 10.16, 12.7, [("12","VDD","power_in",0,15.24,270), ("4","VSS","power_in",0,-15.24,90), ("7","SDA","bidirectional",L,10.16,0), ("8","SCL","input",L,7.62,0), ("3","~{RESET}","input",L,2.54,0), ("14","A0","input",L,-2.54,0), ("15","A1","input",L,-5.08,0), ("16","A2","input",L,-7.62,0),
    ("1","~{SS0}","output",R,10.16,180), ("2","~{SS1}","output",R,7.62,180), ("11","SPICLK","output",R,5.08,180), ("6","MOSI","output",R,2.54,180), ("5","MISO","input",R,0,180), ("9","~{INT}","open_collector",R,-5.08,180), ("10","SS2","output",R,-7.62,180), ("13","SS3","output",R,-10.16,180)]),
    "Package_SO:TSSOP-16_4.4x5mm_P0.65mm", mpn="SC18IS602BIPW,128")
add("Phoenix_4", std("Connector_Generic", "Conn_01x04", "Phoenix_4"), "Connector_Phoenix_MC:PhoenixContact_MCV_1,5_4-G-3.81_1x04_P3.81mm_Vertical", mpn="1803442")
add("Jumper_Channel", std("Connector_Generic", "Conn_02x02_Odd_Even", "Jumper_Channel"), "Connector_PinHeader_2.54mm:PinHeader_2x02_P2.54mm_Vertical", mpn="PZ254V-12-04P")
def two(s, sym, ref, x, y, a, b, val=None, rot=0, q=()): s.place(ref, sym, x, y, {"1": a, "2": b}, rot=rot, val=val, quiet=q)

# ---------------------------------------------------------------- the link sockets, the channel number and the I2C to SPI converter
s = Sheet(pr, "link", "Link sockets, channel number and converter", "A4")
s.text("LINK: from J6 on the control board, and on to the next metering board", 4, 4)
for k, n in enumerate(("J1", "J2")):
    x = 14+20*k; s.place(n, "Link_Socket", x, 13, {"1": "GND", "2": "+3V3", "3": "LINK_SDA", "4": "LINK_SCL", "MP": "GND"}, val="Link", tpos=((2.2, -2), (2.2, -1.1)), quiet="1"); s.wire((x-2, 12), (x-6, 12), (x-6, 16)); s.pw("GND", x-6, 16)
for i, n in enumerate(("+3V3", "GND")): pr.pwr += 1; s.place(f"#FLG{pr.pwr:03d}", "PWR_FLAG", 46+6*i, 13, {"1": n}, hide=True, tpos=((-2, -2.6), (-2, -2.6)))
s.text("CHANNEL NUMBER: no caps is 1, +1 is 2, +2 is 3, both is 4", 62, 4)
s.place("JP1", "Jumper_Channel", 72, 13, {"1": "CHAN_ADD1", "3": "CHAN_ADD2", "2": "+3V3", "4": "+3V3"}, val="Channel", quiet="4", tpos=((-1, -3.6), (-1, -2.7))); s.wire((75, 13), (75, 14))
two(s, "R_0805", "R12", 84, 14, "CHAN_ADD1", "GND", "10k"); two(s, "R_0805", "R13", 92, 14, "CHAN_ADD2", "GND", "10k")
s.text("CONVERTER: I2C from the remote unit to SPI for the metering chip. Address 0x28 to 0x2B, set by the channel number", 4, 24)
s.place("U1", "SC18IS602B", 20, 35, {"12": "+3V3", "4": "GND", "7": "LINK_SDA", "8": "LINK_SCL", "3": "RESET", "14": "CHAN_ADD1", "15": "CHAN_ADD2", "16": "GND", "1": "CS", "2": "", "11": "SCLK", "6": "MOSI", "5": "MISO", "9": "", "10": "", "13": ""}, tpos=((1.5, -7.2), (1.5, -6.3)))
two(s, "C_0805", "C6", 38, 35, "+3V3", "GND", "100n"); two(s, "R_0805", "R9", 46, 35, "+3V3", "RESET", "10k"); two(s, "C_0805", "C5", 54, 35, "RESET", "GND", "100n")
for k, n in enumerate(("CS", "MISO")): two(s, "R_0805", f"R{10+k}", 62+8*k, 35, "+3V3", n, "10k")

# ---------------------------------------------------------------- the metering chip and its two inputs
s = Sheet(pr, "meter", "Metering chip and inputs", "A3")
s.text("Chip wired as in Microchip application note 46102. The CT goes to its second current input, the one meant for CTs. The first one is not used and is tied to GND.", 4, 2, 2, False)
s.text("METERING CHIP", 72, 7); cx, cy = 92, 24
s.place("U2", "ATM90E26", cx, cy, {"28": "+3V3", "1": "+3V3", "4": "RESET", "7": "CURRENT_P", "8": "CURRENT_N", "10": "GND", "11": "GND", "12": "GND", "13": "VREF", "27": "MOSI", "26": "MISO", "25": "SCLK", "24": "CS", "23": "XO", "22": "XI", "16": "VOLTAGE_P", "15": "VOLTAGE_N",
    **{p: "" for p in ("17", "18", "19", "20", "21")}, "3": "+3V3", "5": "+3V3", "2": "GND", "9": "GND", "6": "GND", "14": "GND"}, quiet=("1", "10", "11", "5", "6", "14"), tpos=((3, -9.4), (3, -8.5)))
s.wire((cx-6, cy-6), (cx-6, cy-5)); s.wire((cx-6, cy+2), (cx-6, cy+4)); s.wire((cx-1, cy-9), (cx+1, cy-9)); s.wire((cx-1, cy+9), (cx+1, cy+9))
for j, (r, n, v) in enumerate((("C7", "+3V3", "10u 10V X7R"), ("C8", "+3V3", "100n"), ("C9", "+3V3", "100n"), ("C10", "VREF", "1u"), ("C11", "VREF", "1n"))): two(s, "C_0805", r, cx-18+9*j, 44, n, "GND", v)
s.place("Y1", "Crystal_8M", cx-10, 56, {"1": "XI", "2": "XO"}); two(s, "C_0805", "C12", cx+2, 56, "XI", "GND", "12p C0G"); two(s, "C_0805", "C13", cx+11, 56, "XO", "GND", "12p C0G")
s.text("SENSORS", 4, 7); s.place("J3", "Phoenix_4", 14, 15, {"1": "VOLTAGE_A", "2": "VOLTAGE_B", "3": "CURRENT_A", "4": "CURRENT_B"}, val="24 V AC from the transformer, and the CT", tpos=((-1, -3.6), (-1, -2.7)))
s.text("Voltage input: both wires go through 100k, so either way round works, and so does a grounded transformer. Current input: for 0.333 V CTs.", 4, 21, 1.6, False)
ox, y0 = 8, 27
for j in range(4):
    v = j < 2; y = y0+8*j; n = "VOLTAGE" if v else "CURRENT"; a = f"{n}_{'AB'[j%2]}"; o = f"{n}_{'PN'[j%2]}"
    s.label(a, ox, y, 180); s.wire((ox, y), (ox+15.5, y)); s.wire((ox+4, y), (ox+4, y+.5)); two(s, "TVS_43" if v else "TVS_5", f"D{j+1}", ox+4, y+2, "GND", a, rot=90, q="2")
    if not v: s.wire((ox+11, y), (ox+11, y+.5)); two(s, "R_0805", f"R{j+3}", ox+11, y+2, a, "GND", "10k", q="1")
    two(s, "R_0805", f"R{j+1 if v else j+5}", ox+17, y, a, o, "100k 1%" if v else "1k 1%", 90, "12"); s.wire((ox+18.5, y), (ox+35, y)); s.label(o, ox+35, y, 0)
    if v: s.wire((ox+23, y), (ox+23, y+.5)); two(s, "R_0805", f"R{j+3}", ox+23, y+2, o, "GND", "1k 1%", q="1")
    s.wire((ox+29, y), (ox+29, y+.5)); two(s, "C_0805", f"C{j+1}", ox+29, y+2, o, "GND", "33n C0G", q="1")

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
