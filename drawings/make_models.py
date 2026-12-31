"""Builds the real shape of every bought part for the 3D view and saves them in part-models.json. Run get_models.sh first, then:
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd make_models.py
Maker files are used as they are. The rest are modelled from the makers' dimension drawings, named beside each one. Units are mm.
Every part: x to the right, y up, z away from the back wall. Origin: middle of the part and its mounting face, or for rail parts the middle of the rail and the face that rests on it."""
import array, base64, json, math, os
import FreeCAD, Part, MeshPart
from FreeCAD import Vector as V
HERE = os.environ.get("LMS_IMAGES") or os.getcwd(); M = {}
def B(x, y, z, w, h, d): return Part.makeBox(w, h, d, V(x, y, z))  # from its lowest corner
def C(x, y, z, r, l, ax="z"): return Part.makeCylinder(r, l, V(x, y, z), {"x": V(1, 0, 0), "y": V(0, 1, 0), "z": V(0, 0, 1)}[ax])
def fuse(*s): return s[0] if len(s) == 1 else s[0].fuse(list(s[1:]))
def rnd(s, r, pick):  # rounds the edges that pick(edge middle, edge direction) selects
    e = [q for q in s.Edges if isinstance(q.Curve, (Part.Line, Part.LineSegment)) and pick(q.CenterOfMass, (q.Vertexes[1].Point-q.Vertexes[0].Point).normalize())]
    return s.makeFillet(r, e) if e else s
up = lambda c, d: abs(d.z) > .99
def prism(pts, x, w):  # a side profile, given as (y, z), stretched along x
    p = [V(x, a, b) for a, b in pts]; return Part.Face(Part.makePolygon(p+[p[0]])).extrude(V(w, 0, 0))
def hexa(z, af, l, ax="y", at=(0, 0)):
    r = af/2/math.cos(math.pi/6); q = [(r*math.cos(math.pi/3*i), r*math.sin(math.pi/3*i)) for i in range(6)]
    p = [V(a+at[0], z, b+at[1]) for a, b in q]; return Part.Face(Part.makePolygon(p+[p[0]])).extrude(V(0, l, 0))
def mesh(s, tol):
    m = MeshPart.meshFromShape(Shape=s, LinearDeflection=tol, AngularDeflection=.6, Relative=False); pts, tri = m.Topology; used = {}; idx = array.array("I"); pos = array.array("h")
    for t in tri:
        for i in t:
            if i not in used: used[i] = len(used); pos.extend(int(round(100*v)) for v in pts[i])
            idx.append(used[i])
    return {"p": base64.b64encode(pos.tobytes()).decode(), "i": base64.b64encode(idx.tobytes()).decode()}, len(tri)
def save(name, *parts, tol=.12):
    n = 0; M[name] = []
    for c, s, *a in parts: m, k = mesh(s, tol); n += k; M[name].append({"c": c, "a": a[0] if a else 1, **m})
    b = Part.makeCompound([q[1] for q in parts]).BoundBox; print(f"{name:10} {b.XLength:7.1f} x {b.YLength:6.1f} x {b.ZLength:6.1f}   x {b.XMin:.1f}..{b.XMax:.1f}  y {b.YMin:.1f}..{b.YMax:.1f}  z {b.ZMin:.1f}..{b.ZMax:.1f}   {n} triangles", flush=True)
STEEL, BRASS, COPPER, BLACK, CREAM = "#c3cbd0", "#c9a24a", "#c98a5a", "#262b2f", "#e9e2cc"

# --- maker files. They lie with the rail along Z and Y pointing away from it. rx, seat: rail centre and rail face in the file
def step(f, rx, seat, turn=1):
    s = Part.read(f"{HERE}/models/{f}"); m = FreeCAD.Matrix(0, 0, 1, 0, turn, 0, 0, -turn*rx, 0, 1, 0, -seat, 0, 0, 0, 1) if turn > 0 else FreeCAD.Matrix(0, 0, -1, 0, -1, 0, 0, rx, 0, 1, 0, -seat, 0, 0, 0, 1)
    s = s.transformGeometry(m) if False else s.copy(); s.transformShape(m); return s
