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
SO16 = "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm"
side = lambda x, ps, a: [(n, t, k, x, 10.16-2.54*i, a) for i, (n, t, k) in enumerate(ps)]
PW = [("16", "VCC", "power_in", 0, 15.24, 270), ("8", "GND", "power_in", 0, -15.24, 90)]
add("74HC595", custom("74HC595", "U", 10.16, 12.7, PW + side(L, (("14","SER","input"), ("11","SRCLK","input"), ("12","RCLK","input"), ("13","~{OE}","input"), ("10","~{SRCLR}","input")), 0) + side(R, (("15","QA","tri_state"), ("1","QB","tri_state"), ("2","QC","tri_state"), ("3","QD","tri_state"), ("4","QE","tri_state"), ("5","QF","tri_state"), ("6","QG","tri_state"), ("7","QH","tri_state"), ("9","QH'","output")), 180)), SO16, mpn="74HC595D")
add("74HC165", custom("74HC165", "U", 10.16, 12.7, PW + side(L, (("6","H","input"), ("5","G","input"), ("4","F","input"), ("3","E","input"), ("14","D","input"), ("13","C","input"), ("12","B","input"), ("11","A","input")), 0) + side(R, (("9","QH","output"), ("7","~{QH}","output"), ("10","SER","input"), ("2","CLK","input"), ("1","SH/~{LD}","input"), ("15","CLK INH","input")), 180)), SO16, mpn="74HC165D")
add("BSS138", std("Transistor_FET", "BSS138", "BSS138"), S23, mpn="BSS138")
pr.flags = {"METER_SCL", "METER_SDA", "AVDD", "VREF", "MCLR", "VOLTAGE_P", "VOLTAGE_N", "CURRENT_P", "CURRENT_N"}
# ---------------------------------------------------------------- the rail bus and the chain
s = Sheet(pr, "link", "Rail bus and chain")
s.section(2, 2, 78, 50, "RAIL BUS", "J5 plugs into the connector in the DIN rail. Contacts 1 to 14 are shared by every module. 15 and 16 stop at each module and start again, so data passes from one module to the next.")
# contact numbers of the rail connector, from the BC data sheet, figure 11. Seen from the front, the left contact of each pair comes first
CONTACTS = (("2", "1"), ("4", "3"), ("5", "6"), ("7", "8"), ("10", "9"), ("12", "11"), ("14", "13"), ("15a", "15b"), ("16a", "16b"))
BUS = {"1": "V24_OUT", "2": "V24_COM", "3": "GND", "4": "GND", "5": "+3V3", "6": "LINK_SDA", "7": "LINK_SCL", "8": "GND", "9": "CLK", "10": "LATCH", "11": "ALL_OFF", "12": "GND", "13": "", "14": "", "15a": "DOWN_IN", "15b": "DOWN_OUT", "16a": "UP_OUT", "16b": "UP_IN"}
SAY = {"1": "switched 24 V for the outputs", "2": "24 V for the contacts", "3": "ground", "4": "ground", "5": "3.3 V from the controller", "6": "meter data", "7": "meter clock", "8": "ground", "9": "chain clock", "10": "chain latch", "11": "high turns every module off", "12": "ground", "15a": "commands, from above", "15b": "commands, to the next module", "16a": "state, to the module above", "16b": "state, from the next module"}
pin = {str(2*k+1+b): CONTACTS[k][1-b] for k in range(9) for b in (0, 1)}     # odd pins are the row farther from the board, on the right seen from the front
s.place("J5", "Rail_Pins", 40, 25, {p: BUS[c] for p, c in pin.items()}, val="Rail bus", tpos=((-1, -6.2), (-1, -5.4)), plain=True, notes={p: f"{SAY[c]} ({c})" for p, c in pin.items() if BUS[c]})
s.note("The number in brackets is the contact in the rail. The numbers at J5 are the pins on this board. Contacts 13 and 14 are spare.", 4, 35, 72)
for i, n in enumerate(("+3V3", "GND")): s.flag(n, 8+10*i, 45); s.wire((8+10*i, 45), (12+10*i, 45)); s.pw(n, 12+10*i, 45)
s.note("For the software check only", 27, 44.6)
s.section(82, 2, 74, 50, "COMMANDS COME DOWN", "U3 keeps the last 8 bits that went by as this module's command and passes the rest on. The output needs ON_A high and ON_B low, so a data wire stuck either way means off.")
s.place("U3", "74HC595", 113, 24, {"16": "+3V3", "8": "GND", "14": "DOWN_IN", "11": "CLK", "12": "LATCH", "13": "ALL_OFF", "10": "+3V3", "15": "ON_A", "1": "ON_B", "2": "METER_ON", "3": "", "4": "", "5": "", "6": "", "7": "", "9": "DOWN_OUT"}, tpos=((2, -7), (2, -6.2)), plain=True,
    notes={"14": "from above", "12": "act on the command", "13": "lets go of the outputs", "15": "high to switch on", "1": "low to switch on", "2": "connects the meter", "9": "to the next module"})
