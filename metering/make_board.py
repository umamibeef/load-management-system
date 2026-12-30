"""Builds the metering board: parts, printing, tracks and copper areas. Run with KiCad's own Python:
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 make_board.py
Overwrites LS-RU-METER.kicad_pcb. The tracks are in tracks.json; if parts move, route again (add the word bare to leave the tracks out)."""
import json, os, re, subprocess, sys, tempfile
import pcbnew
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"; OUT = "LS-RU-METER.kicad_pcb"
W, H = 46, 49.4                          # board size
XC = [W/2 + 8.4*(i-1.5) for i in range(4)]   # middle of each circuit's column
net = os.path.join(tempfile.mkdtemp(), "n.net"); subprocess.run([CLI, "sch", "export", "netlist", "-o", net, "LS-RU-METER.kicad_sch"], check=True, capture_output=True)
head, nets = open(net).read().split("(nets", 1); bd = pcbnew.NewBoard(OUT); mm = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y)); F = {}
for b in re.split(r'\(comp\s+\(ref ', head)[1:]:
    r = re.match(r'"([^"]+)"\)\s+\(value "([^"]*)"\)\s+\(footprint "LS-parts:([^"]*)"', b); path = re.search(r'\(sheetpath.*?\(tstamps "([^"]*)"', b, re.S)[1] + re.findall(r'\(tstamps "([^"]*)"\)', b)[-1]
    f = pcbnew.FootprintLoad("LS-parts.pretty", r[3]); f.SetFPID(pcbnew.LIB_ID("LS-parts", r[3])); f.SetReference(r[1]); f.SetValue(r[2]); f.SetPath(pcbnew.KIID_PATH(path)); m = re.search(r'\(field\s+\(name "MPN"\)\s+"([^"]*)"', b); m and (f.SetField("MPN", m[1]), f.GetField("MPN").SetVisible(False)); bd.Add(f); F[r[1]] = f; f.Reference().SetVisible(False)
for b in re.split(r'\(net\s+\(code ', nets)[1:]:
    n = pcbnew.NETINFO_ITEM(bd, re.search(r'\(name "([^"]*)"', b)[1]); bd.Add(n)
    for r, p in re.findall(r'\(ref "([^"]+)"\)\s+\(pin "([^"]+)"', b):
        for pad in F[r].Pads():
            if pad.GetNumber() == p: pad.SetNet(n)
taken = {}
def box(f): f.BuildCourtyardCaches(); b = f.GetCourtyard(pcbnew.F_CrtYd).BBox(); return b.GetX()/1e6, b.GetY()/1e6, b.GetWidth()/1e6, b.GetHeight()/1e6
def put(ref, x, y, rot=0):
    f = F[ref]; f.SetPosition(V(0, 0)); f.SetOrientationDegrees(rot); a, b, w, h = box(f); f.SetPosition(V(x-a, y-b)); taken[ref] = (x, y, w, h)
def taken_w(ref): F[ref].SetPosition(V(0, 0)); return box(F[ref])[2]
def mid(ref): x, y, w, h = taken[ref]; return x+w/2, y+h/2
def pin(ref, n): p = next(p for p in F[ref].Pads() if p.GetNumber() == str(n)).GetPosition(); return p.x/1e6, p.y/1e6
# the two sensor plugs, one above the other; the label and the controller plug line up with their edges
L0 = (W-taken_w("J2"))/2; R0 = W-L0; put("J3", L0, 4, 180); put("J2", L0, 37.4); put("J1", R0-11.25, 14.8)
# one column per circuit, all the same: chip, its dividers and filters. The three parts they share sit in the row above the chips
for i, x in enumerate(XC):
    n = i+1; put(f"C{n}3", x-3.87, 22.2); put(f"U{10+n}", x-3.9, 24.6)
    if i < 3: put(("C1", "R1", "R2")[i], x+.02, 22.2)
    for k, (a, b) in enumerate(((f"C{n}1", f"C{n}2"), (f"R{n}2", f"R{n}4"), (f"R{n}1", f"R{n}3"))): put(a, x-3.87, 30.4+2.2*k); put(b, x+.02, 30.4+2.2*k)
HOLES = [(x, y) for x in (3, W-3) for y in (3, H-3)]
for k, (x, y) in enumerate(HOLES):
    f = pcbnew.FootprintLoad("LS-parts.pretty", "MountingHole_3.2mm_M3"); f.SetFPID(pcbnew.LIB_ID("LS-parts", "MountingHole_3.2mm_M3")); f.SetReference(f"H{k+1}"); f.SetValue("M3 screw"); f.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES); f.SetPosition(V(x, y)); f.Reference().SetVisible(False); bd.Add(f)
for r in F:
    if r not in taken: print("NOT PLACED", r)
