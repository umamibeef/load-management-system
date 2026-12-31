"""Places every part on the controller board, prints the words, and adds the tracks from route_board.py.

Run with KiCad's own Python:
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 make_board.py
Overwrites LMS-C.kicad_pcb, so stop running it once the board is being laid out by hand.
"""
import os, re, subprocess, sys, tempfile
import pcbnew
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CLI = os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"); OUT = "LMS-C.kicad_pcb"
import route_board as rb
W, H = rb.W, rb.H
net = os.path.join(tempfile.mkdtemp(), "n.net"); subprocess.run([CLI, "sch", "export", "netlist", "-o", net, "LMS-C.kicad_sch"], check=True, capture_output=True)
t = open(net).read(); head, nets = t.split("(nets", 1); head = head.split("(libparts")[0]
C = {}
for b in re.split(r'\(comp\s+\(ref ', head)[1:]:
    r = re.match(r'"([^"]+)"\)\s+\(value "([^"]*)"\)\s+\(footprint "LMS-parts:([^"]*)"', b); path = re.search(r'\(sheetpath.*?\(tstamps "([^"]*)"', b, re.S)[1]
    C[r[1]] = (r[2], r[3], path + re.findall(r'\(tstamps "([^"]*)"\)', b)[-1], {k: v for k, v in re.findall(r'\(field\s+\(name "(MPN|LCSC)"\)\s+"([^"]*)"', b)})
bd = pcbnew.NewBoard(OUT); mm = pcbnew.FromMM; F = {}
for ref, (val, fp, path, info) in C.items():
    f = pcbnew.FootprintLoad("LMS-parts.pretty", fp); f.SetFPID(pcbnew.LIB_ID("LMS-parts", fp)); f.SetReference(ref); f.SetValue(val); f.SetPath(pcbnew.KIID_PATH(path)); [(f.SetField(k, v), f.GetField(k).SetVisible(False)) for k, v in info.items()]; bd.Add(f); F[ref] = f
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
def centre(ref, x, y, rot=0): put(ref, 0, 0, rot); _, _, w, h = taken[ref]; put(ref, x-w/2, y-h/2, rot)
def pins_at(ref, x, y, rot):
    """pin 1 at x, y"""
    f = F[ref]; f.SetOrientationDegrees(rot); f.SetPosition(pcbnew.VECTOR2I(0, 0)); p = next(p for p in f.Pads() if p.GetNumber() == "1").GetPosition(); f.SetPosition(pcbnew.VECTOR2I(mm(x)-p.x, mm(y)-p.y)); taken[ref] = box(f)
# the rail pins, on the back at the top: two rows of nine, the first 3.88 mm from the case's side of the narrow part. The left contact of the bus is in the upper row
f = F["J2"]; f.SetPosition(pcbnew.VECTOR2I(0, 0)); f.Flip(pcbnew.VECTOR2I(0, 0), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
for rot in (0, 90, 180, 270):
    f.SetOrientationDegrees(rot); P = {p.GetNumber(): p.GetPosition() for p in f.Pads()}
    if P["2"].y < P["1"].y and P["17"].x < P["1"].x: break
else: print("RAIL PINS: no fitting rotation")
f.SetPosition(pcbnew.VECTOR2I(mm(W/2+10.16)-P["1"].x, mm(.75+3.88+2.54)-P["1"].y)); taken["J2"] = (W/2-11.2, 3.75, 22.4, 4.4)      # only its solder joints are on this side
[f.Delete(d) for d in list(f.GraphicalItems()) if d.GetLayer() == pcbnew.B_SilkS]
# left end: the test header and the trunk plug. Right end: display, USB and buttons. All of them open to the front, outside the case's lid
pins_at("J1", 3.1, 24.9, 270)
centre("J7", 3.1, 10.8, 0); F["J7"].SetDNP(True); centre("J5", 80.95, 26.6, 90); centre("J4", 81.6, 9, 270); centre("J3", 81.6, 41.3, 270)
# trunk power and CAN: one block, turned a quarter so that the plug is on its left
def turned(ref, x, y, rot=0): put(ref, 0, 0, rot); _, _, w, h = taken[ref]; put(ref, rb.TX-y-h, rb.TY+x, rot+270)
for ref, *a in (("F1", 8.1, 84.8, 90), ("D2", 8.1, 74.4, 90), ("D1", 14.4, 74.4, 90), ("C1", 18.1, 75.2), ("D3", 26.9, 74.4, 270), ("C8", 30.9, 75.4), ("F2", 8.1, 62.2), ("D4", 8.1, 66.5, 180), ("C3", 8.1, 70.5), ("R4", 15.2, 70.3, 90),
                ("D7", 19, 62.3, 90), ("C4", 22, 62.1, 90), ("C7", 25.7, 62.1, 90), ("L1", 29.5, 62.1, 90), ("C10", 24, 67.8), ("U2", 23.4, 70.2), ("R2", 19, 68.8), ("R3", 19, 72, 180), ("C9", 29.3, 69, 90), ("C2", 31.8, 68.4, 90)): turned(ref, *a)
# the two lights that show through the case's side
put("LED2", 12.2, 1.8); put("LED3", 12.2, 4.2)
# processor, antenna up
put("U1", 55.05, .8, 0)      # as far right as the case's wall lets it go
# USB's protection parts, under the processor
put("D6", 55.2, 28.3, 180); put("D8", 65.6, 28.3, 0); put("R8", 70.5, 28.5, 180); put("R9", 70.5, 30.6, 180)
# what a person looks at and presses
centre("S1", 69.6, 36, 0); centre("S2", 60.4, 36, 0); centre("LED1", 49.6, 37.6, 90)
# Everything that is free to move: place.cpp searched for the places with the shortest nets and the fewest crossings. See place_input.py
import json
FOUND = json.load(open("placement.json"))
for r, (x, y, a) in FOUND.items():
    if r != "ROWS": f = F[r]; f.SetOrientationDegrees(a); f.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y))); taken[r] = box(f)
