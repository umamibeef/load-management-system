#!/usr/bin/env python3
"""Writes the KiCad schematic, project library and footprints for the switching module, LMS-S.
Uses the same helper as the controller, ../controller/kisch.py. Stop running it once the schematic is edited by hand: it overwrites."""
import os, re, shutil, subprocess, sys, tempfile
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "../controller")
from kisch import *

pr = Project("LMS-S"); pr.unfitted = set(); FPD = {}
def add(new, body, fp=None, mpn=None, value=None):
    if fp: l, n = fp.split(":"); FPD[n] = f"{FPS}{l}.pretty/{n}.kicad_mod"; body = setprop(body, "Footprint", "LMS-parts:" + n)
    body = setprop(body, "Value", value or new)
    if mpn: body = setprop(body, "MPN", mpn)
    pr.lib[new] = body
dev = lambda new, base, fp, **k: add(new, std("Device", base, new), fp, **k)
dev("R_0805", "R", "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder", value="R"); dev("C_0805", "C", "Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder", value="C")
dev("TVS_43", "D_TVS", "Diode_SMD:D_SOD-123F", mpn="SMF4L43CA", value="SMF4L43CA"); dev("TVS_5", "D_Zener", "Diode_SMD:D_SOD-123F", mpn="SMF5.0A", value="SMF5.0A")
dev("LED_G", "LED", "LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder", mpn="XL-2012SYGC", value="yellow-green")
# the sensor terminals of the BC 17,8 case, at the left end of the board seen from the parts. Power and data come through the rail
for n, m in (("Terminal_R", "2854092"), ("Terminal_L", "2854102")): add(n, std("Connector", "Screw_Terminal_01x03", n), mpn=m); pr.lib[n] = setprop(pr.lib[n], "Footprint", "LMS-parts:Phoenix_MKDSO_2.5_3_"+n[-1])
add("Rail_Pins", std("Connector_Generic", "Conn_02x09_Odd_Even", "Rail_Pins"), "Connector_PinHeader_2.54mm:PinHeader_2x09_P2.54mm_Horizontal", mpn="TSW-109-08-G-D-RA")
for n in ("GND", "+3V3", "PWR_FLAG"): add(n, std("power", n))
add("MCP39F521", std("Sensor_Energy", "MCP39F521", "MCP39F521"), "Package_DFN_QFN:QFN-28-1EP_5x5mm_P0.5mm_EP3.25x3.25mm", mpn="MCP39F521-E/MQ")
add("BAV199", std("Diode", "BAV99", "BAV199"), "Package_TO_SOT_SMD:SOT-23_Handsoldering", mpn="BAV199,215")
L, R = -12.7, 12.7
S89, S23 = "Package_TO_SOT_SMD:SOT-89-3_Handsoldering", "Package_TO_SOT_SMD:SOT-23_Handsoldering"
add("BCX53-16", std("Transistor_BJT", "BCX53", "BCX53-16"), S89, mpn="BCX53-16"); add("MMBT5551", std("Transistor_BJT", "MMBT5551L", "MMBT5551"), S23, mpn="MMBT5551LT1G"); add("MMBT5401", std("Transistor_BJT", "MMBT3906", "MMBT5401"), S23, mpn="MMBT5401")
add("LTV-354T-A", std("Isolator", "LTV-354T", "LTV-354T-A"), "Package_SO:SO-4_4.4x3.6mm_P2.54mm", mpn="LTV-354T-A")
dev("R_3k3_1210", "R", "Resistor_SMD:R_1210_3225Metric_Pad1.30x2.65mm_HandSolder", mpn="RC1210FR-073K3L", value="3.3k 0.5W")
add("74HC4052", custom("74HC4052", "U", 10.16, 15.24, [("16","VCC","power_in",-2.54,17.78,270), ("8","GND","power_in",2.54,-17.78,90), ("7","VEE","power_in",-2.54,-17.78,90), ("13","X","passive",R,10.16,180), ("3","Y","passive",R,-2.54,180), ("10","A","input",L,-7.62,0), ("9","B","input",L,-10.16,0), ("6","~{E}","input",L,-12.7,0),
    ("12","X0","passive",L,12.7,0), ("14","X1","passive",L,10.16,0), ("15","X2","passive",L,7.62,0), ("11","X3","passive",L,5.08,0), ("1","Y0","passive",L,2.54,0), ("5","Y1","passive",L,0,0), ("2","Y2","passive",L,-2.54,0), ("4","Y3","passive",L,-5.08,0)]), "Package_SO:TSSOP-16_4.4x5mm_P0.65mm", mpn="74HC4052PW")