save("fuse1", ("#3a4046", step("EHCC1DU.STEP", 1.1, -47.7)), tol=.25)
s = step("EHCC2DU.STEP", 1.1, -47.7); s.translate(V(8.755, 0, 0)); save("fuse2", ("#3a4046", s), tol=.25)
save("term", ("#c9cdd0", step("KN-T4GRY.STEP", 0, -22.5)), tol=.2)
g = step("KN-G4.STEP", 0, -22.1).Solids; g.sort(key=lambda q: -q.Volume); save("ground", ("#5f9f3a", g[0]), (STEEL, Part.makeCompound(g[1:])), tol=.2)
save("bracket", ("#9aa1a6", step("KN-EB3.STEP", 2.5, -11.1)), tol=.2)

# --- ABB definite-purpose contactors, 1SXU100114C0201 pages 9 and 10. Origin: middle of the base plate
def slot(x, y, w, h): return fuse(B(x-(w-h)/2, y-h/2, -1, w-h, h, 6), C(x-(w-h)/2, y, -1, h/2, 6), C(x+(w-h)/2, y, -1, h/2, 6))
def contactor(name, W, H, D, low, high, zs, pitch, scr, cover, tabz, tabl, tabo, coil, big):
    foot = (H-low)/2-2.5; plate = fuse(B(-W/2, -H/2, 0, W, foot, 1.3), B(-W/2, H/2-foot, 0, W, foot, 1.3), B(-W/2, -low/2-1.5, 2, W, low+3, 1.3), *[B(-W/2, k*(low/2+2)-1.25, 0, W, 2.5, 3.3) for k in (-1, 1)])
    t = [(-22.2, 41.4), (22.2, 41.4), (-23.75, -41.4), (23.75, -41.4)] if big else [(sx*25.4, sy*41.3) for sx in (-1, 1) for sy in (-1, 1)]
    plate = plate.cut([slot(x, y, 12.5 if big else 11.55, 5.9 if big else 5.2) for x, y in t]+[C(0, H/2-13.5, -1, 5.65, 6), B(-2.6, H/2-11, -1, 5.2, 7, 6), C(0, H/2-4, -1, 2.6, 6), B(-2.6, -H/2-1, -1, 5.2, 10, 6)])
    lo = rnd(B(-W/2+1, -low/2, 3.3, W-2, low, zs-3.3), 1.5, up) if big else None
    hi = rnd(B(-W/2, -high/2, zs, W, high, D-1.2-zs), 3 if big else 1.5, lambda c, d: abs(d.x) > .99 and c.z > D-3)
    y0 = cover/2; cut = []
    for k in (-1, 1):  # terminal pockets, open to the front and to the end
        for i in (-1, 0, 1): w = pitch-5.5; cut.append(B(i*pitch-w/2, y0 if k > 0 else -high/2-1, zs+(4 if big else 40)-(0 if big else 0), w, high/2-y0+1, D))
    hi = hi.cut(cut); top = rnd(B(-W/2+1, -cover/2, D-1.3, W-2, cover, 1.3), 1.5, up).cut(B(-5, -4, D-.8, 10, 8, 2))
    lug, screw, tab = [], [], []; lz = zs+4 if big else zs+40
    for k in (-1, 1):
        for i in (-1, 0, 1):
            x, y = i*pitch, k*scr
            if big: b = B(x-5.6, y-6, lz+1, 11.2, 12, 17); lug.append(b.cut(C(x, y-7, lz+7.4, 4.05, 14, "y"))); screw.append(C(x, y, lz+18, 4.2, 3.2).cut(B(x-5, y-.6, lz+20, 10, 1.2, 3)))
            else: lug.append(B(x-5.5, y-5.5, lz, 11, 11, 1.6)); s = C(x, y, lz+1.6, 6, 1).fuse(C(x, y, lz+2.6, 4, 3)); screw.append(s.cut([B(x-5, y-.6, lz+4.4, 10, 1.2, 3), B(x-.6, y-5, lz+4.4, 1.2, 10, 3)]))
            for u in (-tabo, tabo): e = tabl/2; a = scr-4; q = B(x+u-.4, a if k > 0 else -e, tabz-3.15, .8, e-a, 6.3); tab.append(q.cut(C(x+u-1, k*(e-3.6), tabz, .9, 2, "x")))
    sx, sy = (10.6, 22) if big else (9.5, 17.5); screw += [C(k*sx, k*sy, D-.6, 3, .9) for k in (-1, 1)]
    cx, tip, cz = coil; ct = [B(k*cx-3.15, low/2-1, cz-.4, 6.3, tip-low/2+1, .8).cut(C(k*cx, tip-3.6, cz-1, .9, 2)) for k in (-1, 1)]
    parts = [(STEEL, plate), ("#2c3236", hi), ("#3b4247", top), (BRASS, fuse(*lug)), (STEEL, Part.makeCompound(screw)), (COPPER, Part.makeCompound(tab+ct))]
    if lo: parts.insert(1, (CREAM, lo))
    save(name, *parts)
