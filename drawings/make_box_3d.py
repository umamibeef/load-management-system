#!/usr/bin/env python3
"""Builds drawings/box-3d.html, a 3D view of the boxes that opens in any browser. Run: python3 make_box_3d.py
Positions and wires come from make_box.py, make_box2.py and make_box4.py. The two boards are exported from KiCad with their real parts. Depths are set in box-3d.js."""
import array, base64, contextlib, io, json, os, runpy, struct, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
CLI = os.environ.get("KICAD_CLI", "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
def shapes():
    if not os.path.isfile("part-models.json"): sys.exit("part-models.json is missing. Run get_models.sh, then make_models.py with FreeCAD")
    base = "wave ups cbmc ptcb quad4 quadend fbs2 fbs4 clip split rj45 m12b m12plug gland20 duct ductlid tie tie1 stud plate rail screw resistor".split()   # only in base-3d.html
    return {k: v for k, v in json.load(open("part-models.json")).items() if k not in base}
b64 = lambda a: base64.b64encode(a.tobytes()).decode()

def board(pcb, origin):
    """Exports a board and merges its thousands of faces into one mesh per color, in units of 0.01 mm."""
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "b.glb"); subprocess.run([CLI, "pcb", "export", "glb", "-f", "--subst-models", "--no-dnp", "--include-silkscreen", "--include-soldermask", "--include-pads", "--user-origin", origin, "-o", f, pcb], check=True, capture_output=True); raw = open(f, "rb").read()
    n = struct.unpack("<I", raw[12:16])[0]; j = json.loads(raw[20:20+n]); data = raw[28+n:]; out = {}
    def read(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = {"SCALAR": 1, "VEC3": 3}[a["type"]]; code = {5123: "H", 5125: "I", 5126: "f", 5121: "B"}[a["componentType"]]
        size = struct.calcsize(code)*k; st = v.get("byteStride", size); p = v.get("byteOffset", 0)+a.get("byteOffset", 0)
        assert st == size; return array.array(code, data[p:p+size*a["count"]])
    def mul(A, B): return [sum(A[k*4+r]*B[c*4+k] for k in range(4)) for c in range(4) for r in range(4)]
    def local(nd):
        if "matrix" in nd: return nd["matrix"]
        x, y, z, w = nd.get("rotation", (0, 0, 0, 1)); s = nd.get("scale", (1, 1, 1)); t = nd.get("translation", (0, 0, 0))
        R = [1-2*(y*y+z*z), 2*(x*y+z*w), 2*(x*z-y*w), 2*(x*y-z*w), 1-2*(x*x+z*z), 2*(y*z+x*w), 2*(x*z+y*w), 2*(y*z-x*w), 1-2*(x*x+y*y)]
        return [R[0]*s[0], R[1]*s[0], R[2]*s[0], 0, R[3]*s[1], R[4]*s[1], R[5]*s[1], 0, R[6]*s[2], R[7]*s[2], R[8]*s[2], 0, *t, 1]
    def walk(i, M):
        nd = j["nodes"][i]; M = mul(M, local(nd))
        if "mesh" in nd:
            for p in j["meshes"][nd["mesh"]]["primitives"]:
                m = j["materials"][p["material"]]["pbrMetallicRoughness"]; key = tuple(round(c, 3) for c in m.get("baseColorFactor", (1, 1, 1, 1)))
                pos, idx = out.setdefault(key, ({}, array.array("I"))); v = read(p["attributes"]["POSITION"]); q = []
                for a in range(0, len(v), 3):
                    x, y, z = v[a:a+3]; P = tuple(round(1e5*(M[r]*x+M[4+r]*y+M[8+r]*z+M[12+r])) for r in range(3)); q.append(pos.setdefault(P, len(pos)))
                ix = read(p["indices"]) if "indices" in p else range(len(q))
                for a in range(0, len(ix), 3):
                    t = [q[ix[a+b]] for b in range(3)]
                    if len(set(t)) == 3: idx.extend(t)
        for c in nd.get("children", ()): walk(c, M)
    for r in j["scenes"][0]["nodes"]: walk(r, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1])
    return [{"c": c, "p": b64(array.array("h", [q for P in pos for q in P])), "i": b64(idx)} for c, (pos, idx) in out.items()]

def box(script, arg):
    argv, sys.argv = sys.argv, [script, arg]
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): g = runpy.run_path(script)
    os.chdir(HERE); sys.argv = argv; d = {k.lower(): g[k] for k in ("PARTS", "WIRES", "SCREWS", "RINGS", "LIST")}
    if "SCENE" in g: return {**d, **g["SCENE"]}
    big = arg != "120"; n = 0 if arg == "240" else 1  # the single-circuit box
    return {**d, "name": "Bud NBF-32422", "w": g["IW"], "h": g["IH"], "deep": 135, "plate": g["PLATE"], "glands": [(125, big)], "px": 218, "sens": [(g["SX"], g["SY"], 56.6, 46.5)], **g["LOW"].scene(),
            "cont": [(115, 52.1, 70, 95.8, True, ("Contactor", "ABB DP60C3P-2"), (129, 150, 171), (139.5, 160.5)) if big else (122, 54, 60.3, 92, False, ("Contactor", "ABB DP30C3P-1"), (133.3, 152.15, 171), (141.95, 162.35))],
            "joins": g["JOINS"], "duct": g["DUCT"], "rails": [(23-12*n, 85+12*n, 100) if big else (36.5, 79.5, 100), (199, 18.5, 100)], "covers": g["COVERS"]}

import low_voltage as lvp
def finish(d): return {**d, "lids": list(lid(d)), "case": [lvp.CASE, lvp.MOD_H], "board": [lvp.BW, lvp.BH]}
def lid(d):  # each clear cover: x, y, width, height. It reaches past its posts, the terminals and the current sensors
    for p, c in zip(d["covers"], d["cont"]):
        xs, ys = [q[0] for q in p]+[c[0]+6, c[0]+c[2]-6], [q[1] for q in p]; ring = max(r[1] for r in d["rings"])+14
        x, y = min(xs)-6, min(ys+[46])-6; yield [round(v, 1) for v in (x, y, max(xs)+6-x, max(ys+[ring])+6-y)]
D = {"versions": {k: finish(box(f, a)) for k, f, a in (("neutral", "make_box.py", "neutral"), ("240", "make_box.py", "240"), ("120", "make_box.py", "120"), ("two240", "make_box2.py", "240"), ("two120", "make_box2.py", "120"), ("mixed", "make_box2.py", "mixed"), ("four240", "make_box4.py", "240"), ("four120", "make_box4.py", "120"), ("four", "make_box4.py", "mixed"))},
     "control": board("../controller/LMS-C.kicad_pcb", "0x0mm"), "models": shapes(), "switching": board("../switching/LMS-S.kicad_pcb", "0x0mm")}
h = open("box-3d.template.html").read()
for k, v in (("/*THREE*/", open("three.min.js").read()), ("/*DATA*/", "const D = "+json.dumps(D, separators=(",", ":"))+";"), ("/*APP*/", open("box-3d.js").read())):
    assert h.count(k) == 1; h = h.replace(k, v.replace("</script", "<\\/script"))
open("box-3d.html", "w").write(h); print(f"box-3d.html, {len(h)/1e6:.1f} MB")