add("74LVC1G04", custom("74LVC1G04", "U", 5.08, 5.08, [("5","VCC","power_in",0,7.62,270), ("3","GND","power_in",0,-7.62,90), ("2","A","input",-7.62,0,0), ("4","Y","output",7.62,0,180), ("1","NC","no_connect",-7.62,-2.54,0)]), "Package_TO_SOT_SMD:SOT-23-5_HandSoldering", mpn="74LVC1G04GV")
pr.flags = {"OUT_SENSE", "AVDD", "VREF", "MCLR", "VOLTAGE_P", "VOLTAGE_N", "CURRENT_P", "CURRENT_N", "NEXT0"}
# ---------------------------------------------------------------- the rail bus, and the automatic channel number
s = Sheet(pr, "link", "Rail bus and channel number")
s.section(2, 2, 78, 50, "RAIL BUS", "J5 plugs into the connector in the DIN rail. Contacts 1 to 14 are shared by every module. 15 and 16 stop at each module and start again, so each one can pass a number to the next.")
# contact numbers of the rail connector, from the BC data sheet, figure 11. Seen from the front, the left contact of each pair comes first
CONTACTS = (("2", "1"), ("4", "3"), ("5", "6"), ("7", "8"), ("10", "9"), ("12", "11"), ("14", "13"), ("15a", "15b"), ("16a", "16b"))
BUS = {"1": "V24_OUT", "2": "V24_COM", "3": "GND", "4": "CMD3", "5": "+3V3", "6": "LINK_SDA", "7": "LINK_SCL", "8": "FB0", "9": "FB1", "10": "FB2", "11": "FB3", "12": "CMD0", "13": "CMD1", "14": "CMD2", "15a": "N0", "15b": "NEXT0", "16a": "N1", "16b": "N0"}
SAY = {"1": "switched 24 V for the outputs", "2": "24 V for the contacts", "3": "ground", "4": "turn on circuit 3", "5": "3.3 V from the controller", "6": "I2C data", "7": "I2C clock", "8": "contactor 0 feedback", "9": "contactor 1 feedback", "10": "contactor 2 feedback", "11": "contactor 3 feedback", "12": "turn on circuit 0", "13": "turn on circuit 1", "14": "turn on circuit 2", "15a": "number wire 0, from above", "15b": "number wire 0, to the next", "16a": "number wire 1, from above", "16b": "number wire 1, to the next"}
pin = {str(2*k+1+b): CONTACTS[k][1-b] for k in range(9) for b in (0, 1)}     # odd pins are the row farther from the board, on the right seen from the front
s.place("J5", "Rail_Pins", 40, 25, {p: BUS[c] for p, c in pin.items()}, val="Rail bus", tpos=((-1, -6.2), (-1, -5.4)), plain=True, notes={p: f"{SAY[c]} ({c})" for p, c in pin.items()})
s.note("The number in brackets is the contact in the rail. The numbers at J5 are the pins on this board.", 4, 35, 72)
for i, n in enumerate(("+3V3", "GND")): s.flag(n, 8+10*i, 45); s.wire((8+10*i, 45), (12+10*i, 45)); s.pw(n, 12+10*i, 45)
s.note("For the software check only", 27, 44.6)
s.section(82, 2, 74, 50, "CHANNEL NUMBER", "Each module reads its number on N0 and N1, then sends the next number on: NEXT0 is N1 inverted, and N0 goes on as the next module's N1.")
s.pw("+3V3", 116, 13); s.wire((116, 13), (130, 13)); s.V("C12", "C_0805", 130, 13, "+3V3", "GND", "100n"); s.wire((116, 13), (116, 19))
s.place("U4", "74LVC1G04", 116, 22, {"2": "N1", "4": "NEXT0", "5": "+3V3", "3": "GND", "1": ""}, tpos=((2.5, -2.6), (2.5, -1.8))); s.wire((119, 22), (134, 22)); s.label("NEXT0", 134, 22)
s.label("N1", 91, 22, 180); s.wire((91, 22), (113, 22)); s.V("R12", "R_0805", 100, 22, "N1", "GND", "100k", first="2")
s.label("N0", 91, 32, 180); s.wire((91, 32), (100, 32)); s.V("R11", "R_0805", 100, 32, "N0", "GND", "100k"); s.note("R11 and R12 pull a loose contact to 0,|so a number repeats and the firmware sees it", 105, 34)
s.note("N0 N1|0  0   channel 0|1  0   channel 1|1  1   channel 2|0  1   channel 3", 90, 41.5, z=1.5); s.note("Only one of the two wires|changes at each step", 116, 42)
s.section(2, 54, 78, 40, "SELECTOR", "Every module sees all four commands. U3 joins this module to the pair with its own number.")
s.pw("+3V3", 39, 63); s.wire((39, 63), (54, 63)); s.V("C11", "C_0805", 54, 63, "+3V3", "GND", "100n"); s.wire((39, 63), (39, 67))
s.place("U3", "74HC4052", 40, 74, {"16": "+3V3", "8": "GND", "7": "GND", "6": "GND", "10": "N0", "9": "N1", "13": "CMD", "3": "FB", "12": "CMD0", "14": "CMD1", "11": "CMD2", "15": "CMD3", "1": "FB0", "5": "FB1", "4": "FB2", "2": "FB3"}, tpos=((1, -7.8), (1, -7)), plain=True,
    notes={"12": "circuit 0", "14": "circuit 1", "15": "circuit 3", "11": "circuit 2", "1": "contactor 0", "5": "contactor 1", "2": "contactor 3", "4": "contactor 2", "10": "this module's number", "9": "this module's number", "6": "always enabled", "13": "this module's command", "3": "this module's feedback"})
