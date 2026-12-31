"""Writes the starting board for a router: placement without tracks, plus no-go areas for via holes in printed words and solder pads.  prepare_route.py <output.kicad_pcb>
Run with KiCad's own Python after "make_board.py bare"."""
import shutil, sys, pcbnew
bd = pcbnew.LoadBoard("LMS-S.kicad_pcb"); mm = pcbnew.FromMM
def keep(b, tracks=False):
    z = pcbnew.ZONE(bd); z.SetIsRuleArea(True); s = pcbnew.LSET(); s.AddLayer(pcbnew.F_Cu); s.AddLayer(pcbnew.B_Cu); z.SetLayerSet(s); z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetDoNotAllowZoneFills(False); o = z.Outline(); o.NewOutline()
    for x, y in ((b.GetLeft(), b.GetTop()), (b.GetRight(), b.GetTop()), (b.GetRight(), b.GetBottom()), (b.GetLeft(), b.GetBottom())): o.Append(x, y)
    bd.Add(z)
for d in list(bd.GetDrawings()):
    if d.GetClass() == "PCB_TEXT": keep(d.GetBoundingBox())
for t in bd.GetTracks(): t.SetLocked(True)   # the GND vias
for f in bd.GetFootprints():
    for p in f.Pads():
        if not p.GetDrillSize().x: keep(p.GetBoundingBox())
for x in (25.65, 58.65): keep(pcbnew.BOX2I(pcbnew.VECTOR2I(mm(x-1), mm(37.2)), pcbnew.VECTOR2I(mm(2), mm(11))), True)   # the case holds the board here
def box(a, b, c, d): return pcbnew.BOX2I(pcbnew.VECTOR2I(mm(a), mm(b)), pcbnew.VECTOR2I(mm(c-a), mm(d-b)))
keep(box(37.2, .9, 54, 10.9))      # no holes in the label on the back
keep(box(54.4, .4, 61.4, 6.9), True)   # the output's cooling area
keep(box(62.2, 33.5, 73.3, 47), True); keep(box(66, 28, 73.3, 47), True)   # 5 mm around the feedback wire
pcbnew.ZONE_FILLER(bd).Fill(bd.Zones()); bd.Save(sys.argv[1])
for e in ("kicad_pro", "kicad_dru"): shutil.copy("LMS-S."+e, sys.argv[1][:-9]+e)
