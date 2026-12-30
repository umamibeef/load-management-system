"""Places every part on the board at its real size, for the 3D view and as a start for the layout. No tracks.

Run with KiCad's own Python:
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 make_board.py
Overwrites LS-RU-CTRL.kicad_pcb, so stop running it once the board is being laid out by hand.
"""
import os, re, subprocess, sys, tempfile
import pcbnew
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"; OUT = "LS-RU-CTRL.kicad_pcb"
X0, Y0 = 8.1, 3.6
import route_board as rb
W, H, TOP, S, PLUG = rb.W, rb.H, -5, rb.S, rb.PLUG   # S: top of the channel rows. PLUG: top of the channel plugs
net = os.path.join(tempfile.mkdtemp(), "n.net"); subprocess.run([CLI, "sch", "export", "netlist", "-o", net, "LS-RU-CTRL.kicad_sch"], check=True, capture_output=True)
t = open(net).read(); head, nets = t.split("(nets", 1)
C = {}
for b in re.split(r'\(comp\s+\(ref ', head)[1:]:
    r = re.match(r'"([^"]+)"\)\s+\(value "([^"]*)"\)\s+\(footprint "LS-parts:([^"]*)"', b); path = re.search(r'\(sheetpath.*?\(tstamps "([^"]*)"', b, re.S)[1]
    C[r[1]] = (r[2], r[3], path + re.findall(r'\(tstamps "([^"]*)"\)', b)[-1])
bd = pcbnew.NewBoard(OUT); mm = pcbnew.FromMM; F = {}
for ref, (val, fp, path) in C.items():
    f = pcbnew.FootprintLoad("LS-parts.pretty", fp); f.SetFPID(pcbnew.LIB_ID("LS-parts", fp)); f.SetReference(ref); f.SetValue(val); f.SetPath(pcbnew.KIID_PATH(path)); bd.Add(f); F[ref] = f
for b in re.split(r'\(net\s+\(code ', nets)[1:]:
    n = pcbnew.NETINFO_ITEM(bd, re.search(r'\(name "([^"]*)"', b)[1]); bd.Add(n)
    for r, p in re.findall(r'\(ref "([^"]+)"\)\s+\(pin "([^"]+)"', b):
        for pad in F[r].Pads():
            if pad.GetNumber() == p: pad.SetNet(n)
taken = {}
def box(f):
    f.BuildCourtyardCaches(); b = f.GetCourtyard(pcbnew.F_CrtYd).BBox(); return (b.GetX()/1e6, b.GetY()/1e6, b.GetWidth()/1e6, b.GetHeight()/1e6)
def put(ref, x, y, rot=0):
    """top left corner of the part's outline at x, y"""
    f = F[ref]; f.SetPosition(pcbnew.VECTOR2I(0, 0)); f.SetOrientationDegrees(rot); a, b, w, h = box(f)
    f.SetPosition(pcbnew.VECTOR2I(mm(x-a), mm(y-b))); taken[ref] = (x, y, w, h)
def free(x, y, w, h): return all(x >= a+c or a >= x+w or y >= b+d or b >= y+h for a, b, c, d in taken.values())
def line(refs, x, y, dx=0, dy=0, rot=0):
    """several parts in a straight row or column, dx or dy apart"""
    for k, r in enumerate(refs.split()): put(r, x+k*dx, y+k*dy, rot)
