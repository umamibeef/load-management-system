#!/usr/bin/env python3
"""Tracks and copper areas for the controller.

The copper that matters is drawn here by hand: power and the converter.
The ordinary signals are in tracks.json. A small router of our own laid them, KiCadRoutingTools (github.com/drandyhaas/KiCadRoutingTools) finished them, and three were moved by hand.
make_board.py calls apply(). If parts move, tracks.json no longer fits: run prepare_route.py and route again.
"""
import json, os, pcbnew
mm = lambda v: int(round(v*1e6)); V = lambda p: pcbnew.VECTOR2I(mm(p[0]), mm(p[1]))
F, B = pcbnew.F_Cu, pcbnew.B_Cu
# Phoenix BC 71,6 case, main board (data sheet 102981, figure 17), drawn the way it hangs: rail vertical, rail pins at the top. x runs across the rail, y down it
W, H = 86.4, 67.7
NX0, NX1 = 22.2, 64.2      # between these the board is 0.75 mm narrower on both long sides
def outline():
    m = H/2; end = [(0, m-2.15), (1.1, m-2.15), (1.9, m-1.2), (10.1, m-1.2), (10.7, m-.6), (10.7, m+.6), (10.1, m+1.2), (1.9, m+1.2), (1.1, m+2.15), (0, m+2.15)]      # the slot in the middle of each end, for the case's wall
    top = [(0, 0), (NX0-.75, 0), (NX0, .75), (NX1, .75), (NX1+.75, 0), (W, 0)]
    return top + [(W-x, y) for x, y in end] + [(x, H-y) for x, y in top[::-1]] + end[::-1]
TX, TY = 108.4, 30.3   # the power block is written in an older drawing's position and turned a quarter: (x, y) there becomes (TX - y, TY + x) here

POURS = []

