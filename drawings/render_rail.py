"""Renders the controller and modules on their rail with Blender's path tracer. make_pictures.sh runs it:
blender -b -P render_rail.py -- <folder with neutral.json, four.json from box-3d.html> <output folder> <samples> [picture ...]"""
import bpy, json, math, re, sys
from mathutils import Vector
SRC, OUT, N, *ONLY = sys.argv[sys.argv.index("--")+1:]; S = .01  # one unit is 100 mm
bpy.ops.wm.read_factory_settings(use_empty=True); scene = bpy.context.scene

def material(name, rgb, rough=.45, metal=0, alpha=1, edge=0, coat=0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; i = b.inputs
    i["Base Color"].default_value = (*rgb, 1); i["Roughness"].default_value = rough; i["Metallic"].default_value = metal; i["Coat Weight"].default_value = coat; i["Coat Roughness"].default_value = .15; i["Alpha"].default_value = alpha
    if edge:  # catches light on the edges, as moulded and rolled parts do
        e = t.nodes.new("ShaderNodeBevel"); e.samples = 6; e.inputs["Radius"].default_value = edge*S; t.links.new(e.outputs[0], i["Normal"])
    return m
def clear():
    m = bpy.data.materials.get("clear lid")
    if m: return m
    m = bpy.data.materials.new("clear lid"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = t.nodes.new
    a, g, x, f, o = n("ShaderNodeBsdfTransparent"), n("ShaderNodeBsdfGlossy"), n("ShaderNodeMixShader"), n("ShaderNodeFresnel"), n("ShaderNodeOutputMaterial")
    a.inputs[0].default_value = (.965, .98, .985, 1); g.inputs["Roughness"].default_value = .04; f.inputs[0].default_value = 1.35
    lp, mu, inv = n("ShaderNodeLightPath"), n("ShaderNodeMath"), n("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; mu.operation = "MULTIPLY"  # light passes straight through
    for p, q in ((lp.outputs["Is Shadow Ray"], inv.inputs[1]), (inv.outputs[0], mu.inputs[1]), (f.outputs[0], mu.inputs[0]), (mu.outputs[0], x.inputs[0]), (a.outputs[0], x.inputs[1]), (g.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0])): t.links.new(p, q)
    return m
lin = lambda h: tuple((c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[k:k+2], 16)/255 for k in (0, 2, 4)))
def look(name, hexa, alpha, metal):
    board = name in ("Controller",) or name.endswith("its board")
    if alpha < .5: return clear()
    if board:
        if hexa == "353535": return material("solder mask", (.006, .006, .007), .34, coat=.25)
        if hexa in ("bcbcbc", "d2d1c7", "bfc2c7"): return material("tin "+hexa, (.72, .72, .70), .28, 1)
        if hexa == "dbbc7e": return material("gold", (.86, .60, .25), .25, 1)
        if hexa in ("818181", "5f5f5f"): return material("shield "+hexa, (.55, .56, .57), .32, 1)
        if hexa in ("262424", "141618", "141418", "292929"): return material("chip "+hexa, (.018, .018, .02), .42)
        if hexa == "adb393": return material("laminate", (.23, .22, .12), .6)
        return material("part "+hexa, lin(hexa), .4)
    if metal > .5: return material("zinc", (.60, .62, .64), .33, 1, edge=.35)
    if hexa == "2e7d32": return material("terminal green", (.018, .20, .045), .38, edge=.3)
    if hexa == "3f9b4b": return material("plug green", (.03, .27, .06), .36, edge=.25)
    if hexa == "c6cbca": return material("case grey", (.44, .455, .45), .46, edge=.45)
    if hexa == "23282b": return material("case black", (.014, .016, .018), .48, edge=.4)
    return material("plastic "+hexa, lin(hexa), .5, edge=.3)

def load(version, dx=0, more=0):
    """Adds one assembly with the rail's middle at x = dx mm and the controller's top edge at z = 0. more: further modules below the last one."""
    d = json.load(open(f"{SRC}/{version}.json")); rail = next(o[2] for o in d if o[0].startswith("DIN rail")); x0 = (min(rail[0::3])+max(rail[0::3]))/2
    case = next(o[2] for o in d if o[0].startswith("Controller case")); y0 = min(case[1::3])
    end, step = max(max(o[2][1::3]) for o in d if o[0].startswith("Switching module, channel")), 17.8; down = lambda p, k: [c+step*k if i % 3 == 1 else c for i, c in enumerate(p)]
    if more:
        new = []
        for n, inst, p, *rest in d:
            if n.startswith("End bracket") and min(p[1::3]) > end-3: p = down(p, more)
            if n.startswith("Bus connector"): p = [c+step*more if i % 3 == 1 and c > end-8 else c for i, c in enumerate(p)]
            new.append([n, inst, p, *rest])
            if n.startswith(last(d)): new += [[n, inst, down(p, k), *rest] for k in range(1, more+1)]
        d = new
    for n, inst, p, ix, ends, (h, a, m) in d:
        if not n: continue  # the wall and the extra rail
        if n.startswith("DIN rail"): lo, hi = min(p[1::3]), max(p[1::3]); p = [c if i % 3 != 1 else y0-400 if c-lo < 1 else y0+600 if hi-c < 1 else c for i, c in enumerate(p)]
        if h == "2e7d32": mid = (min(p[1::3])+max(p[1::3]))/2; p = [mid+(c-mid)*.985 if i % 3 == 1 else c for i, c in enumerate(p)]  # terminals sit just inside the case's faces
        v = [((p[i]-x0+dx)*S, -p[i+2]*S, -(p[i+1]-y0)*S) for i in range(0, len(p), 3)]; ix = ix or list(range(len(v)))
        me = bpy.data.meshes.new(n or "rail"); me.from_pydata(v, [], [ix[i:i+3] for i in range(0, len(ix), 3)]); me.materials.append(look(n, h, a, m))
        o = bpy.data.objects.new(n or "rail", me); scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.004*S); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32)); o.select_set(False)
        if lift and n.startswith(last(d)): o.location.y -= lift*S
