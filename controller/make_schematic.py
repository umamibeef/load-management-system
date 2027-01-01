#!/usr/bin/env python3
"""Writes the KiCad schematic, project library and footprints for the controller.

Run it from this folder. Once you start editing in KiCad, stop running it: it overwrites.
"""
import os, re, shutil, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ".")
from kisch import *

pr = Project("LMS-C"); pr.flags = {"EN", "BOOT", "UART_TX", "UART_RX", "USB_DP", "USB_DN", "RGB_R", "RGB_G", "RGB_B"}
FPD = {}
def add(new, body, fp=None, mpn=None, lcsc=None, value=None):
    """fp: 'Library:Name' copied into the project, or a name made below."""
    if fp:
        if ":" in fp: l, n = fp.split(":"); FPD[n] = f"{FPS}{l}.pretty/{n}.kicad_mod"
        else: n = fp
        body = setprop(body, "Footprint", "LMS-parts:" + n)
    body = setprop(body, "Value", value or new)
    if mpn: body = setprop(body, "MPN", mpn)
    if lcsc: body = setprop(body, "LCSC", lcsc)
    pr.lib[new] = body
def dev(new, base, fp, **k): add(new, std("Device", base, new), fp, **k)

R8, C8, C12 = "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder", "Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder", "Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder"
C10 = "Capacitor_SMD:C_1210_3225Metric_Pad1.33x2.70mm_HandSolder"
dev("R_0805", "R", R8, value="R"); dev("R_1206", "R", "Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder", value="R")
dev("R_3k3_1210", "R", "Resistor_SMD:R_1210_3225Metric_Pad1.30x2.65mm_HandSolder", mpn="RC1210FR-073K3L", value="3.3k 0.5W")
dev("C_0805", "C", C8, value="C"); dev("C_1u_50V", "C", C12, mpn="CL31B105KBHNNNE", value="1u 50V X7R")
dev("C_2u2_100V", "C", C10, mpn="GRM32ER72A225KA35L", value="2.2u 100V"); dev("C_22u_25V", "C", C10, mpn="CL32B226KAJNNNE", value="22u 25V"); dev("C_10u", "C", C10, value="10u 50V X7R")
dev("C_100u_63V", "C_Polarized", "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm", mpn="EEUFC1J101LJ", value="100u 63V")
dev("L_33u", "L", "Inductor_SMD:L_Sunlord_SWPA5040S", mpn="SMNR5040-330MT", lcsc="C9390", value="33u")
SMA, SMB = "Diode_SMD:D_SMA_Handsoldering", "Diode_SMD:D_SMB_Handsoldering"
dev("SS110", "D_Schottky", SMA, mpn="SS110"); dev("SS16", "D_Schottky", SMA, mpn="SS16")
dev("SMBJ28CA", "D_TVS", SMB, mpn="SMBJ28CA"); dev("SMBJ33CA", "D_TVS", SMB, mpn="SMBJ33CA"); dev("SMF5.0A", "D_Zener", "Diode_SMD:D_SOD-123F", mpn="SMF5.0A"); dev("BZT52C5V1", "D_Zener", "Diode_SMD:D_SOD-123", mpn="BZT52C5V1", value="5.1 V")
dev("LED_YG", "LED", "LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder", mpn="XL-2012SYGC", lcsc="C965816", value="yellow-green")
dev("Fuse_1A", "Fuse", "Fuse:Fuseholder_Littelfuse_Nano2_154x", mpn="0154001.DRT", lcsc="C206909", value="1A slow")
P18 = "Fuse:Fuse_1812_4532Metric_Pad1.30x3.40mm_HandSolder"
P12 = "Fuse:Fuse_1206_3216Metric_Pad1.42x1.75mm_HandSolder"; dev("PTC_LID", "Polyfuse", P12, mpn="1206L020YR", value="0.2A"); dev("PTC_MOD", "Polyfuse", P12, mpn="1206L050/15YR", value="0.5A")
dev("PTC_0A5", "Polyfuse", P18, mpn="1812L050/60GR", value="0.5A 60V"); dev("PTC_0A2", "Polyfuse", P18, mpn="1812L020/60GR", value="0.2A 60V")
S89, S23 = "Package_TO_SOT_SMD:SOT-89-3_Handsoldering", "Package_TO_SOT_SMD:SOT-23_Handsoldering"
add("BCX53-16", std("Transistor_BJT", "BCX53", "BCX53-16"), S89, mpn="BCX53-16")
add("MMBT5551", std("Transistor_BJT", "MMBT5551L", "MMBT5551"), S23, mpn="MMBT5551LT1G")
add("MMBT5401", std("Transistor_BJT", "MMBT3906", "MMBT5401"), S23, mpn="MMBT5401")
add("ESP32-S3-WROOM-1-N8", std("RF_Module", "ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1-N8"), "RF_Module:ESP32-S3-WROOM-1", mpn="ESP32-S3-WROOM-1-N8")
add("74HC123D", std("74xx", "74HC123", "74HC123D"), "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", mpn="74HC123D")
add("USBLC6-2SC6", std("Power_Protection", "USBLC6-2SC6"), "Package_TO_SOT_SMD:SOT-23-6_Handsoldering", mpn="USBLC6-2SC6")
add("LTV-354T-A", std("Isolator", "LTV-354T", "LTV-354T-A"), "Package_SO:SO-4_4.4x3.6mm_P2.54mm", mpn="LTV-354T-A", lcsc="C10802")
add("SW_Button", std("Switch", "SW_Push", "SW_Button"), "Button_Switch_SMD:SW_SPST_PTS810", mpn="PTS810SJM250SMTRLFS")
P5 = "Connector_Phoenix_MC:PhoenixContact_MCV_1,5_5-G-3.81_1x05_P3.81mm_Vertical"
add("Phoenix_5", std("Connector", "Screw_Terminal_01x05", "Phoenix_5"), P5, mpn="1803455", value="Phoenix 1803455")


