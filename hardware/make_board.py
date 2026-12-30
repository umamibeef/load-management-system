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
def pack(refs, zone, up=False, gap=0):
    """first free spot for each part in turn, leaving gap mm around it"""
    x0, y0, x1, y1 = zone; S = .25
    for ref in refs.split():
        best = None
        for rot in (0, 90):
            F[ref].SetPosition(pcbnew.VECTOR2I(0, 0)); F[ref].SetOrientationDegrees(rot); w, h = (v + 2*gap for v in box(F[ref])[2:])
            for j in range(int((y1-y0-h)/S)+1):
                y = y1-h-j*S if up else y0+j*S
                x = next((x0+i*S for i in range(int((x1-x0-w)/S)+1) if free(x0+i*S, y, w, h)), None)
                if x is not None:
                    k = (j*S + h, x)
                    if best is None or k < best[0]: best = (k, x+gap, y+gap, rot)
                    break
        if not best: print("NO ROOM for", ref, "in", zone); continue
        put(ref, *best[1:])
# top and bottom edges
put("J2", 1, Y0, 180); put("J4", 23.6, Y0); put("J6", 35.6, Y0)
put("U1", W-26.7, 4.4, 270)   # antenna to the right, over the cut-out corner, so wireless can work
put("C12", 68.5, 2.1); put("C11", 63, .7); pack("C13 R6", (54, .7, 62.8, 4.3), gap=.1)
put("D10", 30.4, 9.9); put("F4", 36.4, 9.95)
# USB on the right edge for programming, its small parts beside it, the address switch below it lying sideways
put("J5", 73.9, 38.6, 90); put("D6", 68.3, 41); put("D8", 68.6, 45.1); put("R8", 69.4, 48.2); put("R9", 65.3, 48.2); put("SW1", 67.1, 50.8, 90)
put("J1", X0, 96.3); put("F3", 30.4, 98, 90); put("J3", 35.1, 96.3)
# four output channels side by side, then the master switch
for i in range(4):
    x = X0 + 6.8*i; r = 21 + 8*i; n = [f"R{r+k}" for k in range(8)]; q1, q2 = f"Q{8+2*i}", f"Q{9+2*i}"
    put(f"Q{i+2}", x+.8, 14, 90); put(q1, x+.6, 22.2); put(q2, x+.6, 26.4)
    small = [n[0], n[1], n[2], n[3], n[4], n[5], n[6], f"C{17+i}", n[7], f"LED{4+i}"]
    for k, s in enumerate(small[:9]): put(s, x+.2+2.12*(k % 3), 30.7+4.2*(k//3), 90)
    put(small[9], x+1.4, 43.4); put(f"R{94+i}", x+1.4, 45.6)
pack("Q1 R16 Q7 R15 R17 R18 R19 R20 R93 C16 TP8 TP9", (X0, 47.9, 35.2, 60), gap=.15)
# power: trunk comes up the left edge
put("F1", X0, 84.6, 90); put("D2", X0, 74.9, 90); put("D1", X0+5, 74.9, 90)
pack("C1 D3 C8 U2 C9 C2 C10 L1 C4 C7 R2 R3 D7 D4 C3 R4 F2 TP1 TP2 TP3 TP4", (X0, 50, 35.2, 79), up=True, gap=.1)
pack("D5 D9 R1 JP1 U4 C15 C14 Q6 R13 R14", (14, 70, 35.2, 96), up=True)
# inputs: one column each
for i in range(8):
    x = 35.6 + 4.55*i; r = 56 + 4*i; put(f"R{r}", x+.4, 91.1, 90); put(f"U{7+i}", x, 82, 90)
    for k, s in enumerate((f"R{r+1}", f"R{r+3}", f"C{22+i}", f"R{r+2}", f"LED{8+i}")): put(s, x+.2, 79.8-2.1*k)
# processor, USB, lights, buttons, address, watchdog
put("LED1", 37, 17); put("LED2", 44.8, 15, 90); put("LED3", 44.8, 19, 90)
put("S1", 36.3, 61.2); put("S2", 47.2, 61.2); put("U6", 53, 48.4); put("U5", 38, 36)
pack("R7 R10 R11 R12 R5", (48.4, 14, 53, 36), gap=.3); pack("C30 R88 R89 R90", (53.5, 40, 62.6, 48.2), gap=.3)
pack("R53 C5 R54 C6 R55 C21 C31 R91 R92 TP5 TP6 TP7", (36, 24, 53.5, 60), gap=.3)
# two Hammond 1427DINCLIP clips on the back, one at each side: holes 29.75 mm apart, 4.3 mm for the #6 screws and the clip's tolerance
for k, (x, y) in enumerate((x, H/2 - 2 + d) for x in (4.3, 66.5) for d in (-14.875, 14.875)):
    f = pcbnew.FootprintLoad("shedbox.pretty", "DIN_Clip_Hole_4.3mm"); f.SetFPID(pcbnew.LIB_ID("shedbox", "DIN_Clip_Hole_4.3mm")); f.SetReference(f"H{k+1}"); f.SetValue("DIN clip screw")
    f.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES); f.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y))); f.Reference().SetVisible(False); bd.Add(f); taken[f"H{k+1}"] = (x-3.7, y-3.7, 7.4, 7.4)
for r in F:
    if r not in taken: print("NOT PLACED", r)
for r, (x, y, w, h) in taken.items():
    if x < .4 or y < .4 or (x+w > W-.4 and r != "U1") or y+h > H-.4: print("too near the board edge:", r, round(x, 2), round(y, 2), round(x+w, 2), round(y+h, 2))
L = list(taken.items())
for i, (r, (x, y, w, h)) in enumerate(L):
    for s, (a, b, c, d) in L[i+1:]:
        if x+.02 < a+c and a+.02 < x+w and y+.02 < b+d and b+.02 < y+h: print("overlap", r, s)
# outline: a plain rectangle with the top right corner cut away around the antenna. The inside corner is rounded for the cutter
CX, CY, CR = W-6.1, 25.4, 1.5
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
used = sum(w*h for _, _, w, h in taken.values()); print(f"{sum(r in taken for r in F)} of {len(F)} parts placed, {used/(W*H):.0%} of the board covered")
pcbnew.SaveBoard(OUT, bd)
