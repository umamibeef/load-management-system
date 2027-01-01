"""Renders the base unit with Blender's path tracer. make_base_pictures.sh runs it:
blender -b -P render_base.py -- <folder with base.json and the labels as PNG> <output folder> <samples> [picture ...]"""
import array, base64, bpy, json, math, sys
from mathutils import Matrix, Vector
SRC, OUT, N, *ONLY = sys.argv[sys.argv.index("--")+1:]; S = .01   # one unit is 100 mm
SMALL = float(ONLY.pop(0)[1:]) if ONLY and ONLY[0].startswith("x") else 1
bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene; D = json.load(open(f"{SRC}/base.json"))
lin = lambda h: tuple((c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[k:k+2], 16)/255 for k in (1, 3, 5)))
def material(key, c, rough=.45, metal=0, edge=.3, coat=0, grain=0):
    m = bpy.data.materials.get(key)
    if m: return m
    m = bpy.data.materials.new(key); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; i = b.inputs
    i["Base Color"].default_value = (*c, 1); i["Roughness"].default_value = rough; i["Metallic"].default_value = metal; i["Coat Weight"].default_value = coat; i["Coat Roughness"].default_value = .2; last = None
    if edge: e = t.nodes.new("ShaderNodeBevel"); e.samples = 6; e.inputs["Radius"].default_value = edge*S; last = e.outputs[0]   # edges catch the light, as moulded and folded parts do
    if grain:   # the fine texture of moulded plastic and powder coat
        g, u = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeBump"); c_ = t.nodes.new("ShaderNodeTexCoord"); g.inputs["Scale"].default_value = 260; u.inputs["Strength"].default_value = grain; u.inputs["Distance"].default_value = .0012
        t.links.new(c_.outputs["Object"], g.inputs["Vector"]); t.links.new(g.outputs[0], u.inputs["Height"]); last and t.links.new(last, u.inputs["Normal"]); last = u.outputs[0]
    if last: t.links.new(last, i["Normal"])
    return m
def glass(key, tint, mix=1.0):
    m = bpy.data.materials.get(key)
    if m: return m
    m = bpy.data.materials.new(key); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = t.nodes.new
    a, g, x, f, o, lp, mu, inv = (n("ShaderNode"+k) for k in ("BsdfTransparent", "BsdfGlossy", "MixShader", "LayerWeight", "OutputMaterial", "LightPath", "Math", "Math"))
    a.inputs[0].default_value = (*tint, 1); g.inputs["Roughness"].default_value = .05; f.inputs[0].default_value = .12; inv.operation = "SUBTRACT"; inv.inputs[0].default_value = mix; mu.operation = "MULTIPLY"
    for p, q in ((lp.outputs["Is Shadow Ray"], inv.inputs[1]), (inv.outputs[0], mu.inputs[1]), (f.outputs[1], mu.inputs[0]), (mu.outputs[0], x.inputs[0]), (a.outputs[0], x.inputs[1]), (g.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0])): t.links.new(p, q)
    return m
def look(key, h, alpha):
    if alpha < 1: return glass("plug", (.86, .92, .95)) if key == "rj45" else glass("door", (.95, .975, .985))
    if h == "#c3cbd0": return material("zinc", (.62, .64, .66), .3, 1, .25)
    if h == "#c9a24a": return material("gold", (.83, .60, .25), .25, 1, .15)
    if h == "#c98a5a": return material("copper", (.80, .48, .30), .3, 1, .15)
    if key == "plate": return material("plate", (.50, .53, .55), .42, .75, .4, grain=.25)
    if key == "box2": return material("box", (.60, .63, .65), .5, 0, .8, grain=.35)
    if key == "split" and h in ("#1b1e21", "#15181a"): return material("powder "+h, (.016, .018, .02), .5, .1, .3, grain=.9)
    if key == "split" and h == "#101214": return material("film", (.008, .009, .010), .3, 0, 0)
    if h == "#34c26a": return material("light", (.03, .75, .22), .2, 0, .1, .6)
    return material("plastic "+h, lin(h), .46, 0, .3, grain=.3)
def mesh(name, v, f, m, smooth=32):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.003*S); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth)); o.select_set(False); return o
def read(m): p = array.array("h", base64.b64decode(m["p"])); i = array.array("I", base64.b64decode(m["i"])); return [(p[k]/100, p[k+1]/100, p[k+2]/100) for k in range(0, len(p), 3)], [tuple(i[k:k+3]) for k in range(0, len(i), 3)]
W = lambda q: (q[0]*S, -q[2]*S, q[1]*S)   # the wall is the x-z plane, the door faces -y
LAYER = {}; models = {k: [(q["c"], q["a"], *read(q)) for q in v] for k, v in D["models"].items()}
for it in D["items"]:
    R, P = it["r"], it["p"]
    for c, a, v, f in models[it["m"]]: LAYER.setdefault(it["layer"], []).append(mesh(it["name"], [W([sum(R[r][k]*q[k] for k in range(3))+P[r] for r in range(3)]) for q in v], f, look(it["m"], c, a)))
