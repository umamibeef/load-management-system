#!/usr/bin/env python3
"""Writes the KiCad schematic, project library and footprints for the control board.

Run it from this folder. Once you start editing in KiCad, stop running it: it overwrites.
"""
import os, re, shutil, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ".")
from kisch import *

pr = Project("LS-RU-CTRL")
FPD = {}
def add(new, body, fp=None, mpn=None, lcsc=None, value=None):
    """fp: 'Library:Name' copied into the project, or a name made below."""
    if fp:
        if ":" in fp: l, n = fp.split(":"); FPD[n] = f"{FPS}{l}.pretty/{n}.kicad_mod"
        else: n = fp
        body = setprop(body, "Footprint", "LS-parts:" + n)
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
dev("PTC_0A5", "Polyfuse", P18, mpn="1812L050/60GR", value="0.5A 60V"); dev("PTC_0A2", "Polyfuse", P18, mpn="1812L020/60GR", value="0.2A 60V")
S89, S23 = "Package_TO_SOT_SMD:SOT-89-3_Handsoldering", "Package_TO_SOT_SMD:SOT-23_Handsoldering"
add("BCX53-16", std("Transistor_BJT", "BCX53", "BCX53-16"), S89, mpn="BCX53-16")
add("MMBT5551", std("Transistor_BJT", "MMBT5551L", "MMBT5551"), S23, mpn="MMBT5551LT1G")
add("MMBT5401", std("Transistor_BJT", "MMBT3906", "MMBT5401"), S23, mpn="MMBT5401")
add("ESP32-S3-WROOM-1-N8", std("RF_Module", "ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1-N8"), "RF_Module:ESP32-S3-WROOM-1", mpn="ESP32-S3-WROOM-1-N8")
add("74HC123D", std("74xx", "74HC123", "74HC123D"), "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm", mpn="74HC123D")
add("MCP23008-E_SO", std("Interface_Expansion", "MCP23008-xSO", "MCP23008-E_SO"), "Package_SO:SOIC-18W_7.5x11.6mm_P1.27mm", mpn="MCP23008-E/SO", value="MCP23008-E/SO")
add("USBLC6-2SC6", std("Power_Protection", "USBLC6-2SC6"), "Package_TO_SOT_SMD:SOT-23-6_Handsoldering", mpn="USBLC6-2SC6")
add("LTV-354T-A", std("Isolator", "LTV-354T", "LTV-354T-A"), "Package_SO:SO-4_4.4x3.6mm_P2.54mm", mpn="LTV-354T-A", lcsc="C10802")
add("SW_Address", std("Switch", "SW_DIP_x04", "SW_Address"), "Button_Switch_SMD:SW_DIP_SPSTx04_Slide_6.7x11.72mm_W8.61mm_P2.54mm_LowProfile", mpn="DSIC04LSGET", lcsc="C54950", value="Address")
add("SW_Button", std("Switch", "SW_Push", "SW_Button"), "Button_Switch_SMD:SW_SPST_PTS645Sx43SMTR92", mpn="PTS645SK43SMTR92LFS")
P5, P9 = [f"Connector_Phoenix_MC:PhoenixContact_MCV_1,5_{n}-G-3.81_1x{n:02d}_P3.81mm_Vertical" for n in (5, 9)]
add("Phoenix_5", std("Connector", "Screw_Terminal_01x05", "Phoenix_5"), P5, mpn="1803455", value="Phoenix 1803455")
add("Phoenix_9", std("Connector", "Screw_Terminal_01x09", "Phoenix_9"), P9, mpn="1803497", value="Phoenix 1803497")
add("KK_4", std("Connector_Generic", "Conn_01x04", "KK_4"), "Connector_Molex:Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical", mpn="22-23-2041", value="Molex 22-23-2041")
add("Jumper_120R", std("Jumper", "Jumper_2_Open", "Jumper_120R"), "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical", mpn="PZ254V-11-02P", value="Fit to terminate")
add("Jumper_Channels", std("Connector_Generic", "Conn_02x02_Odd_Even", "Jumper_Channels"), "Connector_PinHeader_2.54mm:PinHeader_2x02_P2.54mm_Vertical", mpn="PZ254V-12-04P", value="Channels in use")
add("USB_C", std("Connector", "USB_C_Receptacle_USB2.0_16P", "USB_C"), "USB_C_ShouHan_TYPE-C-16PLC-H10.0_Vertical", mpn="TYPE-C 16PLC-H10.0", lcsc="C3151747")
add("TestPoint", std("Connector", "TestPoint"), "TestPoint:TestPoint_Pad_D1.5mm")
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
    open(f"LS-parts.pretty/{name}.kicad_mod", "w").write(t + ")\n")
