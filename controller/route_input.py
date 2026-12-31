"""Writes what route.cpp needs: route_input.py <board from prepare_route.py> <output.txt>
All on a 0.1 mm grid. For each cell, who already blocks a thin track, a wide track or a via there, and for each net the groups of copper it has to join."""
import sys, collections, pcbnew
bd = pcbnew.LoadBoard(sys.argv[1]); EDGE = pcbnew.SHAPE_POLY_SET(); bd.GetBoardPolygonOutlines(EDGE, True); P = EDGE.Outline(0); G = 100000; W, H = round(P.BBox().GetRight()/G), round(P.BBox().GetBottom()/G); mm = lambda v: int(round(v*1e6)); LAY = (pcbnew.F_Cu, pcbnew.B_Cu)
THIN, WIDE, VIA, CL = mm(.2), mm(.4), mm(.6), mm(.2); BIG = {"+3V3", "+24V", "IN_COM", "LID_3V3", "VBUS", "VBUS_F", "MASTER", "CANH", "CANL", "V24_OUT", "V24_COM", "MODULE_3V3"}; short = lambda n: n.split("/")[-1]
if not any(f.GetReference() == "U1" and "ESP32" in f.GetFPIDAsString() for f in bd.GetFootprints()): BIG -= {"+3V3"}      # the switching module takes only 15 mA, and its metering chip has fine pins
nets = sorted({p.GetNetname() for p in bd.GetPads()} - {""}); ID = {n: i for i, n in enumerate(nets)}
M = [{} for _ in range(6)]      # thin front, thin back, wide front, wide back, via, and nothing
def put(m, c, n):
    o = M[m].get(c); M[m][c] = n if o is None or o == n else -1
def cells(shape, bb, gap):
    for x in range(max(3, (bb.GetLeft()-gap)//G), min(W-3, (bb.GetRight()+gap)//G+1)+1):
        for y in range(max(3, (bb.GetTop()-gap)//G), min(H-3, (bb.GetBottom()+gap)//G+1)+1):
            if shape.Collide(pcbnew.VECTOR2I(x*G, y*G), gap): yield x*H+y
def block(shape, bb, k, n, gap, wires=True, vias=True):
    if wires: [put(k, c, n) for c in cells(shape, bb, gap+THIN//2)]; [put(2+k, c, n) for c in cells(shape, bb, gap+WIDE//2)]
    if vias: [put(4, c, n) for c in cells(shape, bb, gap+VIA//2)]
for i in [*bd.GetTracks(), *bd.GetPads(), *[d for d in bd.GetDrawings() if d.IsOnCopperLayer()]]:
    n = ID.get(i.GetNetname(), -1) if hasattr(i, "GetNetname") else -1
    for k, l in enumerate(LAY):
        if i.IsOnLayer(l):
            block(i.GetEffectiveShape(l), i.GetBoundingBox(), k, n, CL+mm(.01))
            if i.GetClass() == "PAD" and not i.GetDrillSize().x: [put(4, c, -1) for c in cells(i.GetEffectiveShape(l), i.GetBoundingBox(), mm(.32))]      # no via hole in a solder pad
    d = i.GetDrillSize().x if i.GetClass() == "PAD" else i.GetDrill() if i.GetClass() == "PCB_VIA" else 0
    if d: q = i.GetPosition(); c = pcbnew.SHAPE_SEGMENT(q, pcbnew.VECTOR2I(q.x+10, q.y), d); [put(4, q, -1) for q in cells(c, i.GetBoundingBox(), mm(.42))]      # holes keep apart, whatever the net
for z in bd.Zones():
    rule = z.GetIsRuleArea(); n = -1 if rule else ID[z.GetNetname()]
    if not rule and z.GetAssignedPriority() == 0: continue
    for k, l in enumerate(LAY):
        if z.IsOnLayer(l): block(z.Outline(), z.GetBoundingBox(), k, n, 0 if rule else mm(.27), not rule or z.GetDoNotAllowTracks(), not rule or z.GetDoNotAllowVias())
for x in range(W+1):
    for y in range(H+1):
        p = pcbnew.VECTOR2I(x*G, y*G); c = x*H+y; d = P.Distance(p, True) if P.PointInside(p) else 0
        if d < mm(.62): put(0, c, -1); put(1, c, -1)
        if d < mm(.72): put(2, c, -1); put(3, c, -1)
        if d < mm(.82): put(4, c, -1)
import json; json.dump([[t.GetNetname(), t.GetStart().x, t.GetStart().y] + ([t.GetWidth(F_), t.GetDrill()] if t.GetClass() == "PCB_VIA" else [t.GetEnd().x, t.GetEnd().y, t.GetWidth(), int(t.GetLayer() == LAY[1])]) for F_ in LAY[:1] for t in bd.GetTracks() if short(t.GetNetname()) == "GND" and not t.IsLocked()], open(sys.argv[2]+".gnd", "w"))      # the GND holes made before routing go with the result
out = open(sys.argv[2], "w"); print(W, H, len(nets), file=out)
for m in range(5): print(len(M[m]), *(f"{c} {n}" for c, n in M[m].items()), file=out)
def groups(n):
    its = [i for i in [*bd.GetTracks(), *bd.GetPads()] if i.GetNetname() == n] + [z for z in bd.Zones() if not z.GetIsRuleArea() and z.GetNetname() == n and z.GetAssignedPriority() > 0]; up = list(range(len(its)))
    def f(a):
        while up[a] != a: a = up[a]
        return a
    S = [{l: i.Outline() if i.GetClass() == "ZONE" else i.GetEffectiveShape(l) for l in LAY if i.IsOnLayer(l)} for i in its]
    for a in range(len(its)):
        for b in range(a):
            if f(a) != f(b) and any(l in S[b] and (S[a][l].Collide(S[b][l], 0) if its[a].GetClass() == "ZONE" else S[b][l].Collide(S[a][l], 0)) for l in S[a]): up[f(a)] = f(b)
    g = collections.defaultdict(set)
    for q, i in enumerate(its):
        for k, l in enumerate(LAY):
            if l in S[q]:
                inside = {c*2+k for c in cells(S[q][l], i.GetBoundingBox(), 0)}
                if i.GetClass() == "PAD": p = i.GetPosition(); r = i.GetBoundingBox(); w, h = r.GetWidth()*.3, r.GetHeight()*.3; mid_ = {c for c in inside if abs(c//2//H*G-p.x) <= max(w, 1e5) and abs(c//2%H*G-p.y) <= max(h, 1e5)}; inside = mid_ or inside      # end a track well inside the pad
                g[f(q)] |= inside
    return [v for v in g.values() if v]
for n in nets:
    g = groups(n) if short(n) != "GND" and not short(n).startswith("unconnected") else []
    if len(g) < 2: g = []
    print(n.replace(" ", "~"), int(short(n) in BIG), len(g), *(f"{len(v)} " + " ".join(map(str, v)) for v in g), file=out)