add("KK_4", std("Connector_Generic", "Conn_01x04", "KK_4"), "Connector_Molex:Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical", mpn="22-23-2041", value="Molex 22-23-2041")
add("KK_5", std("Connector_Generic", "Conn_01x05", "KK_5"), "Connector_Molex:Molex_KK-254_AE-6410-05A_1x05_P2.54mm_Vertical", mpn="22-23-2051", value="Molex 22-23-2051")
dev("C_4n7_TH", "C", "Capacitor_THT:C_Disc_D3.8mm_W2.6mm_P2.50mm", mpn="C315C472K1R5TA", value="4.7n 100V X7R")
add("USB_C", std("Connector", "USB_C_Receptacle_USB2.0_16P", "USB_C"), "Connector_USB:USB_C_Receptacle_G-Switch_GT-USB-7051x", mpn="GT-USB-7051A", lcsc="C2843970")
add("Rail_Pins", std("Connector_Generic", "Conn_02x09_Odd_Even", "Rail_Pins"), "Connector_PinHeader_2.54mm:PinHeader_2x09_P2.54mm_Vertical", mpn="PZ254V-12-18P", value="Rail bus pins, fitted on the back")
add("Header_Test", std("Connector_Generic", "Conn_01x06", "Header_Test"), "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical", mpn="PZ254V-11-06P", value="Test header, not fitted")
for n in ("GND", "+3V3", "+24V", "PWR_FLAG"): add(n, std("power", n))
add("LMR51606XFDBVR", custom("LMR51606XFDBVR", "U", 7.62, 10.16, [("5","VIN","power_in",-10.16,5.08,0),("4","EN","input",-10.16,0,0),("2","GND","power_in",0,-12.7,90),("1","CB","passive",10.16,7.62,180),("6","SW","power_out",10.16,0,180),("3","FB","input",10.16,-7.62,180)]), "Package_TO_SOT_SMD:SOT-23-6_Handsoldering", mpn="LMR51606XFDBVR")
add("TCAN3414DR", custom("TCAN3414DR", "U", 7.62, 7.62, [("1","TXD","input",-10.16,5.08,0),("4","RXD","output",-10.16,0,0),("8","STB","input",-10.16,-5.08,0),("5","SHDN","input",-10.16,-2.54,0),("3","VCC","power_in",0,10.16,270),("2","GND","power_in",0,-10.16,90),("7","CANH","bidirectional",10.16,2.54,180),("6","CANL","bidirectional",10.16,-2.54,180)]), "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", mpn="TCAN3414DR")
add("GL5050RGB01-A", custom("GL5050RGB01-A", "LED", 5.08, 5.08, [("4","R+","passive",-7.62,2.54,0),("6","G+","passive",-7.62,0,0),("2","B+","passive",-7.62,-2.54,0),("3","R-","passive",7.62,2.54,180),("5","G-","passive",7.62,0,180),("1","B-","passive",7.62,-2.54,180)]), "LED_RGB_Guiguang_GL5050RGB01-A", mpn="GL5050RGB01-A", lcsc="C51933351")

# ---------------------------------------------------------------- footprints made from the makers' drawings
def fp(name, descr, pads, body, court, kind):
    q = lambda *a: uid("fp", name, *a)
    ln = lambda x0, y0, x1, y1, l, w: f'(fp_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width {w}) (type solid)) (fill no) (layer "{l}") (uuid "{q(l,x0)}"))'
    t = f'(footprint "{name}" (version 20241229) (generator "kisch") (layer "F.Cu") (descr "{descr}") (attr {kind})\n'
    t += f'(property "Reference" "REF**" (at 0 {-court[1]-1} 0) (layer "F.SilkS") (uuid "{q("r")}") (effects (font (size 1 1) (thickness 0.15))))\n(property "Value" "{name}" (at 0 {court[1]+1} 0) (layer "F.Fab") (uuid "{q("v")}") (effects (font (size 1 1) (thickness 0.15))))\n'
    t += ln(-body[0], -body[1], body[0], body[1], "F.Fab", 0.1) + ln(-body[0]-.12, -body[1]-.12, body[0]+.12, body[1]+.12, "F.SilkS", 0.12)*(kind == "through_hole") + ln(-court[0], -court[1], court[0], court[1], "F.CrtYd", 0.05)
    t += f'(fp_circle (center {pads[0][1]-(.9 if kind=="through_hole" else 1.3)} {pads[0][2]-(1.6 if kind=="through_hole" else 0)}) (end {pads[0][1]-(.75 if kind=="through_hole" else 1.15)} {pads[0][2]-(1.6 if kind=="through_hole" else 0)}) (stroke (width 0.2) (type solid)) (fill yes) (layer "F.SilkS") (uuid "{q("dot")}"))\n'
    for i, (n, x, y, w, h, *d) in enumerate(pads):
        if d: t += f'(pad "{n}" thru_hole {"oval" if len(d)>1 else "circle"} (at {x} {y}) (size {w} {h}) (drill {"oval "+str(d[0])+" "+str(d[1]) if len(d)>1 else d[0]}) (layers "*.Cu" "*.Mask") (uuid "{q(i)}"))\n'
        else: t += f'(pad "{n}" smd rect (at {x} {y}) (size {w} {h}) (layers "F.Cu" "F.Paste" "F.Mask") (uuid "{q(i)}"))\n'
    open(f"LMS-parts.pretty/{name}.kicad_mod", "w").write(t + ")\n")
fp("LED_RGB_Guiguang_GL5050RGB01-A", "5050 RGB LED. Pins 1 3 5 left, 2 4 6 right, from the data sheet page 2. Pads 0.4 mm longer outward for hand soldering, LCSC C51933351",
   [(n, x, y, 1.7, h) for n, x, y, h in (("1",-2.4,-1.6,1.4),("3",-2.4,0,1.3),("5",-2.4,1.6,1.4),("2",2.4,-1.6,1.4),("4",2.4,0,1.3),("6",2.4,1.6,1.4))], (2.7, 2.5), (3.5, 2.8), "smd")