s.wire((39, 81), (39, 83), (41, 83), (41, 81)); s.pw("GND", 40, 83)
s.section(82, 54, 74, 40, "SUPPLY LIGHT AND CLAMP", "LED1 shows that the 3.3 V from the controller is there. D5 holds it down if something higher touches it.")
s.pw("+3V3", 98, 69); s.wire((98, 69), (124, 69)); s.V("R13", "R_0805", 98, 69, "+3V3", "ON_A", "1k"); s.wire((98, 72), (98, 74)); s.V("LED1", "LED_G", 98, 74, "ON_A", "GND", "ON", first="2")
s.V("D5", "TVS_5", 124, 69, "+3V3", "GND"); s.note("The striped end, pin 1,|is on 3.3 V", 129, 69)

# ---------------------------------------------------------------- the output and the feedback input
s = Sheet(pr, "output", "Output and feedback")
s.section(2, 2, 108, 52, "OUTPUT: 24 V FOR THE INTERFACE RELAY", "CMD high turns on Q3, then Q1, which sends 24 V to the relay that drives the contactor's coil. The 24 V comes through the controller's master switch, so it is gone when the watchdog trips.")
s.label("V24_OUT", 12, 15, 180); s.wire((12, 15), (68, 15))
s.group(48, 11.5, 28, 13.5, "Current limit: a short draws about 20 mA"); s.V("R14", "R_0805", 68, 15, "V24_OUT", "OUT_E", "33"); s.wire((68, 18), (68, 28)); s.wire((68, 21), (56, 21)); s.place("Q2", "MMBT5401", 54, 21, {"1": "OUT_E", "2": "V24_OUT", "3": "OUT_B"}, rot=180, tpos=((3.3, -3.4), (3.3, -2.6))); s.wire((53, 15), (53, 19)); s.wire((53, 23), (53, 30))
s.note("At 0.6 V across R14,|Q2 starts to turn Q1 off", 77.5, 15.5)
s.V("R15", "R_0805", 40, 15, "V24_OUT", "OUT_B", "10k"); s.wire((40, 18), (40, 32)); s.wire((40, 30), (65, 30)); s.place("Q1", "BCX53-16", 67, 30, {"3": "OUT_E", "1": "OUT_B", "2": "OUT"}, mir="x")
s.V("R16", "R_0805", 40, 32, "OUT_B", "OUT_D", "10k"); s.wire((40, 35), (40, 38)); s.place("Q3", "MMBT5551", 39, 40, {"1": "OUT_DB", "3": "OUT_D", "2": "GND"})
s.label("CMD", 14, 40, 180); s.H("R17", "R_0805", 15, 40, "CMD", "OUT_DB", "4.7k"); s.wire((14, 40), (15, 40)); s.wire((18, 40), (37, 40)); s.V("R18", "R_0805", 26, 40, "OUT_DB", "GND", "47k"); s.note("Off when nothing|drives CMD", 25, 46.3)
s.wire((68, 32), (68, 36), (97, 36)); s.label("OUT", 70, 36); s.V("R22", "R_0805", 80, 36, "OUT", "OUT_L", "22k"); s.wire((80, 39), (80, 41)); s.V("LED2", "LED_G", 80, 41, "OUT_L", "GND", "OUT", first="2")
s.place("J3", "Terminal_L", 99, 37, {"1": "OUT", "2": "", "3": "GND"}, val="Coil", tpos=((-.5, -3.4), (-.5, -2.6))); s.wire((97, 38), (94, 38), (94, 40)); s.pw("GND", 94, 40); s.note("1 relay +|2 not used|3 relay -", 101, 35.8)
s.section(112, 2, 44, 52, "OUTPUT CHECK", "The metering chip's spare input reads back whether the output is on: 2.6 V at 24 V, 3.0 V at 28 V.")
s.label("OUT", 121, 15, 0)
s.V("R19", "R_0805", 121, 17, "OUT", "OUT_DIV", "100k"); s.wire((121, 15), (121, 17)); s.wire((121, 20), (121, 26)); s.V("R20", "R_0805", 121, 26, "OUT_DIV", "GND", "12k"); s.wire((121, 23), (128, 23)); s.H("R21", "R_0805", 128, 23, "OUT_DIV", "OUT_SENSE", "10k"); s.wire((131, 23), (142, 23)); s.V("C5", "C_0805", 136, 23, "OUT_SENSE", "GND", "100n"); s.label("OUT_SENSE", 142, 23)
s.section(2, 56, 108, 38, "FEEDBACK FROM THE CONTACTOR", "A spare contact on the contactor closes with it and returns the 24 V. LED3 lights and FB goes low. U2 keeps the 24 V away from the 3.3 V side.")
s.place("J4", "Terminal_L", 14, 77, {"1": "V24_COM", "2": "", "3": "FB_WIRE"}, val="Feedback", mir="y", tpos=((-.5, -3.4), (-.5, -2.6))); s.note("1 24 V out|2 not used|3 24 V back", 5, 79.6)
s.wire((16, 78), (30, 78)); s.label("FB_WIRE", 19, 78); s.H("R23", "R_3k3_1210", 30, 78, "FB_WIRE", "FB_A"); s.wire((33, 78), (43, 78)); s.note("7 mA", 36, 78.4)
s.place("U2", "LTV-354T-A", 46, 79, {"1": "FB_A", "2": "GND", "3": "GND", "4": "FB"}, tpos=((-2, -3.4), (-2, -2.5))); s.wire((49, 78), (84, 78)); s.label("FB", 84, 78)
s.V("R24", "R_0805", 66, 68, "+3V3", "FB_L", "2.2k"); s.wire((66, 71), (66, 73)); s.V("LED3", "LED_G", 66, 73, "FB_L", "FB", "FB", first="2"); s.wire((66, 76), (66, 78)); s.note("The pull-up and the filter|are on the controller", 82, 80)
s.section(112, 56, 44, 38, "WHAT THE FIRMWARE CAN TELL", "", True)
s.para(["On, and the contact closed: working.", "Off, but the contact is still closed: the contactor is stuck, or its override switch is on.", "On, but the contact is open: the coil, its wiring or the contactor has failed.", "Output on without a command, or off with one: a fault on this module or a short on its wiring."], 114, 60, 40)