XS = (-3.25, -2.3, -1.35, -0.45, 0.45, 1.35, 2.3, 3.25)
usb = [(n, x, -0.7, 0.6, 0.6, 0.4) for n, x in zip(("A1","A4","A5","A6","A7","A8","A9","A12"), XS)] + [(n, x, 0.7, 0.6, 0.6, 0.4) for n, x in zip(("B12","B9","B8","B7","B6","B5","B4","B1"), XS)]
usb += [("SH", x, y, 1.8, 0.9, 1.4, 0.5) for x in (-2, 2) for y in (-1.93, 1.93)]
fp("USB_C_ShouHan_TYPE-C-16PLC-H10.0_Vertical", "Upright USB-C socket, 16 pin, from drawing 1016-FXXXXX rev A, recommended PCB layout, LCSC C3151747", usb, (4.75, 1.9), (5.1, 2.7), "through_hole")
fp("LED_RGB_Guiguang_GL5050RGB01-A", "5050 RGB LED. Pins 1 3 5 left, 2 4 6 right, from the data sheet page 2. Pads 0.4 mm longer outward for hand soldering, LCSC C51933351",
   [(n, x, y, 1.7, h) for n, x, y, h in (("1",-2.4,-1.6,1.4),("3",-2.4,0,1.3),("5",-2.4,1.6,1.4),("2",2.4,-1.6,1.4),("4",2.4,0,1.3),("6",2.4,1.6,1.4))], (2.7, 2.5), (3.5, 2.8), "smd")

# ---------------------------------------------------------------- shorthand
n_ref = {}
def nx(k): n_ref[k] = n_ref.get(k, 0)+1; return f"{k}{n_ref[k]}"
def two(s, sym, x, y, a, b, val=None, ref=None, rot=0, q=(), pre=None):
    ref = ref or nx(pre or sym[0]); s.place(ref, sym, x, y, {"1": a, "2": b}, rot=rot, val=val, quiet=q); return ref
n_ref.update(R=1, C=7, LED=1)
def flag(s, net, x, y): pr.pwr += 1; s.place(f"#FLG{pr.pwr:03d}", "PWR_FLAG", x, y, {"1": net}, quiet="1", hide=True, tpos=((-2, -2.6), (-2, -2.6)))
def tp(s, net, x, y): s.place(nx("TP"), "TestPoint", x, y, {"1": net}, val=net, rot=180 if net[0] == "+" else 0, tpos=((1, .5), (1, 1.4)) if net[0] == "+" else ((1, -1.9), (1, -1)))