for k, (n, ref, a, b) in enumerate((("ALL_OFF", "R11", "+3V3", "ALL_OFF"), ("ON_A", "R12", "ON_A", "GND"), ("ON_B", "R19", "+3V3", "ON_B"), ("METER_ON", "R21", "METER_ON", "GND"))):
    x = 88+13*k; s.V(ref, "R_0805", x, 40, a, b, "100k"); y = 43 if a == "+3V3" else 40; s.wire((x, y), (x+3, y)); s.label(n, x+3, y)
s.V("C11", "C_0805", 143, 40, "+3V3", "GND", "100n"); s.note("With ALL_OFF high, or its contact loose, these four hold the module off", 88, 47.6)
s.section(2, 54, 78, 40, "STATE GOES BACK UP", "U4 reads this module's state at each latch and sends it up, followed by the ones from below. The fixed 1, 0 and 1 let the controller count the modules.")
s.place("U4", "74HC165", 38, 75, {"16": "+3V3", "8": "GND", "6": "+3V3", "5": "GND", "4": "ON_A", "3": "ON_B", "14": "OUT_ON", "13": "FB", "12": "METER_ON", "11": "+3V3", "9": "UP_OUT", "7": "", "10": "UP_IN", "2": "CLK", "1": "LATCH", "15": "GND"}, tpos=((2, -7), (2, -6.2)), plain=True,
    notes={"6": "always 1", "5": "always 0", "4": "command as held", "3": "command as held", "14": "output is on", "13": "low: contact closed", "12": "meter connected", "11": "always 1", "9": "to the module above", "10": "from the next module", "1": "low takes the picture"})
s.V("R20", "R_0805", 64, 82, "UP_IN", "GND", "100k"); s.wire((61, 82), (64, 82)); s.label("UP_IN", 61, 82, 180); s.note("The last module|reads 0 from below", 58, 87.5); s.V("C12", "C_0805", 14, 84, "+3V3", "GND", "100n")
s.section(82, 54, 74, 40, "METER SWITCH, SUPPLY LIGHT AND CLAMP", "Every metering chip has the same address, so the controller connects one at a time through Q4 and Q5. LED1 shows the 3.3 V, and D5 holds it down if something higher touches it.")
for k, (q, w, rr) in enumerate((("Q4", "SCL", "R25"), ("Q5", "SDA", "R26"))):
    x = 98+25*k; s.place(q, "BSS138", x, 74, {"1": "METER_ON", "2": "LINK_"+w, "3": "METER_"+w}, tpos=((2.6, -1), (2.6, -.2)), plain=True); s.V(rr, "R_0805", x+11, 66, "+3V3", "METER_"+w, "10k"); s.wire((x+11, 69), (x+9, 69)); s.label("METER_"+w, x+9, 69, 180)
s.V("R13", "R_0805", 90, 82, "+3V3", "ON_L", "1k"); s.wire((90, 85), (90, 86)); s.V("LED1", "LED_G", 90, 86, "ON_L", "GND", "ON", first="2"); s.V("D5", "TVS_5", 143, 82, "+3V3", "GND"); s.note("The striped end, pin 1,|is on 3.3 V", 131, 88)

