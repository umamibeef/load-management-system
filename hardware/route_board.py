#!/usr/bin/env python3
"""Tracks and copper areas for the control board.

The copper that matters is drawn here by hand: power, the converter, the cooling areas of the outputs and the input wires.
The ordinary signals are in tracks.json. A small router of our own laid them, KiCadRoutingTools (github.com/drandyhaas/KiCadRoutingTools) finished them, and three were moved by hand.
make_board.py calls apply(). If parts move, tracks.json no longer fits: run prepare_route.py and route again.
"""
import json, os, pcbnew
mm = lambda v: int(round(v*1e6)); V = lambda p: pcbnew.VECTOR2I(mm(p[0]), mm(p[1]))
F, B = pcbnew.F_Cu, pcbnew.B_Cu
W, H = 86, 117.5
TX, TY = 43.3, 103.24   # the power block is drawn upside down here and turned half way round: x becomes TX - x, y becomes TY - y
GROUND = [(.6, -4.4), (85.4, -4.4), (85.4, 93.75), (.6, 93.75)]   # stops short of the feedback wires, on both sides
CH = [4.74 + 19.6*i for i in range(4)]   # left end of each channel plug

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
    turn = lambda pts: [(TX-x, TY-y) for x, y in pts]   # the power block is written in its old, upside-down position
    def ttrack(net, w, *pts, layer=F): track(net, w, *turn(pts), layer=layer)
    def tvia(net, *pts, **k): via(net, *turn(pts), **k)
    def tpour(net, layer, pts, *a): pour(net, layer, turn(pts), *a)
    # ---- the trunk's 24 V: from J1 over the top of the CAN clamps to the fuse, and from the power block down to F3 and the master switch
    track("TRUNK_24V", 1.5, (19.57, 3), (19.57, 4.6), (20.5, 5.5), (30, 5.5), (32.38, 7.9), (32.38, 9.6))
    track("+24V", .8, (25.5, 42.44), (29.8, 46.7), (33.9, 46.7), (32.24, 48.4), (32.24, 61.6), layer=B); via("+24V", (33.9, 46.7), (32.24, 61.6)); track("+24V", .8, (33.9, 46.7), (33.9, 44.2)); track("+24V", .8, (32.24, 61.6), (32.24, 64))
    # ---- trunk power, from the fuse along the row
    ttrack("FUSED", 1.5, (10.91, 87.2), (10.6, 82)); ttrack("FUSED", 1.5, (11, 81), (13.4, 79), (15.8, 76.8)); tpour("FUSED", F, [(8.8, 79.2), (12.2, 79.2), (12.2, 75), (17.4, 75), (17.4, 78.9), (14.6, 78.9), (14.6, 89.6), (8.8, 89.6)], 5, True)
    ttrack("+24V", 1.5, (16.2, 81.9), (28.7, 81.9)); ttrack("+24V", 1.2, (20.65, 79.5), (20.65, 81.9)); ttrack("+24V", .8, (28.7, 81.9), (30.5, 80.1), (30.5, 77.4), (31.6, 76.4)); tpour("+24V", F, [(15.1, 79.5), (22, 78.4), (22, 80.8), (29.9, 80), (29.9, 75.6), (32.4, 75.6), (32.4, 77.6), (31, 78.4), (31, 83.4), (15.1, 83.4)], 5, True)
    tvia("+24V", (18.2, 82.4)); ttrack("+24V", .8, (18.2, 82.4), (17.8, 82), (17.8, 60.8), layer=B)
    # ---- 3.3 V converter
    ttrack("VIN", 1, (28.7, 76), (28.7, 73.6), (27.4, 72.6)); ttrack("VIN", .6, (27.2, 72.05), (27.2, 73)); ttrack("VIN", 1, (28.7, 73.6), (30.3, 72.2), (33.4, 72.4)); tpour("VIN", F, [(26.3, 71.7), (28.9, 71.7), (29.4, 71.2), (34.9, 71.2), (34.9, 73.5), (29.8, 74.5), (29.8, 78.3), (27.6, 78.3), (27.6, 74), (26.3, 73.6)], 6, True)
    ttrack("VIN", .8, (27.4, 73.2), (25.9, 74.7), (18.4, 74.7), (17.9, 74.2), (17.9, 69.6), (16.4, 68.3))
    ttrack("Net-(U2-SW)", .6, (27.2, 71.09), (27.2, 68.7)); ttrack("Net-(U2-SW)", 1, (27.4, 69), (29.4, 67.6), (31, 66.8)); tpour("Net-(U2-SW)", F, [(26.2, 67.9), (29.2, 67.9), (30.1, 66), (34.4, 66), (34.4, 67.6), (30.4, 68), (28.4, 69.8), (28.2, 71.5), (26.3, 71.5)], 7, True)
    ttrack("Net-(U2-CB)", .3, (24.5, 71.09), (24.93, 68.7))
    ttrack("FB", .25, (24.5, 73), (23.4, 73), (23.1, 72.7), (23.1, 71), (21.9, 69.8), (20.9, 70.8), (20.9, 72), (19.9, 73))
    ttrack("+3V3", 1, (20.2, 66.2), (28.4, 66.2), (29.3, 65.3), (29.3, 64), (30.2, 63.1), (35.8, 63.1)); ttrack("+3V3", .3, (19.9, 66), (19.9, 69.8)); tpour("+3V3", F, [(19.5, 65.2), (28.6, 65.2), (28.9, 62.3), (34.6, 62.3), (34.6, 64), (30.4, 64), (29.8, 64.8), (29.8, 67.1), (19.5, 67.1)], 7, True)
    # ---- USB supply
    ttrack("VBUS_F", .8, (13.5, 64.2), (11.4, 66.3), (10.2, 67.9)); ttrack("VBUS_F", .8, (10.1, 68.3), (9.1, 70), (9.1, 72)); ttrack("VBUS_F", .3, (9.1, 72.9), (10.2, 74.05), (15.4, 74.05), (16.2, 73.3))
    ttrack("VBUS", .8, (9.05, 63.4), (11.3, 63.4)); tvia("VBUS", (11.3, 63.4)); ttrack("VBUS", .6, (11.3, 63.4), (11.3, 60.8), layer=B)
    # ---- each GND pad of the power parts gets its own via to the back
    for a, *b in (((30.3, 69.9), (31.5, 69.9)), ((10.4, 76.4), (8.7, 76.4)), ((23.6, 63.1), (23.6, 64.2)), ((27.3, 63.1), (27.3, 64.2)), ((24.5, 72.05), (25.1, 72.05), (25.7, 71.4), (25.7, 70.4)), ((12.2, 72.1), (13.3, 72.1)),
                  ((21.9, 73), (21.9, 71.8)), ((33.4, 69.4), (33.4, 70.5)), ((20.2, 63.1), (21.2, 63.1)), ((16.2, 71.2), (16.2, 70.1)), ((33.9, 76.4), (34.9, 76.4)), ((32.5, 79.6), (32.5, 80.7))):
        ttrack("GND", .3, a, *b); tvia("GND", b[-1], d=.7, h=.35)
    # ---- the supply for the contacts: from F3 down between channels 1 and 2, then along the back to every COM pin
    track("IN_COM", .8, (29.45, 44.2), (29.45, 45), (27.3, 47.2), (27.3, 66.5), (24.3, 69.5), (24.3, 106.9)); via("IN_COM", (24.3, 106.9)); track("IN_COM", .8, (24.3, 106.9), (24.3, 107.8), layer=B)
    track("IN_COM", .8, (CH[0]+10.77, 107.8), (CH[3]+10.77, 107.8), layer=B)
    for i, x in enumerate(CH):
        n, d = f"OUT{i+1}", x+5.9     # d: middle of the output transistor
        # ---- output: the transistor's tab spreads its heat into copper on both sides, joined by vias, and a wide track runs to the plug
        track(n, 1.5, (d, 89.5), (d, 92.5), (x+3.15, 95.25), (x+3.15, 110.5))
        pour(n, F, rect(d-3.4, 86.45, d+3.4, 94.9), 5, True); pour(n, B, rect(d-3.4, 81.5, d+3.4, 94.9), 5, True); via(n, *[(d+dx, y) for dx in (-2, 2) for y in (90.6, 92, 93.4)])
        track("GND", .8, (x+6.96, 110.5), (x+6.96, 97.8), (x+10.2, 94.56), (x+10.2, 92.5)); via("GND", (x+10.2, 92.5))
        track("IN_COM", .8, (x+10.77, 110.5), (x+10.77, 107.8), layer=B)
        # ---- feedback wire: straight from the plug through its resistor to the optocoupler, and its own GND return under the optocoupler
        track(f"IN{i+1}_WIRE", .5, (x+14.58, 110.5), (x+14.58, 105.5)); track(f"Net-(R{56+4*i}-Pad2)", .5, (x+14.2, 102.1), (x+13.3, 101.2), (x+13.3, 100.1)); track("GND", .5, (x+15.84, 99.8), (x+15.84, 93.1), (x+17.3, 92.2)); via("GND", (x+17.3, 92.2))
    # ---- the signals
    if auto and os.path.exists("tracks.json"):
        for t in json.load(open("tracks.json")):
            if len(t) == 5: v = pcbnew.PCB_VIA(bd); v.SetPosition(pcbnew.VECTOR2I(t[1], t[2])); v.SetWidth(t[3]); v.SetDrill(t[4])
            else: v = pcbnew.PCB_TRACK(bd); v.SetStart(pcbnew.VECTOR2I(t[1], t[2])); v.SetEnd(pcbnew.VECTOR2I(t[3], t[4])); v.SetWidth(t[5]); v.SetLayer(B if t[6] else F)
            v.SetNet(bd.FindNet(t[0])); bd.Add(v)
    if final:
        for layer in (F, B): pour("GND", layer, GROUND, 0)
