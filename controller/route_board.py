#!/usr/bin/env python3
"""Tracks and copper areas for the controller.

The copper that matters is drawn here by hand: power and the converter.
The ordinary signals are in tracks.json, laid by route.cpp. octo.py checks that everything is level, upright or at 45 degrees.
If parts move, tracks.json no longer fits. Then:
  make_board.py bare; prepare_route.py in.kicad_pcb; route_input.py in.kicad_pcb r.txt
  clang++ -O3 -std=c++17 route.cpp -o route; ./route r.txt <seed> 40 1.8 35 > t.txt      (a few seeds, about 20 seconds each)
  route_save.py t.txt r.txt.gnd; make_board.py
"""
import json, os, pcbnew
mm = lambda v: int(round(v*1e6)); V = lambda p: pcbnew.VECTOR2I(mm(p[0]), mm(p[1]))
F, B = pcbnew.F_Cu, pcbnew.B_Cu
# Phoenix BC 53,6 case, main board (data sheet 102981, figure 16), drawn the way it hangs: rail vertical, rail pins at the top. x runs across the rail, y down it
W, H = 86.4, 49.7
NX0, NX1 = 22.2, 64.2      # between these the board is 0.75 mm narrower on both long sides
def outline(area=False):
    """The notches for filler plugs are left out: plugs use both ends"""
    top = [(0, 0), (NX0-.75, 0), (NX0, .75), (NX1, .75), (NX1+.75, 0), (W, 0)]
    return top + [(x, H-y) for x, y in top[::-1]]
UP = 18      # the power block was drawn for a board 18 mm longer: its copper below is written in those positions and moves up by this much
TX, TY = 108.4, 30.3-UP   # the power block is written in an older drawing's position and turned a quarter: (x, y) there becomes (TX - y, TY + x) here

LX, LY, LW, LH = 54.6, 37.2, 19.4, 10.6      # the label, on the back: middle of its copper line
POURS = []