# ---------------------------------------------------------------- the output and the feedback contact
s = Sheet(pr, "output", "Output and feedback")
s.section(2, 2, 108, 52, "OUTPUT: 24 V FOR THE INTERFACE RELAY", "ON_A high and ON_B low turn on Q3, then Q1, which sends 24 V to the relay that drives the contactor's coil. The 24 V comes through the controller's master switch, so it is gone when the watchdog trips.")
s.label("V24_OUT", 12, 15, 180); s.wire((12, 15), (68, 15))
s.group(48, 11.5, 28, 13.5, "Current limit: a short draws about 20 mA"); s.V("R14", "R_0805", 68, 15, "V24_OUT", "OUT_E", "33"); s.wire((68, 18), (68, 28)); s.wire((68, 21), (56, 21)); s.place("Q2", "MMBT5401", 54, 21, {"1": "OUT_E", "2": "V24_OUT", "3": "OUT_B"}, rot=180, tpos=((3.3, -3.4), (3.3, -2.6))); s.wire((53, 15), (53, 19)); s.wire((53, 23), (53, 30))
s.note("At 0.6 V across R14,|Q2 starts to turn Q1 off", 77.5, 15.5)
s.V("R15", "R_0805", 40, 15, "V24_OUT", "OUT_B", "10k"); s.wire((40, 18), (40, 32)); s.wire((40, 30), (65, 30)); s.place("Q1", "BCX53-16", 67, 30, {"3": "OUT_E", "1": "OUT_B", "2": "OUT"}, mir="x")
s.V("R16", "R_0805", 40, 32, "OUT_B", "OUT_D", "10k"); s.wire((40, 35), (40, 38)); s.place("Q3", "MMBT5551", 39, 40, {"1": "OUT_DB", "3": "OUT_D", "2": "ON_B"}); s.wire((40, 42), (40, 45)); s.label("ON_B", 40, 45)
s.label("ON_A", 14, 40, 180); s.H("R17", "R_0805", 15, 40, "ON_A", "OUT_DB", "22k"); s.wire((14, 40), (15, 40)); s.wire((18, 40), (37, 40)); s.V("R18", "R_0805", 26, 40, "OUT_DB", "GND", "47k"); s.V("C5", "C_0805", 33, 40, "OUT_DB", "GND", "2.2u"); s.note("R17 and C5 ignore a wrong|command under 4 ms", 5, 46.3)
s.wire((68, 32), (68, 36), (97, 36)); s.label("OUT", 70, 36); s.V("R22", "R_0805", 80, 36, "OUT", "OUT_L", "22k"); s.wire((80, 39), (80, 41)); s.V("LED2", "LED_G", 80, 41, "OUT_L", "GND", "OUT", first="2")
s.place("J3", "Terminal_L", 99, 37, {"1": "OUT", "2": "", "3": "GND"}, val="Coil", tpos=((-.5, -3.4), (-.5, -2.6))); s.wire((97, 38), (94, 38), (94, 40)); s.pw("GND", 94, 40); s.note("1 relay +|2 not used|3 relay -", 101, 35.8)
s.section(112, 2, 44, 52, "OUTPUT CHECK", "Reads back whether the output is on: 2.5 V at 19 V, and 3.7 V at 28 V. R29 limits the current into U4's own clamp above 3.3 V.")
s.label("OUT", 121, 15, 0); s.V("R27", "R_0805", 121, 17, "OUT", "OUT_DIV", "100k"); s.wire((121, 15), (121, 17)); s.wire((121, 20), (121, 26)); s.V("R28", "R_0805", 121, 26, "OUT_DIV", "GND", "15k"); s.wire((121, 23), (130, 23)); s.H("R29", "R_0805", 130, 23, "OUT_DIV", "OUT_ON", "10k"); s.wire((133, 23), (138, 23)); s.label("OUT_ON", 138, 23)
s.section(2, 56, 108, 38, "FEEDBACK FROM THE CONTACTOR", "The contactor's normally closed contact returns the 24 V while the contactor is open. LED3 then lights and FB goes low. A broken wire reads as closed, so it shows. U2 keeps the 24 V away from the 3.3 V side.")
s.place("J4", "Terminal_L", 14, 77, {"1": "V24_COM", "2": "", "3": "FB_WIRE"}, val="Feedback", mir="y", tpos=((-.5, -3.4), (-.5, -2.6))); s.note("1 24 V out|2 not used|3 24 V back", 5, 79.6)
s.wire((16, 78), (30, 78)); s.label("FB_WIRE", 19, 78); s.H("R23", "R_3k3_1210", 30, 78, "FB_WIRE", "FB_A"); s.wire((33, 78), (43, 78)); s.note("7 mA", 36, 78.4)
s.place("U2", "LTV-354T-A", 46, 79, {"1": "FB_A", "2": "GND", "3": "GND", "4": "FB"}, tpos=((-2, -3.4), (-2, -2.5))); s.wire((49, 78), (84, 78)); s.label("FB", 84, 78)
s.V("R24", "R_0805", 66, 68, "+3V3", "FB_L", "2.2k"); s.wire((66, 71), (66, 73)); s.V("LED3", "LED_G", 66, 73, "FB_L", "FB", "FB", first="2"); s.wire((66, 76), (66, 78)); s.V("R30", "R_0805", 76, 73, "+3V3", "FB", "10k"); s.wire((76, 76), (76, 78)); s.note("The firmware filters it", 82, 80)
s.section(112, 56, 44, 38, "WHAT THE FIRMWARE CAN TELL", "", True)
s.para(["On, and the contactor is closed: working.", "Off, but the contactor is still closed: it is stuck, its override switch is on, or the feedback wire is broken.", "On, but the contactor is open: the coil, its wiring or the contactor has failed.", "Output on without a command, or off with one: a fault on this module or a short on its wiring."], 114, 60, 40)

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
s.section(90, 2, 66, 58, "METERING CHIP", "Leave this page's parts out for a module that only switches. U1 works out volts, amps, watts and energy, and reports them over I2C. Wired as in its data sheet, DS20005442A page 3, without the optional crystal.")
s.place("U1", "MCP39F521", 121, 29, {"25": "+3V3", "11": "AVDD", "10": "+3V3", "26": "MCLR", "16": "CURRENT_P", "17": "CURRENT_N", "19": "VOLTAGE_P", "18": "VOLTAGE_N", "20": "GND", "23": "VREF", "12": "GND", "15": "GND", "13": "METER_SCL", "14": "METER_SDA", "4": "COMMON", "5": "COMMON", "21": "GND", "24": "GND", "27": "GND", "29": "GND",
    **{p: "" for p in ("1", "2", "3", "6", "7", "8", "9", "22", "28")}}, tpos=((2.5, -9.4), (2.5, -8.6)), notes={"13": "clock", "14": "data", "23": "reference", "26": "reset", "20": "not used"})
