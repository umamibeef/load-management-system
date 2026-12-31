"""Builds the switching module: parts, printing, tracks and copper areas. Run with KiCad's own Python:
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 make_board.py
Overwrites LMS-S.kicad_pcb. The tracks are in tracks.json; if parts move, route again (add the word bare to leave the tracks out)."""
import json, math, os, re, subprocess, sys, tempfile
import pcbnew
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CLI = os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"); OUT = "LMS-S.kicad_pcb"
W, H = 84.3, 51                          # board size
net = os.path.join(tempfile.mkdtemp(), "n.net"); subprocess.run([CLI, "sch", "export", "netlist", "-o", net, "LMS-S.kicad_sch"], check=True, capture_output=True)
head, nets = open(net).read().split("(nets", 1); head = head.split("(libparts")[0]; bd = pcbnew.NewBoard(OUT); mm = pcbnew.FromMM; V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y)); F = {}
for b in re.split(r'\(comp\s+\(ref ', head)[1:]:
    r = re.match(r'"([^"]+)"\)\s+\(value "([^"]*)"\)\s+\(footprint "LMS-parts:([^"]*)"', b); path = re.search(r'\(sheetpath.*?\(tstamps "([^"]*)"', b, re.S)[1] + re.findall(r'\(tstamps "([^"]*)"\)', b)[-1]
    f = pcbnew.FootprintLoad("LMS-parts.pretty", r[3]); f.SetFPID(pcbnew.LIB_ID("LMS-parts", r[3])); f.SetReference(r[1]); f.SetValue(r[2]); f.SetPath(pcbnew.KIID_PATH(path)); m = re.search(r'\(field\s+\(name "MPN"\)\s+"([^"]*)"', b); m and (f.SetField("MPN", m[1]), f.GetField("MPN").SetVisible(False)); bd.Add(f); F[r[1]] = f; f.Reference().SetVisible(False)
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
# The board stands on edge in a Phoenix Contact BC 17,8 case, its top edge at the case's front and the DIN rail under its bottom edge.
# Outline, terminal pins and rail pins are from the board drawing in the case's data sheet, 102981_en_05.
CX = W/2
def at(ref, x, y, rot=0): f = F[ref]; f.SetPosition(V(x, y)); f.SetOrientationDegrees(rot); taken[ref] = box(f)
def cen(ref, x, y, rot=0): put(ref, 0, 0, rot); w, h = taken[ref][2:]; put(ref, x-w/2, y-h/2, rot)
at("J1", CX-18.75, 20.35); at("J2", CX-28.8, 37.85); at("J3", CX+18.75, 20.35); at("J4", CX+28.8, 37.85)
f = F["J5"]; [g.SetLayer(pcbnew.F_Fab) for g in f.GraphicalItems() if g.GetLayer() == pcbnew.F_SilkS]     # its printing would run off the edge
for p in f.Pads(): p.GetNumber() in ("5", "6", "13", "14") and p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
f.SetOrientationDegrees(90); p1, p2, p3 = [next(p for p in f.Pads() if p.GetNumber() == n).GetPosition() for n in "123"]     # tips of the pins 2.1 mm above the board's bottom edge
flip = p2.y < p1.y; f.SetOrientationDegrees(270 if flip else 90); p1, p2, p17 = [next(p for p in f.Pads() if p.GetNumber() == n).GetPosition() for n in ("1", "2", "17")]
o = f.GetPosition(); f.SetPosition(pcbnew.VECTOR2I(mm(CX)-(p1.x+p17.x)//2+o.x, mm(H-2.1-10.04)-p2.y+o.y)); x0, y0, w0, h0 = box(f); taken["J5"] = (x0, y0, w0, h0)
# Everything that is free to move: place.cpp searched for the places with the shortest nets and the fewest crossings. See place_input.py
for r, (x, y, a) in json.load(open("placement.json")).items(): at(r, x, y, a)
# the lights along the front edge, and the output transistor in its cooling corner
for k in range(3): cen(f"LED{k+1}", 26+9*k, 2)
cen("Q1", 57.6, 5.4, 90)
# feedback: resistor and optocoupler beside the terminal, 5 mm from everything else
cen("U2", 64.7, 33, 180); cen("R23", 67, 40.6, 90)
for r in F:
    if r not in taken: print("NOT PLACED", r)
L = list(taken.items())
for i, (r, (x, y, w, h)) in enumerate(L):
    for s, (a, b, c, d) in L[i+1:]:
        if x+.02 < a+c and a+.02 < x+w and y+.02 < b+d and b+.02 < y+h: print("overlap", r, s)
half = [(CX-19.2+.3, 0), (CX-19.2, .5), (CX-19.2, 7.2), (CX-21.15, 7.2), (CX-21.15, 27.95), (CX-31.2, 27.95), (CX-31.2, 45.45), (CX-42.15, 45.45), (CX-42.15, 51), (CX-23.8, 51), (CX-20.45, 47.65), (CX-14.4, 47.65), (CX-14.4, 44.1)]
P = half + [(W-x, y) for x, y in half[::-1]] + half[:1]
for a, b in zip(P, P[1:]): e = pcbnew.PCB_SHAPE(bd, pcbnew.SHAPE_T_SEGMENT); e.SetStart(V(*a)); e.SetEnd(V(*b)); e.SetLayer(pcbnew.Edge_Cuts); e.SetWidth(mm(.05)); bd.Add(e)
# ---- printing
def rect(x, y, w, h, layer, line=0, fill=True): b = pcbnew.PCB_SHAPE(bd, pcbnew.SHAPE_T_RECT); b.SetStart(V(x, y)); b.SetEnd(V(x+w, y+h)); b.SetLayer(layer); b.SetWidth(mm(line)); b.SetFilled(fill); bd.Add(b); return b
def word(t, x, y, size=.9, rot=0, left=False, layer=pcbnew.F_SilkS):
    o = pcbnew.PCB_TEXT(bd); o.SetText(t); o.SetLayer(layer); o.SetTextSize(V(size, size)); o.SetTextThickness(mm(max(.15, size*.15)) if size > .8 else mm(.13)); o.SetTextAngleDegrees(rot); o.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    o.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT if left else pcbnew.GR_TEXT_H_ALIGN_CENTER); o.SetPosition(V(x, y)); o.SetMirrored(layer == pcbnew.B_SilkS); bd.Add(o)
FX, FY, FW, FH = 37.7, 1.4, 15.8, 9      # the label is on the back, where there are no parts
for x, y, w, h in ((FX-.2, FY-.2, FW+.4, .4), (FX-.2, FY+FH-.2, FW+.4, .4), (FX-.2, FY-.2, .4, FH+.4), (FX+FW-.2, FY-.2, .4, FH+.4)): b = rect(x, y, w, h, pcbnew.B_Cu); b.SetHasSolderMask(True); b.SetNet(bd.FindNet("GND"))
bw = lambda t, x, y, z: word(t, FX+FW-x, y, z, left=True, layer=pcbnew.B_SilkS)
bw("LMS-S", 1, FY+1.45, 1); bw("SWITCHING MODULE", 1, FY+2.95, .9); bw("WITH METERING", 1, FY+4.35, .9); bw("REV A  CLASS 2", 1, FY+5.75, .9); [word(t, 26+9*k-(.6 if k == 2 else 0), 4.5, .9) for k, t in enumerate(("ON", "OUT", "FB"))]; rect(FX+1, FY+6.75, FW-2, 1.35, pcbnew.B_SilkS)
# ---- tracks and the GND areas, which fill both sides
NET = lambda n: next(k for k in (str(q) for q in bd.GetNetsByName()) if k.split("/")[-1] == n)
# drawn by hand: the output transistor's cooling area on both sides, the two 24 V feeds, and the feedback wire
def track(net, w, layer, *pts):
    for a, b in zip(pts, pts[1:]): t = pcbnew.PCB_TRACK(bd); t.SetStart(V(*a)); t.SetEnd(V(*b)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(bd.FindNet(net)); t.SetLocked(True); bd.Add(t)
def via(net, *pts):
    for p in pts: v = pcbnew.PCB_VIA(bd); v.SetPosition(V(*p)); v.SetWidth(mm(.7)); v.SetDrill(mm(.35)); v.SetNet(bd.FindNet(net)); v.SetLocked(True); bd.Add(v)
COOL = (54.6, .7, 60.8, 6.6)
for l in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(bd); z.SetLayer(l); z.SetNet(bd.FindNet(NET("OUT"))); o = z.Outline(); o.NewOutline(); x0, y0, x1, y1 = COOL
    for p in ((x0+1, y0), (x1-1, y0), (x1, y0+1), (x1, y1-1), (x1-1, y1), (x0+1, y1), (x0, y1-1), (x0, y0+1)): o.Append(mm(p[0]), mm(p[1]))
    z.SetAssignedPriority(5); z.SetLocalClearance(mm(.25)); z.SetMinThickness(mm(.25)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); bd.Add(z)
via(NET("OUT"), (55.4, 1.5), (55.4, 3), (55.4, 4.5), (59.9, 1.5), (59.9, 3), (59.9, 4.5))
track(NET("OUT"), .8, pcbnew.B_Cu, (59.9, 4.5), (58.7, 5.7), (58.7, 18.15), (60.9, 20.35))
a, b = pin("J5", 2), pin("J4", 1); track(NET("V24_COM"), .6, pcbnew.B_Cu, a, (a[0]+2.3, a[1]), (a[0]+2.3+a[1]-36.4, 36.4), (b[0]-1.45, 36.4), b)
a, b = pin("R23", 1), pin("J4", 3); track(NET("FB_WIRE"), .5, pcbnew.F_Cu, a, (a[0]+.7, b[1]), b); a, b = pin("R23", 2), pin("U2", 1); track(NET("Net-(R23-Pad2)"), .5, pcbnew.F_Cu, a, (b[0], a[1]-(b[0]-a[0]) if b[0] > a[0] else a[1]), b)
track("GND", .5, pcbnew.F_Cu, pin("U2", 2), pin("U2", 3))
# the metering chip's ground pins go straight to the pad under it, and that to the back
EP = pin("U1", 29)
for n in (21, 24, 27): a, b = pin("U1", n); track("GND", .2, pcbnew.F_Cu, (a, b), (a, EP[1]) if abs(b-EP[1]) > abs(a-EP[0]) else (EP[0], b))
via("GND", (EP[0]-.5, EP[1]-.5), (EP[0]+.5, EP[1]+.5))
# each GND pad gets its own via to the back, before the other tracks. A loose grid of them, at the end, ties the two sides together
gnd = bd.FindNet("GND"); LAY = (pcbnew.F_Cu, pcbnew.B_Cu); words = [d.GetBoundingBox() for d in bd.GetDrawings() if d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS)]
def rec(i): return [(i.GetNetname(), i.GetClass() == "PAD", l, i.GetEffectiveShape(l), i.GetBoundingBox()) for l in LAY if i.IsOnLayer(l)]
others = [r for i in [*bd.GetTracks(), *bd.GetPads()] for r in rec(i)]
def free(i, gap, via):   # clear of other nets; a via also stays out of GND pads, so solder cannot drain into it
    bb = i.GetBoundingBox(); bb.Inflate(mm(.3))
    for l in LAY:
        if i.IsOnLayer(l):
            q = i.GetEffectiveShape(l)
            for net, pad, m, shape, b in others:
                if m == l and b.Intersects(bb) and (net != "GND" or via and pad) and q.Collide(shape, mm(gap if net != "GND" else .1)): return False
    return True
AREA = pcbnew.SHAPE_POLY_SET(); AREA.NewOutline(); [AREA.Append(mm(x), mm(y)) for x, y in P[:-1]]; AREA.Inflate(-mm(.6), pcbnew.CORNER_STRATEGY_ALLOW_ACUTE_CORNERS, mm(.01)); sys.path.insert(0, "../controller"); import octo; AREA = octo.square(AREA)
def hole(x, y):
    if FX-.6 < x < FX+FW+.6 and FY-.6 < y < FY+FH+.6 or x > 59.8 and y > 25.6: return None     # not in the label, and not where there is no GND copper
    v = pcbnew.PCB_VIA(bd); v.SetPosition(V(x, y)); v.SetWidth(mm(.7)); v.SetDrill(mm(.35)); v.SetNet(gnd); q = v.GetPosition(); near = [t.GetPosition() for t in bd.GetTracks() if t.GetClass() == "PCB_VIA"]
    ok = not (COOL[0]-.7 < x < COOL[2]+.7 and y < COOL[3]+.7) and AREA.Contains(V(x, y)) and AREA.Outline(0).Distance(V(x, y), True) > mm(.45) and not any(abs(x-c) < 1.5 and y > 36 for c in (CX-16.5, CX+16.5))
    return v if ok and free(v, .22, True) and not any(b.Contains(q) for b in words) and all((p-q).EuclideanNorm() > mm(1) for p in near) else None
def keepit(i): bd.Add(i); others.extend(rec(i))
saved = []
if "bare" not in sys.argv and os.path.exists("tracks.json"):   # the saved tracks count as taken before the GND vias look for a place
    for t in json.load(open("tracks.json")):
        if len(t) == 5: v = pcbnew.PCB_VIA(bd); v.SetPosition(pcbnew.VECTOR2I(t[1], t[2])); v.SetWidth(t[3]); v.SetDrill(t[4])
        else: v = pcbnew.PCB_TRACK(bd); v.SetStart(pcbnew.VECTOR2I(t[1], t[2])); v.SetEnd(pcbnew.VECTOR2I(t[3], t[4])); v.SetWidth(t[5]); v.SetLayer(pcbnew.B_Cu if t[6] else pcbnew.F_Cu)
        v.SetNet(bd.FindNet(t[0])); saved.append(v); others.extend(rec(v))
for f in F.values():
    for p in f.Pads():
        if p.GetNetname() != "GND" or p.GetDrillSize().x or f.GetReference() == "U1": continue
        px, py = p.GetPosition().x/1e6, p.GetPosition().y/1e6; done = False
        for r in [.9+.2*k for k in range(16)]:
            for a in range(0, 360, 15):
                x, y = px+r*math.cos(math.radians(a)), py+r*math.sin(math.radians(a)); v = hole(x, y)
                if not v: continue
                A, Z = p.GetPosition(), v.GetPosition(); dx, dy = Z.x-A.x, Z.y-A.y; m = min(abs(dx), abs(dy)); d = pcbnew.VECTOR2I(m if dx > 0 else -m, m if dy > 0 else -m)      # level or upright, then 45 degrees, or the other way round
                for bend in (A+d, Z-d):
                    ts = []
                    for s, e in ((A, bend), (bend, Z)):
                        if (s-e).EuclideanNorm() > 2000: q = pcbnew.PCB_TRACK(bd); q.SetStart(s); q.SetEnd(e); q.SetWidth(mm(.3)); q.SetLayer(pcbnew.F_Cu); q.SetNet(gnd); ts.append(q)
                    if all(free(q, .2, False) for q in ts): keepit(v); [keepit(q) for q in ts]; done = True; break
                if done: break
            if done: break
        if not done: print("no via for", f.GetReference(), p.GetNumber())
if "bare" not in sys.argv and os.path.exists("tracks.json"):
    for v in saved: keepit(v)
    for x in range(3, int(W), 6):
        for y in range(4, int(H), 6):
            if x > 61 and y > 32: continue   # clear of the feedback wire
            v = hole(x, y); v and keepit(v)
# no GND copper within 5 mm of the feedback wire: one shape with 45 degree corners on both sides, so the fill does not follow the pads in curves
VOID = ((66.2, 26), (60.4, 31.8), (60.4, 45.4), (66.2, 51.2), (84.5, 51.2), (84.5, 26))
z = pcbnew.ZONE(bd); z.SetIsRuleArea(True); q = pcbnew.LSET(); q.AddLayer(pcbnew.F_Cu); q.AddLayer(pcbnew.B_Cu); z.SetLayerSet(q); z.SetDoNotAllowZoneFills(True); [g(False) for g in (z.SetDoNotAllowTracks, z.SetDoNotAllowVias, z.SetDoNotAllowPads, z.SetDoNotAllowFootprints)]; o = z.Outline(); o.NewOutline(); [o.Append(mm(x), mm(y)) for x, y in VOID]; bd.Add(z)
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(bd); z.SetLayer(layer); z.SetNet(bd.FindNet("GND")); o = z.Outline(); o.NewOutline()
    q = AREA.Outline(0); [o.Append(q.CPoint(k).x, q.CPoint(k).y) for k in range(q.PointCount())]
    z.SetLocalClearance(mm(.25)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.4)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); bd.Add(z)