def apply(bd, auto=True, final=True):
    nets = {str(n).split("/")[-1]: v for n, v in bd.GetNetsByName().items()}
    def track(net, w, *pts, layer=F):
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(bd); t.SetStart(V(a)); t.SetEnd(V(b)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(nets[net]); t.SetLocked(True); bd.Add(t)
    def via(net, *pts, d=.8, h=.4):
        for p in pts:
            v = pcbnew.PCB_VIA(bd); v.SetPosition(V(p)); v.SetWidth(mm(d)); v.SetDrill(mm(h)); v.SetNet(nets[net]); v.SetLocked(True); bd.Add(v)
    def pour(net, layer, pts, pri, solid=False, gap=.25):
        POURS.append((net, layer, pts, pri))
        if not final: return
        z = pcbnew.ZONE(bd); z.SetLayer(layer); z.SetNet(nets[net]); o = z.Outline(); o.NewOutline()
        for p in pts: o.Append(mm(p[0]), mm(p[1]))
        z.SetAssignedPriority(pri); z.SetLocalClearance(mm(gap)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.5))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); bd.Add(z)
    rect = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
    turn = lambda pts: [(TX-y, TY+x) for x, y in pts]
    def ttrack(net, w, *pts, layer=F): track(net, w, *turn(pts), layer=layer)
    def tvia(net, *pts, **k): via(net, *turn(pts), **k)
    def tpour(net, layer, pts, *a): pour(net, layer, turn(pts), *a)
    # ---- the trunk's 24 V, from its plug past the shield pin to the fuse
    pad = lambda ref, n: next(p for p in bd.FindFootprintByReference(ref).Pads() if n in (p.GetNumber(), p.GetNetname().split("/")[-1])).GetPosition()
    a, b = pad("J1", "2"), pad("F1", "TRUNK_24V"); a, b = (a.x/1e6, a.y/1e6), (b.x/1e6, b.y/1e6); track("TRUNK_24V", 1.5, a, (a[0]+1.2, a[1]), (a[0]+1.2+a[1]-b[1], b[1]), b)
    # ---- trunk power, from the fuse along the row
    ttrack("FUSED", 1.5, (10.91, 87.2), (10.6, 82)); ttrack("FUSED", 1.5, (11, 81), (13.4, 79), (15.8, 76.8)); tpour("FUSED", F, [(8.8, 79.2), (12.2, 79.2), (12.2, 75), (17.4, 75), (17.4, 78.9), (14.6, 78.9), (14.6, 89.6), (8.8, 89.6)], 5, True)
    ttrack("+24V", 1.5, (16.2, 81.9), (28.7, 81.9)); ttrack("+24V", 1.2, (20.65, 79.5), (20.65, 81.9)); ttrack("+24V", .8, (28.7, 81.9), (30.5, 80.1), (30.5, 77.4), (31.6, 76.4)); tpour("+24V", F, [(15.1, 79.5), (22, 78.4), (22, 80.8), (29.9, 80), (29.9, 75.6), (32.4, 75.6), (32.4, 77.6), (31, 78.4), (31, 83.4), (15.1, 83.4)], 5, True)
    tvia("+24V", (18.2, 82.4));
    # ---- 3.3 V converter
    ttrack("VIN", 1, (28.7, 76), (28.7, 73.6), (27.4, 72.6)); ttrack("VIN", .6, (27.2, 72.05), (27.2, 73)); ttrack("VIN", 1, (28.7, 73.6), (30.3, 72.2), (33.4, 72.4)); tpour("VIN", F, [(26.3, 71.7), (28.9, 71.7), (29.4, 71.2), (34.9, 71.2), (34.9, 73.5), (29.8, 74.5), (29.8, 78.3), (27.6, 78.3), (27.6, 74), (26.3, 73.6)], 6, True)
    ttrack("VIN", .8, (27.4, 73.2), (25.9, 74.7), (18.4, 74.7), (17.9, 74.2), (17.9, 69.6), (16.4, 68.3))
    ttrack("Net-(U2-SW)", .6, (27.2, 71.09), (27.2, 68.7)); ttrack("Net-(U2-SW)", 1, (27.4, 69), (29.4, 67.6), (31, 66.8)); tpour("Net-(U2-SW)", F, [(26.2, 67.9), (29.2, 67.9), (30.1, 66), (34.4, 66), (34.4, 67.6), (30.4, 68), (28.4, 69.8), (28.2, 71.5), (26.3, 71.5)], 7, True)
    ttrack("Net-(U2-CB)", .3, (24.5, 71.09), (24.93, 68.7))
    ttrack("FB", .25, (24.5, 73), (23.4, 73), (23.1, 72.7), (23.1, 71), (21.9, 69.8), (20.9, 70.8), (20.9, 72), (19.9, 73))
    ttrack("+3V3", 1, (20.2, 66.2), (28.4, 66.2), (29.3, 65.3), (29.3, 64), (30.2, 63.1), (35.2, 63.1)); ttrack("+3V3", .3, (19.9, 66), (19.9, 69.8)); tpour("+3V3", F, [(19.5, 65.2), (28.6, 65.2), (28.9, 62.3), (34.6, 62.3), (34.6, 64), (30.4, 64), (29.8, 64.8), (29.8, 67.1), (19.5, 67.1)], 7, True)
    # ---- USB supply
    ttrack("VBUS_F", .8, (13.5, 64.2), (11.4, 66.3), (10.2, 67.9)); ttrack("VBUS_F", .8, (10.1, 68.3), (9.1, 70), (9.1, 72)); ttrack("VBUS_F", .3, (9.1, 72.9), (10.2, 74.05), (15.4, 74.05), (16.2, 73.3))
    ttrack("VBUS", .8, (9.05, 63.4), (11.3, 63.4)); tvia("VBUS", (11.3, 63.4))
    # ---- each GND pad of the power parts gets its own via to the back
    for a, *b in (((30.3, 69.9), (31.5, 69.9)), ((10.4, 76.4), (8.7, 76.4)), ((23.6, 63.1), (23.6, 64.2)), ((27.3, 63.1), (27.3, 64.2)), ((24.5, 72.05), (25.1, 72.05), (25.7, 71.4), (25.7, 70.4)), ((12.2, 72.1), (13.3, 72.1)),
                  ((21.9, 73), (21.9, 71.8)), ((33.4, 69.4), (33.4, 70.5)), ((20.2, 63.1), (21.2, 63.1)), ((16.2, 71.2), (16.2, 70.1)), ((33.9, 76.4), (34.9, 76.4)), ((32.5, 79.6), (32.5, 80.7))):
        ttrack("GND", .3, a, *b); tvia("GND", b[-1], d=.7, h=.35)
    # ---- the USB socket. Its pins are in two facing rows, the data pair crosses over between them, and every track passes above or below the socket's two metal pegs
    track("USBC_DN", .2, (80.84, 26.22), (81.21, 26.22), (82, 27.01), (82.36, 27.01)); track("USBC_DN", .2, (80.84, 26.22), (79.92, 26.22), (79.92, 25.75), (79.72, 25.55), (79, 25.55), (78.4, 26.15), (76.3, 26.15), (74.83, 27.62), (60.6, 27.62), (59, 29.2))
    track("USBC_DP", .2, (82.36, 26.22), (83.28, 26.22), (83.28, 25.75), (83.48, 25.55), (84.2, 25.55), (84.6, 25.95), (84.6, 26.3)); via("USBC_DP", (84.6, 26.3), (77.6, 27.6), d=.6, h=.3); track("USBC_DP", .25, (84.6, 26.3), (83.7, 27.2), (78, 27.2), (77.6, 27.6), layer=B)
    track("USBC_DP", .2, (80.84, 27.01), (79.92, 27.01), (79.92, 27.45), (79.77, 27.6), (75.9, 27.6), (75.39, 28.11), (61.9, 28.11), (61.3, 28.71), (61.3, 29.9), (60.1, 31.09), (59, 31.09))
    track("CC1", .2, (80.84, 27.8), (80.34, 27.8), (80.04, 28.1), (78.9, 28.1), (77.5, 29.5), (73.4, 29.5)); track("CC2", .2, (82.36, 25.43), (83, 25.43), (83.38, 25.05), (85.2, 25.05), (85.5, 25.35), (85.5, 30.4), (84.8, 31.1), (74.6, 31.1), (74.1, 31.6), (73.4, 31.6))
    for y in (24.64, 28.59): track("VBUS", .3, (80.84, y), (82.36, y))
    track("VBUS", .2, (80.84, 24.64), (80.34, 24.64), (79.93, 25.05), (77.9, 25.05)); track("VBUS", .3, (82.36, 28.59), (82.86, 28.59), (83.45, 28), (84.6, 28)); via("VBUS", (77.9, 25.05), (84.6, 28), d=.6, h=.3); track("VBUS", .4, (84.6, 28), (78.7, 28), (78.1, 28.6), (77, 28.6), (76.6, 28.2), (76.6, 25.6), (77.15, 25.05), (77.9, 25.05), layer=B)
    for y, v in ((23.85, 24.2), (29.38, 29)): track("GND", .3, (79.45, v), (80.84, y), (82.36, y), (83.75, v))
    # ---- the signals
    if auto and os.path.exists("tracks.json"):
        for t in json.load(open("tracks.json")):
            if len(t) == 5: v = pcbnew.PCB_VIA(bd); v.SetPosition(pcbnew.VECTOR2I(t[1], t[2])); v.SetWidth(t[3]); v.SetDrill(t[4])
            else: v = pcbnew.PCB_TRACK(bd); v.SetStart(pcbnew.VECTOR2I(t[1], t[2])); v.SetEnd(pcbnew.VECTOR2I(t[3], t[4])); v.SetWidth(t[5]); v.SetLayer(B if t[6] else F)
            v.SetNet(bd.FindNet(t[0])); bd.Add(v)
    if final:
        s = pcbnew.SHAPE_POLY_SET(); s.NewOutline(); [s.Append(mm(x), mm(y)) for x, y in outline()]; s.Inflate(-mm(.6), pcbnew.CORNER_STRATEGY_ALLOW_ACUTE_CORNERS, mm(.01)); q = s.Outline(0)
        for layer in (F, B): pour("GND", layer, [(q.CPoint(k).x/1e6, q.CPoint(k).y/1e6) for k in range(q.PointCount())], 0)

