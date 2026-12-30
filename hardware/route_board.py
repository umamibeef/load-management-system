#!/usr/bin/env python3
"""Tracks and copper areas for the control board.

The copper that matters is drawn here by hand: power, the converter, the cooling areas of the outputs and the input wires.
The ordinary signals are in tracks.json. A small router of our own laid them, KiCadRoutingTools (github.com/drandyhaas/KiCadRoutingTools) finished them, and three were moved by hand.
make_board.py calls apply(). If parts move, tracks.json no longer fits: run prepare_route.py and route again.
"""
import json, os, pcbnew
mm = lambda v: int(round(v*1e6)); V = lambda p: pcbnew.VECTOR2I(mm(p[0]), mm(p[1]))
F, B = pcbnew.F_Cu, pcbnew.B_Cu
W, H = 82, 107.5
GROUND = [(.6, -4.4), (81.4, -4.4), (81.4, 83.75), (33.05, 83.75), (33.05, 106.9), (.6, 106.9)]   # leaves out the input wires' corner on both sides
XC = [10.64 + 7.15*(3-i) for i in range(4)]; XP = [26.48, 22.68, 18.86, 15.05]   # the four output transistors, and their pins on J2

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
    # ---- trunk power, from J1 up the left edge and along the row
    track("TRUNK_24V", 1.5, (15.05, 100), (15.05, 98.2), (13, 96), (11.5, 94)); pour("TRUNK_24V", F, [(8.8, 91.3), (14, 91.3), (14, 96), (16.4, 98), (16.4, 103), (13.4, 103), (13.4, 98.6), (8.8, 97)], 5, True)
    track("FUSED", 1.5, (10.91, 87.2), (10.6, 82)); track("FUSED", 1.5, (11, 81), (13.4, 79), (15.8, 76.8)); pour("FUSED", F, [(8.8, 79.2), (12.2, 79.2), (12.2, 75), (17.4, 75), (17.4, 78.9), (14.6, 78.9), (14.6, 89.6), (8.8, 89.6)], 5, True)
    track("+24V", 1.5, (16.2, 81.9), (28.7, 81.9)); track("+24V", 1.2, (20.65, 79.5), (20.65, 81.9)); track("+24V", .8, (28.7, 81.9), (30.5, 80.1), (30.5, 77.4), (31.6, 76.4)); pour("+24V", F, [(15.1, 79.5), (22, 78.4), (22, 80.8), (29.9, 80), (29.9, 75.6), (32.4, 75.6), (32.4, 77.6), (31, 78.4), (31, 83.4), (15.1, 83.4)], 5, True)
    via("+24V", (18.2, 82.4)); track("+24V", .8, (18.2, 82.4), (17.8, 82), (17.8, 60.8), layer=B)
    # ---- 3.3 V converter
    track("VIN", 1, (28.7, 76), (28.7, 73.6), (27.4, 72.6)); track("VIN", .6, (27.2, 72.05), (27.2, 73)); track("VIN", 1, (28.7, 73.6), (30.3, 72.2), (33.4, 72.4)); pour("VIN", F, [(26.3, 71.7), (28.9, 71.7), (29.4, 71.2), (34.9, 71.2), (34.9, 73.5), (29.8, 74.5), (29.8, 78.3), (27.6, 78.3), (27.6, 74), (26.3, 73.6)], 6, True)
    track("VIN", .8, (27.4, 73.2), (25.9, 74.7), (18.4, 74.7), (17.9, 74.2), (17.9, 69.6), (16.4, 68.3))
    track("Net-(U2-SW)", .6, (27.2, 71.09), (27.2, 68.7)); track("Net-(U2-SW)", 1, (27.4, 69), (29.4, 67.6), (31, 66.8)); pour("Net-(U2-SW)", F, [(26.2, 67.9), (29.2, 67.9), (30.1, 66), (34.4, 66), (34.4, 67.6), (30.4, 68), (28.4, 69.8), (28.2, 71.5), (26.3, 71.5)], 7, True)
    track("Net-(U2-CB)", .3, (24.5, 71.09), (24.93, 68.7))
    track("FB", .25, (24.5, 73), (23.4, 73), (23.1, 72.7), (23.1, 71), (21.9, 69.8), (20.9, 70.8), (20.9, 72), (19.9, 73))
    track("+3V3", 1, (20.2, 66.2), (28.4, 66.2), (29.3, 65.3), (29.3, 64), (30.2, 63.1), (35.8, 63.1)); track("+3V3", .3, (19.9, 66), (19.9, 69.8)); pour("+3V3", F, [(19.5, 65.2), (28.6, 65.2), (28.9, 62.3), (34.6, 62.3), (34.6, 64), (30.4, 64), (29.8, 64.8), (29.8, 67.1), (19.5, 67.1)], 7, True)
    # ---- USB supply
    track("VBUS_F", .8, (13.5, 64.2), (11.4, 66.3), (10.2, 67.9)); track("VBUS_F", .8, (10.1, 68.3), (9.1, 70), (9.1, 72)); track("VBUS_F", .3, (9.1, 72.9), (10.2, 74.05), (15.4, 74.05), (16.2, 73.3))
    track("VBUS", .8, (9.05, 63.4), (11.3, 63.4)); via("VBUS", (11.3, 63.4)); track("VBUS", .6, (11.3, 63.4), (11.3, 60.8), layer=B)
    # ---- each GND pad of the power parts gets its own via to the back
    for a, *b in (((30.3, 69.9), (31.5, 69.9)), ((10.4, 76.4), (8.7, 76.4)), ((23.6, 63.1), (23.6, 64.2)), ((27.3, 63.1), (27.3, 64.2)), ((24.5, 72.05), (25.1, 72.05), (25.7, 71.4), (25.7, 70.4)), ((12.2, 72.1), (13.3, 72.1)),
                  ((21.9, 73), (21.9, 71.8)), ((33.4, 69.4), (33.4, 70.5)), ((20.2, 63.1), (21.2, 63.1)), ((16.2, 71.2), (16.2, 70.1)), ((33.9, 76.4), (34.9, 76.4)), ((32.5, 79.6), (32.5, 80.7))):
        track("GND", .3, a, *b); via("GND", b[-1], d=.7, h=.35)
    # ---- outputs: each transistor's tab spreads its heat into copper on both sides, joined by vias
    for i, (x, p) in enumerate(zip(XC, XP)):
        n = f"OUT{i+1}"; track(n, 1.5, (x, 22.3), (x, 9), (p, 5), (p, 2.2), layer=B)   # on the back, because the label is in front
        a, b = x-3.4, x+3.4
        pour(n, F, rect(a, 18.8, b, 29.1), 5, True); pour(n, B, [(p-1.75, -.4), (p+1.75, -.4), (p+1.75, 4.6), (b, 8.6), (b, 29.1), (a, 29.1), (a, 8.6), (p-1.75, 4.6)], 5, True)
        via(n, *[(x+dx, y) for dx in (-2, 2) for y in (19.7, 21.1, 22.5)])
    track("Net-(Q1-B)", .25, (9.14, 56.1), (8.9, 55.8), (8.9, 51.1), (9.25, 50.75), (14.4, 50.75), (15.7, 52))   # over the top of the master switch
    # ---- input wires: straight from J3 through their resistors to the optocouplers, and each one's own GND return under its optocoupler
    track("IN_COM", .8, (32.8, 103.4), (36.4, 103.4), (38.6, 101.2), (40.24, 101.2)); track("+24V", .8, (29.4, 82.4), (29.4, 84.1), (30, 84.7), (35.6, 84.7), (35.9, 85), (35.9, 98.2), (35.1, 98.95), (32.8, 98.95))
    for k in range(8):
        j, r, u = 44.05 + 3.81*k, 39.42 + 4.61*k, 38.22 + 4.61*k
        track(f"IN{k+1}_WIRE", .5, (j, 100.5), (j, 98.2), (r + max(-1, min(1, j-r)), 95.4)); track(f"Net-(R{56+4*k}-Pad2)", .5, (r-.6, 92), (u, 90.6), (u, 89.8)); track("GND", .5, (u+2.55, 89.8), (u+2.55, 83.5))
    # ---- the signals
    if auto and os.path.exists("tracks.json"):
        for t in json.load(open("tracks.json")):
            if len(t) == 5: v = pcbnew.PCB_VIA(bd); v.SetPosition(pcbnew.VECTOR2I(t[1], t[2])); v.SetWidth(t[3]); v.SetDrill(t[4])
            else: v = pcbnew.PCB_TRACK(bd); v.SetStart(pcbnew.VECTOR2I(t[1], t[2])); v.SetEnd(pcbnew.VECTOR2I(t[3], t[4])); v.SetWidth(t[5]); v.SetLayer(B if t[6] else F)
            v.SetNet(bd.FindNet(t[0])); bd.Add(v)
    if final:
        for layer in (F, B): pour("GND", layer, GROUND, 0)