# the four button inputs, all alike, two and two. They move as one block
for i in range(4):
    x, y, _ = FOUND["ROWS"]; x += 10.3*(i % 2); y += 5.05*(i//2)-2.3; q = 72 + 4*i
    put(f"R{q}", x, y, 90)
    for k, p in enumerate((f"R{q+1}", f"R{q+2}", f"C{26+i}")): put(p, x+3.4+2.08*k, y+.5, 90)
for d in list(F["J1"].GraphicalItems()):
    if d.GetLayer() == pcbnew.F_SilkS and d.GetBoundingBox().GetLeft() < mm(.3): F["J1"].Delete(d)
for d in list(F["U1"].GraphicalItems()):     # the module's end is flush with the board's edge, so its printed outline stops short of it
    if d.GetLayer() == pcbnew.F_SilkS and d.GetClass() == "PCB_SHAPE" and d.GetBoundingBox().GetTop() < mm(1.3):
        p, q = d.GetStart(), d.GetEnd()
        if max(p.y, q.y) < mm(1.3): F["U1"].Delete(d)
        elif p.y < q.y: d.SetStart(pcbnew.VECTOR2I(p.x, mm(1.4)))
        else: d.SetEnd(pcbnew.VECTOR2I(q.x, mm(1.4)))
[d.Move(pcbnew.VECTOR2I(mm(.95), mm(-.05))) for d in F["U5"].GraphicalItems() if d.GetLayer() == pcbnew.F_SilkS and d.GetShape() == pcbnew.SHAPE_T_POLY]     # clear of a via that would cut into the pin 1 mark
for r in F:
    if r not in taken: print("NOT PLACED", r)
for r, (x, y, w, h) in taken.items():
    if r not in ("J1", "J2", "J3", "J4", "J5", "J7") and (x < 11.85 or x+w > W-(11.65 if r == "U1" else 11.85) or y < (.75 if x+w > rb.NX0 and x < rb.NX1 else 0)+.4 and r != "U1" or y+h > H-.75-.4): print("under the case's wall or too near the edge:", r, round(x, 2), round(y, 2), round(x+w, 2), round(y+h, 2))
    if r[0] == "J" and r != "J2" and x+w > 9.45 and x < W-9.45: print("plug outside its space:", r, [round(v, 2) for v in (x, y, x+w, y+h)])
L = list(taken.items())
for i, (r, (x, y, w, h)) in enumerate(L):
    for s, (a, b, c, d) in L[i+1:]:
        if x+.02 < a+c and a+.02 < x+w and y+.02 < b+d and b+.02 < y+h: print("overlap", r, s)
P = rb.outline()
for a, b in zip(P, P[1:]+P[:1]):
    if a != b: e = pcbnew.PCB_SHAPE(bd, pcbnew.SHAPE_T_SEGMENT); e.SetStart(pcbnew.VECTOR2I(mm(a[0]), mm(a[1]))); e.SetEnd(pcbnew.VECTOR2I(mm(b[0]), mm(b[1]))); e.SetLayer(pcbnew.Edge_Cuts); e.SetWidth(mm(.05)); bd.Add(e)
# no copper under the antenna
z = pcbnew.ZONE(bd); z.SetIsRuleArea(True); z.SetZoneName("antenna"); q = pcbnew.LSET(); [q.AddLayer(l) for l in (pcbnew.F_Cu, pcbnew.B_Cu)]; z.SetLayerSet(q); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); o = z.Outline(); o.NewOutline()
for p in ((55.2, 0), (74, 0), (74, 6.9), (55.2, 6.9)): o.Append(mm(p[0]), mm(p[1]))
bd.Add(z)
# ---- printing on the board: first the words a person needs, then every part's name wherever it fits
def rect(o):
    b = o.GetBoundingBox(); return (b.GetLeft()/1e6, b.GetTop()/1e6, b.GetRight()/1e6, b.GetBottom()/1e6)