lift = 0
last = lambda d: max(o[0].split(":")[0] for o in d if re.match(r"Switching module, channel \d+:", o[0]))
def area(at, to, size, watts, tint=(1, 1, 1)):
    l = bpy.data.lights.new("light", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = size; l.energy = watts; l.color = tint; o = bpy.data.objects.new("light", l); o.location = at; o.rotation_euler = (Vector(to)-Vector(at)).to_track_quat("-Z", "Y").to_euler(); scene.collection.objects.link(o)
def stage(width=0):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, -.04, 0), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(material("wall", (.93, .935, .93), .8))
    area((-4.5-width, -6, 4.5), (0, 0, -.8), (3.5, 3.5), 430, (1, .975, .94)); area((5.5+width, -5, .5), (0, 0, -.8), (2, 5), 130, (.93, .97, 1)); area((-.6, -11, 1.6), (0, 0, -.8), (4, 3), 420); area((0, -4, -6), (0, 0, -.8), (6, 2), 60)
def shoot(name, at, eye, dist, lens, size):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.clip_end = 200; o = bpy.data.objects.new("cam", c); t = Vector(at)*S; o.location = t+Vector(eye).normalized()*dist*S; o.rotation_euler = (t-o.location).to_track_quat("-Z", "Y").to_euler(); scene.collection.objects.link(o); scene.camera = o
    scene.render.resolution_x, scene.render.resolution_y = size; scene.render.filepath = f"{OUT}/{name}.png"; bpy.ops.render.render(write_still=True)

w = bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.9, .95, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .42
scene.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences
try: p.compute_device_type = "METAL"; p.get_devices(); [setattr(x, "use", x.type == "METAL") for x in p.devices]; scene.cycles.device = "GPU"
except TypeError: pass
scene.cycles.samples = int(N); scene.cycles.use_denoising = True; scene.cycles.max_bounces = 10; scene.cycles.transparent_max_bounces = 24; scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"; scene.view_settings.exposure = .2
want = lambda *n: not ONLY or set(n) & set(ONLY)
# at: the point looked at, in mm (right, out of the wall is negative, up from the controller's top edge). eye: direction from it to the camera
if want("rail-loaded", "controller-case"):
    stage(); load("four")
    if want("rail-loaded"): shoot("rail-loaded", (0, -35, -63), (-.42, -1, .26), 540, 85, (1400, 1050))
    if want("controller-case"): shoot("controller-case", (4, -40, -42), (-.30, -1, .20), 430, 85, (1400, 1050))
if want("rail-add", "switching-case"):
    lift = 80; stage(); load("four"); lift = 0
    if want("rail-add"): shoot("rail-add", (14, -62, -84), (-.62, -1, .30), 610, 85, (1400, 1050))
    if want("switching-case"): shoot("switching-case", (6, -105, -130), (-.62, -1, .62), 400, 85, (1400, 1050))
if want("rail-modules"):
    stage(2)
    for i, (v, more) in enumerate((("neutral", 0), ("four", 0), ("four", 12))): load(v, (i-1)*165, more)
    shoot("rail-modules", (-4, -30, -166), (-.26, -1, .17), 3000, 168, (1920, 1200))
