"""The house that explains why the system is needed, as a cutaway model with its front walls off. make_house.sh runs it:
blender -b --factory-startup -P render_house.py -- <output.png> <samples> <percent of full size> <scene>"""
import bpy, json, math, sys, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT, N, SCALE, WHICH = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
#                 grid rooms range water heat EV LMS
GRID, ROOMS, COOK, WATER, HEAT, EV, LMS = {
    "grid-on":     (1, 1, 1, 1, 1, 1, 1),
    "without-lms": (0, 0, 0, 0, 0, 0, 0),
    "with-lms":    (0, 1, 0, 0, 0, 0, 1),
    "cooking":     (0, 1, 1, 0, 0, 0, 1),
    "grid-back":   (1, 1, 0, 1, 1, 0, 1)}[WHICH]
lin = lambda h: tuple((c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[k:k+2], 16)/255 for k in (0, 2, 4)))
def mat(h, rough=.55, metal=0, glow=0, coat=0):
    n = f"{h} {rough} {metal} {glow} {coat}"; m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; i = m.node_tree.nodes["Principled BSDF"].inputs
    i["Base Color"].default_value = (*lin(h), 1); i["Roughness"].default_value = rough; i["Metallic"].default_value = metal; i["Coat Weight"].default_value = coat
    if glow: i["Emission Color"].default_value = (*lin(h), 1); i["Emission Strength"].default_value = glow
    return m
def finish(o, m, bevel=0, seg=3, smooth=True):
    o.data.materials.append(m)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(40)
    if smooth:
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); o.select_set(False)
    return o
def mesh(v, f, m, bevel=0, seg=3):
    me = bpy.data.meshes.new("m"); me.from_pydata(v, [], f); me.update(); o = bpy.data.objects.new("o", me); sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(False)
    return finish(o, m, bevel, seg)
def box(x0, x1, y0, y1, z0, z1, m, bevel=.02, seg=3):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    return mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, bevel, seg)
def prism(pts, a, b, axis, m, bevel=.02, seg=3):
    """A flat outline pushed from a to b along x or y. pts are (other horizontal, z)."""
    p = lambda q, t: (t, q[0], q[1]) if axis == "x" else (q[0], t, q[1]); n = len(pts); v = [p(q, a) for q in pts]+[p(q, b) for q in pts]
    return mesh(v, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, (i+1) % n, (i+1) % n+n, i+n) for i in range(n)], m, bevel, seg)