L = list(taken.items())
for i, (r, (x, y, w, h)) in enumerate(L):
    for s, (a, b, c, d) in L[i+1:]:
        if x+.02 < a+c and a+.02 < x+w and y+.02 < b+d and b+.02 < y+h: print("overlap", r, s)
P = [(0, 0), (W, 0), (W, H), (0, H), (0, 0)]
for a, b in zip(P, P[1:]): e = pcbnew.PCB_SHAPE(bd, pcbnew.SHAPE_T_SEGMENT); e.SetStart(V(*a)); e.SetEnd(V(*b)); e.SetLayer(pcbnew.Edge_Cuts); e.SetWidth(mm(.05)); bd.Add(e)
# ---- printing
def rect(x, y, w, h, layer, line=0, fill=True): b = pcbnew.PCB_SHAPE(bd, pcbnew.SHAPE_T_RECT); b.SetStart(V(x, y)); b.SetEnd(V(x+w, y+h)); b.SetLayer(layer); b.SetWidth(mm(line)); b.SetFilled(fill); bd.Add(b); return b
def word(t, x, y, size=.9, rot=0, left=False, layer=pcbnew.F_SilkS):
    o = pcbnew.PCB_TEXT(bd); o.SetText(t); o.SetLayer(layer); o.SetTextSize(V(size, size)); o.SetTextThickness(mm(max(.15, size*.15)) if size > .8 else mm(.13)); o.SetTextAngleDegrees(rot); o.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    o.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT if left else pcbnew.GR_TEXT_H_ALIGN_CENTER); o.SetPosition(V(x, y)); o.SetMirrored(layer == pcbnew.B_SilkS); bd.Add(o)
for k, t in enumerate(("3V3", "GND", "OUT", "IN")): word(t, pin("J1", k+1)[0], 13.7, .8)
for j, y1, y2 in (("J2", H-1.3, H-2.8), ("J3", 1.4, 2.9)):
    for k in range(4):
        a, c = (2*k+1, 2*k+2) if j == "J2" else (8-2*k, 7-2*k)
        word(f"{'CT' if j == 'J2' else 'VOLTS'} {k+1}", (pin(j, a)[0]+pin(j, c)[0])/2, y1, .9); word("+", pin(j, a)[0], y2, .9); word("-", pin(j, c)[0], y2, .9)
FX, FY, FW, FH = L0+.2, 13.2, 19.4, 8.3
for x, y, w, h in ((FX-.2, FY-.2, FW+.4, .4), (FX-.2, FY+FH-.2, FW+.4, .4), (FX-.2, FY-.2, .4, FH+.4), (FX+FW-.2, FY-.2, .4, FH+.4)): b = rect(x, y, w, h, pcbnew.F_Cu); b.SetHasSolderMask(True); b.SetNet(bd.FindNet("GND"))
word("LOAD SHEDDER", FX+.9, FY+1.5, 1.1, left=True); word("METERING BOARD  REV A", FX+.9, FY+3.3, .85, left=True); rect(FX+.9, FY+4.6, FW-1.8, 2.8, pcbnew.F_SilkS)
# ---- tracks and the GND areas, which fill both sides
if "bare" not in sys.argv and os.path.exists("tracks.json"):
    for t in json.load(open("tracks.json")):
        if len(t) == 5: v = pcbnew.PCB_VIA(bd); v.SetPosition(pcbnew.VECTOR2I(t[1], t[2])); v.SetWidth(t[3]); v.SetDrill(t[4])
        else: v = pcbnew.PCB_TRACK(bd); v.SetStart(pcbnew.VECTOR2I(t[1], t[2])); v.SetEnd(pcbnew.VECTOR2I(t[3], t[4])); v.SetWidth(t[5]); v.SetLayer(pcbnew.B_Cu if t[6] else pcbnew.F_Cu)
        v.SetNet(bd.FindNet(t[0])); bd.Add(v)
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(bd); z.SetLayer(layer); z.SetNet(bd.FindNet("GND")); o = z.Outline(); o.NewOutline()
    for x, y in ((.6, .6), (W-.6, .6), (W-.6, H-.6), (.6, H-.6)): o.Append(mm(x), mm(y))
    z.SetLocalClearance(mm(.25)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.4)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); bd.Add(z)
print(f"{len(taken)} of {len(F)} parts placed")
pcbnew.SaveBoard(OUT, bd); bd = pcbnew.LoadBoard(OUT); pcbnew.ZONE_FILLER(bd).Fill(bd.Zones()); pcbnew.SaveBoard(OUT, bd)
# black solder mask, white printing: the same layer stack as the control board
s = open("../hardware/LS-RU-CTRL.kicad_pcb").read(); a = s.index("\t\t(stackup\n"); stack = s[a:s.index("\n\t\t)\n", a)+5]
t = open(OUT).read(); open(OUT, "w").write(t.replace("\n\t(setup\n", "\n\t(setup\n" + stack, 1) if "(stackup" not in t else t)