print(f"{len(taken)} of {len(F)} parts placed")
pcbnew.SaveBoard(OUT, bd); bd = pcbnew.LoadBoard(OUT); isl = lambda m: [z.SetIslandRemovalMode(m) for z in bd.Zones() if not z.GetIsRuleArea()]; isl(pcbnew.ISLAND_REMOVAL_MODE_NEVER); pcbnew.ZONE_FILLER(bd).Fill(bd.Zones())
if "bare" not in sys.argv: sys.path.insert(0, "../controller"); import join_ground; join_ground.join(bd, [pcbnew.BOX2I(V(FX-.3, FY-.3), V(FW+.6, FH+.6))])
sys.path.insert(0, "../controller"); import octo; bent = octo.fix(bd); wrong = octo.check(bd)
close = octo.near_edge(bd, P[:-1], skip=("J5",))      # the rail plug reaches into the rail
if close: print("TOO NEAR THE EDGE:", *close)
if bent or wrong[0] or wrong[1]: print("NOT AT 45 DEGREES:", bent, *wrong)
isl(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); pcbnew.ZONE_FILLER(bd).Fill(bd.Zones()); pcbnew.SaveBoard(OUT, bd)
# KiCad gives bare copper shapes the net of whatever they touch, so its rule check cannot see a label frame that sits on a signal. This does
frame = {d.GetNetname() for d in pcbnew.LoadBoard(OUT).GetDrawings() if d.IsOnCopperLayer()}
if frame != {"GND"}: raise SystemExit(f"the label frame touches {frame-{'GND'}}")
# black solder mask, white printing: the same layer stack as the controller, but 1.2 mm thick: the BC 17,8 case takes boards up to 1.5 mm
s = open("../controller/LMS-C.kicad_pcb").read(); a = s.index("\t\t(stackup\n"); stack = s[a:s.index("\n\t\t)\n", a)+5].replace("(thickness 1.51)", "(thickness 1.11)")
t = open(OUT).read(); open(OUT, "w").write(t.replace("\n\t(setup\n", "\n\t(setup\n" + stack, 1).replace("(thickness 1.6)", "(thickness 1.2)", 1) if "(stackup" not in t else t)
