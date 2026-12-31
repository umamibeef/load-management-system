"""Writes the starting board for a router: placement, the hand-drawn copper (locked), the copper areas, and the no-go areas.  prepare_route.py <output.kicad_pcb> [net ...]
With nets named, it keeps the finished tracks of all the others, so only those are routed again."""
import shutil, sys, pcbnew, route_board as rb
bd = pcbnew.LoadBoard("LMS-C.kicad_pcb"); F, B = rb.F, rb.B; BOTH = (F, B)
for t in list(bd.GetTracks()): bd.Delete(t)
for z in list(bd.Zones()): bd.Delete(z)
redo = sys.argv[2:]; rb.apply(bd, auto=bool(redo))
if redo:
    for t in list(bd.GetTracks()):
        if not t.IsLocked() and t.GetNetname().split("/")[-1] in redo: bd.Delete(t)
rb.stitch(bd, grid=False)      # the GND vias go in first, so that the signals leave room for them
def keep(name, layers, a, b, c, d):
    z = pcbnew.ZONE(bd); z.SetIsRuleArea(True); z.SetZoneName(name); s = pcbnew.LSET()
    for l in layers: s.AddLayer(l)
    z.SetLayerSet(s); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(False); o = z.Outline(); o.NewOutline()
    for p in ((a, b), (c, b), (c, d), (a, d)): o.Append(rb.mm(p[0]), rb.mm(p[1]))
    bd.Add(z)
keep("converter", (B,), 27.5, 44-rb.UP, 46.5, 66.5-rb.UP)      # an unbroken GND area under the converter
for net, layer, pts, pri in rb.POURS:      # no foreign tracks through the power areas that nothing else has to leave
    if net in ("FUSED", "VIN", "SW"):
        z = pcbnew.ZONE(bd); z.SetIsRuleArea(True); z.SetZoneName("power"); z.SetLayer(layer); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(False); o = z.Outline(); o.NewOutline(); [o.Append(rb.mm(x), rb.mm(y)) for x, y in pts]; bd.Add(z)
keep("antenna", BOTH, 54.6, 0, 74.6, 7.3); keep("label", (B,), rb.LX-.6, rb.LY-.6, rb.LX+rb.LW+.6, rb.LY+rb.LH+.6)
for d in bd.GetDrawings():      # no via holes in the printed words
    if d.GetClass() == "PCB_TEXT" and d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
        b = d.GetBoundingBox(); keep("text", BOTH, *(v/1e6 for v in (b.GetLeft(), b.GetTop()+2e5, b.GetRight(), b.GetBottom()-2e5))); list(bd.Zones())[-1].SetDoNotAllowTracks(False)
for f in bd.GetFootprints():      # no via holes inside solder pads
    for p in f.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: b = p.GetBoundingBox(); b.Inflate(rb.mm(.3)); keep('peg', BOTH, *(v/1e6 for v in (b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom())))
        if not p.GetDrillSize().x and f.GetReference() != "U1": b = p.GetBoundingBox(); keep("pad", BOTH, *(v/1e6 for v in (b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom()))); list(bd.Zones())[-1].SetDoNotAllowTracks(False)
pcbnew.ZONE_FILLER(bd).Fill(bd.Zones()); out = sys.argv[1]; bd.Save(out)
for e in ("kicad_pro", "kicad_dru"): shutil.copy("LMS-C."+e, out[:-9]+e)