# ================================================================ power
s = Sheet(pr, "power", "Power", "A4")
s.text("TRUNK POWER: fuse, surge clamp, polarity diode", 4, 4)
s.place("J1", "Phoenix_5", 8, 13, {"1": "", "2": "TRUNK_24V", "3": "GND", "4": "CANH", "5": "CANL"}, mir="y", quiet="23", val="Trunk", tpos=((-2, -4.2), (-2, -3.4)))
two(s, "Fuse_1A", 15, 12, "TRUNK_24V", "FUSED", ref="F1", rot=90, q="12"); s.wire((10, 12), (13.5, 12)); s.wire((10, 13), (15, 13), (15, 16)); s.pw("GND", 15, 16); s.label("TRUNK_24V", 12, 12, 90); flag(s, "TRUNK_24V", 11, 12)
two(s, "SMBJ28CA", 19, 14, "FUSED", "GND", ref="D2", rot=270, q="1"); s.wire((16.5, 12), (22, 12)); s.wire((19, 12), (19, 12.5)); s.label("FUSED", 17.5, 12, 90)
s.place("D1", "SS110", 23.5, 12, {"2": "FUSED", "1": "+24V"}, rot=180, quiet="12")
s.wire((25, 12), (39.5, 12)); s.pw("+24V", 27, 12); flag(s, "+24V", 38, 12)
two(s, "C_100u_63V", 28.5, 14, "+24V", "GND", ref="C1", q="1"); s.wire((28.5, 12), (28.5, 12.5))
two(s, "C_0805", 34.5, 14, "+24V", "GND", "100n 50V", q="1"); s.wire((34.5, 12), (34.5, 12.5))
s.text("3.3 V CONVERTER: runs from the trunk or USB, whichever is higher", 40, 4)
s.place("D3", "SS110", 41, 12, {"2": "+24V", "1": "VIN"}, rot=180, quiet="12")
s.wire((42.5, 12), (59, 12)); s.label("VIN", 44, 12, 90); flag(s, "VIN", 56, 12)
two(s, "C_2u2_100V", 46.5, 14, "VIN", "GND", ref="C2", q="1"); s.wire((46.5, 12), (46.5, 12.5))
two(s, "C_0805", 53, 14, "VIN", "GND", "100n 100V", q="1"); s.wire((53, 12), (53, 12.5))
s.place("U2", "LMR51606XFDBVR", 63, 14, {"5": "VIN", "4": "VIN", "2": "GND", "1": "CB", "6": "SW", "3": "FB"}, quiet="451" + "63", tpos=((-3, -5.6), (-3, -4.7)))
s.wire((58, 12), (58, 14), (59, 14))
two(s, "C_0805", 70, 12.5, "CB", "SW", "100n 50V", q="12"); s.wire((67, 11), (70, 11)); s.wire((67, 14), (74.5, 14))
two(s, "L_33u", 76, 14, "SW", "+3V3", ref="L1", rot=90, q="12"); s.wire((77.5, 14), (102, 14))
two(s, "R_0805", 80, 15.5, "+3V3", "FB", "31.6k 1%", q="12"); two(s, "R_0805", 80, 18.5, "FB", "GND", "10k 1%", q="1"); s.wire((67, 17), (80, 17)); s.label("FB", 72, 17, 90)
two(s, "C_22u_25V", 86, 15.5, "+3V3", "GND", ref="C4", q="1"); two(s, "C_22u_25V", 91.5, 15.5, "+3V3", "GND", ref="C7", q="1")
two(s, "SMF5.0A", 97, 15.5, "+3V3", "GND", ref="D7", rot=270, q="1"); s.pw("+3V3", 102, 14); flag(s, "+3V3", 100, 14)
s.text("D7 holds 3.3 V down if U2 fails shorted", 84, 21, 1.5, False)
s.text("USB POWER: feeds the converter only, never the 24 V side.", 4, 28)
two(s, "SMF5.0A", 16, 36, "VBUS", "GND", ref="D8", rot=270, q="1"); s.wire((10, 34), (20.5, 34)); s.wire((16, 34), (16, 34.5)); s.label("VBUS", 10, 34, 180)
two(s, "PTC_0A5", 22, 34, "VBUS", "VBUS_F", ref="F2", rot=90, q="12"); s.wire((23.5, 34), (40.5, 34)); s.label("VBUS_F", 25, 34, 90)
two(s, "C_10u", 27, 36, "VBUS_F", "GND", "10u 50V", ref="C3", q="1"); s.wire((27, 34), (27, 34.5)); two(s, "R_0805", 34, 36, "VBUS_F", "GND", "1k", q="1"); s.wire((34, 34), (34, 34.5))
s.place("D4", "SS16", 42, 34, {"2": "VBUS_F", "1": "VIN"}, rot=180, quiet="12"); s.wire((43.5, 34), (45, 34)); s.label("VIN", 45, 34, 0)
s.text("Drains D4 leakage", 32, 40, 1.5, False)
s.text("POWER LIGHT AND TEST PADS", 58, 28)
two(s, "R_0805", 62, 34, "+3V3", "LED_PWR", "1k", q="2"); s.place("LED2", "LED_YG", 62, 37, {"2": "LED_PWR", "1": "GND"}, rot=90, quiet="2", val="PWR"); n_ref["LED"] = 2
for i, n in enumerate(("+24V", "VIN", "+3V3", "GND")): tp(s, n, 72+7*i, 34)
flag(s, "GND", 100, 34); s.wire((100, 34), (100, 35)); s.pw("GND", 100, 35)

# ================================================================ processor
s = Sheet(pr, "processor", "Processor and USB", "A4")
s.text("PROCESSOR", 4, 4)
# with the module turned right, pins 1 to 14 face the top connectors, 15 to 26 the outputs and lights, 27 to 40 the inputs
# the voltage-sensing signals must stay on GPIO1 to 10
N = {"1": "GND", "40": "GND", "41": "GND", "2": "+3V3", "3": "EN", "13": "USB_DN", "14": "USB_DP", "27": "BOOT", "36": "UART_RX", "37": "UART_TX",
     "4": "", "5": "LID_SCL", "8": "LID_SDA", "6": "MASTER_SENSE", "7": "OUT1_SENSE", "12": "OUT2_SENSE", "17": "OUT3_SENSE", "18": "OUT4_SENSE", "9": "RGB_R", "10": "RGB_G", "11": "RGB_B",
     "19": "CMD1", "20": "CMD2", "21": "CMD3", "22": "CMD4", "23": "HEARTBEAT", "24": "BRD_SDA", "25": "BRD_SCL", "28": "CAN_TX", "29": "CAN_RX",
     "30": "IN1", "31": "IN2", "32": "IN3", "33": "IN4", "34": "IN5", "35": "IN6", "38": "IN7", "39": "IN8", "15": "", "26": "", "16": ""}