contactor("dp60", 70, 95.8, 83.7, 64, 86, 41, 21, 32, 51, 52.6, 99.2, 4.3, (10.5, 47, 27), True)
contactor("dp30", 60.3, 92, 73.9, 63.7, 63.7, 3.3, 18.85, 26, 37.4, 48.7, 83, 3, (10.2, 39.5, 29.5), False)
# feedback contact CADP40-11: 0.5 in wide (ABB). Length and depth from a distributor, so approximate
b = rnd(B(-6.35, -26.3, 8, 12.7, 52.6, 58), 1, up); h = [B(-10.3, y-1, z, 4, 2, 5) for y in (-20, 0, 20) for z in (20, 48)]; q = [B(x-.4, k*26.3-(8 if k < 0 else 0), z, .8, 8, 6.3) for k in (-1, 1) for x, z in ((-3, 22), (3, 46))]
save("aux", (BLACK, fuse(b, *h)), ("#f2f2f2", B(-3, -5, 66, 6, 10, .6)), (BRASS, Part.makeCompound(q)))

# --- ABB E211-16-10 switch, 2CCC441003C0301 page 6/1
p = [(-42.5, 0-.0), (-42.5, 22.6), (-33, 22.6), (-33, 43.5), (-22.5, 43.5), (-22.5, 56.5), (-7, 58.5), (-5, 61.5), (0, 63), (5, 61.5), (7, 58.5), (22.5, 57), (22.5, 43.5), (33, 43.5), (33, 22.6), (42.5, 22.6), (42.5, -6.8), (15.6+3, -6.8), (17.6, -5), (17.6, 0), (-17.6, 0), (-17.6, -2), (-19, -6.8), (-42.5, -6.8)]
s = prism(p, -4.5, 9); s = s.cut([C(0, k*27, 40, 2.2, 5) for k in (-1, 1)]+[C(0, k*38, 18, 2.6, 6) for k in (-1, 1)]+[B(-2.6, k*42.5-(9 if k > 0 else 0), 8, 5.2, 9, 7) for k in (-1, 1)])
save("switch", ("#e4e6e7", s), ("#2b3035", fuse(B(-2.8, -8, 58, 5.6, 6, 8).fuse(C(-2.8, -3, 60, 3, 5.6, "x")))), (STEEL, Part.makeCompound([C(0, k*27, 38, 2.1, 3) for k in (-1, 1)])))
# --- Konnect-It KN-P4-2-2, four-wire block, 2D drawing KN-P4-2-2BLK
p = [(-46.6, -4.5), (-46.6, 24), (-44, 26), (-44, 30.8), (-10, 30.8), (-9, 27), (-4, 24), (5, 24), (8, 27), (13, 30.8), (44, 30.8), (44, 26), (46.6, 24), (46.6, 5), (44, 4), (19, -6.3), (16.6, -5), (17.6, -2), (17.6, 0), (-17.4, 0), (-17.4, -5), (-19, -6.3), (-46.6, -6.3)]
s = prism(p, -3.1, 6.2).cut([C(0, y, 18, 2.4, 14) for y in (-39, -22.3, 22.3, 39)]+[B(-1.6, y-2, 24, 3.2, 3.5, 8) for y in (-32.5, -16, 16, 32.5)]); save("quad", ("#eef0f0", s))
# --- Phoenix PLC-RSC-24DC/21: 6.2 x 80 x 94. The steps are read off a photo, so approximate
p = [(-40, 4), (-40, 22), (-36, 24), (-36, 40), (-31, 42), (-31, 58), (-22, 60), (-22, 86), (-14, 86), (-14, 94), (-8, 94), (-6, 84), (18, 84), (18, 60), (29, 58), (29, 42), (35, 40), (35, 24), (40, 22), (40, 4), (30, -4), (17.6, -4), (17.6, 0), (-17.6, 0), (-17.6, -4), (-30, -4)]
s = prism(p, -3.1, 6.2).cut([C(0, k*y, z, 1.7, 9) for k in (-1, 1) for y, z in ((38, 15), (33.5, 33), (26, 51))]); save("relay", ("#56a23c", s), ("#d9dddf", B(-2.6, -6, 76, 5.2, 23, 12)))

