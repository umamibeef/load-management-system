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
b = across([(44.85, 1), (44.85, 13), (33.8, 13), (33.8, 46), (22.5, 46), (22.5, 62.2)], 53.4)
room = fuse(B(-43.4, -25.5, 4, 86.8, 51, 9.1), B(-32.2, -25.5, 13, 64.4, 51, 31.4), B(-20.6, -25.5, 40, 41.2, 51, 30))
vents = [B(s_*28.2-3.6, -21+7*i, 40, 7.2, 1.6, 10) for s_ in (-1, 1) for i in range(7)]
save("bc536", (BASE, trim(b, 0, 13).cut([foot(53.4), room])), (GREY, trim(b, 13, 60).cut([room]+vents)), (LID, trim(b, 60, 62.2), .12))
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
# ===== the base unit =====
def slotscrew(x, y, z, r=1.9, ax="z"): return C(x, y, z, r, .8, ax).cut({"z": B(x-r, y-.3, z+.4, 2*r, .6, 1), "y": B(x-r, y-.1, z-.3, 2*r, 1.2, .6)}[ax])
ORANGE, GREEN = "#f08a1c", "#4fb06c"
RAILCUT = lambda w: B(-w/2-1, -17.8, -12, w+2, 35.6, 12)
# --- Waveshare ESP32-S3-POE-ETH-8DI-8DO: 175 x 90 x 40. Outline from the maker's dimension picture, the connectors scaled from it to about 0.5 mm
b = fuse(B(-87.5, -45, -1, 175, 90, 10), rnd(B(-80.2, -45, 8.9, 161, 90, 30.1), 1.5, lambda c, d: c.z > 38)); b = b.cut([B(-68.7, 36.7, 10.5, 137.6, 20, 40), B(-68.7, -56.2, 10.5, 137.6, 20, 40), RAILCUT(175)]+[C(k*82.4, j*35, -3, 2.3, 14) for k in (-1, 1) for j in (-1, 1)]+[C(k*75.3, j*40.5, 20, 3, 20) for k in (-1, 1) for j in (-1, 1)]+[B(k*80.5-1, -30+4*i, 14, 2, 2, 18) for k in (-1, 1) for i in range(16)]+[B(-68, -34, 12, 136, 68, 24), B(35.2, 33, 12, 16.8, 5, 14)])
green, scr, holes = [], [], []
def block(x0, n, k):   # screw terminals, 5.08 mm apart. k: 1 top edge, -1 bottom edge. Wires go in from the edge
    y = 36.9 if k > 0 else -45.1; q = B(x0-2.54, y, 12.2, n*5.08, 8.2, 19); xs = [x0+5.08*i for i in range(n)]
    green.append(q.cut([B(x-1.5, 44 if k > 0 else -46, 14, 3, 4, 4) for x in xs]+[C(x, k*41, 28, 2, 4) for x in xs])); scr.extend(slotscrew(x, k*41, 28.6) for x in xs)
for x0, n, k in ((-62, 3, 1), (-45, 3, 1), (-28, 8, 1), (-59, 10, -1), (-3.9, 10, -1), (53.7, 2, -1)): block(x0, n, k)
jack = B(35.5, 31, 12.2, 16.2, 15, 13.4).cut([B(37.5, 32, 14.5, 12.2, 15, 8.4), B(41.4, 32, 12.8, 4.4, 15, 3)])
save("wave", ("#1d2022", b), ("#12324c", B(-68, -44.5, 10.6, 136, 89, 1.6)), (GREEN, Part.makeCompound(green)), (STEEL, Part.makeCompound(scr+[jack, B(26.2, 37, 12.2, 2.8, 9.5, 9)])), (BRASS, fuse(C(57.7, 42, 15.4, 3.1, 11, "y"), B(54.5, 37, 12.2, 6.4, 6.4, 6.4))), ("#d8392b", Part.makeCompound([B(x, 44, -1, 9, 4.2, 4) for x in (-51, 41)])), (BLACK, fuse(B(13, 38, 12.2, 6, 6, 3.5), C(16, 43, 14, 1.6, 4, "y"))))
# --- Phoenix STEP-UPS 1081430: 108 x 90 x 71. Front view from figure 1 of data sheet 105623, side view from figure 3, where it is a sketch
b = prism([(-45, -4), (-45, 30), (45, 30), (45, -4)], -54, 108).cut(RAILCUT(108))
g = prism([(-45, 30), (-44.6, 41), (-41.5, 48.5), (-24, 53.5), (24, 53.5), (41.5, 48.5), (44.6, 41), (45, 30)], -54, 108)
top = [-48.4, -43.3, 33.2, 38.2, 43.3, 48.3]; bot = [22.9, 28, 33.2, 38.2, 43.2, 48.3]; cut = [B(-39+3.3*i, 29, 36, 2, 20, 22) for i in range(20)]+[B(-49+3.3*i, -49, 36, 2, 20, 22) for i in range(20)]
for xs, k in ((top, 1), (bot, -1)):
    for x in xs: cut += [C(x, k*37.4, 46, 2.1, 12), B(x-1.7, 38 if k > 0 else -48, 37.6, 3.4, 10, 4)]