def cyl(at, r, h, m, axis="z", bevel=.01, r2=None, sides=40):
    rot = {"z": (0, 0, 0), "x": (0, math.pi/2, 0), "y": (math.pi/2, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r, radius2=r if r2 is None else r2, depth=h, location=at, rotation=rot); return finish(bpy.context.object, m, bevel)
def ball(at, r, m, s=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=r, location=at); o = bpy.context.object; o.scale = s; return finish(o, m)
def tube(pts, m, r=.045, smooth=False):
    c = bpy.data.curves.new("w", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True
    s = c.splines.new("BEZIER" if smooth else "POLY")
    if smooth:
        s.bezier_points.add(len(pts)-1)
        for p, q in zip(s.bezier_points, pts): p.co = q; p.handle_left_type = p.handle_right_type = "AUTO"
    else:   # rounded corners
        out = [Vector(pts[0])]
        for a, b, d in zip(pts, pts[1:], pts[2:]):
            a, b, d = map(Vector, (a, b, d)); k = min(.11, (b-a).length/2.1, (d-b).length/2.1); p, q = b+(a-b).normalized()*k, b+(d-b).normalized()*k
            out += [p.lerp(b, t).lerp(b.lerp(q, t), t) for t in (0, .25, .5, .75, 1)]
        out.append(Vector(pts[-1])); s.points.add(len(out)-1)
        for p, q in zip(s.points, out): p.co = (*q, 1)
    c.materials.append(m); o = bpy.data.objects.new("w", c); sc.collection.objects.link(o); return o
def light(at, watts, r=.25, tint=(1, .72, .42)):
    l = bpy.data.lights.new("l", "POINT"); l.energy = watts; l.shadow_soft_size = r; l.color = tint; o = bpy.data.objects.new("l", l); o.location = at; sc.collection.objects.link(o)
def text(s, at, size, m, rot=(math.pi/2, 0, 0), depth=.006):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = depth
    try: c.font = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Bold.ttf", check_existing=True)
    except Exception: pass
    c.materials.append(m); o = bpy.data.objects.new("t", c); o.location = at; o.rotation_euler = rot; sc.collection.objects.link(o)
pick = lambda on, a, b: a if on else b

WALL, TRIM, WOOD, DARKWOOD = mat("efe6d6"), mat("f7f5f0"), mat("c08a58", .5), mat("8f623c", .5)
WHITE, INK, STEEL = mat("f4f5f5", .3, coat=.4), mat("22282c", .4), mat("aeb8be", .35, .6)
LIVE, DEAD = mat("ff5c00", .4, glow=.5), mat("77848c", .5)
OFF = mat("a3adb3", .5)      # what is switched off is plain grey
wire = lambda pts, on, r=.05: tube(pts, LIVE if on else DEAD, r)

# --- ground, sliced open along y = 0
GRASS, SOIL, DEEP, CONC, CONC2 = mat("7fae5e", .9), mat("8a6044", .95), mat("6d4a35", .95), mat("b4babd", .8), mat("cfd4d6", .8)
X0, X1, D, B = -8.2, 19.6, 7.2, -3.95        # ends of the block, how deep it is, basement floor
for a, b, y in ((X0, -.45, 0), (10.35, X1, 0), (-.45, 10.35, 3.75)): box(a, b, y, D, -.28, 0, GRASS, .03); box(a, b, y, D, -2.6, -.28, SOIL, 0)
box(X0, X1, 0, D, B-1.5, B-.45, DEEP, 0); box(X0, -.45, 0, D, B-.45, -2.6, DEEP, 0); box(10.35, X1, 0, D, B-.45, -2.6, DEEP, 0)
random.seed(4)
for _ in range(34):
    x = random.uniform(X0+.4, X1-.4); z = random.uniform(B-1.3, -.8)
    if -.9 < x < 10.8 and z > B-.75: continue
    ball((x, .02, z), random.uniform(.06, .15), mat("a98a72", .9), (1.4, .4, .8))
# basement
box(-.45, 10.35, 0, 3.75, B-.45, B, CONC, 0); box(-.45, 0, 0, 3.75, B, -.3, CONC, 0); box(9.9, 10.35, 0, 3.75, B, -.3, CONC, 0); box(0, 9.9, 1.8, 2.1, B, -.3, CONC2, 0)
# --- the house: floors, back and left walls
H = 3.3; Y = 3.6
for z in (0, H): box(-.45, 10.35, 0, Y+.2, z-.3, z, mat("ddd2bf"), .015)
box(0, 10.3, .03, Y, 0, .025, WOOD, 0); box(5.15, 10.3, .03, Y, .02, .032, mat("dfe6e4", .4), 0); box(0, 10.3, .03, Y, H, H+.025, mat("c99c6c", .5), 0)
for k in range(1, 12): box(0, 5.1, k*.3, k*.3+.012, .02, .03, DARKWOOD, 0); box(0, 10.3, k*.3, k*.3+.012, H+.02, H+.03, DARKWOOD, 0)
rooms = ((0, 5.05, 0, "e9c98a"), (5.2, 10.35, 0, "a9cdc9"), (0, 5.05, H, "9db8d6"), (5.2, 10.35, H, "d9b3c0"))
for a, b, z, c in rooms:
    box(a, b, Y, Y+.2, z, z+H-.3, mat(c, .8), 0); box(a, b, Y-.03, Y, z+.03, z+.17, TRIM, .008)
for z in (0, H):
    box(-.45, 0, 0, Y+.2, z, z+H-.3, WALL, .01); box(-.001, .012, 0, Y, z, z+H-.3, mat(rooms[0 if z == 0 else 2][3], .8), 0); box(.01, .04, 0, Y, z+.03, z+.17, TRIM, .008)
    box(5.05, 5.2, 1.7, Y, z, z+H-.3, WALL, .01)     # the wall between rooms stops short, to see past it
# roof
E, R, P = 2*H, 2*H+2.35, Y/2+.1
box(-.45, 10.35, 0, Y+.2, E-.3, E-.02, mat("ddd2bf"), .015)
prism([(-.55, E-.06), (P, R), (Y+.75, E-.06), (Y+.75, E-.26), (P, R-.24), (-.55, E-.26)], -.85, 10.75, "x", mat("56646f", .75), .02)
prism([(.0, E-.2), (P, R-.3), (Y+.2, E-.2)], -.44, 10.34, "x", WALL, 0)
sl = Vector((0, P+.55, R-E+.06)); L = sl.length; sl.normalize(); nr = Vector((0, -sl.z, sl.y)); base = Vector((0, -.55, E-.06))
def onroof(x0, x1, s0, s1, h, t, m, bevel=.01):
    v = [Vector((x, 0, 0))+base+sl*s+nr*k for x in (x0, x1) for s in (s0, s1) for k in (h, h+t)]
    return mesh([tuple(q) for q in v], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, bevel)
k = 0
while (k+1)*.36 < L: onroof(-.86, 10.76, k*.36, k*.36+.39, .0, .045, mat("667682" if k % 2 else "61707b", .75), .012); k += 1
for a in range(5):
    for b in range(2):
        x, s = 1.7+a*1.18, .46+b*1.28; onroof(x, x+1.13, s, s+1.22, .1, .05, mat("d5dce0", .3, .5), .01); onroof(x+.04, x+1.09, s+.04, s+1.18, .14, .02, mat("16375c", .12, .2, coat=1), 0)
        for c in (1, 2): onroof(x+.04+c*.35-.006, x+.04+c*.35+.006, s+.04, s+1.18, .155, .008, mat("5e86b0"), 0)
        for c in (1, 2, 3): onroof(x+.04, x+1.09, s+.04+c*.285-.006, s+.04+c*.285+.006, .155, .008, mat("5e86b0"), 0)
box(-.9, 10.8, P-.12, P+.12, R-.06, R+.07, mat("46535d", .7), .05); box(-.9, 10.8, -.72, -.52, E-.3, E-.1, TRIM, .04)
BRICK = mat("a65a45", .85); box(8.85, 9.6, 1.35, 2.05, R-1.0, R+.75, BRICK, .01); box(8.77, 9.68, 1.27, 2.13, R+.75, R+.9, mat("c9ced1", .7), .03)
for k in range(9): box(8.843, 9.607, 1.343, 2.057, R-.95+k*.19, R-.935+k*.19, mat("cbb3a4"), 0)
cyl((9.22, 1.7, R+1.0), .16, .25, INK)

# --- furniture
def lamp(x, y, z):
    tube([(x, y, z), (x, y, z-.38)], INK, .015); cyl((x, y, z-.5), .3, .24, mat("ffd45a", .5, glow=1.2 if ROOMS else 0), r2=.1, bevel=.005)
    if ROOMS: ball((x, y, z-.62), .09, mat("fff1c9", glow=14)); light((x, y, z-.8), 40 if GRID else 62)
def bed(x, w, c):
    y1 = Y-.06; box(x, x+w, y1-.12, y1, H, H+1.12, DARKWOOD, .04); box(x, x+w, y1-2.15, y1-.1, H+.12, H+.36, WOOD, .03); box(x+.04, x+w-.04, y1-2.12, y1-.12, H+.34, H+.56, WHITE, .07, 5)
    box(x+.01, x+w-.01, y1-2.15, y1-.75, H+.38, H+.63, mat(c, .9), .08, 5); box(x+.01, x+w-.01, y1-.98, y1-.72, H+.55, H+.655, mat("f1ede4", .9), .04)
    for k in range(2 if w > 1.4 else 1): u = w/2 if w > 1.4 else w; box(x+.1+k*u, x+u-.1+k*u, y1-.62, y1-.18, H+.52, H+.73, mat("ffffff", .9), .09, 5)
    for a in (x+.06, x+w-.14):
        for b in (y1-2.1,): box(a, a+.08, b, b+.08, H, H+.14, DARKWOOD, .01)
bed(1.55, 1.7, "3f6fa8"); bed(6.0, 1.15, "d8764a")
for x in (.85, 3.42): box(x, x+.5, Y-.55, Y-.07, H, H+.55, WOOD, .02); box(x+.05, x+.45, Y-.57, Y-.54, H+.3, H+.5, DARKWOOD, .01); box(x+.05, x+.45, Y-.57, Y-.54, H+.06, H+.26, DARKWOOD, .01)
cyl((1.1, Y-.3, H+.66), .05, .22, STEEL); cyl((1.1, Y-.3, H+.84), .15, .2, mat("fff0cf", .6, glow=3 if ROOMS else 0), r2=.09)
box(.9, 3.9, .5, 1.25, H+.02, H+.045, mat("e8ddc8", 1), .02)                         # rug
box(8.0, 9.7, Y-.75, Y-.07, H+.72, H+.79, WOOD, .015)
for a in (8.05, 9.57):
    for b in (Y-.72, Y-.18): box(a, a+.08, b, b+.08, H, H+.73, DARKWOOD, .01)
box(8.55, 9.15, Y-.55, Y-.15, H+.79, H+.815, STEEL, .01); mesh([(8.55, Y-.16, H+.81), (9.15, Y-.16, H+.81), (9.15, Y-.06, H+1.22), (8.55, Y-.06, H+1.22)], [(0, 1, 2, 3)], mat("7cc4f2", .3, glow=1.5 if ROOMS else 0))
box(8.6, 9.05, 1.75, 2.2, H+.42, H+.49, mat("3f7f8c"), .03); cyl((8.82, 1.97, H+.22), .04, .42, STEEL); cyl((8.82, 1.97, H+.03), .24, .05, INK); box(8.6, 9.05, 1.72, 1.79, H+.6, H+1.0, mat("3f7f8c"), .03)
def leftwindow(z):
    box(-.46, .03, 1.15, 2.45, z+.95, z+2.15, TRIM, .02); box(-.47, .036, 1.24, 2.36, z+1.04, z+2.06, mat("5f7f98", .1, glow=.35), 0); box(.02, .05, 1.77, 1.83, z+1.0, z+2.1, TRIM, .005); box(.02, .05, 1.2, 2.4, z+1.52, z+1.58, TRIM, .005)
    tube([(.1, .85, z+2.28), (.1, 2.75, z+2.28)], INK, .022)
    for a in (.9, 2.4):
        for k in range(4): cyl((.1, a+.04+k*.08, z+1.55), .052, 1.45, mat("c9603f" if z else "3f7d74", .9), bevel=0)
leftwindow(H); leftwindow(0)
# living room
SOFA, SOFA2 = mat("2f7683", .9), mat("3d8b99", .9)
box(1.35, 3.75, Y-1.02, Y-.1, .1, .45, SOFA, .06, 5); box(1.35, 3.75, Y-.38, Y-.08, .3, 1.02, SOFA, .1, 6)
for a in (1.2, 3.62): box(a, a+.28, Y-1.05, Y-.1, .08, .7, SOFA, .1, 6)
for k in range(2): box(1.5+k*1.06, 2.54+k*1.06, Y-1.06, Y-.38, .42, .6, SOFA2, .07, 5)
box(1.6, 2.0, Y-.55, Y-.38, .6, .95, mat("f2c14e", .9), .08, 5)
box(1.1, 3.9, .75, 2.2, .025, .05, mat("d9d2c4", 1), .02); box(1.9, 3.1, 1.2, 1.8, .36, .42, WOOD, .02)
for a in (1.98, 2.94):
    for b in (1.26, 1.68): box(a, a+.06, b, b+.06, .04, .37, DARKWOOD, .005)
box(.05, .5, .45, 1.05, 0, .42, WOOD, .02)
box(.05, .5, .3, 2.0, 0, .42, WOOD, .02); box(.2, .27, .5, 1.8, .55, 1.3, INK, .02); box(.268, .274, .54, 1.76, .59, 1.26, mat("58b2ef", .3, glow=2.2 if ROOMS else 0), 0); box(.15, .33, .95, 1.35, .42, .56, INK, .01)
cyl((4.55, Y-.4, .2), .2, .4, mat("e7dfd2"), r2=.24)
for k in range(7): a = k*.9; ball((4.55+.17*math.cos(a), Y-.4+.17*math.sin(a), .72+.09*(k % 3)), .2, mat("4f8a4b", .9), (.8, .8, 1.3))
# kitchen
CAB, TOP = mat("5f948c", .5), mat("f0eadc", .25, coat=.4)
box(5.35, 6.2, Y-.78, Y-.06, .03, 1.86, WHITE, .05, 5); box(5.352, 6.198, Y-.79, Y-.77, 1.2, 1.215, INK, 0); tube([(5.47, Y-.83, .55), (5.47, Y-.83, 1.1)], STEEL, .02); tube([(5.47, Y-.83, 1.3), (5.47, Y-.83, 1.7)], STEEL, .02)
for a, b in ((6.28, 7.72), (8.62, 9.95)):
    box(a, b, Y-.68, Y-.06, .1, .88, CAB, .01); box(a+.03, b, Y-.62, Y-.06, .03, .1, INK, 0); box(a-.02, b+.02, Y-.74, Y-.05, .88, .94, TOP, .012); n = 3 if b-a > 1.4 else 2
    for k in range(n): u = (b-a)/n; box(a+k*u+.03, a+(k+1)*u-.03, Y-.7, Y-.67, .14, .85, mat("6da399", .5), .012); tube([(a+(k+.5)*u-.08, Y-.725, .76), (a+(k+.5)*u+.08, Y-.725, .76)], STEEL, .012)
box(6.65, 7.35, Y-.6, Y-.2, .925, .945, STEEL, .02); tube([(7.0, Y-.16, .94), (7.0, Y-.16, 1.28), (7.0, Y-.42, 1.28), (7.0, Y-.42, 1.18)], STEEL, .02)
body = pick(COOK, WHITE, OFF); box(7.76, 8.58, Y-.72, Y-.06, .03, .9, body, .02); box(7.74, 8.6, Y-.75, Y-.05, .9, .945, mat("15191c", .1, coat=1), .012)
box(7.86, 8.48, Y-.735, Y-.71, .22, .66, mat("ff6a10", .2, glow=1.1) if COOK else mat("3c464d", .2), .02); tube([(7.88, Y-.78, .74), (8.46, Y-.78, .74)], STEEL, .018)
for x, y in ((7.96, Y-.55), (8.38, Y-.55), (7.96, Y-.22), (8.38, Y-.22)): cyl((x, y, .948), .13, .006, mat("ff2f55", glow=1.6) if COOK else mat("30383d"), bevel=0)
cyl((8.38, Y-.55, 1.05), .15, .2, STEEL, bevel=.02); cyl((8.38, Y-.55, 1.155), .155, .02, STEEL); ball((8.38, Y-.55, 1.185), .03, INK); cyl((8.38, Y-.78, 1.1), .018, .2, INK, "y")
if COOK: light((8.15, Y-.95, .5), 7, .1, (1, .45, .15))
box(6.6, 8.6, 1.0, 1.6, .74, .8, WOOD, .02)
for a in (6.68, 8.44):
    for b in (1.06, 1.46): box(a, a+.08, b, b+.08, .03, .75, DARKWOOD, .01)
for x in (7.1, 8.1):
    cyl((x, .72, .47), .2, .05, mat("e2694a")); cyl((x, .72, .24), .035, .44, STEEL); cyl((x, .72, .05), .17, .03, STEEL)
cyl((7.6, 1.3, .84), .17, .08, WHITE, r2=.22)
for k, c in enumerate(("d8412f", "f0a92e", "7fae3f")): ball((7.53+.075*k, 1.3+.04*(k % 2), .91), .065, mat(c, .4))
for x, y, z in ((2.6, 1.0, H-.3), (7.6, 1.1, H-.3), (2.6, .9, 2*H-.3), (7.7, .9, 2*H-.3)): lamp(x, y, z)

# --- basement
YB = 1.8
def switchbox(x, on):
    box(x, x+.72, YB-.2, YB, B+1.05, B+1.87, mat("ffc915", .35, coat=.4), .06, 5); text("LMS", (x+.36, YB-.212, B+1.66), .25, INK); z = B+1.3
    for a in (.17, .55): cyl((x+a, YB-.215, z), .055, .03, INK, "y")
    tube([(x+.17, YB-.225, z), (x+.55, YB-.225, z) if on else (x+.5, YB-.225, z+.21)], INK, .024)
box(.75, 1.95, YB-.24, YB, B+1.02, B+1.88, WHITE, .07, 5); text("Inverter", (1.35, YB-.247, B+1.18), .19, INK); mesh([(1.38, YB-.25, B+1.8), (1.16, YB-.25, B+1.52), (1.33, YB-.25, B+1.52), (1.27, YB-.25, B+1.3), (1.55, YB-.25, B+1.6), (1.36, YB-.25, B+1.6), (1.46, YB-.25, B+1.8)], [tuple(range(7))], mat("ffb300", glow=1.2) if ROOMS else mat("d8241a", glow=.6))
if not ROOMS:   # overloaded
    for z, e in ((1.72, .1), (1.45, 0), (1.18, -.1)): tube([(2.05, YB-.2, B+z), (2.36, YB-.2, B+z+e)], mat("e0281a", .4, glow=.8), .045)
box(.75, 1.95, YB-.4, YB-.02, B, B+.72, WHITE, .06, 5); text("Battery", (1.35, YB-.407, B+.2), .19, INK)
for k in range(4): box(.92+k*.225, 1.1+k*.225, YB-.415, YB-.39, B+.38, B+.58, mat("2fae62", glow=1.1), .015)
if LMS: switchbox(2.75, WATER and HEAT); switchbox(6.75, EV); switchbox(7.9, COOK)
w = pick(WATER, WHITE, OFF); cyl((4.55, YB-.5, B+.82), .4, 1.45, w, bevel=.08); cyl((4.55, YB-.5, B+.05), .36, .1, INK)
for a, c in ((-.18, "d8412f"), (.18, "2f7fd0")): tube([(4.55+a, YB-.5, B+1.5), (4.55+a, YB-.5, B+1.8), (4.55+a, YB-.02, B+1.8)], mat(c), .035)
ball((4.55, YB-.9, B+.88), .11, mat("3f9bd6" if WATER else "66727a", .3), (1, .35, 1)); cyl((4.55, YB-.89, B+1.02), .095, .2, mat("3f9bd6" if WATER else "66727a", .3), r2=0, bevel=0).scale = (1, .35, 1)
a = pick(HEAT, WHITE, OFF); box(5.55, 6.45, YB-.85, YB-.08, B, B+1.6, a, .04); box(5.75, 6.25, YB-.55, YB-.12, B+1.6, B+3.0, STEEL, .02)
for k in range(5): box(5.67, 6.33, YB-.862, YB-.84, B+.18+k*.08, B+.21+k*.08, INK, .005)
cyl((6.0, YB-.86, B+1.15), .27, .03, mat("67737b"), "y"); cyl((6.0, YB-.875, B+1.15), .06, .03, INK, "y")
for k in range(5): t = k*math.tau/5; tube([(6.0, YB-.88, B+1.15), (6.0+.23*math.cos(t), YB-.88, B+1.15+.23*math.sin(t))], INK, .018)
if ROOMS:
    for x in (2.4, 6.9): light((x, .5, -.75), 26, .3, (1, .86, .68))

# --- outside
u = pick(HEAT, WHITE, OFF); box(-3.35, -1.95, .75, 1.65, 0, .1, CONC, .02); box(-3.25, -2.05, .85, 1.55, .1, 1.25, u, .05, 4); cyl((-2.75, .84, .68), .43, .04, mat("56626a"), "y"); cyl((-2.75, .815, .68), .09, .04, INK, "y")
for k in range(3):
    t = k*math.tau/3+.4; o = ball((-2.75+.21*math.cos(t), .82, .68+.21*math.sin(t)), .2, mat("323b41"), (1, .1, .5)); o.rotation_euler = (0, -t, 0)
for r in (.2, .32, .43):
    tube([(-2.75+r*math.cos(t*math.tau/40), .79, .68+r*math.sin(t*math.tau/40)) for t in range(41)], STEEL, .01, True)
for k in range(6): box(-2.24+k*.03-.02, -2.24+k*.03-.01, .838, .85, .25, 1.1, INK, 0)
# carport with two cars
G0, G1, GY = 12.3, 18.9, 5.6
box(G0-.1, G1+.1, .15, GY+.1, 0, .08, CONC, .02); box(G0, G1, GY-.2, GY, .08, 2.75, WALL, .02); box(G0, G0+.2, .3, GY, .08, 2.75, WALL, .02)
box(G0-.06, G1+.06, GY-.26, GY+.06, 2.75, 2.85, TRIM, .02); box(G0-.06, G0+.26, .24, GY+.06, 2.75, 2.85, TRIM, .02)
def car(x, c):
    y = 1.0; m = mat(c, .22, coat=1); g = mat("26343d", .08, coat=1); w = 1.75; Q = lambda p: [(y+a, .08+b) for a, b in p]
    prism(Q([(0, .28), (.02, .72), (.2, .86), (1.0, .92), (2.7, .9), (3.5, .78), (3.72, .6), (3.75, .28)]), x, x+w, "x", m, .09, 6)
    prism(Q([(.42, .86), (.85, 1.36), (2.05, 1.4), (2.85, .86)]), x+.1, x+w-.1, "x", g, .06, 5); prism(Q([(.86, 1.33), (.98, 1.42), (1.95, 1.45), (2.1, 1.36)]), x+.12, x+w-.12, "x", m, .03, 4)
    for a in (.72, 2.95):
        for b in (x+.02, x+w-.02): cyl((b, y+a, .4), .33, .24, mat("1b1f22", .8), "x", .04); cyl((b+(.06 if b > x+1 else -.06), y+a, .4), .19, .16, STEEL, "x", .02)
    for b in (x+.12, x+w-.42): box(b, b+.3, y-.03, y+.08, .74, .86, mat("d3261c", .3, glow=.6), .02)
    box(x+.6, x+w-.6, y-.02, y+.05, .5, .64, WHITE, .01)
car(13.05, "2f78b7"); car(16.3, "cf4b33")
for x in (15.45, 12.75):
    p = x; box(p-.17, p+.17, GY-.38, GY-.2, 1.3, 1.95, pick(EV, WHITE, OFF), .06, 5); cyl((p, GY-.39, 1.75), .06, .02, mat("2fae62", glow=4) if EV else mat("4e5b64"), "y")
tube([(12.75, GY-.3, 1.32), (12.72, GY-.5, .75), (12.85, 4.6, .55), (13.05, 4.35, .8)], INK, .035, True); tube([(15.45, GY-.3, 1.32), (15.5, GY-.5, .7), (15.95, 4.6, .55), (16.3, 4.35, .8)], INK, .035, True)
# trees and shrubs
def tree(x, y, s): cyl((x, y, .5*s), .1*s, 1.0*s, DARKWOOD); [ball((x+a*s, y+b*s, c*s), r*s, mat("4f8f52" if r > .6 else "5c9f5a", .95)) for a, b, c, r in ((0, 0, 1.75, .75), (.4, -.15, 1.35, .5), (-.42, .05, 1.4, .52), (.05, -.3, 2.3, .5))]
tree(-1.7, 4.9, 1.05); tree(11.35, 5.9, 1.0)
for x, y, r in ((-1.0, 2.9, .38), (-1.35, 2.2, .3), (18.95, 6.4, .5), (18.2, 6.5, .4)): ball((x, y, r*.6), r, mat("4a8550", .95))
# the grid
TW = mat("8e9ba3", .4, .5); tx, ty, th = -6.3, 3.6, 9.6; hw = lambda z: .95-.075*z if z < 6.6 else .455-.02*(z-6.6)
lv = [0, 1.5, 2.8, 3.95, 4.95, 5.8, 6.6, 7.3, 8.0, 8.7]
crn = lambda z, k: (tx+hw(z)*(-1, 1, 1, -1)[k], ty+hw(z)*(-1, -1, 1, 1)[k], z)
for k in range(4):
    tube([crn(z, k) for z in lv]+[(tx, ty, th)], TW, .045)
    for a, b in zip(lv, lv[1:]): tube([crn(a, k), crn(b, (k+1) % 4)], TW, .022); tube([crn(b, k), crn(a, (k+1) % 4)], TW, .022); tube([crn(b, k), crn(b, (k+1) % 4)], TW, .022)
ends = []
for z, r in ((6.6, 1.75), (7.6, 2.15), (8.6, 1.6)):
    for e in (-1, 1):
        q = (tx+e*r, ty, z+.05)
        for s in (-1, 1): tube([(tx+e*hw(z), ty+s*hw(z), z), q], TW, .03); tube([(tx+e*hw(z), ty+s*hw(z), z+.42), q], TW, .025)
        for n in range(4): cyl((q[0], q[1], q[2]-.1-n*.1), .07, .05, mat("7c4a35", .3))
        ends.append((q[0], q[1], q[2]-.46))
for x, y, z in ends:
    if x < tx: tube([(x, y, z), (x-1.4, y+.9, z-.5)], LIVE if GRID else DEAD, .025)
a = Vector(ends[3]); m0 = Vector((-.24, -.02, 2.75))
if GRID: tube([a, a.lerp(m0, .5)+Vector((0, 0, -.75)), m0+Vector((-.1, 0, .02))], LIVE, .045, True)
else:   # the line has snapped
    tube([a, a+Vector((.35, -.25, -1.0)), a+Vector((.45, -.35, -2.3))], DEAD, .04, True)
    tube([m0+Vector((-.2, 0, .1)), m0+Vector((-.75, .2, -.2)), m0+Vector((-1.0, .25, -1.15))], DEAD, .04, True)
    X = mat("e0281a", .4, glow=1.0); cx = Vector((-2.2, 1.3, 4.35)); d = .42; tube([cx+Vector((-d, 0, -d)), cx+Vector((d, 0, d))], X, .1); tube([cx+Vector((-d, 0, d)), cx+Vector((d, 0, -d))], X, .1)
# a storm cloud with lightning
def cloud(x, y, z, s, m):
    for a, b, r in ((-1.5, 0, .75), (-.7, .35, 1.0), (.35, .5, 1.15), (1.3, .15, .85), (2.0, -.1, .55), (.2, -.15, .8), (-.9, -.2, .7)): ball((x+a*s, y, z+b*s), r*s, m, (1, .8, .82))
if GRID: ball((-3.0, 3.5, 11.2), .95, mat("ffc21a", glow=1.1)); cloud(3.2, 5, 11.9, .62, mat("ffffff", 1)); cloud(14.6, 4.5, 9.4, .9, mat("ffffff", 1))
else:
    cloud(-3.0, 3.5, 11.0, .85, mat("7d8c98", 1)); cloud(14.6, 4.5, 9.2, 1.0, mat("8896a1", 1))
    prism([(-2.7+a, 10.3+b) for a, b in ((.1, 0), (-.5, -1.15), (-.05, -1.1), (-.4, -2.2), (.65, -.8), (.15, -.85), (.6, 0))], 2.9, 3.05, "y", mat("ffb400", glow=1.1), .02)

# --- wiring. Everything comes to the sliced front, where it can be followed
F = -.06; wy = YB-.05; run = lambda *p: p
box(-.42, -.1, -.13, 0, 2.5, 3.0, mat("dfe4e6", .4), .04); cyl((-.26, -.15, 2.78), .12, .05, WHITE, "y"); tube([(-.26, -.18, 2.78), (-.2, -.18, 2.84)], INK, .012)
wire([(-.36, F, 2.5), (-.36, F, B+1.25), (-.1, F, B+1.25), (.06, F, B+1.25), (.06, wy, B+1.25), (.75, wy, B+1.25)], GRID)                                                         # grid, dead
S0 = base+sl*.9+nr*.16; wire([(1.7, S0.y, S0.z), (-.22, S0.y, S0.z), tuple(Vector((-.22, 0, 0))+base+nr*.12+sl*.05)], ROOMS); wire([(-.22, F, E-.3), (-.22, F, 3.05)], ROOMS)   # solar
wire([(-.22, F, 2.52), (-.22, F, B+1.6), (.06, F, B+1.6), (.06, wy, B+1.6), (.75, wy, B+1.6)], ROOMS)
wire([(1.35, wy-.1, B+1.05), (1.35, wy-.1, B+.7)], 1)                                                                                                                          # battery
bz = B+2.05; wire([(1.95, wy, B+1.5), (2.3, wy, B+1.5), (2.3, wy, bz), (8.26, wy, bz), (8.26, wy, B+1.86)], ROOMS); wire([(7.11, wy, bz), (7.11, wy, B+1.86)], ROOMS); wire([(3.11, wy, bz), (3.11, wy, B+1.86)], ROOMS)
wire([(2.3, wy, bz), (2.3, wy, -.36), (2.3, F, -.36), (2.3, F, -.15)], ROOMS); wire([(5.78, F, -.15), (-.06, F, -.15), (-.06, F, 2*H-.15), (7.7, F, 2*H-.15), (7.7, F, 2*H-.36), (7.7, .9, 2*H-.36)], ROOMS)
wire([(2.6, F, 2*H-.15), (2.6, F, 2*H-.36), (2.6, .9, 2*H-.36)], ROOMS); wire([(-.06, F, H-.15), (7.6, F, H-.15), (7.6, F, H-.36), (7.6, 1.1, H-.36)], ROOMS); wire([(2.6, F, H-.15), (2.6, F, H-.36), (2.6, 1.0, H-.36)], ROOMS)
wire([(.28, F, -.15), (.28, F, .07), (.28, .3, .07)], ROOMS); wire([(5.78, F, -.15), (5.78, F, .08), (5.78, Y-.8, .08)], ROOMS)
fb = B-.2; lo = B+.06
wire([(3.3, wy, B+1.06), (3.3, wy, lo), (3.3, F, lo), (3.3, F, fb), (-1.75, F, fb), (-1.75, F, .06), (-1.75, 1.2, .06), (-2.05, 1.2, .3)], HEAT)
wire([(3.47, wy, B+1.4), (3.85, wy, B+1.4), (3.85, wy, B+.75), (4.2, wy-.2, B+.75)], WATER); wire([(3.05, wy, B+1.06), (3.05, wy, lo+.3), (3.05, .55, lo), (5.75, .55, lo), (5.75, .95, lo)], HEAT)
wire([(8.62, wy, B+1.5), (8.88, wy, B+1.5), (8.88, wy, -.36), (8.88, F, -.36), (8.88, F, .08), (8.88, Y-.9, .08), (8.17, Y-.9, .08), (8.17, Y-.72, .12)], COOK)
wire([(6.95, wy, B+1.06), (6.95, wy, lo), (6.95, F, lo), (6.95, F, fb), (12.75, F, fb), (12.75, F, .14), (12.75, GY-.25, .14), (12.75, GY-.25, 1.3)], EV)
wire([(7.25, wy, B+1.06), (7.25, wy, lo), (7.25, F, lo), (7.25, F, fb-.25), (15.45, F, fb-.25), (15.45, F, .14), (15.45, GY-.25, .14), (15.45, GY-.25, 1.3)], EV)

if not LMS:     # the same circuits, wired straight through
    for x, a, b in ((3.11, 3.05, 3.3), (7.11, 6.95, 7.25)): wire([(x, wy, B+1.86), (x, wy, B+1.25)], 0); wire([(a, wy, B+1.06), (a, wy, B+1.25), (b, wy, B+1.25), (b, wy, B+1.06)], 0)
    wire([(3.11, wy, B+1.4), (3.47, wy, B+1.4)], 0); wire([(8.26, wy, B+1.86), (8.26, wy, B+1.5), (8.62, wy, B+1.5)], 0)

# --- camera and light
cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
az, el = math.radians(28), math.radians(24); v = Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el))); mid = Vector((5.6, 3, 2.75)); co.location = mid+v*60; co.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); cam.ortho_scale = 31; cam.clip_end = 200
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.62, .78, 1, 1) if GRID else (.36, .50, .72, 1); bg.inputs[1].default_value = .62 if GRID else .42 if ROOMS else .2
sun = bpy.data.lights.new("s", "SUN"); sun.energy = 2.6 if GRID else 1.15 if ROOMS else .5; sun.angle = .12 if GRID else .35; sun.color = (1, .94, .84) if GRID else (.82, .9, 1); so = bpy.data.objects.new("s", sun); so.rotation_euler = Vector((-.55, .75, -1.0)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(so)
sc.render.engine = "CYCLES"; sc.cycles.samples = int(N); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.sample_clamp_indirect = 4
try:
    pf = bpy.context.preferences.addons["cycles"].preferences; pf.compute_device_type = "METAL"; pf.get_devices(); [setattr(q, "use", True) for q in pf.devices]; sc.cycles.device = "GPU"
except Exception as e: print("cpu", e)
sc.render.film_transparent = True; sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "High Contrast"; sc.view_settings.exposure = .75
sc.render.resolution_x, sc.render.resolution_y = 2400, 1860; sc.render.resolution_percentage = int(SCALE); sc.render.filepath = OUT; sc.render.image_settings.color_mode = "RGBA"
bpy.ops.render.render(write_still=True)
spots = {"Heat pump": (-3.0, .8, .12), "Hot water": (4.45, YB-.9, B+.25), "Air handler": (6.0, YB-.88, B+.12), "Range": (8.3, Y-.3, .96), "EV chargers": (15.45, GY-.39, 1.9)}   # where the labels point
json.dump({k: (lambda p: (p.x, 1-p.y))(world_to_camera_view(sc, co, Vector(q))) for k, q in spots.items()}, open(OUT.replace(".png", ".json"), "w"))
