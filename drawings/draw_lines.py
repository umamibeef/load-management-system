"""Draws the black line pictures of the guides, in true isometric, from the same shapes as the 3D pages. make_lines.sh runs it:
blender -b -P draw_lines.py -- <folder with neutral.json, two240.json, base.json> <output folder> <width in dots> [picture ...]
Each picture is rendered twice without light: once for the direction each surface faces, once for its distance and its part. A line goes where one of them jumps."""
import array, base64, bpy, json, math, numpy as np, os, re, sys
from mathutils import Matrix, Vector
SRC, OUT, WIDE, *ONLY = sys.argv[sys.argv.index("--")+1:]; WIDE = int(WIDE); S = .01; HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene; POINTS = {}
W = lambda q: (q[0]*S, -q[2]*S, q[1]*S)   # x right, y up, z toward the viewer, in mm; the wall is the x-z plane
def flat(name, ink=None):
    """direction: the camera's view of the surface's direction. distance: distance, part number, and 1 where a picture is dark"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = lambda k: t.nodes.new("ShaderNode"+k); e, o = n("Emission"), n("OutputMaterial"); t.links.new(e.outputs[0], o.inputs[0])
    if name == "direction": g, v = n("NewGeometry"), n("VectorTransform"); v.vector_type = "NORMAL"; v.convert_from, v.convert_to = "WORLD", "CAMERA"; t.links.new(g.outputs["Normal"], v.inputs[0]); t.links.new(v.outputs[0], e.inputs[0]); return m
    c, i, x = n("CameraData"), n("ObjectInfo"), n("CombineXYZ"); t.links.new(c.outputs["View Z Depth"], x.inputs[0]); t.links.new(i.outputs["Object Index"], x.inputs[1]); t.links.new(x.outputs[0], e.inputs[0])
    if ink: p = n("TexImage"); p.image = bpy.data.images.load(ink); p.image.colorspace_settings.name = "Non-Color"; d = n("Math"); d.operation = "LESS_THAN"; d.inputs[1].default_value = .55; t.links.new(p.outputs[0], d.inputs[0]); t.links.new(d.outputs[0], x.inputs[2])
    return m
DIRECTION, DISTANCE = flat("direction"), flat("distance"); parts = {}
def mesh(name, v, f, smooth=32, mat=None):
    me = bpy.data.meshes.new("m"); me.from_pydata([W(q) for q in v], [], f); me.materials.append(mat or DISTANCE); o = bpy.data.objects.new("o", me); scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    if not mat: bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.004*S); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth))
    o.select_set(False); o.pass_index = parts.setdefault(name, len(parts)+1); return o
def block(name, x, y, z, w, h, d): return mesh(name, [(x+w*a, y+h*b, z+d*c) for a in (0, 1) for b in (0, 1) for c in (0, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
def rod(name, x, y, z, r, d, n=64): a = [(x+r*math.cos(2*math.pi*k/n), y+r*math.sin(2*math.pi*k/n)) for k in range(n)]; return mesh(name, [(*p, z) for p in a]+[(*p, z+d) for p in a], [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)])
def remote(which, move):
    """move: a part's name and instance -> how far it is pulled out of the box in mm, or None to leave it out"""
    for name, inst, p, ix, *_ in json.load(open(f"{SRC}/{which}.json")):
        dz = move(name)
        if dz is None: continue
        if not name and min(p[2::3]) > 95: continue   # screws of the clear cover, which is left out
        ix = ix or list(range(len(p)//3)); mesh((name+inst if inst else name) or "screws", [(p[k], -p[k+1], p[k+2]+dz) for k in range(0, len(p), 3)], [ix[k:k+3] for k in range(0, len(ix), 3)], 50 if re.match(r"\d+\.", name) else 32)
def base(move):
    D = json.load(open(SRC+"/base.json")); rd = lambda m: (array.array("h", base64.b64decode(m["p"])), array.array("I", base64.b64decode(m["i"]))); sh = {k: [rd(q) for q in v] for k, v in D["models"].items()}
    for n, it in enumerate(D["items"]):
        dz = move(it["layer"], it["name"])
        if dz is None: continue
        R, P = it["r"], it["p"]
        for p, i in sh[it["m"]]: mesh(f"{it['name']} {n}", [[sum(R[r][j]*p[k+j]/100 for j in range(3))+P[r]+(dz if r == 2 else 0) for r in range(3)] for k in range(0, len(p), 3)], [tuple(i[k:k+3]) for k in range(0, len(i), 3)])
    for w in D["tubes"]:
        dz = move(w["layer"], w["name"])
        if dz is not None: p, i = rd(w); mesh(w["name"], [(p[k]/100, p[k+1]/100, p[k+2]/100+dz) for k in range(0, len(p), 3)], [tuple(i[k:k+3]) for k in range(0, len(i), 3)], 50)
def panel(x, y, z):
    """The display with its four buttons. x, y: its top left corner. The same picture as display.png, or display-fr.png for the French guides"""
    block("panel", x, y-60, z, 98, 60, 5); block("glass", x+9, y-50.5, z+5, 80, 41, .8)
    me = mesh("glass", [(x+9, y-50.5, z+5.9), (x+89, y-50.5, z+5.9), (x+89, y-9.5, z+5.9), (x+9, y-9.5, z+5.9)], [(0, 1, 2, 3)], mat=flat("distance ink", f"{HERE}/../docs/images/display{os.environ.get('LANGUAGE_OF_DISPLAY', '')}.png")).data; uv = me.uv_layers.new()
    for k, q in enumerate(((.117, .17), (.763, .17), (.763, .765), (.117, .765))): uv.data[k].uv = q
    for k in range(4): rod(f"ring {k}", x+109, y-7.5-15*k, z, 5.8, 1); rod(f"button {k}", x+109, y-7.5-15*k, z+1, 4.6, 2.5)
def wipe():
    for o in list(scene.collection.objects): bpy.data.objects.remove(o)
    parts.clear()
def draw(name, eye, labels={}, lines=(), pad=6, wide=1):
    """labels: key -> the start of the name of its part. Its point is the middle of what can be seen of that part. lines: dashed lines between two points"""
    obs = [o for o in scene.collection.objects if o.type == "MESH"]; e = Vector(W(eye)).normalized(); q = e.to_track_quat("Z", "Y"); inv = q.to_matrix().transposed(); P = np.concatenate([np.array([v.co for v in o.data.vertices]) for o in obs])@np.array(inv.transposed())
    lo, hi = P.min(0)-pad*S, P.max(0)+pad*S; w, h = hi[0]-lo[0], hi[1]-lo[1]; c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = max(w, h); c.clip_end = 200; cam = bpy.data.objects.new("c", c); scene.collection.objects.link(cam); scene.camera = cam
    cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = q; cam.location = q@Vector(((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, hi[2]+1)); X = round(WIDE*2*wide); Y = round(X*h/w); r = scene.render; r.resolution_x, r.resolution_y = X, Y; got = []
    for k in ("direction", "distance"):
        if k == "direction":
            kept = [(o, o.data.materials[0]) for o in obs]
            for o in obs: o.data.materials[0] = DIRECTION
        else:
            for o, m in kept: o.data.materials[0] = m
        r.filepath = f"{OUT}/{name}-{k}.exr"; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath); a = np.empty(X*Y*4, np.float32); im.pixels.foreach_get(a); got.append(a.reshape(Y, X, 4)); bpy.data.images.remove(im)
    N, D = got[0][..., :3], got[1]; z, pid = D[..., 0]/S, np.round(D[..., 1]); z = np.where(pid == 0, 5000, z); thin, mid, thick = (np.zeros((Y, X), bool) for _ in range(3))
    for ax in (0, 1):
        s = lambda a, k: np.roll(a, k, ax); jump = s(z, 1)+s(z, -1)-2*z > 1.2   # the nearer surface carries the line
        for k in (1, -1): far = s(pid, k); thick |= (pid > 0) & (far == 0); mid |= (pid > 0) & (far != pid) & (s(z, k) > z-.6)
        mid |= (pid > 0) & jump; thin |= (pid > 0) & (np.sum(N*s(N, 1), -1) < .86) & (s(pid, 1) == pid)
    def grow(a, r):
        b = a.copy()
        for dy in range(-r, r+1):
            for dx in range(-r, r+1):
                if dx*dx+dy*dy <= r*r+.5 and (dx or dy): b |= np.roll(np.roll(a, dy, 0), dx, 1)
        return b
    u = WIDE/2600; ink = (grow(thin, round(1.5*u)) | grow(mid, round(2.6*u)) | grow(thick, round(5*u)) | (D[..., 2] > .5)).astype(np.float32); to = lambda p: ((Vector(W(p))@inv.transposed()).x, (Vector(W(p))@inv.transposed()).y)
    at = lambda p: ((to(p)[0]-lo[0])/w, (to(p)[1]-lo[1])/h)
    for a, b in lines:   # dashed, and hidden behind the parts
        (x0, y0), (x1, y1) = at(a), at(b); n = int(math.hypot((x1-x0)*X, (y1-y0)*Y)); za, zb = (-(Vector(W(p))@inv.transposed()).z/S+(hi[2]+1)/S for p in (a, b))
        for k in range(n):
            if k % round(44*u) < 26*u: t = k/n; cx, cy, r_ = int((x0+(x1-x0)*t)*X), int((y0+(y1-y0)*t)*Y), max(1, round(2*u)); ink[max(cy-r_, 0):cy+r_+1, max(cx-r_, 0):cx+r_+1][z[max(cy-r_, 0):cy+r_+1, max(cx-r_, 0):cx+r_+1] > za+(zb-za)*t-1] = 1
    X2, Y2 = X//2, Y//2; a = ink[:Y2*2, :X2*2].reshape(Y2, 2, X2, 2).mean((1, 3)); px = np.zeros((Y2, X2, 4), np.float32); px[..., 3] = a; im = bpy.data.images.new(name, X2, Y2, alpha=True); im.pixels.foreach_set(px.ravel()); im.filepath_raw = f"{OUT}/{name}.png"; im.file_format = "PNG"; im.save()
    at = {}; small = pid[::8, ::8]
    for k, n in labels.items():
        m = np.isin(small, [v for q, v in parts.items() if re.match(n, q)]); assert m.any(), f"{name}: {k} cannot be seen"; m = np.pad(m, 1)
        while True:
            less = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
            if not less.any(): break
            m = less
        ys, xs = np.nonzero(m); k0 = len(ys)//2; at[k] = [round((xs[k0]-.5)*8/X, 4), round(1-(ys[k0]-.5)*8/Y, 4)]
    POINTS[name] = {"size": [X2, Y2], "at": at}; bpy.data.objects.remove(cam); print("made", name, X2, Y2, flush=True)
r = scene.render; r.engine = "CYCLES"; scene.cycles.samples = 1; scene.cycles.use_denoising = False; scene.cycles.use_adaptive_sampling = False; scene.cycles.max_bounces = 0; scene.cycles.filter_width = .01; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_depth = "32"; r.film_transparent = True; scene.view_settings.view_transform = "Raw"
want = lambda n: not ONLY or n in ONLY
LEFT, BELOW = (-1, 1, 1), (-1, -1, 1); BOARD = re.compile(r"Controller$|.*its board$"); BOX = re.compile("Box|Cable gland|Original|Trunk c|Trunk s"); DOOR = re.compile("Clear door|20 x 4|Button \\("); SHUT = re.compile("Clear cover|Nylon|Partition|14\\. .*to the door")
def pulled(out, door): return lambda n: None if BOARD.match(n) or SHUT.match(n) or n.startswith(("20 x 4", "Button (", "14.")) else 0 if BOX.match(n) else door if DOOR.match(n) else out
if want("line-remote"):
    wipe(); remote("two240", pulled(190, 430)); panel(290, -60, 153+430); draw("line-remote", LEFT, {}, [((x, y, 6), (x, y, 110+430)) for x in (4, 414) for y in (-10, -309)])
if want("line-circuit"):
    wipe(); remote("neutral", lambda n: None if BOARD.match(n) or SHUT.match(n) or BOX.match(n) or DOOR.match(n) or n.startswith(("13. Trunk cables", "14.")) else 0)
    draw("line-circuit", LEFT, {"K1": "Contactor", "G": "Ground terminal", "N": "Neutral terminal", "T2": "Current sensor, around L1", "T3": "Current sensor, around L2", "F1 F2": "Two fuses", "S1": "Override", "K2": "Interface relay", "T1": "Voltage sensor", "LMS-C": "Controller case", "LMS-S": "Switching module"})
if want("line-mounted"):
    wipe(); remote("neutral", lambda n: None if not (BOX.match(n) or n == "Clear door") else 0); panel(205, -50, 142); draw("line-mounted", LEFT, {"1": "Original cable, from", "2": "Original cable, to", "3": "Trunk cable", "4": "glass"})
if want("line-below"):
    wipe(); remote("neutral", lambda n: 0 if n == "Clear door" or BOX.match(n) else None); draw("line-below", BELOW, {"1": "Trunk cable connector, in", "2": "Trunk cable connector, out", "3": "Original cable, to"})
if want("line-base"):
    wipe(); base(lambda l, n: None if l in ("door", "lid", "box", "out") or "socket for trunk" in n or n.startswith("Gland") else 0); draw("line-base", LEFT, {k: k+"[ ,]" for k in ("A1", "G1", "F1", "F2", "X1", "T1")})
if want("line-sockets"):
    wipe(); base(lambda l, n: 0 if l in ("door", "box") or "socket for trunk" in n or n.startswith("Gland") else None); draw("line-sockets", BELOW, {**{f"XS{k}": f"XS{k}," for k in range(1, 5)}, "1": "Gland for the shed", "2": "Gland for the ground", "3": "Gland for the network"})
if want("line-display"):
    wipe(); panel(0, 0, 0); draw("line-display", LEFT, {str(k+1): f"button {k}" for k in range(4)}, pad=3)
json.dump(POINTS, open(f"{OUT}/lines.json", "w"), indent=1)