def ink(t):
    b = t.GetEffectiveTextShape().BBox(); return (b.GetLeft()/1e6, b.GetTop()/1e6, b.GetRight()/1e6, b.GetBottom()/1e6)
solid = []   # everything the printing has to miss: pads, bodies and the lines around parts
for f in bd.GetFootprints():
    if f.GetReference() == "J2": solid += [rect(p) for p in f.Pads()]; continue
    solid += [rect(p) for p in f.Pads()]
    g = [rect(d) for d in f.GraphicalItems() if d.GetLayer() == pcbnew.F_Fab and d.GetClass() != "PCB_TEXT"]
    if g: solid.append((min(a[0] for a in g), min(a[1] for a in g), max(a[2] for a in g), max(a[3] for a in g)))
    solid += [rect(d) for d in f.GraphicalItems() if d.GetLayer() == pcbnew.F_SilkS and d.GetClass() != "PCB_TEXT"]
def clear(b, m=.08): return b[0] > .3 and b[1] > .3 and b[2] < W-.3 and b[3] < H-.3 and all(b[2]+m <= a[0] or a[2]+m <= b[0] or b[3]+m <= a[1] or a[3]+m <= b[1] for a in solid)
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
def pin(ref, n):
    p = next(p for p in F[ref].Pads() if p.GetNumber() == str(n)).GetPosition(); return p.x/1e6, p.y/1e6
def mid(ref): x, y, w, h = taken[ref]; return x+w/2, y+h/2
# every plug has its name above it and the names of the wires people connect beside its pins
for ref, title, names, dx in (("J1", "TRUNK", "SHLD 24V GND CANH CANL", 5.3), ("J3", "BUTTONS", "COM B0 B1 B2 B3", 0), ("J4", "DISPLAY", "3V3 GND SDA SCL", 0), ("J7", "TEST", "3V3 TX RX BEAT GND MSTR", 0), ("J5", "USB", "", 0)):
    x, y, w, h = taken[ref]; word(title, x+w/2-(.3 if ref == "J3" else 0) if ref != "J1" else 4.7, y-(.72 if ref == "J3" else 1), .9)   # BUTTONS sits close to its plug, clear of the notch above it
    for k, n in enumerate(names.split()): word(n, 9 if ref == "J1" else 5.5 if ref == "J7" else 77.3, pin(ref, k+1)[1], .8, left=ref in ("J1", "J7"), right=ref not in ("J1", "J7"))
word("PWR", 17.8, mid("LED2")[1], .9); word("CAN", 17.8, mid("LED3")[1], .9); [word(n, mid(q)[0], 33.3, .9) for q, n in (("LED1", "STATUS"), ("S1", "BOOT"), ("S2", "RESET"))]
word("F1  1 A SLOW", mid("F1")[0], taken["F1"][1]-.75, .8)
# the board's own label: a bare copper frame joined to GND, the words lined up on the left inside it, and a white strip to write the box and serial number on
FX, FY, FW, FH = rb.LX, rb.LY, rb.LW, rb.LH
def rectangle(x, y, w, h, layer, line, fill):
    b = pcbnew.PCB_SHAPE(bd, pcbnew.SHAPE_T_RECT); b.SetStart(pcbnew.VECTOR2I(mm(x), mm(y))); b.SetEnd(pcbnew.VECTOR2I(mm(x+w), mm(y+h))); b.SetLayer(layer); b.SetWidth(mm(line)); b.SetFilled(fill); bd.Add(b); return b
for x, y, w, h in ((FX-.3, FY-.3, FW+.6, .6), (FX-.3, FY+FH-.3, FW+.6, .6), (FX-.3, FY-.3, .6, FH+.6), (FX+FW-.3, FY-.3, .6, FH+.6)):   # four solid bars, because a drawn line has round corners
    bar = rectangle(x, y, w, h, pcbnew.B_Cu, 0, True); bar.SetHasSolderMask(True); bar.SetNet(bd.FindNet("GND"))