s.place("U1", "ESP32-S3-WROOM-1-N8", 34, 26, N, tpos=((2, -11.6), (2, -10.7)))
s.text("Pins IO3, IO45 and IO46 set the start-up mode. Leave them open.", 22, 42, 1.5, False)
two(s, "C_10u", 50, 12, "+3V3", "GND", "10u"); two(s, "C_0805", 57, 12, "+3V3", "GND", "100n")
s.text("RESET AND BOOT", 64, 4)
two(s, "R_0805", 68, 12, "+3V3", "EN", "10k", q="2"); two(s, "C_0805", 68, 16, "EN", "GND", "1u", q="1"); s.wire((68, 13.5), (68, 14.5)); s.wire((68, 14), (74, 14)); s.label("EN", 71, 14, 90)
s.place("S2", "SW_Button", 76, 14, {"1": "EN", "2": "GND"}, quiet="1", val="RESET")
two(s, "R_0805", 86, 12, "+3V3", "BOOT", "10k", q="2"); s.wire((86, 13.5), (86, 14), (92, 14)); s.label("BOOT", 89, 14, 90); s.place("S1", "SW_Button", 94, 14, {"1": "BOOT", "2": "GND"}, quiet="1", val="BOOT")
s.text("USB: programming and logs", 64, 24)
J = {k: "GND" for k in ("A1", "A12", "B1", "B12", "SH")}; J.update({k: "VBUS" for k in ("A4", "A9", "B4", "B9")}); J.update(A5="CC1", B5="CC2", A6="USBC_DP", B6="USBC_DP", A7="USBC_DN", B7="USBC_DN", A8="", B8="")
s.place("J5", "USB_C", 70, 38, J, tpos=((-4, -8.8), (-4, -8)))
two(s, "R_0805", 84, 34, "CC1", "GND", "5.1k"); two(s, "R_0805", 91, 34, "CC2", "GND", "5.1k")
s.place("D6", "USBLC6-2SC6", 90, 44, {"1": "USBC_DP", "6": "USB_DP", "3": "USBC_DN", "4": "USB_DN", "2": "GND", "5": "VBUS"}, tpos=((3, -3), (3, -2.1)))
s.text("STATUS LIGHT", 4, 48)
s.place("LED1", "GL5050RGB01-A", 26, 56, {"4": "RGB_RA", "6": "RGB_GA", "2": "RGB_BA", "3": "GND", "5": "GND", "1": "GND"}, quiet="462135", tpos=((-2, -3.8), (-2, -2.9)))
for (net, a, v), y in zip((("RGB_R", "RGB_RA", "470"), ("RGB_G", "RGB_GA", "150"), ("RGB_B", "RGB_BA", "150")), (52, 56, 60)):
    two(s, "R_0805", 13, y, net, a, v, rot=90, q="2")
s.wire((14.5, 52), (18, 52), (18, 55), (23, 55)); s.wire((14.5, 56), (23, 56)); s.wire((14.5, 60), (18, 60), (18, 57), (23, 57))
s.wire((29, 55), (31, 55), (31, 58)); s.wire((29, 56), (31, 56)); s.wire((29, 57), (31, 57)); s.pw("GND", 31, 58)
s.text("Green and blue have little headroom at 3.3 V: check brightness", 6, 64, 1.5, False)
for i, n in enumerate(("UART_TX", "UART_RX", "HEARTBEAT")): tp(s, n, 48+9*i, 54)

# ================================================================ CAN
s = Sheet(pr, "can", "CAN", "A4")
s.text("CAN TRUNK: surge clamps at the connector, termination only on the last box.", 4, 4)
s.place("U4", "TCAN3414DR", 28, 22, {"1": "CAN_TX", "4": "CAN_RX", "8": "GND", "5": "GND", "3": "+3V3", "2": "GND", "7": "CANH", "6": "CANL"}, quiet=("7", "6", "8", "5"), tpos=((2.5, -5.6), (2.5, -4.7)))
s.wire((24, 23), (22, 23), (22, 26)); s.wire((24, 24), (22, 24)); s.pw("GND", 22, 26)
s.wire((32, 21), (62, 21)); s.wire((32, 23), (62, 23)); s.label("CANH", 62, 21, 0); s.label("CANL", 62, 23, 0)
s.place("JP1", "Jumper_120R", 40, 16, {"1": "CANH", "2": "TERM"}, quiet="12", tpos=((-2, -2.6), (-2, -1.7))); s.wire((38, 16), (37, 16), (37, 21))
two(s, "R_1206", 46, 18.5, "TERM", "CANL", "120 0.25W", ref="R1", q="12"); s.wire((42, 16), (46, 16), (46, 17)); s.wire((46, 20), (46, 23))
two(s, "SMBJ33CA", 51, 26, "CANH", "GND", ref="D5", rot=270, q="1"); s.wire((51, 21), (51, 24.5)); two(s, "SMBJ33CA", 57, 26, "CANL", "GND", ref="D9", rot=270, q="1"); s.wire((57, 23), (57, 24.5))
two(s, "C_10u", 10, 14, "+3V3", "GND", "10u"); two(s, "C_0805", 17, 14, "+3V3", "GND", "100n")
s.text("CAN LIGHT: on while anyone is talking", 4, 38)
s.place("Q6", "MMBT5401", 18, 48, {"1": "CANLED_B", "2": "+3V3", "3": "CANLED_C"}, mir="x", quiet="13"); two(s, "R_0805", 12.5, 48, "CAN_RX", "CANLED_B", "10k", rot=90, q="2"); s.wire((14, 48), (16, 48))
two(s, "R_0805", 19, 52.5, "CANLED_C", "CANLED_A", "1k", q="12"); s.wire((19, 50), (19, 51)); s.place(nx("LED"), "LED_YG", 19, 56, {"2": "CANLED_A", "1": "GND"}, rot=90, quiet="2", val="CAN"); s.wire((19, 54), (19, 54.5))
n_ref["Q"] = 6