# ---------------------------------------------------------------- the metering chip and its two inputs
s = Sheet(pr, "meter", "Metering")
SAFE = "Swapped wires, a swapped sensor or 24 V on either wire does no damage."
for v, y0, n, J, val, what in ((1, 2, "VOLTAGE", "J1", "Voltage sensor", "The sensor is a sealed transformer that gives 0.333 V at full scale, so no mains comes here. "), (0, 49, "CURRENT", "J2", "Current sensor", "The sensor is a ring around the circuit's wire and gives 0.333 V at full scale. ")):
    s.section(2, y0, 86, 45, n + " INPUT", what + SAFE); s.off = (0, y0-2)
    s.place(J, "Terminal_R", 9, 23, {"1": n+"_A", "2": "", "3": n+"_B"}, val=val, mir="y", tpos=((-.5, 2.8), (-.5, 3.6))); s.wire((11, 22), (15, 22), (15, 15), (31, 15)); s.wire((11, 24), (15, 24), (15, 31), (31, 31))
    for k, y in enumerate((15, 31)):
        j = k if v else k+2; a, o = f"{n}_{'AB'[k]}", f"{n}_{'PN'[k]}"
        s.label(a, 16, y); s.V(f"D{j+1}", "TVS_43", 25, y, a, "GND", first="2"); s.H(f"R{j+1 if v else j+5}", "R_0805", 31, y, a, o, "10k 1%"); s.wire((34, y), (74, y)); s.V(f"R{j+3}", "R_0805", 41, y, o, "GND", "4.7k 1%"); s.V(f"C{j+1}", "C_0805", 51, y, o, "GND", "10n C0G")
        s.wire((63, y), (63, y+1)); s.place(f"D{6+j}", "BAV199", 63, y+3, {"1": "GND", "2": "GND", "3": o}, mir="x", tpos=((-2, 1.2), (-2, 2))); s.label(o, 74, y)
    s.note("Stops|surges", 19.5, 24); s.note("Scale the signal, and limit|the current of a wiring mistake", 31, 23.5); s.note("Filter", 52, 23.5); s.note("Clamp: the chip's|pin takes 2 V at most", 60, 23.5); s.off = (0, 0)
