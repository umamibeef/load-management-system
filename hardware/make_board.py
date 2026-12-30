"""Places every part on the board at its real size, for the 3D view and as a start for the layout. No tracks.

Run with KiCad's own Python:
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 make_board.py
Overwrites shed-controller.kicad_pcb, so stop running it once the board is being laid out by hand.
"""
import os, re, subprocess, sys, tempfile
import pcbnew
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"; OUT = "shed-controller.kicad_pcb"
W, H = 80, 107.5; X0, X1, Y0, Y1 = 8.1, 71.9, 2.8, 104.7
net = os.path.join(tempfile.mkdtemp(), "n.net"); subprocess.run([CLI, "sch", "export", "netlist", "-o", net, "shed-controller.kicad_sch"], check=True, capture_output=True)
t = open(net).read(); head, nets = t.split("(nets", 1)
C = {}
for b in re.split(r'\(comp\s+\(ref ', head)[1:]:
    r = re.match(r'"([^"]+)"\)\s+\(value "([^"]*)"\)\s+\(footprint "shedbox:([^"]*)"', b); path = re.search(r'\(sheetpath.*?\(tstamps "([^"]*)"', b, re.S)[1]
    C[r[1]] = (r[2], r[3], path + re.findall(r'\(tstamps "([^"]*)"\)', b)[-1])
bd = pcbnew.NewBoard(OUT); mm = pcbnew.FromMM; F = {}
for ref, (val, fp, path) in C.items():
    f = pcbnew.FootprintLoad("shedbox.pretty", fp); f.SetFPID(pcbnew.LIB_ID("shedbox", fp)); f.SetReference(ref); f.SetValue(val); f.SetPath(pcbnew.KIID_PATH(path)); bd.Add(f); F[ref] = f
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
# top and bottom edges
put("J2", X0, Y0, 180); put("J4", 37.1, Y0); put("J6", 49.3, Y0)   # J2 sits over J1, and J4 starts where J3 does
put("U1", W-26.7, 11.4, 270)   # antenna to the right, over the cut-out corner, so wireless can work
put("C11", 68.4, .7); line("R6 C13 C12", 68.95, 4.5, dy=2.3)
put("D10", 37.1, 10.05); put("F4", 42.5, 9.9)
put("J1", X0, 96.3); put("F3", 30.4, 98, 90); put("J3", 37.1, 96.3)   # J3 and the input parts stay over 5 mm from the CAN parts
# four output channels side by side, then the master switch
for i in range(4):
    x = X0 + 6.8*i; r = 21 + 8*i; n = [f"R{r+k}" for k in range(8)]; q1, q2 = f"Q{8+2*i}", f"Q{9+2*i}"
    put(f"Q{i+2}", x+.8, 14, 90); put(q1, x+.6, 22.2); put(q2, x+.6, 26.4)
    small = [n[0], n[1], n[2], n[3], n[4], n[5], n[6], f"C{17+i}", n[7], f"LED{4+i}"]
    for k, s in enumerate(small[:9]): put(s, x+.2+2.12*(k % 3), 30.7+4.2*(k//3), 90)
    put(small[9], x+1.4, 43.4); put(f"R{94+i}", x+1.4, 45.6)
put("Q1", X0, 48.6); put("R16", 15.9, 48.6); put("Q7", 21.5, 48.6); line("R15 R18", 27.4, 48.6, dy=2.3); line("R17 R19", 31.4, 48.6, dy=2.3)
line("R20 R93 C16", X0, 54.3, dx=4.1); line("TP8 TP9", 22, 54, dx=3.3)
# power: trunk comes up the left edge, then right through the bulk capacitor and D3 to the converter. USB power joins from above
put("F1", X0, 84.6, 90); put("D2", X0, 74.9, 90); put("D1", X0+5, 74.9, 90); put("C8", 13.1, 72.6); put("C1", 17.3, 75.4)
put("D3", 26.1, 76.9, 180); put("C2", 29.7, 73.4); put("C9", 30.2, 71.2); put("U2", 23.8, 71.2); put("C10", 24.4, 69); line("R2 R3", 19.4, 70.8, dy=2.2)
put("L1", 29.5, 65.3, 90); put("C7", 29.8, 61.8); put("C4", 24.5, 61.8); put("D7", 24.7, 65.5); line("TP3 TP2 TP1 TP4", 22.6, 58.7, dx=3.2)
put("F2", X0, 58.7); put("C3", 15, 59); put("D4", X0, 63.2, 180); put("R4", 17.8, 64)
# CAN: clamps right behind J1, then the 120 ohm and its jumper, then the chip and its light
line("D5 D9", 14.3, 91.6, dx=9.7); put("JP1", 14.3, 87.8, 90); put("R1", 14.9, 85.2); put("U4", 21.6, 85.8)
put("C14", 25.9, 80.8); put("C15", 31.3, 81.4); put("Q6", 36.6, 63.2); line("R13 R14", 42.8, 64, dx=4.1)   # the CAN light driver, kept over 5 mm from the input wires
# inputs: one column each
for i in range(8):
    x = 37.6 + 4.55*i; r = 56 + 4*i; put(f"R{r}", x+.4, 91.1, 90); put(f"U{7+i}", x, 82, 90)
    for k, s in enumerate((f"R{r+1}", f"R{r+3}", f"C{22+i}", f"R{r+2}", f"LED{8+i}")): put(s, x+.2, 79.8-2.1*k)
# power and CAN lights, then the lid bus parts, in rows beside the processor
line("LED2 R5 LED3 R7", 36.6, 15.8, dx=4.1); line("R91 R92 C31", 36.6, 18.9, dx=4.1)
# watchdog and its two timing pairs, with the address chip under it
line("R53 R54", 36.6, 23, dy=2.6); line("C5 C6", 40.7, 22.8, dy=2.6); line("C21 R55", 46.1, 23, dy=2.6); line("TP7 TP5 TP6", 36.9, 28.6, dx=3.3)
put("U5", 37.65, 33); put("U6", 35.5, 47); line("C30 R88 R89 R90", 48.6, 48.6, dy=2.4)
# what a person looks at and presses, in one close column centred on COL: status light, BOOT, RESET, address switch
COL = 63
put("LED1", COL-3.55, 35.2); line("R10 R11 R12", 67.3, 35, dy=2.05)
# USB beside the status light, for programming only, with its small parts around it
put("J5", 48.2, 35.3); put("D6", 47.6, 31.4); put("D8", 53.1, 32); line("R8 R9", 48.6, 41.1, dx=4.2)
put("S1", COL-5.1, 41.5); put("S2", COL-5.1, 48.9); put("SW1", COL-6.2, 56.3, 90)
# two Hammond 1427DINCLIP clips on the back, one at each side: holes 29.75 mm apart, 4.3 mm for the #6 screws and the clip's tolerance
for k, (x, y) in enumerate((x, H/2 - .6 + d) for x in (4.3, W-4.3) for d in (-14.875, 14.875)):
    f = pcbnew.FootprintLoad("shedbox.pretty", "DIN_Clip_Hole_4.3mm"); f.SetFPID(pcbnew.LIB_ID("shedbox", "DIN_Clip_Hole_4.3mm")); f.SetReference(f"H{k+1}"); f.SetValue("DIN clip screw")
    f.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES); f.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y))); f.Reference().SetVisible(False); bd.Add(f); taken[f"H{k+1}"] = (x-3.1, y-3.1, 6.2, 6.2)   # roughly the round keep-clear area; the design rule check tests the exact circle
