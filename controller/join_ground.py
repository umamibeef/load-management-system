"""Joins separate pieces of the GND areas with short tracks and vias. Used by make_board.py here and in ../switching after the areas are filled.
join(board, keepouts) adds the copper and returns how many pieces it could not reach. Fill the areas again afterwards."""
import heapq, math, numpy as np, pcbnew
STEP = .1
def join(bd, no_via=(), via=(.6, .3), width=.25, gap=.205, say=True, small=6):
    mm = pcbnew.FromMM; LAY = (pcbnew.F_Cu, pcbnew.B_Cu); e = bd.GetBoardEdgesBoundingBox(); X0, Y0 = e.GetLeft()/1e6, e.GetTop()/1e6; NX, NY = int(e.GetWidth()/1e6/STEP)+1, int(e.GetHeight()/1e6/STEP)+1
    xs = X0+np.arange(NX)*STEP; ys = Y0+np.arange(NY)*STEP
    def paint(grid, polys, value=True):
        for i in range(polys.OutlineCount()):
            rings = [polys.Outline(i)]+[polys.Hole(i, h) for h in range(polys.HoleCount(i))]; b = rings[0].BBox(); a0, a1 = max(0, int((b.GetLeft()/1e6-X0)/STEP)), min(NX, int((b.GetRight()/1e6-X0)/STEP)+2); b0, b1 = max(0, int((b.GetTop()/1e6-Y0)/STEP)), min(NY, int((b.GetBottom()/1e6-Y0)/STEP)+2)
            if a0 >= a1 or b0 >= b1: continue
            px, py = np.meshgrid(xs[a0:a1], ys[b0:b1], indexing="ij"); c = np.zeros(px.shape, bool)
            for r in rings:
                P = [(r.CPoint(k).x/1e6, r.CPoint(k).y/1e6) for k in range(r.PointCount())]
                for (x, y), (u, v) in zip(P, P[1:]+P[:1]):
                    if y != v: c ^= ((y > py) != (v > py)) & (px < (u-x)*(py-y)/(v-y)+x)
            grid[a0:a1, b0:b1][c] = value
    def grown(items, grow, layer):
        s = pcbnew.SHAPE_POLY_SET()
        for i in items:
            if i.IsOnLayer(layer): i.TransformShapeToPolygon(s, layer, mm(grow), mm(.01), pcbnew.ERROR_OUTSIDE)
        s.Simplify(); return s
    gnd = next(n for k, n in bd.GetNetsByName().items() if str(k).split("/")[-1] == "GND"); G = gnd.GetNetname(); pads = list(bd.GetPads()); base = [i for i in [*bd.GetTracks(), *pads, *[d for d in bd.GetDrawings() if d.IsOnCopperLayer()]] if i.GetNetname() != G]; r, R = width/2, via[0]/2
    zones = [z for z in bd.Zones() if not z.GetIsRuleArea()]; bar = [np.zeros((NX, NY), bool) for _ in LAY]; vbar = np.zeros((NX, NY), bool)
    for k, l in enumerate(LAY):
        paint(bar[k], grown(base, r+gap, l)); paint(vbar, grown(base, R+gap, l)); paint(vbar, grown(pads, R+.03, l))
        for z in zones:
            if z.IsOnLayer(l) and z.GetNetname() != G: s = pcbnew.SHAPE_POLY_SET(z.Outline()); s.Inflate(mm(r+.26), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(.01)); paint(bar[k], s); s.Inflate(mm(R-r), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(.01)); paint(vbar, s)
    o = pcbnew.SHAPE_POLY_SET(); bd.GetBoardPolygonOutlines(o, False) if bd.GetBoardPolygonOutlines.__code__.co_argcount > 1 else bd.GetBoardPolygonOutlines(o)
    s = pcbnew.SHAPE_POLY_SET(o); s.Deflate(mm(.55+r), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(.01)); ins = np.zeros((NX, NY), bool); paint(ins, s); bar = [b | ~ins for b in bar]; s.Deflate(mm(R-r), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(.01)); vin = np.zeros((NX, NY), bool); paint(vin, s); vbar |= ~vin
    for p in pads:
        if p.GetDrillSize().x: s = pcbnew.SHAPE_POLY_SET(); p.TransformShapeToPolygon(s, LAY[0], mm(max(0, .25+via[1]/2)), mm(.01), pcbnew.ERROR_OUTSIDE); paint(vbar, s)
    for t in bd.GetTracks():
        if t.GetClass() == "PCB_VIA": s = pcbnew.SHAPE_POLY_SET(); pcbnew.PCB_VIA(t).TransformShapeToPolygon(s, LAY[0], mm(max(0, .28+via[1]/2-.17)), mm(.01), pcbnew.ERROR_OUTSIDE); paint(vbar, s)
    for b in [*no_via, *[d.GetBoundingBox() for d in bd.GetDrawings() if d.GetClass() == "PCB_TEXT" or d.GetLayer() == pcbnew.F_SilkS and d.GetClass() == "PCB_SHAPE" and d.GetShape() == pcbnew.SHAPE_T_RECT]]: a, c = int(((b.GetLeft())/1e6-R-X0)/STEP), int((b.GetTop()/1e6-R-Y0)/STEP); vbar[max(0, a):max(0, int((b.GetRight()/1e6+R-X0)/STEP)+2), max(0, c):max(0, int((b.GetBottom()/1e6+R-Y0)/STEP)+2)] = True
    # the pieces: every filled area, joined where a GND via or through pin touches several
    P = []
    for z in zones:
        if z.GetNetname() == G:
            for k, l in enumerate(LAY):
                if z.IsOnLayer(l):
                    f = z.GetFilledPolysList(l)
                    for i in range(f.OutlineCount()): c = pcbnew.SHAPE_POLY_SET(f.Outline(i)); [c.AddHole(f.Hole(i, h)) for h in range(f.HoleCount(i))]; P.append([k, c])
    loose = [i for i in [*bd.GetTracks(), *pads] if i.GetNetname() == G]
    for i in loose:
        for k, l in enumerate(LAY):
            if i.IsOnLayer(l): c = pcbnew.SHAPE_POLY_SET(); i.TransformShapeToPolygon(c, l, 0, mm(.01), pcbnew.ERROR_INSIDE); P.append([k, c, id(i)])
    par = list(range(len(P)))
    def fd(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    BB = [c[1].BBox() for c in P]; first = {}
    for i, c in enumerate(P):
        if len(c) > 2: par[fd(i)] = fd(first.setdefault(c[2], i))
    for i in range(len(P)):
        for j in range(i):
            if P[i][0] == P[j][0] and fd(i) != fd(j) and BB[i].Intersects(BB[j]) and P[i][1].Collide(P[j][1], 1): par[fd(i)] = fd(j)
    own = [np.full((NX, NY), -1, int) for _ in LAY]
    for i, c in enumerate(P):
        s = pcbnew.SHAPE_POLY_SET(c[1]); q = len(c) < 3
        if q: s.Deflate(mm(.1), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(.01))
        paint(own[c[0]], s, i)
    size = {}
    for i, c in enumerate(P): size[fd(i)] = size.get(fd(i), 0)+c[1].Area()
    lut = np.array([fd(i) for i in range(len(P))]+[-1]); C = []; cells = {}
    for k in (0, 1):
        comp = lut[own[k]]; C.append(comp.tolist())
        for g in size: cells.setdefault(g, [])
        for x, y in zip(*(v.tolist() for v in np.nonzero(comp >= 0))): cells[C[k][x][y]].append((k, x, y))
    BR = [b.tolist() for b in bar]; VB = vbar.tolist(); fixed = {fd(first[id(p)]) for p in pads if id(p) in first}; big = max(size, key=size.get); lost = []
    if say: print("GND pieces:", len(size))
    while True:
        # pieces with a part on them must be joined, and large empty ones are worth it. Small empty ones are left out of the fill
        todo = [g for g in size if g != big and g not in lost and (g in fixed or size[g] > small*1e12)]
        if not todo: break
        me = min(todo, key=size.get); D = {c: 0 for c in cells[me]}; B = {}; q = [(0, c) for c in cells[me]]; heapq.heapify(q); end = None
        while q:
            d, u = heapq.heappop(q)
            if d > D[u]: continue
            k, x, y = u; o_ = C[k][x][y]
            if o_ not in (-1, me): end = u; break
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                v = (k, x+a, y+b)
                if 0 <= v[1] < NX and 0 <= v[2] < NY and (not BR[k][v[1]][v[2]] or C[k][v[1]][v[2]] not in (-1, me)):
                    w = d+math.hypot(a, b)*STEP
                    if w < D.get(v, 1e9): D[v] = w; B[v] = u; heapq.heappush(q, (w, v))
            v = (1-k, x, y)
            if not VB[x][y] and d+1 < D.get(v, 1e9): D[v] = d+1; B[v] = u; heapq.heappush(q, (d+1, v))
        if not end: lost.append(me); continue
        path = [end]
        while path[-1] in B: path.append(B[path[-1]])
        path.reverse(); at = lambda p: pcbnew.VECTOR2I(mm(float(xs[p[1]])), mm(float(ys[p[2]]))); z0 = 0
        for i in range(1, len(path)):
            if path[i][0] != path[i-1][0]:
                v = pcbnew.PCB_VIA(bd); v.SetPosition(at(path[i])); v.SetWidth(mm(via[0])); v.SetDrill(mm(via[1])); v.SetNet(gnd); bd.Add(v); z0 = i; x, y = path[i][1:]; n = int(.6/STEP)
                for a in range(max(0, x-n), min(NX, x+n+1)):
                    for b in range(max(0, y-n), min(NY, y+n+1)): VB[a][b] = True
                continue
            if i+1 == len(path) or path[i+1][0] != path[i][0] or tuple(np.subtract(path[i+1], path[i])) != tuple(np.subtract(path[i], path[i-1])):
                t = pcbnew.PCB_TRACK(bd); t.SetStart(at(path[z0])); t.SetEnd(at(path[i])); t.SetWidth(mm(width)); t.SetLayer(LAY[path[i][0]]); t.SetNet(gnd); bd.Add(t); z0 = i
        to = C[end[0]][end[1]][end[2]]; new = cells.pop(me)+[p for p in path if C[p[0]][p[1]][p[2]] == -1]
        for k, x, y in new: C[k][x][y] = to
        cells[to] += new; size[to] += size.pop(me)
        if me in fixed: fixed.discard(me); fixed.add(to)
        if to in lost: lost.remove(to)
    bad = [g for g in lost if g in fixed]
    for g in bad: a = cells[g][len(cells[g])//2]; say and print("  cannot reach the piece near", round(float(xs[a[1]]), 1), round(float(ys[a[2]]), 1), round(size[g]/1e12, 1), "mm2")
    # vias left in a piece with nothing on it do no work
    for t in list(bd.GetTracks()):
        if t.GetNetname() == G:
            p = t.GetPosition(); a = C[0 if t.IsOnLayer(LAY[0]) else 1][int(round((p.x/1e6-X0)/STEP))][int(round((p.y/1e6-Y0)/STEP))]
            if a != -1 and a != big and a not in fixed: bd.Delete(t)
    return len(bad)