s.section(90, 2, 66, 58, "METERING CHIP", "U1 works out volts, amps, watts and energy, and reports them over I2C. Wired as in its data sheet, DS20005442A page 3, without the optional crystal.")
s.place("U1", "MCP39F521", 121, 29, {"25": "+3V3", "11": "AVDD", "10": "+3V3", "26": "MCLR", "16": "CURRENT_P", "17": "CURRENT_N", "19": "VOLTAGE_P", "18": "VOLTAGE_N", "20": "OUT_SENSE", "23": "VREF", "12": "N0", "15": "N1", "13": "LINK_SCL", "14": "LINK_SDA", "4": "COMMON", "5": "COMMON", "21": "GND", "24": "GND", "27": "GND", "29": "GND",
    **{p: "" for p in ("1", "2", "3", "6", "7", "8", "9", "22", "28")}}, tpos=((2.5, -9.4), (2.5, -8.6)), notes={"12": "address", "15": "address", "13": "clock", "14": "data", "23": "reference", "26": "reset", "20": "is the output on?"})
s.wire((115, 30), (112, 30), (112, 31), (115, 31)); s.wire((120, 38), (120, 40), (122, 40), (122, 38)); s.pw("GND", 121, 40)
s.note("I2C address by channel: 0 is 0x74, 1 is 0x75, 2 is 0x77, 3 is 0x76.|Pins 4 and 5 belong together. Pins 6 and 7 are for the crystal.", 93, 46); s.note("Bidirectional: power sent back through a circuit counts too.", 93, 49)
s.section(90, 62, 66, 32, "SUPPLIES OF THE METERING CHIP", "R10 keeps noise from the digital supply out of the analog one. Each capacitor sits next to its pin.")
s.pw("+3V3", 95, 74); s.wire((95, 74), (113, 74)); s.V("C7", "C_0805", 95, 74, "+3V3", "GND", "100n"); s.V("C6", "C_0805", 103, 74, "+3V3", "GND", "10u 10V X7R"); s.H("R10", "R_0805", 113, 74, "+3V3", "AVDD", "10"); s.wire((116, 74), (136, 74)); s.V("C8", "C_0805", 119, 74, "AVDD", "GND", "100n"); s.V("C9", "C_0805", 127, 74, "AVDD", "GND", "1u"); s.flag("AVDD", 133, 74); s.label("AVDD", 136, 74)
s.label("VREF", 96, 86, 180); s.wire((96, 86), (100, 86)); s.V("C10", "C_0805", 100, 86, "VREF", "GND", "100n"); s.V("R9", "R_0805", 124, 85, "+3V3", "MCLR", "10k"); s.wire((124, 88), (128, 88)); s.label("MCLR", 128, 88)