# ================================================================ outputs
s = Sheet(pr, "outputs", "Outputs", "A3")
s.text("MASTER SWITCH: on only while the watchdog sees the heartbeat. Feeds all four outputs.", 4, 4)
ox, oy = 14, 12
s.pw("+24V", ox, oy-1); s.wire((ox, oy-1), (ox, oy+1.5)); s.wire((ox, oy), (ox+6, oy), (ox+6, oy+.5))
s.place("Q1", "BCX53-16", ox+1, oy+3.5, {"3": "+24V", "1": "MASTER_B", "2": "MASTER"}, rot=180, quiet="312", tpos=((-7, -.6), (-7, .4)))
two(s, "R_0805", ox+6, oy+2, "+24V", "MASTER_B", "10k", q="12"); s.wire((ox+3, oy+3.5), (ox+6, oy+3.5), (ox+6, oy+4.5))
two(s, "R_3k3_1210", ox+6, oy+6, "MASTER_B", "MASTER_D", q="12"); s.wire((ox+6, oy+7.5), (ox+6, oy+9))
s.place(nx("Q"), "MMBT5551", ox+5, oy+11, {"1": "MASTER_DB", "3": "MASTER_D", "2": "GND"}, quiet="13")
two(s, "R_0805", ox-1.5, oy+11, "WD_OK", "MASTER_DB", "4.7k", rot=90, q="2"); s.wire((ox, oy+11), (ox+3, oy+11)); two(s, "R_0805", ox+1.5, oy+13.5, "MASTER_DB", "GND", "47k", q="1"); s.wire((ox+1.5, oy+11), (ox+1.5, oy+12))
s.wire((ox, oy+5.5), (ox, oy+7.5), (ox-3, oy+7.5)); s.label("MASTER", ox-3, oy+7.5, 180)
two(s, "R_0805", ox+16, oy+2, "MASTER", "MASTER_DIV", "100k", q="2"); two(s, "R_0805", ox+16, oy+6, "MASTER_DIV", "GND", "10k", q="1"); s.wire((ox+16, oy+3.5), (ox+16, oy+4.5)); s.wire((ox+16, oy+4), (ox+18.5, oy+4)); two(s, "R_0805", ox+20, oy+4, "MASTER_DIV", "MASTER_SENSE", "10k", ref="R93", rot=90, q="12"); s.wire((ox+21.5, oy+4), (ox+26, oy+4)); s.label("MASTER_SENSE", ox+26, oy+4, 0)
two(s, "C_0805", ox+24, oy+6, "MASTER_SENSE", "GND", "100n", q="1"); s.wire((ox+24, oy+4), (ox+24, oy+4.5))
s.text("R93 to R97 protect the processor if a 100k resistor shorts", ox+3, oy+19)
tp(s, "MASTER", ox+27, oy+10); tp(s, "WD_OK", ox+17, oy+12)
def channel(i, ox, oy):
    M, E, B, D, O = "MASTER", f"CH{i}_E", f"CH{i}_B", f"CH{i}_D", f"OUT{i}"
    s.text(f"OUTPUT {i}: 0.6 V across 33 ohm limits a short to about 20 mA", ox-10, oy-6)
    s.label(M, ox, oy-1, 90); s.wire((ox, oy-1), (ox, oy+.5)); s.wire((ox, oy), (ox+13, oy), (ox+13, oy+1.5)); s.wire((ox+4, oy), (ox+4, oy+1.5))
    two(s, "R_0805", ox, oy+2, M, E, "33", q="12"); s.wire((ox, oy+3.5), (ox+1, oy+3.5))
    s.place(nx("Q"), "MMBT5401", ox+3, oy+3.5, {"1": E, "2": M, "3": B}, mir="x", quiet="123")
    s.place(f"Q{i+1}", "BCX53-16", ox+1, oy+6.5, {"3": E, "1": B, "2": O}, rot=180, quiet="312", tpos=((-7.5, -.6), (-7.5, .4))); s.wire((ox, oy+3.5), (ox, oy+4.5)); s.wire((ox+3, oy+6.5), (ox+13, oy+6.5)); s.wire((ox+4, oy+5.5), (ox+4, oy+6.5))
    two(s, "R_0805", ox+13, oy+3, M, B, "10k", q="12"); s.wire((ox+13, oy+4.5), (ox+13, oy+7)); two(s, "R_0805", ox+13, oy+8.5, B, D, "10k", q="12"); s.wire((ox+13, oy+10), (ox+13, oy+11))
    s.place(nx("Q"), "MMBT5551", ox+12, oy+13, {"1": f"CH{i}_DB", "3": D, "2": "GND"}, quiet="13")
    two(s, "R_0805", ox+.5, oy+13, f"CMD{i}", f"CH{i}_DB", "4.7k", rot=90, q="2"); s.wire((ox+2, oy+13), (ox+10, oy+13)); two(s, "R_0805", ox+4, oy+15.5, f"CH{i}_DB", "GND", "47k", q="1"); s.wire((ox+4, oy+13), (ox+4, oy+14))
    s.wire((ox, oy+8.5), (ox, oy+10), (ox-3, oy+10)); s.label(O, ox-3, oy+10, 180)
    S, V = f"OUT{i}_SENSE", f"OUT{i}_DIV"
    two(s, "R_0805", ox+22, oy+3, O, V, "100k", q="2"); two(s, "R_0805", ox+22, oy+7, V, "GND", "10k", q="1"); s.wire((ox+22, oy+4.5), (ox+22, oy+5.5)); s.wire((ox+22, oy+5), (ox+24.5, oy+5)); two(s, "R_0805", ox+26, oy+5, V, S, "10k", ref=f"R{93+i}", rot=90, q="12"); s.wire((ox+27.5, oy+5), (ox+32, oy+5)); s.label(S, ox+32, oy+5, 0)
    two(s, "C_0805", ox+30, oy+7, S, "GND", "100n", q="1"); s.wire((ox+30, oy+5), (ox+30, oy+5.5))
    two(s, "R_0805", ox+40, oy+3, O, f"CH{i}_L", "22k", q="2"); s.place(nx("LED"), "LED_YG", ox+40, oy+6, {"2": f"CH{i}_L", "1": "GND"}, rot=90, quiet="2", val=f"OUT{i}")