# ---- the grid. Bottom edge: one plug per channel, with that channel's parts straight above it. Top edge: trunk, buttons, display, metering, USB
XR = 37.1; CH0, CHP = rb.CH[0], rb.CHP   # left end of the first channel plug, and the distance to the next
EDGE = TOP+Y0
put("J1", 5, EDGE, 180); put("J3", 27.3, EDGE); put("J4", 41.8, EDGE); put("J6", 53.9, TOP, 180)
for i in range(4):
    x = CH0 + CHP*i; d = x+1.5; r = 21 + 8*i; q = 56 + 4*i; f = x+13.7   # d: left side of the output driver. f: the middle of the feedback parts, which stand beside it
    small = [f"R{r+k}" for k in range(7)] + [f"C{17+i}", f"R{94+i}", f"R{r+7}"]
    for k, p in enumerate(small): put(p, d + 2.05*(k % 5), S + (4.7 if k < 5 else 0), 270 if k in (0, 1, 3, 9) else 90)   # measuring parts on top, the driver's own resistors next to its transistors
    put(f"Q{8+2*i}", d, S+9.3); put(f"Q{9+2*i}", d, S+12.95); put(f"LED{4+i}", d+6.2, S+9.5, 90); put(f"Q{i+2}", d, S+16.7, 270)
    line(f"LED{8+i} R{q+2} C{22+i} R{q+3} R{q+1}", f-1.9, S+.9, dy=2.3); put(f"U{7+i}", f-2.1, S+12.6, 90); put(f"R{q}", f-1.2, S+21.6, 90)
    put(f"J{11+i}", x, PLUG)
# the four button inputs, upside down, because their wires come from the top
for i in range(4):
    x = X0 + 4.61*i; q = 72 + 4*i
    put(f"R{q}", x+.47, 41.5, 270); put(f"U{11+i}", x, 46.6, 270); put(f"R{q+1}", x+.2, 55.9, 90); put(f"R{q+3}", x+2.25, 55.9, 90); put(f"R{q+2}", x+.2, 60.3); put(f"LED{12+i}", x+.2, 62.45); put(f"C{26+i}", 51.4 - 2.05*i, 46.3, 90)
# trunk power and CAN: one block, drawn with the trunk plug at the bottom and then turned half way round, so it hangs from the top edge
def turned(ref, x, y, rot=0): put(ref, 0, 0, rot); _, _, w, h = taken[ref]; put(ref, rb.TX-x-w, rb.TY-y-h, rot+180)
for ref, *a in (("F1", 8.1, 84.8, 90), ("D2", 8.1, 74.4, 90), ("D1", 14.4, 74.4, 90), ("C1", 18.1, 75.2), ("D3", 26.9, 74.4, 270), ("C8", 30.9, 75.4), ("F2", 8.1, 62.2), ("D4", 8.1, 66.5, 180), ("C3", 8.1, 70.5), ("R4", 15.2, 70.3, 90),
                ("D7", 19, 62.3, 90), ("C4", 22, 62.1, 90), ("C7", 25.7, 62.1, 90), ("L1", 29.5, 62.1, 90), ("C10", 24, 67.8), ("U2", 23.4, 70.2), ("R2", 19, 68.8), ("R3", 19, 72), ("C9", 29.3, 69, 90), ("C2", 31.8, 68.4, 90),
                ("D5", 14.3, 91.7), ("D9", 24, 91.7), ("JP1", 14.3, 87.1, 90), ("R1", 14.9, 84.75), ("U4", 21.4, 85.4), ("C14", 30.9, 78.6, 90), ("C15", 29.2, 85.9)): turned(ref, *a)
