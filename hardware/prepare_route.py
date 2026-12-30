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
keep("power", BOTH, 8.1, 24.84, 35.3, 41.24); keep("power2", BOTH, 12.3, 19.64, 35.3, 24.84); keep("channel plugs", BOTH, 0, 95.1, 86, 117.5)
keep("clip left", (B,), 0, 32.3, 9.7, 76); keep("clip right", (B,), 76.3, 31.7, 86, 76); keep("label", (F,), 27.9, 47.6, 56.9, 58)
for x in rb.CH: keep("cooling", (B,), x+2.3, 81.3, x+9.5, 95.1)
for d in bd.GetDrawings():      # no via holes in the printed words
    if d.GetClass() == "PCB_TEXT" and d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
        b = d.GetBoundingBox(); keep("text", BOTH, *(v/1e6 for v in (b.GetLeft(), b.GetTop()+2e5, b.GetRight(), b.GetBottom()-2e5))); list(bd.Zones())[-1].SetDoNotAllowTracks(False)
for f in bd.GetFootprints():      # no via holes inside solder pads
    for p in f.Pads():
        if not p.GetDrillSize().x and f.GetReference() != "U1": b = p.GetBoundingBox(); keep("pad", BOTH, *(v/1e6 for v in (b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom()))); list(bd.Zones())[-1].SetDoNotAllowTracks(False)
pcbnew.ZONE_FILLER(bd).Fill(bd.Zones()); out = sys.argv[1]; bd.Save(out)
for e in ("kicad_pro", "kicad_dru"): shutil.copy("LS-RU-CTRL."+e, out[:-9]+e)