s.wire((127, 25), (143, 25), (143, 27)); s.wire((127, 26), (143, 26)); s.pw("GND", 143, 27); s.note("Address pins", 135, 23.8); s.wire((115, 30), (112, 30), (112, 31), (115, 31)); s.wire((120, 38), (120, 40), (122, 40), (122, 38)); s.pw("GND", 121, 40)
s.note("The I2C address is 0x74 on every module.|Pins 4 and 5 belong together. Pins 6 and 7 are for the crystal.", 93, 46); s.note("Bidirectional: power sent back through a circuit counts too.", 93, 49)
s.section(90, 62, 66, 32, "SUPPLIES OF THE METERING CHIP", "R10 keeps noise from the digital supply out of the analog one. Each capacitor sits next to its pin.")
s.pw("+3V3", 95, 74); s.wire((95, 74), (113, 74)); s.V("C7", "C_0805", 95, 74, "+3V3", "GND", "100n"); s.V("C6", "C_0805", 103, 74, "+3V3", "GND", "10u 10V X7R"); s.H("R10", "R_0805", 113, 74, "+3V3", "AVDD", "10"); s.wire((116, 74), (136, 74)); s.V("C8", "C_0805", 119, 74, "AVDD", "GND", "100n"); s.V("C9", "C_0805", 127, 74, "AVDD", "GND", "1u"); s.flag("AVDD", 133, 74); s.label("AVDD", 136, 74)
s.label("VREF", 96, 86, 180); s.wire((96, 86), (100, 86)); s.V("C10", "C_0805", 100, 86, "VREF", "GND", "100n"); s.V("R9", "R_0805", 124, 85, "+3V3", "MCLR", "10k"); s.wire((124, 88), (128, 88)); s.label("MCLR", 128, 88)

# ---------------------------------------------------------------- the first page
def cover(c):
    c.text("LMS-S, the switching module of one circuit", 3, 1.5, 4, True, INK)
    for i, l in enumerate(wrap("One for each household circuit. It clips onto the DIN rail below the controller and switches the circuit's contactor through an interface relay. Up to 16 fit below one controller. With sensors plugged in, it also measures volts, amps, watts and energy.", 150, 1.8)): c.text(l, 3, 5+1.2*i, 1.8, False, SOFT)
    at = {"link": (56, 16, 44, 14), "output": (18, 48, 44, 14), "meter": (94, 48, 44, 14)}
    say = {"link": ["Plug to the controller through the DIN rail.", "Takes its own command and passes the rest down.", "Sends its state back up."], "output": ["24 V for the interface relay, with a current limit.", "Reads back whether the contactor switched."], "meter": ["Inputs for the voltage and current sensors, both optional.", "Metering chip."]}
    for n, (x, y, w, h) in at.items(): c.para(say[n], x+1.5, y+1.6, w-3, 1.7)
    N = lambda t, x, y: c.note(t, x, y, z=1.7)
    c.arrow((56, 21), (34, 21), (34, 45.5)); N("Command, 24 V", 35.2, 30); c.arrow((46, 45.5), (46, 26), (56, 26)); N("State", 47.2, 36)
    c.arrow((100, 21), (122, 21), (122, 45.5)); N("Meter chosen, 3.3 V", 123.2, 30); c.arrow((110, 45.5), (110, 26), (100, 26)); N("Measurements|(I2C)", 111.2, 36)
    c.arrow((40, 64), (40, 72)); N("Interface relay and contactor", 30, 73); c.arrow((116, 72), (116, 64)); N("Voltage sensor and current sensor", 104, 73)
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