# master switch, and the fuse that feeds the contacts
put("Q1", 28.2, 48.2, 90); put("R16", 33.5, 48.2); put("Q7", 33.5, 51.7); put("F3", 28.5, 42, 180)
for k, q in enumerate("R15 R17 R18 R19 R20 R93 C16".split()): put(q, 39 + 2.05*k, 51.3, 90)
# processor. Antenna to the right, over the cut-out corner, so wireless can work
put("U1", 57.3, 11.4, 270); put("C12", 74.62, 7.17, 90); put("C11", 71.25, 6.03, 90); put("C13", 69.1, 7.17, 90); put("R6", 67.0, 7.26, 270)   # one row against its pins, the 3.3 V capacitors over the power pins
# two columns: power and CAN lights and the bus pull-ups, then the watchdog and its timing parts
put("D10", XR, 10.7); put("F4", 44.2, 10.6)
line("LED2 LED3 R90", XR, 15.4, dy=2.2); line("R5 C31 R91", 44.2, 15.4, dy=2.2)
line("R53 R54 R55 R98", XR, 23, dy=2.4); line("C5 C6 C21 R92", 44.2, 22.8, dy=2.4); put("D11", 49.6, 26, 90)
put("U5", XR, 33.6); put("Q6", 45.6, 34.6); line("R13 R14", 45.6, 38.8, dy=2.2)
# what a person looks at and presses, in one row beside the test header. The light's three resistors and the BOOT pull-up stand between the processor and the light
def centre(ref, x, y, rot=0): put(ref, 0, 0, rot); _, _, w, h = taken[ref]; put(ref, x-w/2, y-h/2, rot)
S1X, S2X, LX1 = 67.3, 74.35, 60.8; ROW = 43.6
centre("LED1", LX1, ROW, 90); centre("S1", S1X, ROW, 90); centre("S2", S2X, ROW, 90)
for k, q in enumerate("R10 R11 R12 R7".split()): put(q, 57.7 + 2.05*k, 32.2, 90)
# USB faces right at the top right corner. Its drawing puts the board edge 6.1 mm in front of the pins. Its protection parts are right behind it
f = F["J5"]; f.SetOrientationDegrees(90); f.SetPosition(pcbnew.VECTOR2I(mm(W-8.1-6.1), mm(.7+2.975))); taken["J5"] = box(f)
for d in list(f.GraphicalItems()):
    if d.GetLayer() == pcbnew.F_SilkS and d.GetBoundingBox().GetRight() > mm(W-8.6): f.Delete(d)   # no printing over the edge
put("D8", 65.6, -4.4); put("D6", 65.6, -.9, 180); put("R8", 65, 7.26, 90); put("R9", 63, 7.26, 90)
put("J7", 53.85, 31.1); F["J7"].SetDNP(True)   # test header, left empty
HC = 50.6   # middle of the clips
# two Hammond 1427DINCLIP clips on the back, one at each side: holes 29.75 mm apart, 4.3 mm for the #6 screws and the clip's tolerance
for k, (x, y) in enumerate((x, HC + d) for x in (4.3, W-4.3) for d in (-14.875, 14.875)):
    f = pcbnew.FootprintLoad("LS-parts.pretty", "DIN_Clip_Hole_4.3mm"); f.SetFPID(pcbnew.LIB_ID("LS-parts", "DIN_Clip_Hole_4.3mm")); f.SetReference(f"H{k+1}"); f.SetValue("DIN clip screw")
    f.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES); f.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y))); f.Reference().SetVisible(False); bd.Add(f); taken[f"H{k+1}"] = (x-3.1, y-3.1, 6.2, 6.2)   # roughly the round keep-clear area; the design rule check tests the exact circle
# from Hammond's drawing: the clip is 10 mm wide, its body runs from 5.85 mm above the top hole to 4.5 mm below the bottom one, and its spring tab ends 11.15 mm above the top hole
HT, HB = HC - 14.875, HC + 14.875; CLIPS = [(c-5, HT-5.85, c+5, HB+4.5) for c in (4.3, W-4.3)]
for f in bd.GetFootprints():
    for q in f.Pads():
        b = q.GetBoundingBox(); b = (b.GetLeft()/1e6, b.GetTop()/1e6, b.GetRight()/1e6, b.GetBottom()/1e6)
        if q.GetDrillSize().x and f.GetReference()[0] != "H" and any(b[0] < c[2]+.4 and b[2] > c[0]-.4 and b[1] < c[3]+.4 and b[3] > c[1]-.4 for c in CLIPS): print("solder joint under a DIN clip:", f.GetReference(), q.GetNumber())
for r in F:
    if r not in taken: print("NOT PLACED", r)
for r, (x, y, w, h) in taken.items():
    if x < .4 or y < TOP+.4 or (x+w > W-.4 and r != "U1") or y+h > H-.4: r not in ("J5", "J6") and print("too near the board edge:", r, round(x, 2), round(y, 2), round(x+w, 2), round(y+h, 2))
L = list(taken.items())
for i, (r, (x, y, w, h)) in enumerate(L):
    for s, (a, b, c, d) in L[i+1:]:
        if x+.02 < a+c and a+.02 < x+w and y+.02 < b+d and b+.02 < y+h: print("overlap", r, s)