# ================================================================ power
s = Sheet(pr, "power", "Power")
s.section(2, 2, 74, 35, "24 V IN FROM THE TRUNK CABLE", "The base unit sends 24 V and CAN on one plug. F1 opens on a short circuit, D2 clips surges, and D1 blocks the supply if its two wires are swapped.")
s.place("J1", "Phoenix_5", 9, 20, {"1": "", "2": "TRUNK_24V", "3": "GND", "4": "CANH", "5": "CANL"}, mir="y", val="Trunk", tpos=((-1, -4.2), (-1, -3.4)))
s.note("1 shield|2 24 V|3 GND|4 CANH|5 CANL", 4, 25); s.note("The shield is grounded at the base unit only", 4, 30.5)
s.wire((11, 20), (21, 20), (21, 23)); s.pw("GND", 21, 23)
s.wire((11, 19), (24, 19)); s.label("TRUNK_24V", 12, 19); s.H("F1", "Fuse_1A", 24, 19, "TRUNK_24V", "FUSED"); s.note("1 A slow,|in a holder", 23.5, 21.6)
s.wire((27, 19), (42, 19)); s.label("FUSED", 29, 19); s.V("D2", "SMBJ28CA", 36, 19, "FUSED", "GND"); s.note("Surge|clamp", 30.5, 20)
s.H("D1", "SS110", 42, 19, "FUSED", "+24V", first="2"); s.note("Wrong polarity|goes no further", 41, 21.6)
s.wire((45, 19), (70, 19)); s.pw("+24V", 70, 19); s.V("C1", "C_100u_63V", 54, 19, "+24V", "GND"); s.V("C8", "C_0805", 63, 19, "+24V", "GND", "100n 50V"); s.note("Store charge for the|converter and the outputs", 53, 25.3)
s.section(78, 2, 78, 35, "5 V IN FROM USB", "Lets the processor run from a laptop. USB feeds the 3.3 V converter only, so it can never power the outputs.")
s.label("VBUS", 85, 19, 180); s.wire((85, 19), (99, 19)); s.V("D8", "SMF5.0A", 91, 19, "VBUS", "GND"); s.note("Surge|clamp", 85.5, 20.5)
s.H("F2", "PTC_0A5", 99, 19, "VBUS", "VBUS_F"); s.note("Resets itself", 98, 21.6); s.wire((102, 19), (132, 19)); s.label("VBUS_F", 104, 19)
s.V("C3", "C_10u", 112, 19, "VBUS_F", "GND", "10u 50V"); s.V("R4", "R_0805", 123, 19, "VBUS_F", "GND", "1k"); s.note("Drains what leaks back|through D4", 120, 25.3)
s.H("D4", "SS16", 132, 19, "VBUS_F", "VIN", first="2"); s.note("Keeps 24 V out|of the laptop", 131, 21.6); s.wire((135, 19), (143, 19)); s.label("VIN", 143, 19, 180); s.note("To the 3.3 V|converter", 144.5, 18.2)
s.section(2, 39, 154, 38, "3.3 V CONVERTER", "Runs from the trunk or from USB, whichever is higher: D3 and D4 share the VIN wire. U2 steps VIN down to 3.3 V for the processor, the CAN chip, the display and the switching modules.")
s.off = (0, -7); s.pw("+24V", 7, 60); s.wire((7, 60), (11, 60)); s.H("D3", "SS110", 11, 60, "+24V", "VIN", first="2"); s.wire((14, 60), (52, 60)); s.label("VIN", 17, 60)
s.V("C2", "C_2u2_100V", 26, 60, "VIN", "GND"); s.V("C9", "C_0805", 38, 60, "VIN", "GND", "100n 100V"); s.note("Input capacitors, close to U2", 25, 66.3)
s.place("U2", "LMR51606XFDBVR", 56, 62, {"5": "VIN", "4": "VIN", "2": "GND", "1": "CB", "6": "SW", "3": "FB"}, tpos=((-3, -5.6), (-3, -4.7))); s.wire((50, 60), (50, 62), (52, 62)); s.note("Pin 4 at VIN:|always on", 45, 64.5)
s.wire((60, 59), (68, 59)); s.V("C10", "C_0805", 68, 59, "CB", "SW", "100n 50V"); s.wire((60, 62), (78, 62)); s.label("SW", 61, 62); s.note("Lifts the gate of the|switch inside U2", 69, 56)
s.H("L1", "L_33u", 78, 62, "SW", "+3V3"); s.wire((81, 62), (145, 62)); s.wire((60, 65), (90, 65)); s.label("FB", 61.5, 65)
s.V("R2", "R_0805", 90, 62, "+3V3", "FB", "31.6k 1%"); s.V("R3", "R_0805", 90, 66, "FB", "GND", "10k 1%"); s.wire((90, 65), (90, 66)); s.note("Set the voltage:|0.8 V x (1 + 31.6 / 10) = 3.33 V", 85, 72.5)
s.V("C4", "C_22u_25V", 108, 62, "+3V3", "GND"); s.V("C7", "C_22u_25V", 119, 62, "+3V3", "GND"); s.note("Smooth the output", 110, 68.3)
s.V("D7", "SMF5.0A", 131, 62, "+3V3", "GND"); s.note("Holds 3.3 V down if|U2 fails shorted", 130, 68.3); s.pw("+3V3", 145, 62)
s.off = (0, 0); s.section(2, 79, 40, 25, "POWER LIGHT", "Lit whenever the 3.3 V is there.")
s.off = (0, -6); s.V("R5", "R_0805", 12, 94, "+3V3", "LED_PWR", "1k"); s.V("LED2", "LED_YG", 12, 98, "LED_PWR", "GND", "PWR", first="2", tpos=None); s.wire((12, 97), (12, 98))
s.off = (0, 0); s.section(44, 79, 68, 25, "FOR THE SOFTWARE CHECK", "These flags tell KiCad which nets are supplied. They are not parts.", True)
s.off = (0, -7)
for k, n in enumerate(("TRUNK_24V", "VIN", "+24V", "+3V3", "GND")):
    x = 49+12*k; s.flag(n, x, 98); s.wire((x, 98), (x+(4 if n in POWER else 6), 98))
    if n in POWER: s.pw(n, x+4, 98)
    else: s.label(n, x+6, 98, 180)