def apply(bd, auto=True, final=True):
    nets = {str(n).split("/")[-1]: v for n, v in bd.GetNetsByName().items()}
    lift = [0]; move = lambda pts: [(x, y-lift[0]) for x, y in pts]
    def track(net, w, *pts, layer=F):
        pts = move(pts)
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(bd); t.SetStart(V(a)); t.SetEnd(V(b)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(nets[net]); t.SetLocked(True); bd.Add(t)
    def via(net, *pts, d=.8, h=.4):
        for p in move(pts):
            v = pcbnew.PCB_VIA(bd); v.SetPosition(V(p)); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(nets[net]); v.SetLocked(True); bd.Add(v)
    def pour(net, layer, pts, pri, solid=False, gap=.25):
        pts = move(pts); POURS.append((net, layer, pts, pri))
        if not final: return
        z = pcbnew.ZONE(bd); z.SetLayer(layer); z.SetNet(nets[net]); o = z.Outline(); o.NewOutline()
        for p in pts: o.Append(mm(p[0]), mm(p[1]))
        z.SetAssignedPriority(pri); z.SetLocalClearance(mm(gap)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.5))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); bd.Add(z)
    rect = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
    # ---- the trunk's 24 V, from its plug past the shield pin to the fuse
    pad = lambda ref, n: next(p for p in bd.FindFootprintByReference(ref).Pads() if n in (p.GetNumber(), p.GetNetname().split("/")[-1])).GetPosition()
    a, b = pad("J1", "2"), pad("F1", "TRUNK_24V"); a, b = (a.x/1e6, a.y/1e6), (b.x/1e6, b.y/1e6); track("TRUNK_24V", 1.5, a, (a[0]+1.2, a[1]), (a[0]+1.2+a[1]-b[1], b[1]), b)
    lift[0] = UP
    # Every edge below is level, upright or at 45 degrees. octo.py checks it at each build
    # ---- trunk power: fuse, clamp, first diode, storage capacitor, second diode
    pour("FUSED", F, [(18.8, 39.4), (19.1, 39.1), (28.6, 39.1), (28.9, 39.4), (28.9, 42.3), (29.6, 43), (33.4, 43), (33.9, 43.5), (33.9, 47.2), (33.5, 47.6), (30.5, 47.6), (30, 47.1), (30, 45.6), (28.7, 44.3), (19.2, 44.3), (18.8, 43.9)], 5, True)
    pour("+24V", F, [(25, 45.3), (28.7, 45.3), (29.1, 45.7), (29.1, 49.2), (30.1, 50.2), (30.1, 51.7), (29.6, 52.2), (28.3, 52.2), (27.5, 53), (27.5, 56.5), (28.9, 57.9), (28.9, 59.9), (30.2, 61.2), (32.4, 61.2), (32.9, 61.7), (32.9, 62.6), (32.6, 62.9), (26.6, 62.9), (24.7, 61), (24.7, 45.6)], 5, True)
    # ---- 3.3 V converter: the input capacitors at VIN, the switching node kept small, the output under the coil's other end
    pour("VIN", F, [(30.3, 57.9), (33.8, 57.9), (34.95, 56.75), (36.65, 56.75), (36.65, 58.6), (37.3, 59.25), (37.3, 61.5), (37, 61.8), (37, 65), (36.7, 65.3), (35.2, 65.3), (34.9, 65), (34.9, 61.6), (33.5, 60.2), (30.3, 60.2), (30, 59.9), (30, 58.2)], 6, True)
    track("VIN", .8, (35, 57.5), (33.7, 56.2), (33.7, 49.2), (34.4, 48.5), (38.6, 48.5), (40.1, 47))
    pour("SW", F, [(36.97, 56.75), (37.9, 56.75), (38.25, 56.4), (40.3, 56.4), (40.6, 56.7), (40.6, 59.2), (41.6, 60.2), (42.2, 60.2), (42.5, 60.5), (42.5, 62.6), (42.2, 62.9), (40.9, 62.9), (40.6, 62.6), (40.6, 60.2), (38.9, 58.5), (36.97, 58.5)], 7, True)
    track("Net-(U2-CB)", .3, (37.3, 54.8), (39.19, 54.8), (39.58, 55.19))
    track("FB", .25, (35.41, 54.8), (35.41, 52.2), (38.6, 52.2))
    pour("+3V3", F, [(41.6, 49.6), (43, 49.6), (43.3, 49.9), (43.3, 59), (43.8, 59.5), (46, 59.5), (46.4, 59.9), (46.4, 64.6), (46.1, 64.9), (44.6, 64.9), (44.3, 64.6), (44.3, 61.6), (42.3, 59.6), (41.6, 59.6), (41.3, 59.3), (41.3, 49.9)], 7, True)
    track("+3V3", .5, (42.3, 50.2), (38.6, 50.2))
    # ---- USB supply
    track("VBUS_F", .8, (44.2, 43.8), (42.6, 43.8), (40.1, 41.3), (40.1, 39.36), (36.26, 39.36)); track("VBUS_F", .3, (36.26, 39.36), (34.35, 39.36), (34.35, 45.64), (35.2, 46.49))

    # ---- each GND pad of the power parts gets its own via to the back
    for a, b in (((38.5, 60.62), (38.5, 61.8)), ((31.95, 40.7), (31.95, 39)), ((45.34, 53.95), (44.2, 53.95)), ((45.34, 57.65), (44.2, 57.65)), ((36.35, 54.8), (36.35, 56)), ((36.26, 42.49), (36.26, 43.6)),
                 ((35.41, 50.2), (36.6, 50.2)), ((39.04, 63.74), (37.9, 63.74)), ((45.26, 50.49), (45.26, 51.5)), ((37.2, 46.49), (38.3, 46.49)), ((31.97, 64.16), (31.97, 65.2))):
        track("GND", .3, a, b); via("GND", b, d=.7, h=.35)
    lift[0] = 0
    # ---- the USB socket. Its pins are in two facing rows, the data pair crosses over between them, and every track passes above or below the socket's two metal pegs
    track("USBC_DN", .2, (80.19, 26.22), (80.56, 26.22), (81.35, 27.01), (81.71, 27.01)); track("USBC_DN", .2, (80.19, 26.22), (79.27, 26.22), (79.27, 25.75), (79.07, 25.55), (78.35, 25.55), (77.75, 26.15), (76.3, 26.15), (74.83, 27.62), (60.58, 27.62), (59, 29.2))
    track("USBC_DP", .2, (81.71, 26.22), (82.63, 26.22), (82.63, 25.75), (82.83, 25.55), (83.55, 25.55), (83.95, 25.95), (83.95, 26.3)); via("USBC_DP", (83.95, 26.3), (76.95, 27.6), d=.6, h=.3); track("USBC_DP", .25, (83.95, 26.3), (83.05, 27.2), (77.35, 27.2), (76.95, 27.6), layer=B)
    track("USBC_DP", .2, (80.19, 27.01), (79.27, 27.01), (79.27, 27.45), (79.12, 27.6), (75.9, 27.6), (75.39, 28.11), (61.9, 28.11), (61.3, 28.71), (61.3, 29.9), (60.11, 31.09), (59, 31.09))
    track("CC1", .2, (80.19, 27.8), (79.69, 27.8), (79.39, 28.1), (78.25, 28.1), (76.85, 29.5), (73.4, 29.5)); track("CC2", .2, (81.71, 25.43), (82.35, 25.43), (82.73, 25.05), (84.55, 25.05), (84.85, 25.35), (84.85, 30.4), (84.15, 31.1), (74.6, 31.1), (74.1, 31.6), (73.4, 31.6))
    for y in (24.64, 28.59): track("VBUS", .3, (80.19, y), (81.71, y))
    track("VBUS", .2, (80.19, 24.64), (79.69, 24.64), (79.28, 25.05), (77.25, 25.05)); track("VBUS", .3, (81.71, 28.59), (82.21, 28.59), (82.8, 28), (83.95, 28)); via("VBUS", (77.25, 25.05), (83.95, 28), d=.6, h=.3); track("VBUS", .4, (83.95, 28), (78.05, 28), (77.45, 28.6), (76.35, 28.6), (76.1, 28.2), (76.1, 25.6), (76.5, 25.05), (77.25, 25.05), layer=B)
    for y, v in ((23.85, 24.2), (29.38, 29)): d = abs(v-y); track("GND", .3, (78.8, v), (78.8+d, y), (83.1-d, y), (83.1, v))
    # ---- the signals
    if auto and os.path.exists("tracks.json"):
        for t in json.load(open("tracks.json")):
            if len(t) == 5: v = pcbnew.PCB_VIA(bd); v.SetPosition(pcbnew.VECTOR2I(t[1], t[2])); v.SetWidth(t[3]); v.SetDrill(t[4])
            else: v = pcbnew.PCB_TRACK(bd); v.SetStart(pcbnew.VECTOR2I(t[1], t[2])); v.SetEnd(pcbnew.VECTOR2I(t[3], t[4])); v.SetWidth(t[5]); v.SetLayer(B if t[6] else F)
            v.SetNet(bd.FindNet(t[0])); bd.Add(v)
    if final:
        s = pcbnew.SHAPE_POLY_SET(); s.NewOutline(); [s.Append(mm(x), mm(y)) for x, y in outline(True)]; s.Inflate(-mm(.6), pcbnew.CORNER_STRATEGY_ALLOW_ACUTE_CORNERS, mm(.01)); q = s.Outline(0)
        for layer in (F, B): pour("GND", layer, [(q.CPoint(k).x/1e6, q.CPoint(k).y/1e6) for k in range(q.PointCount())], 0)