# outline: a plain rectangle with the top right corner cut away around the antenna. The inside corner is rounded for the cutter
CX, CY, CR = W-8.1, 31.6, 1.5
def edge(kind, *pts):
    e = pcbnew.PCB_SHAPE(bd, kind); q = [pcbnew.VECTOR2I(mm(x), mm(y)) for x, y in pts]; e.SetLayer(pcbnew.Edge_Cuts); e.SetWidth(mm(.1))
    if len(q) == 3: e.SetArcGeometry(*q)
    else: e.SetStart(q[0]); e.SetEnd(q[1])
    bd.Add(e)
k = CR*(1-2**-.5); P = [(CX+CR, CY), (W, CY), (W, H), (0, H), (0, TOP), (CX, TOP), (CX, CY-CR)]
for a, b in zip(P, P[1:]): edge(pcbnew.SHAPE_T_SEGMENT, a, b)
edge(pcbnew.SHAPE_T_ARC, (CX, CY-CR), (CX+k, CY-k), (CX+CR, CY))
for r, (x, y, w, h) in taken.items():
    if r not in ("U1", "J5") and x+w > CX-.4 and y < CY+.4: print("in the cut-out corner:", r)
# ---- printing on the board: first the words a person needs, then every part's name wherever it fits
def rect(o):
    b = o.GetBoundingBox(); return (b.GetLeft()/1e6, b.GetTop()/1e6, b.GetRight()/1e6, b.GetBottom()/1e6)
def ink(t):
    b = t.GetEffectiveTextShape().BBox(); return (b.GetLeft()/1e6, b.GetTop()/1e6, b.GetRight()/1e6, b.GetBottom()/1e6)
for d in list(F["U1"].GraphicalItems()):   # the module's outline runs past the board's edge there
    if d.GetLayer() == pcbnew.F_SilkS and rect(d)[2] > CX-.2: F["U1"].Remove(d)
solid = []   # everything the printing has to miss: pads, bodies and the lines around parts
for f in bd.GetFootprints():
    if f.GetReference()[0] == "H": x, y, w, h = taken[f.GetReference()]; solid.append((x+.6, y+.6, x+w-.6, y+h-.6)); continue
    solid += [rect(p) for p in f.Pads()]
    g = [rect(d) for d in f.GraphicalItems() if d.GetLayer() == pcbnew.F_Fab and d.GetClass() != "PCB_TEXT"]
    if g: solid.append((min(a[0] for a in g), min(a[1] for a in g), max(a[2] for a in g), max(a[3] for a in g)))
    solid += [rect(d) for d in f.GraphicalItems() if d.GetLayer() == pcbnew.F_SilkS and d.GetClass() != "PCB_TEXT"]
def clear(b, m=.08): return b[0] > .4 and b[1] > TOP+.3 and b[2] < W-.4 and b[3] < H-.3 and not (b[2] > CX-.3 and b[1] < CY+.3) and all(b[2]+m <= a[0] or a[2]+m <= b[0] or b[3]+m <= a[1] or a[3]+m <= b[1] for a in solid)
def style(t, x, y, size, rot):
    t.SetLayer(pcbnew.F_SilkS); t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(max(.15, size*.15)) if size > .8 else mm(.13)); t.SetTextAngleDegrees(rot)
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER); t.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
def word(txt, x, y, size=.8, rot=0, left=False, right=False):
    t = pcbnew.PCB_TEXT(bd); t.SetText(txt); style(t, x, y, size, rot)
    if left: t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    if right: t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    bd.Add(t); b = ink(t)
    if not clear(b, .03): print("printing touches something:", txt, [round(v, 1) for v in b])
    solid.append(b)
for x, y in ((.5, TOP+.5), (W-2.1, CY+.5)):   # a white band down each side
    b = pcbnew.PCB_SHAPE(bd, pcbnew.SHAPE_T_RECT); b.SetStart(pcbnew.VECTOR2I(mm(x), mm(y))); b.SetEnd(pcbnew.VECTOR2I(mm(x+1.6), mm(H-.5))); b.SetLayer(pcbnew.F_SilkS); b.SetWidth(0); b.SetFilled(True); bd.Add(b)
    solid.append((x, y, x+1.6, H-.5))