# --- Continental CTML-0350. Origin: the wire's centre. Hinge, latch and lead exit scaled from the drawing
W, Hh, Th = 30.5, 42.4, 23.2; top = 11+4.5
b = rnd(B(-W/2, -Th/2, top-Hh, W, Th, Hh), 3, lambda c, d: abs(d.y) > .99); b = b.cut([B(-4.45, -Th, -4.5, 8.9, 2*Th, 9)])
gap = [B(-W, -Th, 2.3, 2*W, 2*Th, .5)]; cap = b.common(B(-W, -Th, 2.8, 2*W, 2*Th, 40)); base = b.common(B(-W, -Th, -60, 2*W, 2*Th, 62.3))
save("ct", ("#30363a", base), ("#3c4348", cap), (BLACK, fuse(B(-W/2-4, -6, -8, 4.2, 12, 15), B(W/2-.2, -6, -5, 5.7, 12, 8), B(-7, -5, top-Hh-6, 14, 10, 6.2))))
# --- Magnelab SPT-0375-300: 46.48 x 56.64 x 37.34, leads at the two short ends. Upright here
b = rnd(B(-23.24, -28.32, 0, 46.48, 56.64, 37.34), 1, up).cut([C(k*17.145, -k*22.225, -1, 2.1, 9) for k in (-1, 1)]); lab = B(-17, -9, 37.34, 34, 18, .15)
def lead(cs, y, k, n=3.4, L=2.6): return [(c, C(x, y if k > 0 else y-L, 17, r, L, "y")) for c, x, r in cs]   # the attached leads leave the middle of the two short ends
save("vt", ("#23272b", b), ("#e8eaeb", lab), *lead((("#7a4a22", -2.2, 1.7), ("#2f6fd0", 2.2, 1.7)), 28.32, 1), *lead((("#f2f2f2", -1.2, .9), ("#111416", 1.2, .9)), -28.32, -1),
     (STEEL, Part.makeCompound([C(k*17.145, -k*22.225, -1.4, 3.4, 1.3) for k in (-1, 1)])))
# --- the plugs that go into the boards. Origin: middle of the pins on the board's face, z toward the door. x runs along the pins
def screwplug(n, pitch, w, d, l, z0, name, c="#3f9b4b"):   # straight plug: wires go in from the front, screws face sideways. Phoenix MC 1,5/x-ST-3,81: 11.1 deep, 16.1 long, and 4.6 mm wider than its pins
    xs = [pitch*(i-(n-1)/2) for i in range(n)]
    b = rnd(B(-w/2, -d/2, z0, w, d, l), .5, up).cut([B(x-pitch*.36, -1.6, z0+l-7, pitch*.72, 4.2, 8) for x in xs]+[C(x, -d/2-1, z0+l-6.5, pitch*.33, d*.55, "y") for x in xs])
    save(name, (c, b), (STEEL, Part.makeCompound([C(x, -d/2+1, z0+l-6.5, pitch*.3, 1.2, "y") for x in xs])))
screwplug(4, 3.81, 16.03, 11.1, 16.1, 2.6, "plug4"); screwplug(5, 3.81, 19.84, 11.1, 16.1, 2.6, "plug5")
for n in (4, 5):   # Molex KK 254 crimp housing 22-01-3047 / 22-01-3057, size approximate
    w = 2.54*n; xs = [2.54*(i-(n-1)/2) for i in range(n)]
    save(f"kk{n}", ("#eceae0", B(-w/2, -2.6, 2.6, w, 5.3, 12.7).cut([B(x-.8, -.9, 14, 1.6, 1.8, 2) for x in xs])))
# --- Phoenix BC cases on the upright rail: 89.7 across, 62.2 deep, stepped at both ends. Outline from the data sheet, details approximate. Drawn see-through so that the board inside shows.
# Origin: middle of the rail across, the middle of the case along it, the rail's front face
def across(half, h): return Part.Face(Part.makePolygon([V(-x, -h/2, z) for x, z in half]+[V(x, -h/2, z) for x, z in half[::-1]]+[V(-half[0][0], -h/2, half[0][1])])).extrude(V(0, h, 0))
def foot(h): return B(-17.8, -h/2-1, .2, 35.6, h+2, 3.2)
H_ = across([(44.85, 1), (44.85, 13), (31.8, 13), (31.8, 30), (21.6, 30), (21.6, 62.2)], 17.6)
term, scr = [], []   # screw terminals Phoenix MKDSO 2,5/3 at both ends, in two steps
for s_ in (-1, 1):
    for x, w, z in ((37.9, 11.4, 13.2), (27.6, 10.8, 30.2)):
        term.append(B(s_*x-w/2, -8.3, z, w, 16.6, 17.3).cut([C(s_*x, y, z+12.8, 1.9, 8) for y in (-5, 0, 5)]+[B(s_*(x+w/2)-2, y-1.5, z+3.8, 4, 3, 4) for y in (-5, 0, 5)])); scr += [C(s_*x, y, z+12.8, 1.8, .6) for y in (-5, 0, 5)]