# ================================================================ processor
s = Sheet(pr, "processor", "Processor and USB")
s.section(2, 2, 72, 64, "PROCESSOR", "ESP32-S3 module with 8 MB of flash. The firmware leaves its radio off. The words beside each pin say what it is for. IO3, IO45 and IO46 set how the chip starts, so they must stay open.")
# the antenna points up and the rail pins are on the module's left, so pins 4 to 10 carry the bus, 18 to 26 the watchdog, CAN and light, 27 to 40 the buttons and test header
# MASTER_SENSE must stay on GPIO1 to 10
N = {"1": "GND", "40": "GND", "41": "GND", "2": "+3V3", "3": "EN", "13": "USB_DN", "14": "USB_DP", "27": "BOOT", "36": "UART_RX", "37": "UART_TX",
     "4": "SDA", "5": "SCL", "6": "CLK", "7": "LATCH", "8": "DOWN", "9": "UP", "10": "ALLOW", "18": "MASTER_SENSE", "19": "HEARTBEAT", "20": "CAN_TX", "21": "CAN_RX", "17": "CAN_LIGHT",
     "22": "RGB_R", "23": "RGB_G", "24": "RGB_B", "28": "BTN3", "29": "BTN2", "30": "BTN1", "31": "BTN0", **{k: "" for k in ("11", "12", "15", "16", "25", "26", "32", "33", "34", "35", "38", "39")}}
s.place("U1", "ESP32-S3-WROOM-1-N8", 38, 27, N, tpos=((2, -12.4), (2, -11.6)), notes={"3": "reset", "27": "start-up mode", "6": "chain clock", "4": "display and meters", "5": "display and meters",
    "7": "chain latch", "8": "commands", "9": "state", "10": "low lets modules switch", "18": "master switch on?", "19": "to the watchdog", "20": "send", "21": "receive", "17": "CAN light", "22": "status light, red", "23": "status light, green", "24": "status light, blue",
    "28": "button 3", "29": "button 2", "30": "button 1", "31": "button 0", "13": "programming", "14": "programming", "36": "test header", "37": "test header"})
s.para(["HEARTBEAT must keep changing, or the watchdog turns every output off.", "CLK, LATCH, DOWN and UP are the chain to the switching modules. ALLOW must be low before any module may switch on. It floats while the processor restarts, which means off."], 4, 51, 68)
s.section(2, 68, 34, 26, "SUPPLY FILTER", "Close to the module's 3.3 V pin.")
s.off = (-74, 64); s.pw("+3V3", 84, 15); s.wire((84, 15), (97, 15)); s.V("C11", "C_10u", 84, 15, "+3V3", "GND", "10u"); s.V("C12", "C_0805", 97, 15, "+3V3", "GND", "100n")
s.off = (0, 0); s.section(76, 2, 80, 28, "RESET AND BOOT BUTTONS", "Hold BOOT, then press RESET, to load firmware by hand. USB normally does it by itself.")
s.off = (-26, -2); s.V("R6", "R_0805", 118, 13, "+3V3", "EN", "10k"); s.wire((118, 16), (118, 18)); s.V("C13", "C_0805", 118, 18, "EN", "GND", "1u"); s.wire((118, 17), (126, 17)); s.wire((114, 17), (118, 17)); s.label("EN", 114, 17, 180)
s.place("S2", "SW_Button", 128, 17, {"1": "EN", "2": "GND"}, val="RESET", tpos=((-1, -2.1), (-1, 1.1))); s.wire((130, 17), (132, 17), (132, 19)); s.pw("GND", 132, 19); s.note("Holds reset until|3.3 V is steady", 121, 22.5)
s.off = (-14, -2); s.V("R7", "R_0805", 138, 13, "+3V3", "BOOT", "10k"); s.wire((138, 16), (138, 17), (146, 17)); s.wire((134, 17), (138, 17)); s.label("BOOT", 134, 17, 180); s.place("S1", "SW_Button", 148, 17, {"1": "BOOT", "2": "GND"}, val="BOOT", tpos=((-1, -2.1), (-1, 1.1))); s.wire((150, 17), (152, 17), (152, 19)); s.pw("GND", 152, 19)
s.off = (0, 0); s.section(76, 32, 80, 34, "USB SOCKET", "For programming and logs. D6 absorbs static on the data wires. R8 and R9 tell the laptop to supply 5 V.")
J = {k: "GND" for k in ("A1", "A12", "B1", "B12", "SH")}; J.update({k: "VBUS" for k in ("A4", "A9", "B4", "B9")}); J.update(A5="CC1", B5="CC2", A6="USBC_DP", B6="USBC_DP", A7="USBC_DN", B7="USBC_DN", A8="", B8="")
s.off = (2, -2); s.place("J5", "USB_C", 84, 52, J, val="USB-C", tpos=((-4, -9), (-4, -8.1)))
s.wire((90, 46), (92, 46), (92, 42), (138, 42)); s.label("VBUS", 138, 42)
s.wire((90, 48), (96, 48), (96, 45), (102, 45)); s.label("CC1", 97.5, 45); s.H("R8", "R_0805", 102, 45, "CC1", "GND", "5.1k"); s.wire((90, 49), (102, 49)); s.label("CC2", 97.5, 49); s.H("R9", "R_0805", 102, 49, "CC2", "GND", "5.1k"); s.wire((105, 45), (109, 45), (109, 50)); s.wire((105, 49), (109, 49)); s.pw("GND", 109, 50)
s.wire((90, 51), (92, 51), (92, 52), (90, 52)); s.wire((90, 53), (92, 53), (92, 54), (90, 54))
s.wire((92, 52), (119, 52), (119, 56), (123, 56)); s.label("USBC_DN", 94, 52); s.wire((92, 54), (117, 54), (117, 55), (123, 55)); s.label("USBC_DP", 94, 54)
s.place("D6", "USBLC6-2SC6", 125, 55, {"1": "USBC_DP", "6": "USB_DP", "3": "USBC_DN", "4": "USB_DN", "2": "GND", "5": "VBUS"}, tpos=((1.6, -2.6), (1.6, -1.8))); s.wire((125, 53), (125, 42))
s.wire((127, 55), (138, 55)); s.wire((127, 56), (136, 56), (136, 57), (138, 57)); s.label("USB_DP", 138, 55); s.label("USB_DN", 138, 57); s.note("To the processor", 138, 58.8)
s.off = (0, 0); s.section(76, 68, 80, 26, "STATUS LIGHT", "One red, green and blue light. Each colour has its own resistor.")
s.off = (8, -1)
for (net, a, v, r), y in zip((("RGB_R", "RGB_RA", "470", "R10"), ("RGB_G", "RGB_GA", "150", "R11"), ("RGB_B", "RGB_BA", "150", "R12")), (78, 83, 88)): s.H(r, "R_0805", 87, y, net, a, v)
s.wire((90, 78), (95, 78), (95, 82), (101, 82)); s.wire((90, 83), (101, 83)); s.wire((90, 88), (95, 88), (95, 84), (101, 84))
s.place("LED1", "GL5050RGB01-A", 104, 83, {"4": "RGB_RA", "6": "RGB_GA", "2": "RGB_BA", "3": "GND", "5": "GND", "1": "GND"}, tpos=((-2, -3.8), (-2, -2.9)))
s.wire((107, 82), (110, 82), (110, 86)); s.wire((107, 83), (110, 83)); s.wire((107, 84), (110, 84)); s.pw("GND", 110, 86); s.note("Green and blue have little|headroom at 3.3 V", 98, 90.2)
s.off = (0, 0); s.section(38, 68, 36, 26, "TEST HEADER, NOT FITTED", "Solder one on to probe the board.", True)
s.off = (-84, -1); s.place("J7", "Header_Test", 138, 82, dict(zip("123456", ("+3V3", "UART_TX", "UART_RX", "HEARTBEAT", "GND", "MASTER"))), tpos=((-.5, -4.2), (-.5, -3.4)), val="Test", plain=True); s.note("1 supply|2 log out|3 log in|4 heartbeat|5 ground|6 output supply", 141, 79.4)

