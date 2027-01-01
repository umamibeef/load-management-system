#!/usr/bin/env python3
"""Checks the base unit for parts, wires or cables that run into each other, and for room behind the closed door. Run: python3 check_base_fit.py
Blender compares the same shapes as base-3d.html. A wire may touch the terminal at its own ends, and nothing else."""
import array, base64, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
if "bpy" not in sys.modules and "--" not in sys.argv:
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable, f"{HERE}/make_base_3d.py", "--json", f"{d}/s.json"], check=True)
        r = subprocess.run(["/Applications/Blender.app/Contents/MacOS/Blender", "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.abspath(__file__), "--", f"{d}/s.json"], capture_output=True, text=True)
    out = [l for l in r.stdout.splitlines() if l.startswith(("HIT", "CHECKED", "ROOM"))]; print("\n".join(out) or r.stderr[-900:]); sys.exit(r.returncode or any(l.startswith("HIT") for l in out) or not any(l.startswith("CHECKED") for l in out))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D = json.load(open(sys.argv[-1])); G = []
def read(m): p = array.array("h", base64.b64decode(m["p"])); i = array.array("I", base64.b64decode(m["i"])); return [(p[k]/100, p[k+1]/100, p[k+2]/100) for k in range(0, len(p), 3)], [tuple(i[k:k+3]) for k in range(0, len(i), 3)]
def group(name, key, parts, ends=None):
    v, f = [], []
    for a, b in parts: o = len(v); v += a; f += [tuple(q+o for q in t) for t in b]
    G.append(dict(name=name, key=key, v=v, f=f, ends=[Vector(e) for e in ends] if ends else None, t=BVHTree.FromPolygons(v, f), lo=[min(q[c] for q in v) for c in range(3)], hi=[max(q[c] for q in v) for c in range(3)]))
for it in D["items"]:
    R, P = it["r"], it["p"]; group(it["name"], it["m"], [([tuple(sum(R[r][c]*q[c] for c in range(3))+P[r] for r in range(3)) for q in v], f) for v, f in map(read, D["models"][it["m"]])])
W = {}
for w in D["tubes"]: W.setdefault((w["name"], str(w["ends"])), []).append(w)
for (n, _), ws in W.items(): group(n, "wire", [read(w) for w in ws], ws[0]["ends"])
def skip(a, b):
    k = {a["key"], b["key"]}; n = a["name"]+"|"+b["name"]
    if k <= {"box2", "box2d", "plate", "gland20", "m12b"} or k in ({"plate", "box2"}, {"m12b", "m12plug"}, {"duct", "ductlid"}): return True  # parts that are screwed through or onto each other
    if k & {"rail"} and k & {"clip", "wave", "ups", "cbmc", "ptcb", "quad4", "quadend", "split", "screw"}: return True   # clipped or screwed on
    if k & {"fbs2", "fbs4"} and "quad4" in k or k & {"screw"} and k & {"plate", "duct"}: return True
    if k & {"tie", "tie1"} and ("wire" in k) : return "9." not in n[:3]  # ties hold the bundle
    if "wire" in k and k & {"box2", "gland20"} and any(s in n for s in ("9. ", "11. ", "8. Shed signal: ")): return True   # through the hole for its gland
    if n.count("8. Shed signal") == 2 and "8. Shed signal: " in n: return True   # the two conductors inside their own cable
    return k == {"plate", "duct"} or k == {"plate", "stud"} or k in ({"plate", "tie"}, {"plate", "tie1"})
n = 0
for i, a in enumerate(G):
    for b in G[i+1:]:
        if any(a["lo"][c] > b["hi"][c] or b["lo"][c] > a["hi"][c] for c in range(3)) or skip(a, b): continue
        if not a["ends"] and not b["ends"] and min(min(a["hi"][c], b["hi"][c])-max(a["lo"][c], b["lo"][c]) for c in range(3)) < .2: continue   # faces that touch
        bad = []
        for x, y in a["t"].overlap(b["t"]):
            g, q = (a, x) if a["ends"] else (b, y); c = sum((Vector(g["v"][k]) for k in g["f"][q]), Vector())/3
            own = [e for g in (a, b) if g["ends"] for e in g["ends"]]
            if bool(a["ends"]) != bool(b["ends"]) and min((c-e).length for e in own) < 13: continue
            bad.append(c)
        if bad: n += 1; print("HIT", a["name"][:52], "|", b["name"][:52], "| x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f" % tuple(f(p[k] for p in bad) for k in range(3) for f in (min, max)), len(bad))
door = next(g for g in G if g["key"] == "box2d"); inside = [g for g in G if g["key"] not in ("box2", "box2d") and g["hi"][1] > -150]
for g in sorted(inside, key=lambda g: -g["hi"][2])[:4]:
    d = min((h[3] for h in (door["t"].ray_cast(Vector((v[0], v[1], v[2])), Vector((0, 0, 1))) for v in g["v"] if v[2] > g["hi"][2]-.5) if h[0]), default=None); print(f"ROOM {g['name'][:60]}: {d:.1f} mm to the door" if d is not None else f"ROOM {g['name'][:60]}: no door in front")
print("CHECKED", len(G), "things,", n, "hits")