for r in F:
    if r not in taken: print("NOT PLACED", r)
for r, (x, y, w, h) in taken.items():
    if x < .4 or y < .4 or (x+w > W-.4 and r != "U1") or y+h > H-.4: print("too near the board edge:", r, round(x, 2), round(y, 2), round(x+w, 2), round(y+h, 2))
L = list(taken.items())
for i, (r, (x, y, w, h)) in enumerate(L):
    for s, (a, b, c, d) in L[i+1:]:
        if x+.02 < a+c and a+.02 < x+w and y+.02 < b+d and b+.02 < y+h: print("overlap", r, s)
# outline: a plain rectangle with the top right corner cut away around the antenna. The inside corner is rounded for the cutter
CX, CY, CR = W-6.1, 32.4, 1.5
def edge(kind, *pts):
    e = pcbnew.PCB_SHAPE(bd, kind); q = [pcbnew.VECTOR2I(mm(x), mm(y)) for x, y in pts]; e.SetLayer(pcbnew.Edge_Cuts); e.SetWidth(mm(.1))
    if len(q) == 3: e.SetArcGeometry(*q)
    else: e.SetStart(q[0]); e.SetEnd(q[1])
    bd.Add(e)
k = CR*(1-2**-.5); P = [(CX+CR, CY), (W, CY), (W, H), (0, H), (0, 0), (CX, 0), (CX, CY-CR)]
for a, b in zip(P, P[1:]): edge(pcbnew.SHAPE_T_SEGMENT, a, b)
edge(pcbnew.SHAPE_T_ARC, (CX, CY-CR), (CX+k, CY-k), (CX+CR, CY))
for r, (x, y, w, h) in taken.items():
    if r != "U1" and x+w > CX-.4 and y < CY+.4: print("in the cut-out corner:", r)
for f in F.values():   # small neat names; the outlines are too crowded for more
    f.Reference().SetVisible(f.GetReference()[0] in "JFSU" or f.GetReference() in ("SW1", "C1", "L1"))
for r, y in (("S1", 44.9), ("S2", 52.3)): F[r].Reference().SetPosition(pcbnew.VECTOR2I(mm(56), mm(y)))
F["J5"].Reference().SetPosition(pcbnew.VECTOR2I(mm(46.9), mm(38)))
used = sum(w*h for _, _, w, h in taken.values()); print(f"{sum(r in taken for r in F)} of {len(F)} parts placed, {used/(W*H):.0%} of the board covered")
pcbnew.SaveBoard(OUT, bd)