def pin(ref, n):
    p = next(p for p in F[ref].Pads() if p.GetNumber() == str(n)).GetPosition(); return p.x/1e6, p.y/1e6
def mid(ref): x, y, w, h = taken[ref]; return x+w/2, y+h/2
# every header has one row of words: the names of the pins people wire by hand, with the header's own name turned sideways beside it
for ref, title, names in (("J1", "J1 TRUNK", "SHLD +24V GND CANH CANL"), ("J3", "J3 BUTTONS", "COM B1 B2 B3 B4"), ("J4", "J4 DISPLAY", "")):
    for k, n in enumerate(names.split()): word(n, pin(ref, k+1)[0], TOP+2.7 if ref == "J1" else EDGE+7.6, .85)
    if ref == "J1": word(title, 3.7, pin(ref, 1)[1], 1, 90)
    else: word(title, mid(ref)[0], TOP+2.7, 1)
word("J6 METERING", mid("J6")[0], TOP+8.1, 1)   # J6 opens at the edge, so its name is below it
for i in range(4):
    for k, n in enumerate("OUT GND COM FB".split()): word(n, pin(f"J{11+i}", k+1)[0], PLUG+9.4, .85)
    word(f"CHANNEL {i+1}", pin(f"J{11+i}", 1)[0]-1.2, PLUG-1.35, 1.1, left=True)
# the board's own label: a bare copper frame joined to GND, the words lined up on the left inside it, and a white strip to write the box and serial number on
FX, FY, FW, FH = 55.6, 49.5, 27.6, 9.2   # middle of the copper line
def rectangle(x, y, w, h, layer, line, fill):
    b = pcbnew.PCB_SHAPE(bd, pcbnew.SHAPE_T_RECT); b.SetStart(pcbnew.VECTOR2I(mm(x), mm(y))); b.SetEnd(pcbnew.VECTOR2I(mm(x+w), mm(y+h))); b.SetLayer(layer); b.SetWidth(mm(line)); b.SetFilled(fill); bd.Add(b); return b
for x, y, w, h in ((FX-.3, FY-.3, FW+.6, .6), (FX-.3, FY+FH-.3, FW+.6, .6), (FX-.3, FY-.3, .6, FH+.6), (FX+FW-.3, FY-.3, .6, FH+.6)):   # four solid bars, because a drawn line has round corners
    bar = rectangle(x, y, w, h, pcbnew.F_Cu, 0, True); bar.SetHasSolderMask(True); bar.SetNet(bd.FindNet("GND"))
LX = FX+1.4
word("LOAD SHEDDER REMOTE UNIT", LX, FY+1.55, 1.12, left=True)
word("4-CHANNEL CONTROL BOARD", LX, FY+3.2, .92, left=True); word("REV A  24 V DC CLASS 2  1 A MAX", LX, FY+4.7, .92, left=True)
rectangle(LX, FY+5.75, FW-2.8, 2.5, pcbnew.F_SilkS, .1, True)
word("F1  1 A SLOW 125 V", 36.15, mid("F1")[1]+3, .9, 90);
word("USB", 68.3, 4.3, 1); [word(n, mid(q)[0], 37.4, .9) for q, n in (("LED1", "STATUS"), ("S1", "BOOT"), ("S2", "RESET"))]
word("PWR", 42.3, mid("LED2")[1], 1); word("CAN", 42.3, mid("LED3")[1], 1); word("TERM", rb.TX-17.2, rb.TY-84.25); word("U1", 61.2, 10.6, .9)
for i in range(4): word("OUT", mid(f"LED{4+i}")[0]+.1, S+14.4, .85)
for i in range(4): word("FB", mid(f"LED{8+i}")[0]+2.5, mid(f"LED{8+i}")[1], .85); word(f"B{i+1}", mid(f"LED{12+i}")[0], 65.2, .85)
for k, n in enumerate("3V3 TX RX BEAT GND MASTER".split()):   # lined up on the right, against the pins
    x, y = pin("J7", k+1); word(n, x-1.65, y, .8, right=True)