nose = lambda x, w: rnd(prism([(-23, 53.4), (-21.8, 65), (-19.8, 67), (19.8, 67), (21.8, 65), (23, 53.4)], x, w), .8, lambda c, d: abs(d.x) < .5 and abs(d.y) < .5 or c.z > 66.9)
dial = C(44.9, -12.3, 66.9, 3.7, 1.4).cut(B(42, -12.8, 67.6, 5.8, 1, 2))
save("ups", ("#2b2f33", b), ("#dfe3e2", g.cut(cut)), ("#e6e9e8", nose(-54, 87.9)), ("#dfe3e1", nose(34.2, 19.8)), (STEEL, Part.makeCompound([slotscrew(x, k*37.4, 46.4, 2) for xs, k in ((top, 1), (bot, -1)) for x in xs])), (ORANGE, Part.makeCompound([B(-4, 44.5, -2, 12, 3, 4)])), ("#8f979b", dial), ("#3b4145", Part.makeCompound([C(44.9, y, 66.9, 1.4, .5) for y in (13.5, 6, -1.6)])))
# --- Phoenix CBMC E4 2906031: 36 x 90 x 98 with the rail. Side view and front view from the product drawings in its data sheet
b = prism([(-45, 6), (-45, 79), (45, 79), (45, 6), (39, -1), (-39, -1)], -18, 36).cut([RAILCUT(36)]+[B(-19, k*45-.8, 8+4*i, 38, 1.6, 1.8) for k in (-1, 1) for i in range(17)]); front = rnd(prism([(-45, 79), (-45, 86), (-41.5, 90.5), (41.5, 90.5), (45, 86), (45, 79)], -18, 36), .7, lambda c, d: c.z > 88)
Yc = lambda v: 45-v; rows = [9.9+4.95*i for i in range(8)]; inp = [68.8, 76.3]; lab = [B(-18.2, Yc(v+13), 90, 11, 8, 1) for v in (7.5, 22.6, 37.7, 52.8)]
blk = fuse(B(-3.6, Yc(48.7), 80, 9.6, 42.2, 10.3), B(-4, Yc(82.2), 80, 15.6, 17.6, 10.3)).cut([C(-.6, Yc(v), 82, 1.5, 9) for v in rows]+[B(2, Yc(v)-1.6, 86, 3, 3.2, 5) for v in rows]+[C(1.4, Yc(v), 82, 2.6, 9) for v in inp]+[B(6.6, Yc(v)-2, 86, 3.8, 4, 5) for v in inp])
save("cbmc", ("#c9cecd", b), ("#e6e9e8", front.cut(lab+[B(-3.7, Yc(48.8), 78, 9.8, 42.4, 14), B(-4.1, Yc(82.3), 78, 15.8, 17.8, 14)])), ("#1f2326", blk), ("#34c26a", Part.makeCompound([rnd(B(-14.9, Yc(v)-2, 90.3, 3.4, 4, .6), .8, up) for v in (10.3, 25.3, 40.4, 55.5)])))
# --- Phoenix PTCB E1: 6.2 x 105.8 x 55.6 with the rail. Outline traced from the dimension drawing of 1441496, the same case as 1135751
T_ = lambda q: ((1290-q[0])/3.157, (530-q[1])/3.157)
o = [(1246, 550), (1218, 550), (1147, 533), (1142, 520), (1141, 495), (1148, 470), (1169, 465), (1170, 440), (1175, 427), (1196, 422), (1200, 388), (1206, 384), (1235, 383), (1236, 393), (1262, 393), (1264, 384), (1278, 384), (1281, 458), (1326, 458), (1330, 384), (1413, 384), (1417, 422), (1441, 427), (1446, 440), (1447, 465), (1468, 470), (1476, 495), (1474, 540), (1475, 552), (1344, 552), (1342, 530), (1242, 530)]
s = prism([T_(q) for q in o], -3.1, 6.2); wells = [C(0, k*y, z, 1.45, 12, "z") for k, y, z in ((1, 42.6, 8), (1, 33.6, 21), (1, 24.9, 33), (-1, 54.6, 8), (-1, 45.6, 21), (-1, 37, 33))]
save("ptcb", ("#9aa0a3", s.cut(wells)), (ORANGE, Part.makeCompound([B(-1.3, k*y-1.7, z, 2.6, 3.4, 1.4) for k, y, z in ((1, 38.9, 19.6), (1, 30.4, 33), (1, 21.2, 45.4), (-1, 50.4, 19.6), (-1, 41.9, 33), (-1, 33, 45.4))])), ("#34c26a", C(0, -20, 46, 1.1, .6)))
# --- Phoenix PT 1,5/S-QUATTRO: 3.5 x 63.2, 32 deep with the rail (data sheet). No outline is published there, so the steps are approximate
p = [(-31.6, 1), (-31.6, 14.5), (-29.8, 16.5), (-23.2, 17.5), (-22.6, 21.3), (-13, 22.4), (-11.5, 24.5), (11.5, 24.5), (13, 22.4), (22.6, 21.3), (23.2, 17.5), (29.8, 16.5), (31.6, 14.5), (31.6, 1), (21, -6), (18.5, -6), (17.8, 0), (-17.8, 0), (-18.5, -6), (-21, -6)]
save("quad4", ("#a9aeb0", prism(p, -1.7, 3.4).cut([C(0, k*y, 8, 1.3, 20) for k in (-1, 1) for y in (28.4, 19.8)]+[B(-.9, k*4-1.3, 16, 1.8, 2.6, 10) for k in (-1, 1)])), (ORANGE, Part.makeCompound([B(-1.1, k*y-1.4, z, 2.2, 2.8, 1.3) for k in (-1, 1) for y, z in ((24.9, 16.9), (16.1, 21.7))])))
save("quadend", ("#a9aeb0", prism(p, -1.1, 2.2)))
for n in (2, 4): save(f"fbs{n}", ("#d8342c", rnd(B(-n*1.75+.35, -1.2, 22, n*3.5-.7, 2.4, 6), .5, lambda c, d: c.z > 27)))
# --- Phoenix CLIPFIX 35-5: 5.15 x 48.6, 36.5 deep with the rail (data sheet). Outline from the photo
p = [(-24.3, -2), (-24.3, 9), (-20, 14), (-20, 25), (-16, 29), (-8.5, 29), (-8.5, 22), (-5, 20), (-5, 26), (5, 26), (5, 20), (8.5, 22), (8.5, 29), (16, 29), (20, 25), (20, 14), (24.3, 9), (24.3, -2), (21, -6.3), (18.5, -6), (17.8, 0), (-17.8, 0), (-18.5, -6), (-21, -6.3)]
save("clip", ("#a5abad", prism(p, -2.55, 5.1).cut([B(1.2, -17, 6, 3, 12, 16), B(1.2, 5, 6, 3, 12, 16)])))
# --- TRENDnet TI-SG104: 32 x 104 x 82. Its near twin Digitus DN-651111 has a dimension drawing, which gives the places of the jacks, switch, screw and terminal
b = rnd(B(-16, -52, 2.5, 32, 104, 82), .8, lambda c, d: True); Yt = lambda v: 52-v; jacks = (54.2, 88.5)
hole = [B(-8.3, Yt(v)-8, 70, 13.8, 16, 20) for v in jacks]+[B(-3.4, Yt(23.9), 80, 6.2, 5.1, 9)]+[C(-12.6+6.3*i, -53, 10+5.1*j, 1.3, 4, "y") for i in range(5) for j in range(14)]
shell = b.cut(hole+[B(-14.5, -50.5, 4, 29, 101, 78)]); panel = B(-12.2, -47, 84.4, 22.6, 95, .25).cut(hole)
js = [B(-8.3, Yt(v)-8, 70, 13.8, 16, 15).cut([B(-5.7, Yt(v)-6.1, 72, 8.4, 12.2, 15), B(-7.5, Yt(v)-2.2, 72, 3, 4.4, 15)]) for v in jacks]
plug = rnd(B(-12, 53, 20.4, 15.4, 11.4, 20.8), .5, lambda c, d: abs(d.y) > .99); zs = [24.2+5.08*i for i in range(4)]; plug = plug.cut([B(-6, 60, z-1.5, 3.2, 6, 3) for z in zs]+[C(2, 57.2, z, 1.9, 3, "x") for z in zs])
save("split", ("#1b1e21", shell), ("#101214", panel), (STEEL, Part.makeCompound(js+[C(-3.1, 52, 73, 3.4, 2.2, "y"), C(-3.1, 51, 73, 1.9, 2, "y")]+[C(2.6, 57.2, z, 1.7, .5, "x") for z in zs]+[C(k*15.6-.3, y, 73, 2.6, .8, "x") for k in (-1, 1) for y in (29, -29)])), (GREEN, fuse(plug, B(-9.2, 51.8, 20.7, 9.6, 1.6, 22.7))), ("#c0392b", B(-3.3, Yt(23.8), 81, 6, 4.9, 2.6)), ("#f4f6f7", Part.makeCompound([B(-1, Yt(21.2)+.2, 83.6, 3, 1.6, .9), B(-3, Yt(23.5), 83.6, 3, 1.6, .9)])), ("#15181a", Part.makeCompound([B(-11, -19.5, -1, 22, 8, 4), B(-11, 11.5, -1, 22, 8, 4), B(-11, 17.6, -4.5, 22, 3, 5), B(-11, -20.6, -4.5, 22, 3, 5)])))
# --- network plug without a boot, 21.5 long, 10 mm of it outside the jack. Origin: the jack's face, the cable leaves along +z
save("rj45", ("#dfeaf0", rnd(B(-5.85, -4, -11.3, 11.7, 8, 21.3), .5, lambda c, d: abs(d.z) > .99).cut(C(0, 0, 4, 2.9, 8)), .55), ("#dfeaf0", prism([(4, -9), (5.7, 2), (5.1, 2.4), (4, -6)], -2, 4), .55), (BRASS, Part.makeCompound([B(-3.9+1.02*i, -4.05, -10.5, .5, 1.2, 5) for i in range(8)])))
# --- Phoenix M12 socket 1139805: M20 thread, 19.2 mm behind the wall (data sheet). Flange, nut and details approximate. Outside of the wall at y = 0, pointing down
save("m12b", (STEEL, fuse(hexa(-3, 24, 3), C(0, -11.5, 0, 6, 9, "y"), C(0, 0, 0, 10, 12, "y"), hexa(3.6, 27, 4)).cut(C(0, -12.5, 0, 4.4, 9, "y"))), (BLACK, fuse(C(0, 11.9, 0, 8.6, 7.3, "y"), C(0, -9, 0, 4.4, 9, "y")).cut([C(3.9*math.cos(a), 15, 3.9*math.sin(a), 1.15, 6, "y") for a in (.3, 1.557, 2.813, 4.07, 5.33)])), (BRASS, Part.makeCompound([C(2.7*math.cos(a), -9.3, 2.7*math.sin(a), .6, 2, "y") for a in (.8, 2.36, 3.93, 5.5)]+[C(0, -9.3, 0, .6, 2, "y")])))
kn = C(0, -25, 0, 7.4, 21, "y").cut([C(7.6*math.cos(math.pi/8*i), -26, 7.6*math.sin(math.pi/8*i), .7, 24, "y") for i in range(16)])
save("m12plug", (STEEL, kn), (BLACK, fuse(C(0, -50, 0, 7, 25.1, "y"), hexa(-62, 13, 12)).cut(C(0, -63, 0, 3.8, 4, "y"))))
# --- small cable gland, M20 or 1/2 in, for cables of 5 to 9 mm. Outside of the wall at y = 0, pointing up
save("gland20", ("#33383c", fuse(hexa(0, 24, 6), C(0, 6, 0, 10.8, 4, "y"), hexa(10, 24, 9), C(0, 19, 0, 10, 5, "y"), C(0, -12, 0, 10, 12, "y")).cut(C(0, -13, 0, 3.6, 40, "y"))), ("#4a5156", hexa(-9.3, 26, 5).cut(C(0, -13, 0, 10.05, 12, "y"))))
# --- slotted wiring duct, 370 x 30 x 40, a slot every 10 mm. Origin: middle of its back
d = B(-185, -15, 0, 370, 30, 38).cut([B(-186, -13.4, 1.6, 372, 26.8, 40)]+[B(-177.5+10*i, -16, 4, 5, 32, 40) for i in range(36)])
save("duct", ("#c5cacc", d)); save("ductlid", ("#ccd1d3", B(-185, -15.6, 38, 370, 31.2, 1.6).fuse([B(-185, k*15.1-.5, 34.5, 370, 1, 4) for k in (-1, 1)])))
# --- cable tie on a screwed base. Origin: middle of the base on the plate
for n, L in (("tie", 37.6), ("tie1", 11.5)): save(n, ("#eceae2", rnd(B(-9, -9, 0, 18, 18, 4.4), 1, up).cut(B(-10, -2.6, 2, 20, 5.2, 1.6))), ("#f4f2ea", rnd(B(-1.8, -6.4, 3.6, 3.6, 12.8, L), 2, lambda c, d: abs(d.x) > .99).cut(rnd(B(-3, -5.4, 4.7, 6, 10.8, L-2.2), 1.5, lambda c, d: abs(d.x) > .99)).fuse(B(-2.6, 1, 3.4+L, 5.2, 5, 3.2))))
# --- ground stud: M5 screw, washer, nut and ring lug. The lug's barrel points up
save("stud", (STEEL, fuse(C(0, 0, 0, 5, 1), C(0, 0, 0, 2.5, 11), C(0, 0, 2.4, 4.6, .8), C(0, 0, 3.2, 4.3, 3.4).common(B(-4, -6, 0, 8, 12, 9)))), (COPPER, fuse(C(0, 0, 1, 4.8, 1.3).cut(C(0, 0, 0, 2.6, 4)), B(-2, 3, 1, 4, 5, 1.3), C(0, 7, 2.6, 2.3, 8, "y"))))
# --- the steel plate NBX-32928 (420.1 x 307.1 x 1.5, its front at z = 0) and a 410 mm rail with slots 15 x 5.2 every 25 mm, EN 60715
save("plate", ("#b9c2c7", rnd(B(-210.05, -153.55, -1.5, 420.1, 307.1, 1.5), 9, up)))
r = fuse(B(-205, -12.5, -7.5, 410, 25, 1), *[B(-205, k*13-.5, -7.5, 410, 1, 7.5) for k in (-1, 1)], *[B(-205, k*15-2.5, -1, 410, 5, 1) for k in (-1, 1)])
save("rail", (STEEL, r.cut([fuse(B(x-4.9, -2.6, -9, 9.8, 5.2, 4), C(x-4.9, 0, -9, 2.6, 4), C(x+4.9, 0, -9, 2.6, 4)) for x in range(-187, 200, 25)])))
save("screw", (STEEL, C(0, 0, 0, 3.6, 2.4).cut([B(-2.4, -.45, 1.4, 4.8, .9, 2), B(-.45, -2.4, 1.4, .9, 4.8, 2)])))
save("resistor", ("#4f9fc0", fuse(C(0, 0, 0, 1.25, 6.3), C(0, 0, .2, 1.45, 1.5), C(0, 0, 4.6, 1.45, 1.5))), ("#7a4a22", C(0, 0, 1.9, 1.3, .5)), ("#c62828", C(0, 0, 2.8, 1.3, .5)), ("#2a2a2a", C(0, 0, 3.7, 1.3, .5)))
json.dump(M, open(f"{HERE}/part-models.json", "w"), separators=(",", ":")); print("part-models.json", os.path.getsize(f"{HERE}/part-models.json")//1000, "kB")