# ================================================================ CAN
s = Sheet(pr, "can", "CAN")
s.section(2, 2, 50, 44, "CAN CHIP", "U4 turns the processor's send and receive signals into the two CAN wires, and back.")
s.pw("+3V3", 27, 13); s.wire((27, 13), (45, 13)); s.wire((27, 13), (27, 21)); s.V("C14", "C_10u", 36, 13, "+3V3", "GND", "10u"); s.V("C15", "C_0805", 45, 13, "+3V3", "GND", "100n")
s.place("U4", "TCAN3414DR", 27, 25, {"1": "CAN_TX", "4": "CAN_RX", "8": "GND", "5": "GND", "3": "+3V3", "2": "GND", "7": "CANH", "6": "CANL"}, tpos=((-11, -4.4), (-11, -3.6)))
s.wire((23, 26), (20, 26), (20, 29)); s.wire((23, 27), (20, 27)); s.pw("GND", 20, 29); s.note("Pins 5 and 8 low:|always awake", 6, 27.5)
s.wire((31, 24), (36, 24), (36, 20), (141, 20)); s.wire((31, 26), (36, 26), (36, 32), (141, 32))
s.section(54, 2, 36, 44, "ECHO ABSORBER", "The cables can branch in any way, so signals echo from the far ends. C32 and R1 absorb the echoes without loading the bus at rest.", True)
s.V("C32", "C_4n7_TH", 70, 20, "CANH", "TERM"); s.wire((70, 23), (70, 29)); s.V("R1", "R_1206", 70, 29, "TERM", "CANL", "120 0.25W")
s.section(92, 2, 34, 44, "SURGE CLAMPS", "One from each wire to GND, next to the connector.")
s.V("D5", "SMBJ33CA", 101, 20, "CANH", "GND"); s.V("D9", "SMBJ33CA", 112, 32, "CANL", "GND")
s.section(128, 2, 28, 44, "TRUNK CABLE", "CANH and CANL go to plug J1 on the Power page.")
s.label("CANH", 141, 20); s.label("CANL", 141, 32); s.note("One twisted pair,|50 kbit/s", 131, 25)
s.section(2, 48, 74, 46, "CAN LIGHT", "The firmware blinks it for each message that arrives.")
s.label("CAN_LIGHT", 26, 66, 180); s.wire((26, 66), (32, 66)); s.V("R14", "R_0805", 32, 66, "CAN_LIGHT", "CANLED_A", "1k"); s.wire((32, 69), (32, 72)); s.V("LED3", "LED_YG", 32, 72, "CANLED_A", "GND", "CAN", first="2"); s.note("Dark means a quiet bus:|check the cable and the base unit", 42, 65)
s.section(78, 48, 78, 46, "HOW THE CAN NETWORK IS WIRED", "", True)
s.para(["A star, a chain or a mix: each remote unit has its own cable to the base unit, or the cable goes on through the box. Then each clamp of J1 holds two wires.", "CAN is normally one line with a 120 ohm resistor at each end. A star has more ends than that, so it needs a slow speed and an echo absorber in every box.", "50 kbit/s gives echoes time to die out before each bit is read.", "The numbers and the longest cable are in the remote unit design document, and sim/can_layouts.py simulates them."], 80, 52, 74)