def trim(s, lo, hi): return s.common(B(-50, -60, lo, 100, 120, hi-lo))
GREY, BASE, LID = "#c6cbca", "#23282b", "#cfe6f2"   # light grey top, black base and a clear lid, as Phoenix sells them
hollow = B(-20.4, -7.6, 4, 40.8, 15.2, 60)
save("bc178", (BASE, trim(H_, 0, 13).cut([foot(17.6), hollow])), (GREY, trim(H_, 13, 58).cut(hollow)), (LID, trim(H_, 58, 62.2), .12), ("#2e7d32", Part.makeCompound(term)), (STEEL, Part.makeCompound(scr)))
b = across([(44.85, 1), (44.85, 13), (33.8, 13), (33.8, 46), (22.5, 46), (22.5, 62.2)], 71.4)
room = fuse(B(-43.4, -34.5, 4, 86.8, 69, 9.1), B(-32.2, -34.5, 13, 64.4, 69, 31.4), B(-20.6, -34.5, 40, 41.2, 69, 30))
vents = [B(s_*28.2-3.6, -28+7*i, 40, 7.2, 1.6, 10) for s_ in (-1, 1) for i in range(9)]
fill = [B(s_*39.4-5.4, .1, 13, 10.8, 35.4, 31) for s_ in (-1, 1)]   # filler plugs, 35.6 mm, over the empty upper half of each connector strip
save("bc716", (BASE, trim(b, 0, 13).cut([foot(71.4), room])), (GREY, trim(b, 13, 60).cut([room]+vents)), (GREY, Part.makeCompound([f.cut(B(-43.3, .8, 12, 86.6, 34, 30.5)) for f in fill])), (LID, trim(b, 60, 62.2), .12))
# --- WAGO 221-413: 18.8 x 18.6 x 8.4. Wires enter at the top (+y). Origin: middle
b = prism([(-9.3, 0), (9.3, 0), (9.3, 6.4), (7.4, 8.4), (-7.6, 8.4), (-9.3, 6)], -9.4, 18.8).cut([B(-8.7+6.0*i, -6.5, 1, 5.4, 17, 4.6) for i in range(3)])
save("wago", ("#dfe7ea", b, .45), ("#ef6a1a", Part.makeCompound([rnd(B(-8.8+6.0*i, -3.6, 6.2, 5.6, 12.6, 2.3), .6, up) for i in range(3)])), (COPPER, B(-8.6, -6.2, 1.2, 17.2, 3, 1)))
# --- Lapp SKINTOP ST NPT glands (1 in and 3/4 in reduced). Gland: outside of the wall at y = 0, pointing up
for n, af, thr, L, tl, bore in (("gland1", 42, 33, 60, 15, 20), ("gland34", 33, 26.4, 53, 15, 14)):
    body = fuse(hexa(0, af, 9), C(0, 9, 0, af*.45, 7, "y"), hexa(16, af*.95, 16), C(0, 32, 0, af*.42, L-tl-32, "y"), C(0, -tl, 0, thr/2, tl, "y")).cut(C(0, -tl-1, 0, bore/2, L+2, "y"))
    save(n, ("#33383c", body), ("#4a5156", hexa(-11.5, af, 6).cut(C(0, -13, 0, thr/2, 9, "y"))))
# --- M12 socket: Lumberg 0936 DMC 351 drawing (same family as our 151). Outside of the wall at y = 0, pointing down
save("m12", (STEEL, fuse(hexa(-2.5, 18, 2.5), C(0, -12, 0, 6, 10, "y"), C(0, 0, 0, 8, 10, "y"), hexa(4.5, 18, 3)).cut(C(0, -13, 0, 4.4, 9, "y"))), (BRASS, Part.makeCompound([C(3*math.cos(a), -11, 3*math.sin(a), .5, 9, "y") for a in (.8, 2.36, 3.93, 5.5)]+[C(0, -11, 0, .5, 9, "y")])))