# ---------------------------------------------------------------- the first page
def cover(c):
    c.text("LMS-S, the switching module of one circuit", 3, 1.5, 4, True, INK)
    for i, l in enumerate(wrap("One for each household circuit. It clips onto the DIN rail below the controller, switches the circuit's contactor through an interface relay. With sensors plugged in, it also measures volts, amps, watts and energy.", 150, 1.8)): c.text(l, 3, 5+1.2*i, 1.8, False, SOFT)
    at = {"link": (56, 16, 44, 14), "output": (18, 48, 44, 14), "meter": (94, 48, 44, 14)}
    say = {"link": ["Plug to the controller through the DIN rail.", "Works out which channel this module is.", "Picks this channel's command and feedback wires."], "output": ["24 V for the interface relay, with a current limit.", "Reads back whether the contactor switched."], "meter": ["Inputs for the voltage and current sensors, both optional.", "Metering chip."]}
    for n, (x, y, w, h) in at.items(): c.para(say[n], x+1.5, y+1.6, w-3, 1.7)
    N = lambda t, x, y: c.note(t, x, y, z=1.7)
    c.arrow((56, 21), (34, 21), (34, 45.5)); N("Command, 24 V", 35.2, 30); c.arrow((46, 45.5), (46, 26), (56, 26)); N("Feedback", 47.2, 36)
    c.arrow((100, 21), (122, 21), (122, 45.5)); N("Number, 3.3 V", 123.2, 30); c.arrow((110, 45.5), (110, 26), (100, 26)); N("Measurements|(I2C)", 111.2, 36)
    c.arrow((62, 55), (94, 55)); N("Is the output on?", 70, 53); c.arrow((40, 64), (40, 72)); N("Interface relay and contactor", 30, 73); c.arrow((116, 72), (116, 64)); N("Voltage sensor and current sensor", 104, 73)
    c.rect(4, 84, 96, 16, True); c.text("HOW TO READ THESE PAGES", 5.5, 85.2, 2, True, INK); c.para(["Each box holds one circuit and says what it does. Blue words say what a part is for.", "Dashed boxes hold notes, or parts that share one job.", "A name in a flag is picked up somewhere else, on the same page or another. A plain name stays on its page."], 5.5, 88, 92, 1.7)
    return at

for n, src in FPD.items(): shutil.copy(src, f"LMS-parts.pretty/{n}.kicad_mod")
p = "LMS-parts.pretty/QFN-28-1EP_5x5mm_P0.5mm_EP3.25x3.25mm.kicad_mod"; m = open(p).read(); open(p, "w").write(m.replace("EP3.25x3.25mm.step", "EP3.35x3.35mm.step"))     # KiCad has no 3D body for this pad size
rc = lambda x0, y0, x1, y1, l, w: f'  (fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width {w}) (type solid)) (fill none) (layer "{l}"))\n'
# the case's terminals, from the board drawing in the BC data sheet: pins 5 mm apart in a line. Pole 2 is the middle one seen from outside, but not the middle pin. The body stands outside the board edge, 2.4 mm from the pins. ASSUMED: 1.3 mm holes; check them against the terminal's own drawing
for side, sg in (("R", -1), ("L", 1)):
    a, b = sorted((sg*2.4, sg*13.4)); order = ("3", "1", "2") if sg < 0 else ("2", "1", "3")
    open(f"LMS-parts.pretty/Phoenix_MKDSO_2.5_3_{side}.kicad_mod", "w").write(f'(footprint "Phoenix_MKDSO_2.5_3_{side}" (version 20240108) (generator "make_schematic") (layer "F.Cu")\n  (descr "Phoenix Contact MKDSO 2,5/3-{side}, terminal of the BC case")\n  (attr through_hole)\n  (property "Reference" "REF**" (at 0 -7 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))\n  (property "Value" "MKDSO 2,5/3-{side}" (at 0 7 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))\n'
        + rc(a, -7.4, b, 7.4, "F.Fab", .1) + rc(-1.7, -6.6, 1.7, 6.6, "F.CrtYd", .05) + "".join(f'  (pad "{n}" thru_hole circle (at 0 {5*(q-1)}) (size 2.4 2.4) (drill 1.3) (layers "*.Cu" "*.Mask"))\n' for q, n in enumerate(order)) + ")\n")
for n, b in pr.lib.items():
    q = re.search(r'"Footprint" "LMS-parts:([^"]*)"', b)
    if not q: continue
    pads = set(re.findall(r'\(pad "([^"]+)"', open(f"LMS-parts.pretty/{q[1]}.kicad_mod").read())); ps = {k for u in pins(b).values() for k in u}
    if ps ^ pads: print("PIN AND PAD MISMATCH", n, ps ^ pads)
write(pr, "LMS-S switching module", cover)
if not os.path.exists("LMS-S.kicad_pro"): open("LMS-S.kicad_pro", "w").write('{"meta": {"filename": "LMS-S.kicad_pro", "version": 1}}\n')

sys.exit(verify(pr, os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")))