for i, (x, y) in enumerate(((63, 12), (113, 12), (13, 46), (63, 46)), 1): channel(i, x, y)
s.text("TO THE INTERFACE RELAYS", 116, 40)
s.place("J2", "Phoenix_5", 128, 48, {"1": "OUT1", "2": "OUT2", "3": "OUT3", "4": "OUT4", "5": "GND"}, val="Outputs")

# ================================================================ watchdog
s = Sheet(pr, "watchdog", "Watchdog", "A4")
s.text("WATCHDOG: WD_OK stays high only while HEARTBEAT keeps changing. Times out in 25 to 87 ms.", 4, 4)
s.text("Either half timing out turns the outputs off, so one bad timing part cannot hold them on.", 4, 7, 1.5, False)
def half(ref, unit, x, y, ps, clr, q, C, a, b):
    A, B, CLR, QN, Q, CX, RC = ps
    s.place(ref, "74HC123D", x, y, {A: "GND", B: "HEARTBEAT_WD", CLR: clr, QN: "", Q: q, CX: a, RC: b}, unit=unit, quiet=(CX, RC, A, B) + ((CLR,) if clr == "WD_3V3" else ()), tpos=((-3, -4.7), (-3, -3.8)))
    s.wire((x-5, y-1), (x-14, y-1)); s.wire((x-5, y-2), (x-7, y-2), (x-7, y-4), (x-14, y-4))
    two(s, "C_1u_50V", x-14, y-2.5, b, a, ref=C, q="12"); two(s, "R_0805", x-14, y-6.5, "WD_3V3", b, "110k 1%", q="2"); s.wire((x-14, y-5), (x-14, y-4))
    s.wire((x-5, y+1), (x-14, y+1), (x-14, y+3)); s.pw("GND", x-14, y+3); s.wire((x-5, y+2), (x-7, y+2)); s.label("HEARTBEAT_WD", x-7, y+2, 180)
    if clr == "WD_3V3": s.wire((x, y+5), (x, y+6), (x+4, y+6)); s.label("WD_3V3", x+4, y+6, 0)
half("U5", 1, 26, 24, ("1", "2", "3", "4", "13", "14", "15"), "WD_3V3", "WD_FIRST", "C5", "WD_C1", "WD_RC1")
half("U5", 2, 66, 24, ("9", "10", "11", "12", "5", "6", "7"), "WD_FIRST", "WD_OK", "C6", "WD_C2", "WD_RC2")
s.place("U5", "74HC123D", 24, 48, {"16": "WD_3V3", "8": "GND"}, unit=3, tpos=((2.5, -.5), (2.5, .5))); two(s, "C_0805", 36, 48, "WD_3V3", "GND", "100n")
two(s, "R_0805", 46, 48, "HEARTBEAT_WD", "GND", "10k"); s.text("Holds the heartbeat low during reset", 34, 55, 1.5, False)
two(s, "R_0805", 60, 48, "+3V3", "WD_3V3", "220", ref="R92"); two(s, "BZT52C5V1", 70, 48, "WD_3V3", "GND", ref="D11", rot=270); flag(s, "WD_3V3", 24, 44); two(s, "R_0805", 84, 48, "HEARTBEAT", "HEARTBEAT_WD", "1k", ref="R98")
s.text("R92, D11 and R98 keep this chip alive if the 3.3 V supply fails high,", 56, 58, 1.5, False); s.text("so it still turns the outputs off when the processor dies.", 56, 60, 1.5, False)