def stitch(bd, step=2.5, grid=True):
    """Joins the two GND areas: a via beside every surface-mount GND pad that has room for one, then a loose grid. Vias stay off solder pads, words and the space under the antenna."""
    import math
    gnd = bd.FindNet("GND") or bd.FindNet("/GND"); LAY = (F, B); words = [d.GetBoundingBox() for d in bd.GetDrawings() if d.GetClass() == "PCB_TEXT" or d.GetLayer() == pcbnew.F_SilkS and d.GetClass() == "PCB_SHAPE" and d.GetShape() == pcbnew.SHAPE_T_RECT]; poly = pcbnew.SHAPE_LINE_CHAIN()
    for p in outline(): poly.Append(mm(p[0]), mm(p[1]))
    poly.SetClosed(True); cut = pcbnew.BOX2I(V((55.3, -1)), pcbnew.VECTOR2I(mm(19), mm(8.2))); label = pcbnew.BOX2I(V((LX-.6, LY-.6)), V((LW+1.2, LH+1.2)))   # under the antenna, and the label on the back
    rec = lambda i: [(i.GetNetname() == gnd.GetNetname(), i.GetClass() == "PAD", l, i.GetEffectiveShape(l), i.GetBoundingBox()) for l in LAY if i.IsOnLayer(l)]
    seen = [r for i in [*bd.GetTracks(), *bd.GetPads()] for r in rec(i)]; near = [t.GetPosition() for t in bd.GetTracks() if t.GetClass() == "PCB_VIA"]
    holes = [(p.GetPosition(), p.GetDrillSize().x/2) for p in bd.GetPads() if p.GetDrillSize().x]; other = [z for z in bd.Zones() if z.GetNetname() != gnd.GetNetname()]
    def free(i, gap, via):
        bb = i.GetBoundingBox(); bb.Inflate(mm(.3))
        for l in LAY:
            if i.IsOnLayer(l):
                q = i.GetEffectiveShape(l)
                if any(z.IsOnLayer(l) and z.Outline().Collide(q, mm(.27)) for z in other): return False
                for mine, pad, m, shape, b in seen:
                    if m == l and b.Intersects(bb) and (not mine or via and pad) and q.Collide(shape, mm(.08 if mine else gap)): return False
        return True
    def hole(x, y):
        q = V((x, y))
        if not poly.PointInside(q) or poly.Distance(q, True) < mm(1) or cut.Contains(q) or label.Contains(q) or any(c.Contains(q) for c in words) or any((p-q).EuclideanNorm() < mm(.95) for p in near) or any((p-q).EuclideanNorm() < r+mm(.6) for p, r in holes): return None
        v = pcbnew.PCB_VIA(bd); v.SetPosition(q); v.SetWidth(mm(.7)); v.SetDrill(mm(.35)); v.SetNet(gnd); return v if free(v, .21, True) else None
    def keep(i): bd.Add(i); seen.extend(rec(i)); i.GetClass() == "PCB_VIA" and near.append(i.GetPosition())
    none = []; ends = [q for t in bd.GetTracks() if t.GetNetname() == gnd.GetNetname() for q in ((t.GetPosition(),) if t.GetClass() == "PCB_VIA" else (t.GetStart(), t.GetEnd()))]
    for p in list(bd.GetPads()):
        if p.GetNetname() != gnd.GetNetname() or p.GetDrillSize().x or any(p.HitTest(q) for q in ends): continue   # some have a via already
        px, py = p.GetPosition().x/1e6, p.GetPosition().y/1e6; done = False
        for r in [.8+.2*k for k in range(14)]:
            for a in range(0, 360, 15):
                x, y = px+r*math.cos(math.radians(a)), py+r*math.sin(math.radians(a)); v = hole(x, y)
                if not v: continue
                A, Z = p.GetPosition(), v.GetPosition(); dx, dy = Z.x-A.x, Z.y-A.y; m = min(abs(dx), abs(dy)); d = pcbnew.VECTOR2I(m if dx > 0 else -m, m if dy > 0 else -m)      # level or upright, then 45 degrees, or the other way round
                for bend in (A+d, Z-d):
                    ts = []
                    for s, e in ((A, bend), (bend, Z)):
                        if (s-e).EuclideanNorm() > 2000: q = pcbnew.PCB_TRACK(bd); q.SetStart(s); q.SetEnd(e); q.SetWidth(mm(.3)); q.SetLayer(F); q.SetNet(gnd); ts.append(q)
                    if all(free(q, .21, False) for q in ts): keep(v); [keep(q) for q in ts]; done = True; break
                if done: break
            if done: break
        if not done: none.append(p.GetParentFootprint().GetReference()+"."+p.GetNumber())
    y = 1.5 if grid else H
    while y < H:
        x = 1.5
        while x < W:
            v = hole(x, y); v and keep(v); x += step
        y += step
    return none