UP, DN, LF, RT, LV, RV = (0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0), (-1, 0, 90), (1, 0, 90)
SIDE = {}   # which side of the part its name goes, the same for every part in a group
SIDE.update({"U5": UP, "U2": RV})
PRINTED = "U2 U4 U5".split()   # only the main chips; every other part's name is in the KiCad files, not on the board
# back of the board: where the two DIN clips and the rail go, and which way up the clips are
def back(kind, line, *pts, fill=False):
    b = pcbnew.PCB_SHAPE(bd, kind); q = [pcbnew.VECTOR2I(mm(x), mm(y)) for x, y in pts]; b.SetLayer(pcbnew.B_SilkS); b.SetWidth(mm(line))
    if kind == pcbnew.SHAPE_T_POLY: b.SetPolyPoints(q)
    else: b.SetStart(q[0]); b.SetEnd(q[1])
    b.SetFilled(fill); bd.Add(b)
def dashes(*pts):
    for (x, y), (a, b) in zip(pts, pts[1:]):
        n = max(1, round((abs(a-x)+abs(b-y)+1)/2.5)); step = ((a-x)/n, (b-y)/n)
        for k in range(n):
            if any(p.GetDrillSize().x and abs(x+step[0]*(k+.3)-p.GetPosition().x/1e6) < 2.2 and abs(y+step[1]*(k+.3)-p.GetPosition().y/1e6) < 1.3 for p in bd.GetPads()): continue   # not over a through-hole pad
            back(pcbnew.SHAPE_T_SEGMENT, .2, (x+step[0]*k, y+step[1]*k), (x+step[0]*(k+.6), y+step[1]*(k+.6)))
def back_word(txt, x, y, size, rot=0):
    t = pcbnew.PCB_TEXT(bd); t.SetText(txt); style(t, x, y, size, rot); t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True); bd.Add(t)
SEG, HM = pcbnew.SHAPE_T_SEGMENT, (HT+HB)/2
for a, t, b, u in CLIPS:
    a, b = max(a, .5), min(b, W-.5); m = (4.3 if a < 9 else W-4.3)
    back(pcbnew.SHAPE_T_RECT, .2, (a, max(t, CY+.5) if a > 9 else t), (b, u))
    back_word("DIN CLIP", m, HM+4.6, 1.5, 90); back_word("TAB UP", m, HM-5, 1.2, 90)
    back(SEG, .3, (m+2.6, HM+2), (m+2.6, HM-8)); back(pcbnew.SHAPE_T_POLY, .1, (m+2.6, HM-10), (m+1.7, HM-7.8), (m+3.5, HM-7.8), fill=True)
dashes((.5, HT-5.85), (.5, HT-11.15), (9.3, HT-11.15), (9.3, HT-5.85)); back_word("TAB", 4.9, HT-8.5, 1.2)   # the right clip's tab is in the cut-out corner
for y in (HB+1.4, HB+1.4-35): dashes((9.8, y), (W-9.8, y))
back_word("35 mm DIN RAIL", W/2, HB-.5, 1.5)
missing = []
NAMED = "C1 D5 JP1 U1 J1 J3 J4 J5 J6 F1 S1 S2 LED1".split()
for r in sorted(F, key=lambda r: (r[0] not in "UQL", r)):
    t = F[r].Reference(); t.SetVisible(False)
    if r in NAMED or r[:2] == "LE" or r not in PRINTED: continue
    pads = [rect(p) for p in F[r].Pads()]; body = (min(p[0] for p in pads), min(p[1] for p in pads), max(p[2] for p in pads), max(p[3] for p in pads)); x, y, w, h = taken[r]; cx, cy = mid(r); done = False
    for size in ((1, .8)):
        for step in range(0, 14):
            d = step*.1
            for dx, dy, rot in ([SIDE[r]] if r in SIDE and step < 8 else []) + ([] if r in SIDE and step < 8 else [RT, UP, DN, RV, LV, LF]):
                style(t, 0, 0, size, rot); b = ink(t); tw, th = b[2]-b[0], b[3]-b[1]; ox, oy = (b[0]+b[2])/2, (b[1]+b[3])/2
                gx = (body[2] if dx > 0 else body[0]) + dx*(tw/2+.1+d) if dx else cx; gy = (body[3] if dy > 0 else body[1]) + dy*(th/2+.1+d) if dy else cy
                q = (gx-tw/2, gy-th/2, gx+tw/2, gy+th/2)
                if clear(q, .12): style(t, gx-ox, gy-oy, size, rot); solid.append(q); done = True; break
            if done: break
        if done: break
    t.SetVisible(done)
    if not done: missing.append(r)