# ================================================================ inputs
s = Sheet(pr, "inputs", "Inputs", "A3")
s.text("INPUTS: each contact connects J3 pin 1 to its input. IN1 to IN4 contactor feedback, IN5 to IN8 lid buttons.", 4, 4)
s.place("J3", "Phoenix_9", 24, 18, {"1": "WET_24V", **{str(k+1): f"IN{k}_WIRE" for k in range(1, 9)}}, val="Inputs", mir="y", tpos=((-2, -6.4), (-2, -5.5)))
two(s, "PTC_0A2", 42, 15, "+24V", "WET_24V", ref="F3")
s.text("Low at the processor means the contact is closed. About 10 ms of filtering.", 4, 28, 1.5, False)
def inp(i, x, y):
    X = f"IN{i}_RAW"; s.text(f"IN{i}: " + (f"contactor {i} feedback" if i < 5 else f"button {i-4}"), x-6, y-11, 1.8)
    two(s, "R_3k3_1210", x+2, y, f"IN{i}_WIRE", f"IN{i}_A", rot=90, q="2"); s.wire((x+3.5, y), (x+6, y))
    s.place(f"U{i+6}", "LTV-354T-A", x+9, y+1, {"1": f"IN{i}_A", "2": "GND", "3": "GND", "4": X}, quiet="14", tpos=((-2, -4), (-2, -3.1)))
    s.wire((x+12, y), (x+25.5, y)); two(s, "R_0805", x+15, y-2.5, "+3V3", X, "10k", q="2"); s.wire((x+15, y-1), (x+15, y))
    two(s, "R_0805", x+21, y-6, "+3V3", f"IN{i}_L", "2.2k", q="2"); s.place(nx("LED"), "LED_YG", x+21, y-2.5, {"2": f"IN{i}_L", "1": X}, rot=90, quiet="12", val=f"IN{i}"); s.wire((x+21, y-4.5), (x+21, y-4)); s.wire((x+21, y-1), (x+21, y))
    two(s, "R_0805", x+27, y, X, f"IN{i}", "10k", rot=90, q="12"); s.wire((x+28.5, y), (x+33, y)); s.label(f"IN{i}", x+33, y, 0); two(s, "C_0805", x+31, y+2.5, f"IN{i}", "GND", "1u", q="1"); s.wire((x+31, y), (x+31, y+1))