# ================================================================ watchdog and master switch
s = Sheet(pr, "safety", "Watchdog and master switch")
s.section(2, 2, 48, 46, "PROTECTED SUPPLY AND HEARTBEAT", "R92, D11 and R98 keep U5 working if the 3.3 V fails high, so it still turns the outputs off when the processor stops.")
s.pw("+3V3", 6, 15); s.H("R92", "R_0805", 8, 15, "+3V3", "WD_3V3", "220"); s.wire((6, 15), (8, 15)); s.wire((11, 15), (41, 15)); s.label("WD_3V3", 12, 15); s.V("D11", "BZT52C5V1", 19, 15, "WD_3V3", "GND"); s.V("C21", "C_0805", 28, 15, "WD_3V3", "GND", "100n"); s.flag("WD_3V3", 35, 15)
s.place("U5", "74HC123D", 41, 23, {"16": "WD_3V3", "8": "GND"}, unit=3, tpos=((3.5, 0), (3.5, 1)), hideval=True); s.wire((41, 15), (41, 18)); s.note("U5's supply pins", 38, 31.5)
s.label("HEARTBEAT", 13, 36, 180); s.H("R98", "R_0805", 13, 36, "HEARTBEAT", "HEARTBEAT_WD", "1k"); s.wire((16, 36), (32, 36)); s.label("HEARTBEAT_WD", 32, 36, 180); s.V("R55", "R_0805", 20, 36, "HEARTBEAT_WD", "GND", "10k"); s.note("Holds the line low while|the processor restarts", 25, 38)
def timer(unit, x, ps, C, R, a, b, clr, q, sec, title, text):
    A, B, CLR, QN, Q, CX, RC = ps; y = 29; s.section(*sec, title, text)
    s.place("U5", "74HC123D", x, y, {A: "GND", B: "HEARTBEAT_WD", CLR: clr, QN: "", Q: q, CX: a, RC: b}, unit=unit, tpos=((-3, -4.8), (-3, -4)))
    s.V(R, "R_0805", x-16, 14, "WD_3V3", b, "110k 1%"); s.wire((x-16, 17), (x-16, 21)); s.V(C, "C_1u_50V", x-16, 21, b, a); s.wire((x-16, 19), (x-8, 19), (x-8, y-2), (x-5, y-2)); s.wire((x-16, 24), (x-16, y-1), (x-5, y-1))
    s.wire((x-5, y+1), (x-18, y+1), (x-18, y+3)); s.pw("GND", x-18, y+3); s.wire((x-5, y+2), (x-14, y+2)); s.label("HEARTBEAT_WD", x-14, y+2); s.note("Set the time", x-14.5, 25.2)
timer(1, 84, ("1", "2", "3", "4", "13", "14", "15"), "C5", "R53", "WD_C1", "WD_RC1", "WD_3V3", "WD_FIRST", (52, 2, 50, 46), "FIRST TIMER", "Each heartbeat starts it again. If the heartbeat stops, WD_FIRST goes low after 25 to 87 ms.")
timer(2, 137, ("9", "10", "11", "12", "5", "6", "7"), "C6", "R54", "WD_C2", "WD_RC2", "WD_FIRST", "WD_OK", (104, 2, 52, 46), "SECOND TIMER", "Works the same way, and the first one also holds it off. One bad timing part cannot keep the outputs on.")
s.wire((84, 34), (84, 37), (90, 37)); s.label("WD_3V3", 90, 37, 180); s.wire((89, 27), (99, 27), (99, 42), (137, 42), (137, 34)); s.label("WD_FIRST", 90, 27); s.wire((142, 27), (147, 27)); s.label("WD_OK", 147, 27); s.note("To the master switch|and ALL OFF", 141, 28.7)
s.section(2, 50, 62, 44, "MASTER SWITCH", "Feeds 24 V to the outputs of all the switching modules, and only while WD_OK is high. With it off, no contactor can be held on by this board or by a module.")
s.pw("+24V", 34, 60); s.wire((34, 60), (43, 60), (43, 64)); s.V("R15", "R_0805", 34, 60, "+24V", "MASTER_B", "10k"); s.wire((34, 63), (34, 67)); s.wire((34, 66), (40, 66)); s.place("Q1", "BCX53-16", 42, 66, {"3": "+24V", "1": "MASTER_B", "2": "MASTER"}, mir="x")
s.V("R16", "R_3k3_1210", 34, 67, "MASTER_B", "MASTER_D"); s.wire((34, 70), (34, 76)); s.place("Q7", "MMBT5551", 33, 78, {"1": "MASTER_DB", "3": "MASTER_D", "2": "GND"})
s.wire((8, 78), (13, 78)); s.label("WD_OK", 8, 78, 180); s.H("R17", "R_0805", 13, 78, "WD_OK", "MASTER_DB", "4.7k"); s.wire((16, 78), (31, 78)); s.V("R18", "R_0805", 22, 78, "MASTER_DB", "GND", "47k"); s.note("Keeps Q7 off when nothing drives it", 10, 85)
s.wire((43, 68), (43, 72), (52, 72)); s.label("MASTER", 52, 72); s.note("Switched 24 V, to|the rail bus", 46, 74)
s.section(66, 50, 50, 44, "MASTER CHECK", "Lets the processor see whether the master switch is on: 24 V reads as 2.2 V. R93 protects the processor if R19 shorts.")
s.label("MASTER", 78, 63, 180); s.wire((78, 63), (83, 63)); s.V("R19", "R_0805", 83, 63, "MASTER", "MASTER_DIV", "100k"); s.wire((83, 66), (83, 70)); s.V("R20", "R_0805", 83, 70, "MASTER_DIV", "GND", "10k"); s.wire((83, 68), (90, 68)); s.H("R93", "R_0805", 90, 68, "MASTER_DIV", "MASTER_SENSE", "10k"); s.wire((93, 68), (104, 68)); s.V("C16", "C_0805", 98, 68, "MASTER_SENSE", "GND", "100n"); s.label("MASTER_SENSE", 104, 68)
s.section(118, 50, 38, 44, "WHAT TURNS THE OUTPUTS OFF", "", True)
s.para(["The processor stops or restarts: the heartbeat stops.", "Either timer runs out.", "The 3.3 V supply is lost.", "The trunk cable is cut or its fuse opens.", "The processor lets go of ALLOW: the ALL OFF wire turns off every module, even if the master switch is stuck on.", "The processor changes a command. That turns off one circuit only."], 120, 54, 34)

