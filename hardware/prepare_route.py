"""Writes the starting board for a router: placement, the hand-drawn copper (locked), the copper areas, and the no-go areas.  prepare_route.py <output.kicad_pcb> [net ...]
With nets named, it keeps the finished tracks of all the others, so only those are routed again."""
import shutil, sys, pcbnew, route_board as rb
bd = pcbnew.LoadBoard("LS-RU-CTRL.kicad_pcb"); F, B = rb.F, rb.B; BOTH = (F, B)
for t in list(bd.GetTracks()): bd.Delete(t)
for z in list(bd.Zones()): bd.Delete(z)
redo = sys.argv[2:]; rb.apply(bd, auto=bool(redo))
if redo:
    for t in list(bd.GetTracks()):
        if not t.IsLocked() and t.GetNetname().split("/")[-1] in redo: bd.Delete(t)
def keep(name, layers, a, b, c, d):
    z = pcbnew.ZONE(bd); z.SetIsRuleArea(True); z.SetZoneName(name); s = pcbnew.LSET()
    for l in layers: s.AddLayer(l)
    z.SetLayerSet(s); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(False); o = z.Outline(); o.NewOutline()
    for p in ((a, b), (c, b), (c, d), (a, d)): o.Append(rb.mm(p[0]), rb.mm(p[1]))
    bd.Add(z)
keep("power", BOTH, 8, 62, 35.2, 78.4); keep("power2", BOTH, 8, 78.4, 31, 83.6); keep("inputs", BOTH, 33.2, 84.1, 82, 107.4)
keep("clip left", (B,), 0, 27.4, 9.7, 70.9); keep("clip right", (B,), 72.3, 31.7, 82, 70.9)
keep("label", (F,), 6, 8, 35.1, 18.4); keep("cooling", (B,), 8, -1, 34.6, 29.2); keep("left edge", BOTH, 0, 62, 7.9, 107.4)
for d in bd.GetDrawings():      # no via holes in the printed words
    if d.GetClass() == "PCB_TEXT" and d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
        b = d.GetBoundingBox(); keep("text", BOTH, *(v/1e6 for v in (b.GetLeft(), b.GetTop()+2e5, b.GetRight(), b.GetBottom()-2e5))); list(bd.Zones())[-1].SetDoNotAllowTracks(False)
pcbnew.ZONE_FILLER(bd).Fill(bd.Zones()); out = sys.argv[1]; bd.Save(out)
for e in ("kicad_pro", "kicad_dru"): shutil.copy("LS-RU-CTRL."+e, out[:-9]+e)