for k in range(8): inp(k+1, 12 + 50*(k % 3), 44 + 20*(k//3))

# ================================================================ address, display, metering
s = Sheet(pr, "lid", "Address, display and metering", "A4")
s.text("ADDRESS: on its own wires, so a bad lid cable cannot affect it.", 4, 4)
s.place("U6", "MCP23008-E_SO", 30, 18, {"1": "BRD_SCL", "2": "BRD_SDA", "3": "GND", "4": "GND", "5": "GND", "6": "+3V3", "7": "", "8": "", "9": "GND", "18": "+3V3", "10": "ADDR0", "11": "ADDR1", "12": "ADDR2", "13": "ADDR3", "14": "CHAN_ADD1", "15": "CHAN_ADD2", "16": "", "17": ""}, quiet=("3", "4", "5", "6"), tpos=((2, -7.6), (2, -6.7)))
s.wire((25, 20), (22, 20), (22, 24)); s.wire((25, 21), (22, 21)); s.wire((25, 22), (22, 22)); s.pw("GND", 22, 24); s.wire((25, 14), (22, 14), (22, 13)); s.pw("+3V3", 22, 13)
s.text("I2C address 0x20", 32, 26, 1.5, False)
s.place("SW1", "SW_Address", 52, 16, {"1": "ADDR0", "2": "ADDR1", "3": "ADDR2", "4": "ADDR3", "5": "GND", "6": "GND", "7": "GND", "8": "GND"}, quiet="5678")
s.wire((55, 14), (57, 14), (57, 19)); [s.wire((55, y), (57, y)) for y in (15, 16, 17)]; s.pw("GND", 57, 19)
s.text("Uses the expander's own pull-ups", 46, 22, 1.5, False)
s.place("JP2", "Jumper_Channels", 52, 27, {"1": "CHAN_ADD1", "3": "CHAN_ADD2", "2": "GND", "4": "GND"}, quiet="24", tpos=((-1, -2), (-1, -1.1)))
[s.wire((55, y), (57, y)) for y in (27, 28)]; s.wire((57, 27), (57, 30)); s.pw("GND", 57, 30)
s.text("Channels in use = 1, plus 1 and plus 2 for the caps fitted", 60, 28, 1.5, False)
two(s, "C_0805", 10, 16, "+3V3", "GND", "100n"); two(s, "R_0805", 68, 16, "+3V3", "BRD_SDA", "4.7k"); two(s, "R_0805", 76, 16, "+3V3", "BRD_SCL", "4.7k")
s.text("DISPLAY AND METERING: share one protected supply and one pair of wires.", 4, 34)
two(s, "PTC_0A2", 10, 44, "+3V3", "LID_3V3", ref="F4"); two(s, "C_0805", 18, 44, "LID_3V3", "GND", "100n"); two(s, "R_0805", 26, 44, "+3V3", "LID_SDA", "4.7k"); two(s, "R_0805", 34, 44, "+3V3", "LID_SCL", "4.7k")
s.place("D10", "USBLC6-2SC6", 48, 44, {"1": "LID_SDA", "6": "LID_SDA", "3": "LID_SCL", "4": "LID_SCL", "2": "GND", "5": "+3V3"}, tpos=((3, -3), (3, -2.1)))
s.place("J4", "KK_4", 68, 44, {"1": "LID_3V3", "2": "GND", "3": "LID_SDA", "4": "LID_SCL"}, val="Display", tpos=((-1, -3), (-1, -2.1)), quiet="2"); s.wire((66, 44), (60, 44), (60, 48)); s.pw("GND", 60, 48)
s.place("J6", "KK_4", 88, 44, {"1": "LID_3V3", "2": "GND", "3": "LID_SDA", "4": "LID_SCL"}, val="Metering", tpos=((-1, -3), (-1, -2.1)), quiet="2"); s.wire((86, 44), (80, 44), (80, 48)); s.pw("GND", 80, 48)

for n, src in FPD.items(): shutil.copy(src, f"LS-parts.pretty/{n}.kicad_mod")
# no solder paste under the ESP32's hidden pad, so the module can be replaced with an iron
f = "LS-parts.pretty/ESP32-S3-WROOM-1.kicad_mod"; t = open(f).read(); i = 0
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
    q = re.search(r'"Footprint" "LS-parts:([^"]*)"', b)
    if not q: continue
    pads = set(re.findall(r'\(pad "([^"]+)"', open(f"LS-parts.pretty/{q[1]}.kicad_mod").read())); ps = {k for u in pins(b).values() for k in u}
    if ps - pads or (pads - ps): print("PIN AND PAD MISMATCH", n, "no pad:", sorted(ps-pads), "no pin:", sorted(pads-ps))
open("LS-parts.pretty/DIN_Clip_Hole_4.3mm.kicad_mod", "w").write('''(footprint "DIN_Clip_Hole_4.3mm"
\t(version 20240108) (generator "make_schematic") (layer "F.Cu")
\t(descr "Screw hole for Hammond 1427DINCLIP, #6 pan head screw")
\t(property "Reference" "H**" (at 0 -4.6 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
\t(property "Value" "DIN clip screw" (at 0 4.6 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
\t(attr exclude_from_pos_files exclude_from_bom)
\t(fp_circle (center 0 0) (end 3.5 0) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))
\t(fp_circle (center 0 0) (end 3.7 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))
\t(fp_circle (center 0 0) (end 3.7 0) (stroke (width 0.05) (type solid)) (fill no) (layer "B.CrtYd"))
\t(pad "" np_thru_hole circle (at 0 0) (size 4.3 4.3) (drill 4.3) (layers "*.Cu" "*.Mask"))
)
''')
import make_3d; make_3d.apply()
write(pr, "Load Shedder remote unit: control board")
if not os.path.exists("LS-RU-CTRL.kicad_pro"): open("LS-RU-CTRL.kicad_pro", "w").write('{"meta": {"filename": "LS-RU-CTRL.kicad_pro", "version": 1}}\n')

# ---------------------------------------------------------------- check KiCad reads the same circuit that was intended
import subprocess, tempfile
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
with tempfile.TemporaryDirectory() as d:
    r = subprocess.run([CLI, "sch", "export", "netlist", "-o", d+"/n.net", "LS-RU-CTRL.kicad_sch"], capture_output=True, text=True)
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
W, G = groups({k: v for k, v in want.items() if v}), groups({k: v for k, v in got.items() if not v.startswith("unconnected")})
bad = [(n, sorted(p)) for n, p in W.items() if p not in G.values()] + [(n, sorted(p)) for n, p in G.items() if p not in W.values()]
bad += [(n, m) for n, p in W.items() for m, q in G.items() if p == q and n != m and not m.startswith("Net-")]
print(f"{len({k[0] for k in want})} parts, {len(want)} pins, {len(set(filter(None, want.values())))} nets, {len(bad)} connections differ from what was intended")
for b in bad[:20]: print("  ", b)
one = [n for n in set(filter(None, want.values())) if sum(v == n for v in want.values()) < 2]; print("nets with only one pin:", one)
sys.exit(bool(bad or one))