print("no room for the names of:", *missing)
used = sum(w*h for _, _, w, h in taken.values()); print(f"{sum(r in taken for r in F)} of {len(F)} parts placed, {used/(W*(H-TOP)):.0%} of the board covered")
for r in ("R25", "S1"): [p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL) for p in F[r].Pads() if p.GetNumber() == "2"]   # tracks leave no room for two spokes at these GND pads
rb.apply(bd, auto="bare" not in sys.argv); none = rb.stitch(bd) if "bare" not in sys.argv else []; print("GND pads without their own via:", *none)
pcbnew.SaveBoard(OUT, bd)
bd = pcbnew.LoadBoard(OUT); isl = lambda m: [z.SetIslandRemovalMode(m) for z in bd.Zones() if not z.GetIsRuleArea()]; isl(pcbnew.ISLAND_REMOVAL_MODE_NEVER); pcbnew.ZONE_FILLER(bd).Fill(bd.Zones())
if "bare" not in sys.argv:
    import join_ground; clips = [pcbnew.BOX2I(rb.V((x, 29)), pcbnew.VECTOR2I(pcbnew.FromMM(9.9), pcbnew.FromMM(41.5))) for x in (0, W-9.9)]
    join_ground.join(bd, clips)
isl(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); pcbnew.ZONE_FILLER(bd).Fill(bd.Zones())
pcbnew.SaveBoard(OUT, bd)   # tracks and copper areas
# black solder mask, white printing
t = open(OUT).read(); assert t.count("\n\t(setup\n") == 1 and "(stackup" not in t
layer = lambda n, k, *a: f'\t\t\t(layer "{n}"\n\t\t\t\t(type "{k}")\n' + "".join(f"\t\t\t\t({x})\n" for x in a) + "\t\t\t)\n"
black = ('color "Black"', "thickness 0.01"); copper = ("thickness 0.035",)
stack = layer("F.SilkS", "Top Silk Screen", 'color "White"') + layer("F.Paste", "Top Solder Paste") + layer("F.Mask", "Top Solder Mask", *black) + layer("F.Cu", "copper", *copper) + layer("dielectric 1", "core", "thickness 1.51", 'material "FR4"', "epsilon_r 4.5", "loss_tangent 0.02") + layer("B.Cu", "copper", *copper) + layer("B.Mask", "Bottom Solder Mask", *black) + layer("B.Paste", "Bottom Solder Paste") + layer("B.SilkS", "Bottom Silk Screen", 'color "White"')
open(OUT, "w").write(t.replace("\n\t(setup\n", "\n\t(setup\n\t\t(stackup\n" + stack + '\t\t\t(copper_finish "None")\n\t\t\t(dielectric_constraints no)\n\t\t)\n'))
import json   # where the plugs go, in mm from the board's top left corner: middle of the pins, for the box drawings and the 3D view
json.dump({"size": [W, H-TOP], "rail": HB+1.4-17.5-TOP, "clips": HC-TOP, **{r: [[round(p.GetPosition().x/1e6, 2), round(p.GetPosition().y/1e6-TOP, 2)] for p in bd.FindFootprintByReference(r).Pads() if p.GetNumber().isdigit()] for r in "J1 J3 J4 J6 J11 J12 J13 J14".split()}}, open("connectors.json", "w"))