# --- Bud NBF boxes, drawings hb32022, hb32028 and hb32040. Origin: middle of the floor inside
def rect(w, h, z, r):
    a, b = w/2, h/2; f = Part.makePlane(w, h, V(-a, -b, z)); return f.makeWire() if False else rnd(B(-a, -b, z, w, h, 1), r, up)
def loft(w0, h0, w1, h1, z0, z1, r):  # walls lean outward toward the door
    def ring(w, h, z):
        s = rnd(B(-w/2, -h/2, z, w, h, 1), r, up); return min(s.Faces, key=lambda f: f.CenterOfMass.z).OuterWire
    return Part.makeLoft([ring(w0, h0, z0), ring(w1, h1, z1)], True)
def bud(name, W, H, D, ow, base, cov, lo, hi, rim, ci, big, corner, small, pad):
    # Boss tops are z = 0, where the steel plate rests. rim: opening edge above that. ci: how deep the door is inside. Walls 3.5 mm, scaled
    t = 3.5; back = rim-base; fl = back+t
    skin = loft(lo[0]+2*t, lo[1]+2*t, hi[0]+2*t, hi[1]+2*t, back, rim-.01, 8).fuse(rnd(B(-W/2, -H/2, rim-10, W, H, 9.99), 8, up)); shell = skin.cut(loft(lo[0], lo[1], hi[0], hi[1], fl, rim+.01, 6))
    boss = [C(x, y, fl-.5, r, .5-fl).cut(C(x, y, fl+1, h, -fl)) for q, r, h in ((big, 6.5, 2.5), (small, 5.5, 1.6), (corner, 6, 1.6)) for x, y in q]
    ear = [B(k*W/2-(0 if k > 0 else (ow-W)/2), -H/2+12, rim-8, (ow-W)/2, H-24, 10) for k in (-1, 1)]
    save(name, ("#cfd5d8", Part.makeCompound([shell]+ear+boss)), tol=.3)
    frame = rnd(B(-W/2, -H/2, 0, W, H, 9), 8, up).fuse(rnd(B(-hi[0]/2-t, -hi[1]/2-t, 0, hi[0]+2*t, hi[1]+2*t, cov), 8, up)).cut(rnd(B(-hi[0]/2, -hi[1]/2, -1, hi[0], hi[1], ci+1), 6, up)); lip = rnd(B(-W/2, -H/2, -.1, W, H, 9.2), 8, up)
    lat = [rnd(B(x-14, H/2-1, -16, 28, 9, 30), 2, lambda c, d: abs(d.x) > .99) for x in (-pad, pad)]; hin = [C(x-20, -H/2-4, 1, 4, 40, "x") for x in (-pad, pad)]
    save(name+"d", ("#d8eaf2", frame.cut(lip), .22), ("#d8eaf2", frame.common(lip), .5), ("#59636a", Part.makeCompound(lat+hin)), tol=.3)
row = lambda xs, ys: [(sx*x, sy*y) for x in xs for y in ys for sx in (-1, 1) for sy in (-1, 1)]
bud("box1", 350, 250, 150, 356, 120, 30, (325.6, 225.61), (329.63, 229.64), 108.4, 26.7, row([144.4], [94.4]), row([155], [105]), row([12.5, 37.5, 62.5, 87.5, 112.5], [99])+row([149], [12.5, 37.5, 62.5]), 112)
bud("box2", 450, 350, 163, 457, 130, 33, (418.95, 318.95), (423.35, 323.35), 116.5, 29, row([182.5], [137]), row([201], [151]), row([37.5, 62.5, 87.5, 112.5, 137.5, 162.5], [137])+row([190], [12.5, 37.5, 62.5, 87.5, 112.5]), 150)
bud("box4", 634, 534, 180, 644.4, 150, 30, (592.48, 492.48), (600, 500), 134.5, 26, row([268.4], [219.1])+[(0, 222.5), (0, -222.5)], row([286.7], [236.8]), row([11, 37, 63, 89, 115, 185.5, 211.5, 237.5], [230])+row([281], [34+26*i for i in range(7)]), 220)
json.dump(M, open(f"{HERE}/part-models.json", "w"), separators=(",", ":")); print("part-models.json", os.path.getsize(f"{HERE}/part-models.json")//1000, "kB")