for txt, y, size in (("LMS-C  CONTROLLER", 1.7, 1), ("FOR 1 TO 16 CIRCUITS", 3.5, .95), ("LOAD MANAGEMENT SYSTEM", 5.05, .8), ("REV A  24 V DC CLASS 2", 6.5, .8)):      # read from the back, so they start at the right
    t = pcbnew.PCB_TEXT(bd); t.SetText(txt); style(t, FX+FW-1.1, FY+y, size, 0); t.SetLayer(pcbnew.B_SilkS); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT); t.SetMirrored(True); bd.Add(t)
rectangle(FX+1.1, FY+7.7, FW-2.2, 1.9, pcbnew.B_SilkS, .1, True)
UP, DN, LF, RT, LV, RV = (0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0), (-1, 0, 90), (1, 0, 90)
SIDE = {}   # which side of the part its name goes, the same for every part in a group
SIDE.update({"U5": LV, "U2": RV})
PRINTED = []   # no part names on the board: they are in the KiCad files
missing = []
NAMED = "C1 D5 U1 J1 J3 J4 J5 J6 F1 S1 S2 LED1".split()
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
print(f"{sum(r in taken for r in F)} of {len(F)} parts placed")
[p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL) for p in F["J2"].Pads() if p.GetNumber() in ("3", "7")]   # tracks leave no room for two spokes at these GND pins of the bus connector
rb.apply(bd, auto="bare" not in sys.argv); none = rb.stitch(bd) if "bare" not in sys.argv else []; print("GND pads without their own via:", *none)
for z in F["J5"].Zones():     # no via beside the USB socket's metal pegs
    b = z.GetBoundingBox(); b.Inflate(mm(.35)); [bd.Delete(t) for t in list(bd.GetTracks()) if t.GetClass() == "PCB_VIA" and t.GetNetname().split("/")[-1] == "GND" and b.Contains(t.GetPosition())]
pcbnew.SaveBoard(OUT, bd)
bd = pcbnew.LoadBoard(OUT); isl = lambda m: [z.SetIslandRemovalMode(m) for z in bd.Zones() if not z.GetIsRuleArea()]; isl(pcbnew.ISLAND_REMOVAL_MODE_NEVER); pcbnew.ZONE_FILLER(bd).Fill(bd.Zones())
if "bare" not in sys.argv:
    import join_ground; join_ground.join(bd, [pcbnew.BOX2I(rb.V((55, -1)), pcbnew.VECTOR2I(pcbnew.FromMM(19), pcbnew.FromMM(8.2)))])
isl(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); pcbnew.ZONE_FILLER(bd).Fill(bd.Zones())
import octo; bent = octo.fix(bd); wrong = octo.check(bd)
close = octo.near_edge(bd, rb.outline(), skip=("J1", "U1"))      # the trunk plug and the antenna belong at the edge
if close: print("TOO NEAR THE EDGE:", *close)
if bent or wrong[0] or wrong[1]: print("NOT AT 45 DEGREES:", bent, *wrong)
pcbnew.ZONE_FILLER(bd).Fill(bd.Zones()); pcbnew.SaveBoard(OUT, bd)   # tracks and copper areas
# black solder mask, white printing
t = open(OUT).read(); assert t.count("\n\t(setup\n") == 1 and "(stackup" not in t
layer = lambda n, k, *a: f'\t\t\t(layer "{n}"\n\t\t\t\t(type "{k}")\n' + "".join(f"\t\t\t\t({x})\n" for x in a) + "\t\t\t)\n"
black = ('color "Black"', "thickness 0.01"); copper = ("thickness 0.035",)
stack = layer("F.SilkS", "Top Silk Screen", 'color "White"') + layer("F.Paste", "Top Solder Paste") + layer("F.Mask", "Top Solder Mask", *black) + layer("F.Cu", "copper", *copper) + layer("dielectric 1", "core", "thickness 1.51", 'material "FR4"', "epsilon_r 4.5", "loss_tangent 0.02") + layer("B.Cu", "copper", *copper) + layer("B.Mask", "Bottom Solder Mask", *black) + layer("B.Paste", "Bottom Solder Paste") + layer("B.SilkS", "Bottom Silk Screen", 'color "White"')
open(OUT, "w").write(t.replace("\n\t(setup\n", "\n\t(setup\n\t\t(stackup\n" + stack + '\t\t\t(copper_finish "None")\n\t\t\t(dielectric_constraints no)\n\t\t)\n'))
import json   # where the plugs go, in mm from the board's top left corner: middle of the pins, for the box drawings and the 3D view
json.dump({"size": [W, H], "rail": W/2, **{r: [[round(p.GetPosition().x/1e6, 2), round(p.GetPosition().y/1e6, 2)] for p in bd.FindFootprintByReference(r).Pads() if p.GetNumber().isdigit()] for r in "J1 J2 J3 J4 J7".split()}}, open("connectors.json", "w"))