for w in D["tubes"]: v, f = read(w); bare = w["c"] == "#c3cbd0"; LAYER.setdefault(w["layer"], []).append(mesh(w["name"], [W(q) for q in v], f, material("zinc", (.62, .64, .66), .3, 1, .25) if bare else material("wire "+w["c"], lin(w["c"]), .38, 0, 0, .25), 50))
for n, d in enumerate(D["decals"]):
    R, P, w, h = d["r"], d["p"], d["w"]/2, d["h"]/2; me = bpy.data.meshes.new("label"); me.from_pydata([W([sum(R[r][k]*q[k] for k in range(3))+P[r] for r in range(3)]) for q in ((-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0))], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    m = bpy.data.materials.new("label"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; im = t.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(f"{SRC}/label{n}.png"); im.interpolation = "Cubic"; fw, fh = (4*round(4*d[k])/im.image.size[j] for j, k in enumerate("wh"))   # the label is the top left of its picture
    for k, q in enumerate(((0, 1-fh), (fw, 1-fh), (fw, 1), (0, 1))): uv.data[k].uv = q
    t.links.new(im.outputs[0], b.inputs["Base Color"]); t.links.new(im.outputs[1], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .42; me.materials.append(m)
    o = bpy.data.objects.new("label", me); o.visible_shadow = False; scene.collection.objects.link(o)
door = bpy.data.objects.new("hinge", None); scene.collection.objects.link(door); door.location = W(D["door"]); bpy.context.view_layer.update()
for o in LAYER["door"]: o.parent = door; o.matrix_parent_inverse = door.matrix_world.inverted()
def open_door(deg): door.rotation_euler = (math.radians(deg), 0, 0)
def show(layer, on):
    for o in LAYER.get(layer, []): o.hide_render = not on
def area(at, to, sz, watts, tint=(1, 1, 1)):
    l = bpy.data.lights.new("light", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = sz; l.energy = watts; l.color = tint; o = bpy.data.objects.new("light", l); o.location = at; o.rotation_euler = (Vector(to)-Vector(at)).to_track_quat("-Z", "Y").to_euler(); scene.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=90, location=(0, .17, 0), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(material("wall", lin("#ffc915"), .8, 0, 0))
area((-7, -8, 7), (0, 0, 0), (5, 5), 900, (1, .975, .94)); area((8, -8, 1), (0, 0, 0), (3, 7), 300, (.93, .97, 1)); area((0, -14, 2), (0, 0, 0), (7, 5), 700); area((0, -6, -9), (0, -1, -1), (8, 3), 120)
w = bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.9, .95, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .32
scene.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences
try: p.compute_device_type = "METAL"; p.get_devices(); [setattr(q, "use", q.type == "METAL") for q in p.devices]; scene.cycles.device = "GPU"
except TypeError: pass
scene.cycles.samples = int(N); scene.cycles.use_denoising = True; scene.cycles.max_bounces = 10; scene.cycles.transparent_max_bounces = 24; scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"; scene.view_settings.exposure = .15
def shoot(name, at, eye, dist, lens, size):
    """at: the point looked at and eye: the direction to the camera, in the scene's mm (right, up, toward the door)"""
    if ONLY and name not in ONLY: return
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.clip_end = 300; o = bpy.data.objects.new("cam", c); t = Vector(W(at)); o.location = t+Vector(W(eye)).normalized()*dist*S; o.rotation_euler = (t-o.location).to_track_quat("-Z", "Y").to_euler(); scene.collection.objects.link(o); scene.camera = o
    scene.render.resolution_x, scene.render.resolution_y = size; scene.render.resolution_percentage = int(100*SMALL); scene.render.filepath = f"{OUT}/{name}.png"; bpy.ops.render.render(write_still=True)
open_door(150); shoot("base-unit", (4, -62, 40), (-.34, .16, 1), 1640, 85, (1800, 1620))
show("door", False); show("lid", False)
shoot("base-unit-front", (0, -38, 40), (0, 0, 1), 2150, 125, (1800, 1620))
shoot("base-unit-terminals", (128, 8, 50), (-.2, .2, 1), 700, 85, (1600, 1300))
shoot("base-unit-controller", (-78, 12, 40), (-.22, .22, 1), 900, 85, (1600, 1200))
shoot("base-unit-sockets", (10, -115, 45), (-.15, -.28, 1), 1050, 85, (1800, 1050))
