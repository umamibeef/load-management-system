"""The 45 degree rule for both boards: every track and every edge of a copper area is level, upright or at 45 degrees."""
import pcbnew
TOL = 2000      # nm
def off(a, b): dx, dy = abs(a.x-b.x), abs(a.y-b.y); return min(dx, dy) > TOL and abs(dx-dy) > TOL
def fix(bd, gap=.2):
    """Bends each odd-angled track into a level or upright piece and a 45 degree one, whichever order stays clear of everything else. Returns those with no room."""
    LAY = (pcbnew.F_Cu, pcbnew.B_Cu); rec = lambda i: [(i.GetNetname(), l, i.GetEffectiveShape(l), i.GetBoundingBox()) for l in LAY if i.IsOnLayer(l)]; seen = [r for i in [*bd.GetTracks(), *bd.GetPads(), *[d for d in bd.GetDrawings() if d.IsOnCopperLayer()]] for r in rec(i)]; bans = [z for z in bd.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowTracks()]; left = []
    solid = [z for z in bd.Zones() if not z.GetIsRuleArea() and z.GetAssignedPriority() > 0]
    def clear(t):
        l = t.GetLayer(); q = t.GetEffectiveShape(l); bb = t.GetBoundingBox(); bb.Inflate(pcbnew.FromMM(gap+.05))
        return not any(m == l and n != t.GetNetname() and b.Intersects(bb) and q.Collide(s, pcbnew.FromMM(gap)) for n, m, s, b in seen) and not any(z.IsOnLayer(l) and z.Outline().Collide(q, 0) for z in bans) and not any(z.IsOnLayer(l) and z.GetNetname() != t.GetNetname() and z.Outline().Collide(q, pcbnew.FromMM(.27)) for z in solid)
    for t in list(bd.GetTracks()):
        if t.GetClass() != "PCB_TRACK" or not off(t.GetStart(), t.GetEnd()): continue
        a, b = t.GetStart(), t.GetEnd(); dx, dy = b.x-a.x, b.y-a.y; m = min(abs(dx), abs(dy)); d = pcbnew.VECTOR2I(m if dx > 0 else -m, m if dy > 0 else -m); half = pcbnew.VECTOR2I(d.x//2, d.y//2); done = False
        for path in ((a, a+d, b), (a, b-d, b), (a, a+half, b-(d-half), b)):
            new = []
            for p, q in zip(path, path[1:]):
                if (p-q).EuclideanNorm() < 100: continue
                n = pcbnew.PCB_TRACK(bd); n.SetStart(p); n.SetEnd(q); n.SetWidth(t.GetWidth()); n.SetLayer(t.GetLayer()); n.SetNet(t.GetNet()); n.SetLocked(t.IsLocked()); new.append(n)
            if all(clear(n) for n in new):
                for n in new: bd.Add(n); seen.extend(rec(n))
                bd.Delete(t); done = True; break
        if not done: left.append((t.GetNetname(), round(a.x/1e6, 2), round(a.y/1e6, 2), round(b.x/1e6, 2), round(b.y/1e6, 2)))
    return left
def check(bd):
    """What still breaks the rule: tracks, then edges of copper areas and no-copper areas."""
    T = [(t.GetNetname(), round(t.GetStart().x/1e6, 2), round(t.GetStart().y/1e6, 2)) for t in bd.GetTracks() if t.GetClass() == "PCB_TRACK" and off(t.GetStart(), t.GetEnd())]; Z = []
    for z in bd.Zones():
        for i in range(z.Outline().OutlineCount()):
            L = z.Outline().Outline(i); n = L.PointCount(); Z += [(z.GetNetname() or z.GetZoneName(), round(L.CPoint(k).x/1e6, 2), round(L.CPoint(k).y/1e6, 2)) for k in range(n) if off(L.CPoint(k), L.CPoint((k+1) % n))]
    return T, Z
def square(s):
    """An inset outline can end up with a tiny slanted edge where a corner was cut: put the plain corner back."""
    o = s.Outline(0); q = [(o.CPoint(k).x, o.CPoint(k).y) for k in range(o.PointCount())]; k = 0
    while k < len(q):
        (ax, ay), (bx, by), (px, py) = q[k], q[(k+1) % len(q)], q[k-1]
        if 0 < abs(ax-bx) < 1e5 and 0 < abs(ay-by) < 1e5:
            q[k] = (bx, ay) if abs(py-ay) < TOL else (ax, by); del q[(k+1) % len(q)]
        k += 1
    n = pcbnew.SHAPE_POLY_SET(); n.NewOutline(); [n.Append(int(x), int(y)) for x, y in q]; return n