# ================================================================ the rail bus and the display
s = Sheet(pr, "bus", "Rail bus and display")
s.section(2, 2, 78, 50, "RAIL BUS", "J2 plugs into the connector in the DIN rail, and so does each switching module. Contacts 1 to 14 reach every module. 15 and 16 are the chain: commands go down from module to module, and their state comes back up.")
# contact numbers of the rail connector, from the BC data sheet, figure 11. Seen from the front with the rail lying down, the left contact of each pair comes first. ../switching uses the same table
CONTACTS = (("2", "1"), ("4", "3"), ("5", "6"), ("7", "8"), ("10", "9"), ("12", "11"), ("14", "13"), ("15a", "15b"), ("16a", "16b"))
BUS = {"1": "MASTER", "2": "IN_COM", "3": "GND", "4": "GND", "5": "MODULE_3V3", "6": "SDA", "7": "SCL", "8": "GND", "9": "CLK_BUS", "10": "LATCH_BUS", "11": "ALL_OFF", "12": "GND", "13": "", "14": "", "15a": "", "15b": "DOWN_BUS", "16a": "", "16b": "UP_BUS"}
SAY = {"1": "switched 24 V for the outputs", "2": "24 V for the contacts", "3": "ground", "4": "ground", "5": "3.3 V for the modules", "6": "I2C data", "7": "I2C clock", "8": "ground", "9": "chain clock", "10": "chain latch", "11": "high turns every module off", "12": "ground", "15b": "commands, to the first module", "16b": "state, from the first module"}
pin = {str(2*k+1+b): CONTACTS[k][1-b] for k in range(9) for b in (0, 1)}
s.place("J2", "Rail_Pins", 40, 26, {p: BUS[c] for p, c in pin.items()}, val="Rail bus", tpos=((-1, -6.2), (-1, -5.4)), plain=True, notes={p: f"{SAY[c]} ({c})" for p, c in pin.items() if BUS[c]})
s.note("The number in brackets is the contact in the rail. The numbers at J2 are the pins on this board. J2 is fitted on the back.", 4, 36, 72)
s.section(82, 2, 74, 50, "CHAIN AND ALL OFF", "The resistors calm the edges on the rail and protect the processor. Q8 pulls ALL_OFF low, which lets the modules switch, only while the watchdog sees the heartbeat and the processor holds ALLOW low.")
for k, (n, ref, v) in enumerate((("CLK", "R21", "47"), ("LATCH", "R22", "47"), ("DOWN", "R23", "47"), ("UP", "R24", "1k"))):
    y = 13+5*k; s.label(n, 90, y, 180); s.wire((90, y), (95, y)); s.H(ref, "R_0805", 95, y, n, n+"_BUS", v); s.wire((98, y), (109, y)); s.label(n+"_BUS", 109, y)
s.wire((103, 28), (103, 30)); s.V("R25", "R_0805", 103, 30, "UP_BUS", "GND", "100k"); s.note("Reads 0 with|no modules", 107, 30.5)
s.label("WD_OK", 118, 37, 180); s.wire((118, 37), (120, 37)); s.H("R26", "R_0805", 120, 37, "WD_OK", "ALLOW_B", "10k"); s.wire((123, 37), (132, 37)); s.place("Q8", "MMBT5551", 134, 37, {"1": "ALLOW_B", "3": "ALL_OFF", "2": "ALLOW"}); s.wire((135, 35), (135, 32), (140, 32)); s.label("ALL_OFF", 140, 32); s.wire((135, 39), (135, 42), (140, 42)); s.label("ALLOW", 140, 42)
s.note("The pull-ups are on the modules, so a|loose contact turns that module off", 116, 46)
s.pw("+3V3", 122, 15); s.wire((122, 15), (125, 15)); s.H("F5", "PTC_MOD", 125, 15, "+3V3", "MODULE_3V3"); s.wire((128, 15), (143, 15)); s.V("C17", "C_10u", 135, 15, "MODULE_3V3", "GND", "10u"); s.label("MODULE_3V3", 143, 15); s.note("16 modules draw about 240 mA", 120, 21.5)
s.section(2, 54, 100, 40, "DISPLAY AND I2C", "The display and the metering chips share two data wires. F4 opens if a cable to the display is pinched, and resets itself. D10 absorbs static from the display cable.")
s.pw("+3V3", 7, 68); s.wire((7, 68), (9, 68)); s.H("F4", "PTC_LID", 9, 68, "+3V3", "LID_3V3"); s.wire((12, 68), (24, 68)); s.V("C31", "C_0805", 19, 68, "LID_3V3", "GND", "100n"); s.label("LID_3V3", 24, 68)
s.label("SDA", 38, 78, 180)
s.wire((38, 78), (58, 78)); s.wire((41, 79), (58, 79)); s.wire((41, 79), (41, 82), (38, 82)); s.label("SCL", 38, 82, 180)
s.V("R90", "R_0805", 45, 73, "+3V3", "SDA", "4.7k"); s.wire((45, 76), (45, 78)); s.V("R91", "R_0805", 53, 73, "+3V3", "SCL", "4.7k"); s.wire((53, 76), (53, 79)); s.note("Pull both lines up", 44, 81)
s.place("D10", "USBLC6-2SC6", 60, 78, {"1": "SDA", "6": "SDA", "3": "SCL", "4": "SCL", "2": "GND", "5": "+3V3"}, tpos=((1.6, -2.6), (1.6, -1.8))); s.wire((58, 78), (84, 78)); s.wire((58, 79), (84, 79))
s.place("J4", "KK_4", 86, 77, {"1": "LID_3V3", "2": "GND", "3": "SDA", "4": "SCL"}, val="Display", tpos=((-.5, -3.2), (-.5, -2.4)), plain=True); s.note("1 supply|2 ground|3 data|4 clock", 88, 76)
s.section(104, 54, 52, 40, "HOW THE CHAIN WORKS", "", True)
s.para(["Each frame carries 8 bits for each module, about once a millisecond. A module keeps its own 8 bits and passes on the rest.", "Every module answers with its command, its output and its contactor. The end of the chain reads 0, so the firmware can count the modules.", "The first module is channel 0. Nothing has to be set by hand.", "If two frames in a row are wrong, or three in the last 20, the firmware turns everything off."], 106, 58, 48)