def stitch(bd, step=2.5, grid=True):
    """Joins the two GND areas: a via beside every surface-mount GND pad that has room for one, then a loose grid. Vias stay off solder pads, words and the space under the antenna."""
    import math
    gnd = bd.FindNet("GND") or bd.FindNet("/GND"); LAY = (F, B); words = [d.GetBoundingBox() for d in bd.GetDrawings() if d.GetClass() == "PCB_TEXT" or d.GetLayer() == pcbnew.F_SilkS and d.GetClass() == "PCB_SHAPE" and d.GetShape() == pcbnew.SHAPE_T_RECT]; poly = pcbnew.SHAPE_LINE_CHAIN()
    for p in outline(): poly.Append(mm(p[0]), mm(p[1]))
    poly.SetClosed(True); cut = pcbnew.BOX2I(V((55, -1)), pcbnew.VECTOR2I(mm(19), mm(8.2)))   # under the antenna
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
        if not poly.PointInside(q) or poly.Distance(q, True) < mm(1) or cut.Contains(q) or any(c.Contains(q) for c in words) or any((p-q).EuclideanNorm() < mm(.95) for p in near) or any((p-q).EuclideanNorm() < r+mm(.6) for p, r in holes): return None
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
                t = pcbnew.PCB_TRACK(bd); t.SetStart(p.GetPosition()); t.SetEnd(v.GetPosition()); t.SetWidth(mm(.3)); t.SetLayer(F); t.SetNet(gnd)
                if free(t, .21, False): keep(v); keep(t); done = True; break
            if done: break
        if not done: none.append(p.GetParentFootprint().GetReference()+"."+p.GetNumber())
    y = 1.5 if grid else H
    while y < H:
        x = 1.5
        while x < W:
            v = hole(x, y); v and keep(v); x += step
        y += step
    return none