# ================================================================ buttons
s = Sheet(pr, "inputs", "Buttons")
s.section(2, 2, 44, 92, "BUTTON PLUG", "Each button joins COM, which carries 24 V, to its own wire. F3 opens if a wire touches metal, and resets itself.")
s.V("F3", "PTC_0A5", 25, 24, "+24V", "IN_COM"); s.wire((25, 27), (25, 46), (22, 46)); s.wire((25, 36), (18, 36)); s.label("IN_COM", 18, 36, 180); s.note("Also feeds the|contactor contacts", 5, 38)
s.place("J3", "KK_5", 20, 48, {"1": "IN_COM", **{str(k+2): f"BTN{k}_WIRE" for k in range(4)}}, val="Buttons", mir="y", tpos=((-.5, 3.4), (-.5, 4.2))); s.note("1 COM|2 button 0|3 button 1|4 button 2|5 button 3", 11, 45.6)
for k, (px, y) in enumerate(((36, 15), (40, 38), (40, 61), (36, 84))): s.wire((22, 47+k), (px, 47+k), (px, y), (55, y))
for k in range(4):
    y = 15+23*k; r = 72+4*k; I = f"BTN{k}"; s.section(48, y-13, 108, 22 if k < 3 else 23, f"BUTTON {k}", I + " goes high while the button is pressed: 3.5 V at 19.5 V. Above 3.6 V the processor's own clamp takes under 0.1 mA.")
    s.label(I+"_WIRE", 49, y); s.wire((55, y), (90, y)); s.V(f"R{r}", "R_3k3_1210", 66, y, I+"_WIRE", "GND"); s.note("Draws 7 mA, which|keeps the contact clean", 74, y+1.2)
    s.H(f"R{r+1}", "R_0805", 90, y, I+"_WIRE", I, "100k"); s.wire((93, y), (128, y)); s.V(f"R{r+2}", "R_0805", 102, y, I, "GND", "22k"); s.V(f"C{26+k}", "C_0805", 115, y, I, "GND", "1u"); s.note("18 ms filter", 119, y+3.6); s.label(I, 128, y)

# ================================================================ the first page
def cover(c):
    c.text("LMS-C, the controller of a remote unit", 3, 1.5, 4, True, INK)
    for i, l in enumerate(wrap("One in each remote unit. It listens to the base unit over CAN and switches up to 16 household circuits through the switching modules on the rail below it.", 150, 1.8)): c.text(l, 3, 5+1.2*i, 1.8, False, SOFT)
    at = {"power": (4, 14, 44, 13), "can": (4, 40, 44, 13), "inputs": (4, 66, 44, 13), "processor": (62, 40, 34, 13), "safety": (110, 14, 44, 13), "bus": (110, 40, 44, 13)}
    say = {"power": ["24 V from the trunk cable, or 5 V from USB.", "Fuse, surge clamp and polarity diode.", "3.3 V converter for everything on the board."], "can": ["Talks to the base unit.", "Echo absorber and surge clamps for a cable of its own."], "inputs": ["Four buttons.", "Each with a load, a divider and a filter."],
           "processor": ["Runs the firmware.", "USB, reset, boot, status light and test header."], "safety": ["Cuts the 24 V to every output when the processor stops.", "Works without any firmware."], "bus": ["Plug for up to 16 switching modules on the DIN rail.", "The ALL OFF wire, and the display."]}
    for n, (x, y, w, h) in at.items(): c.para(say[n], x+1.5, y+1.6, w-3, 1.7)
    N = lambda t, x, y: c.note(t, x, y, z=1.7)
    c.arrow((48, 45), (62, 45)); c.arrow((62, 48), (48, 48)); N("CAN", 53.3, 43)
    c.arrow((48, 72), (79, 72), (79, 55)); N("Buttons 0 to 3", 57, 70)
    c.arrow((96, 45), (110, 45)); N("Commands", 98.5, 43); c.arrow((110, 48), (96, 48)); N("State", 98.5, 48.8)
    c.arrow((79, 37.5), (79, 23), (110, 23)); N("Heartbeat", 90, 21); c.arrow((132, 29), (132, 37.5)); N("Switched 24 V", 133.2, 32)
    c.arrow((48, 17), (110, 17)); N("24 V", 77, 15); c.arrow((26, 29), (26, 37.5)); N("3.3 V, to every page", 27.2, 32)
    c.arrow((132, 55), (132, 64)); N("To the switching modules|and the display", 119, 65.5)
    c.rect(4, 86, 92, 16, True); c.text("HOW TO READ THESE PAGES", 5.5, 87.2, 2, True, INK); c.para(["Each box holds one circuit and says what it does. Blue words say what a part is for.", "Dashed boxes hold notes, parts that are not fitted, or parts that share one job.", "A name in a flag is picked up somewhere else, on the same page or another. A plain name stays on its page."], 5.5, 90, 88, 1.7)
    return at

for n, src in FPD.items(): shutil.copy(src, f"LMS-parts.pretty/{n}.kicad_mod")
# no solder paste under the ESP32's hidden pad, so the module can be replaced with an iron
f = "LMS-parts.pretty/ESP32-S3-WROOM-1.kicad_mod"; t = open(f).read(); i = 0
while (m := re.compile(r'\(pad "(41|)" smd').search(t, i)):
    b = block(t, m.start()); c = b.replace('"F.Paste"', "") if m[1] == "41" or '"F.Cu"' not in b else b
    if '"F.Cu"' not in c and '"F.Paste"' not in c and '"B.Cu"' not in c: c = ""
    t = t[:m.start()] + c + t[m.start()+len(b):]; i = m.start()+max(len(c), 1)
# the antenna hangs past the board edge, so drop its clear area, and the vias in the unsoldered pad
for m in reversed(list(re.finditer(r'\((fp_line|zone|pad "41" thru_hole)', t))):
    b = block(t, m.start())
    if m[1] != "fp_line" or '"F.CrtYd"' in b: t = t[:m.start()] + t[m.start()+len(b):]
t = t.rstrip()[:-1] + '\t(fp_rect (start -9.8 -12.9) (end 9.8 13.7) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))\n)\n'
open(f, "w").write(t)
# every symbol pin needs a pad with the same number
for n, b in pr.lib.items():
    q = re.search(r'"Footprint" "LMS-parts:([^"]*)"', b)
    if not q: continue
    pads = set(re.findall(r'\(pad "([^"]+)"', open(f"LMS-parts.pretty/{q[1]}.kicad_mod").read())); ps = {k for u in pins(b).values() for k in u}
    if ps - pads or (pads - ps): print("PIN AND PAD MISMATCH", n, "no pad:", sorted(ps-pads), "no pin:", sorted(pads-ps))
import make_3d; make_3d.apply()
write(pr, "LMS-C controller", cover)
if not os.path.exists("LMS-C.kicad_pro"): open("LMS-C.kicad_pro", "w").write('{"meta": {"filename": "LMS-C.kicad_pro", "version": 1}}\n')

sys.exit(verify(pr, os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")))
