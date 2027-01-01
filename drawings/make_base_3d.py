#!/usr/bin/env python3
"""Builds drawings/base-3d.html, a 3D view of the base unit that opens in any browser. Run: python3 make_base_3d.py
The parts come from part-models.json (make_models.py), their order from base-box.svg and the wires from diagram-base.svg, both drawn by make_base.py. check_base_fit.py and render_base.py read the same scene.
Units are mm. x: to the right from the middle of the box, y: up from the middle, z: toward the door. The steel plate's front is z = 6 and the rail's front z = 13.5, as in box-3d.js."""
import array, base64, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PLATE, RAIL, Y0, WALL = 6, 13.5, 20, -164.5
I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
def rot(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return {"x": ((1, 0, 0), (0, c, -s), (0, s, c)), "y": ((c, 0, s), (0, 1, 0), (-s, 0, c)), "z": ((c, -s, 0), (s, c, 0), (0, 0, 1))}[axis]
def mul(A, B): return tuple(tuple(sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
ITEMS, TUBES, DECALS = [], [], []
def put(key, x, y, z, name, layer="parts", r=I3): ITEMS.append(dict(m=key, p=(x, y, z), r=r, name=name, layer=layer))
b64 = lambda a: base64.b64encode(a.tobytes()).decode()

# ----- wires: a path with rounded corners, swept into a tube
sub = lambda a, b: [p-q for p, q in zip(a, b)]; add = lambda a, b, k=1: [p+q*k for p, q in zip(a, b)]; dot = lambda a, b: sum(p*q for p, q in zip(a, b)); size = lambda a: math.sqrt(dot(a, a)); unit = lambda a: [p/size(a) for p in a]
cross = lambda a, b: [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def rounded(P, R):
    out = [list(P[0])]; tight = 1e3
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = unit(sub(a, b)), unit(sub(c, b)); ang = math.acos(max(-1, min(1, dot(u, v)))); k = math.pi-ang
        if k < .02: continue
        t = min(R*math.tan(k/2), size(sub(a, b))*.49, size(sub(c, b))*.49); r = t/math.tan(k/2); tight = min(tight, r); mid = unit(add(u, v)); o = add(b, mid, r/math.sin(ang/2)); n = max(3, int(k/.2)); p = sub(add(b, u, t), o); q = sub(add(b, v, t), o)
        for i in range(n+1): w = i/n*k; out.append(add(o, add([e*math.sin(k-w)/math.sin(k) for e in p], q, math.sin(w)/math.sin(k))))
    out.append(list(P[-1]))   # a ring 8 mm from each end, so that the fit check can tell the end from the rest
    if size(sub(out[1], out[0])) > 9: out.insert(1, add(out[0], unit(sub(out[1], out[0])), 8))
    if size(sub(out[-2], out[-1])) > 9: out.insert(-1, add(out[-1], unit(sub(out[-2], out[-1])), 8))
    return out, tight
def sweep(path, r, sides=10):
    pos, idx = [], []; t0 = unit(sub(path[1], path[0])); n = unit(cross(t0, [0, 0, 1] if abs(t0[2]) < .9 else [1, 0, 0]))
    for i, p in enumerate(path):
        t = unit(sub(path[min(i+1, len(path)-1)], path[max(i-1, 0)])); n = unit(sub(n, [dot(n, t)*e for e in t])); b = cross(t, n)
        for k in range(sides): a = 2*math.pi*k/sides; pos += add(add(p, n, r*math.cos(a)), b, r*math.sin(a))
        if i:
            for k in range(sides): a, b_, c, d = (i-1)*sides+k, (i-1)*sides+(k+1) % sides, i*sides+k, i*sides+(k+1) % sides; idx += [a, b_, c, b_, d, c]
    for base, flip in ((0, 1), ((len(path)-1)*sides, 0)):
        for k in range(1, sides-1): idx += [base, base+k+flip, base+k+1-flip]
    return pos, idx
def tube(n, name, color, r, P, R=5, layer="low", ends=(1, 1), sides=10):
    path, tight = rounded(P, R); pos, idx = sweep(path, r, sides)
    TUBES.append(dict(n=n, name=f"{n}. {name}", c=color, layer=layer, p=b64(array.array("h", [round(100*v) for v in pos])), i=b64(array.array("I", idx)), ends=[P[0], P[-1]], tight=tight, r=r, length=sum(size(sub(a, b)) for a, b in zip(path, path[1:]))))
    for e, (a, b) in zip(ends, ((P[0], P[1]), (P[-1], P[-2]))):  # a ferrule's collar where the wire goes into its terminal
        if e: u = unit(sub(b, a)); q = [add(a, u, 2.6), add(a, u, 7)]; pos, idx = sweep(q, r*1.28, sides); TUBES.append(dict(n=n, name=f"{n}. {name}", c=color, layer=layer, p=b64(array.array("h", [round(100*v) for v in pos])), i=b64(array.array("I", idx)), ends=[P[0], P[-1]], collar=1))

# ----- parts on the rail, left to right, each against the next
x = -200.6; AT = {}
def on_rail(key, tag, w, name, show=True):
    global x; AT[tag] = x+w/2; put(key, x+w/2, Y0, RAIL, name); x += w
on_rail("clip", "c1", 5.15, "End clamp: stops the rail parts sliding (Phoenix CLIPFIX 35-5)")
on_rail("wave", "A1", 175, "A1, controller: Waveshare ESP32-S3-POE-ETH-8DI-8DO")
on_rail("ups", "G1", 108, "G1, backup battery: Phoenix STEP-UPS 1081430, 46 Wh")
on_rail("cbmc", "F1", 36, "F1, protection of the four trunk cables: Phoenix CBMC E4 2906031, set to 1 A each")
on_rail("ptcb", "F2", 6.2, "F2, protection of the controller: Phoenix PTCB E1 1135751, 1 A")
for k, s in enumerate(("+", "GND", "GND", "GND", "GND", "CANH", "CANH", "CANL", "CANL")): on_rail("quad4", f"X{k}", 3.5, f"X1, terminal {k+1}: {s} (Phoenix PT 1,5/S-QUATTRO)")
on_rail("quadend", "xe", 2.2, "End cover of the terminals")
on_rail("split", "T1", 32, "T1, PoE splitter: TRENDnet TI-SG104, set to 24 V")
on_rail("clip", "c2", 5.15, "End clamp: stops the rail parts sliding (Phoenix CLIPFIX 35-5)")
A, G, F, B, T = (AT[k] for k in ("A1", "G1", "F1", "F2", "T1")); X = [AT[f"X{k}"] for k in range(9)]
for n, a, b, row in ((4, 1, 4, 4), (2, 5, 6, -4), (2, 7, 8, 4)): put(f"fbs{n}", (X[a]+X[b])/2, Y0+row, RAIL, "Plug-in bridge: joins the terminals next to each other (Phoenix FBS)")
# ----- box, plate, rail, duct
put("box2", 0, 0, 4.5, "Box: Bud NBF-32028, 450 x 350 x 163 mm", "box"); put("plate", 0, 0, PLATE, "Steel back plate NBX-32928: everything screws to this"); put("rail", 0, Y0, RAIL, "DIN rail, 35 x 7.5 mm")
for sx in (-1, 1):
    for sy in (-1, 1): put("screw", sx*182.5, sy*137, PLATE, "Plate screw")
for q in (-187, 188): put("screw", q if q < 0 else 188, Y0, PLATE+1, "Rail screw")
DUCT = -85; put("duct", 0, DUCT, PLATE, "Wire duct, 30 x 40 mm"); put("ductlid", 0, DUCT, PLATE, "Lid of the wire duct", "lid")
for q in (-150, 0, 150): put("screw", q, DUCT, PLATE+1.6, "Duct screw")
HANG = 4.5+116.5; DOOR = (0, -(159.5+15.5+4), HANG+5)
put("box2d", 0, 0, HANG, "Door", "door")
# ----- the bottom edge
XS = (-165, -95, -25, 45); SIG, GRD, POE = 115, 145, 175; ZB = 55; UP = rot("x", 180); blue, lblue, red, black, green, grey = "#1565c0", "#7fb4e6", "#c62828", "#22282c", "#2e7d32", "#d5d9da"
for i, q in enumerate(XS):
    put("m12b", q, WALL, ZB, f"XS{i+1}, socket for trunk cable {i+1}: Amphenol M12A-05PFFS-SH8001, M12"); put("m12plug", q, WALL, ZB, f"Plug of trunk cable {i+1}", "out")
    tube("7", f"Trunk cable {i+1}, to the remote units: 24 V and CAN", "#2b3135", 3.4, [(q, WALL-59.5, ZB), (q, WALL-120, ZB)], layer="out", ends=(0, 0), sides=18)
for q, s in ((SIG, "Gland for the shed signal"), (GRD, "Gland for the ground wire"), (POE, "Gland for the network cable")): put("gland20", q, WALL, ZB, s, r=UP)
NAMES = {"1": "24 V from the splitter to the backup battery", "2": "24 V from the battery to F1, F2 and the terminals", "3": "24 V for the controller, through F2", "4": "GND", "5": "CAN between the controller and the terminals, with a 120 ohm resistor", "6": "Trunk cables: 24 V from F1, GND, shield, CANH and CANL to each socket", "7": "Trunk cables outside the box", "8": "Shed signal", "9": "Network cable with PoE, from the switch", "10": "Network data, from the splitter to the controller", "11": "Ground wire, from the plate to the house ground"}
# ----- where wires end. hole(): a terminal of X1. top: upper or lower side, outer: the hole nearer the edge
def hole(k, top, outer): s = 1 if top else -1; return (X[k], Y0+s*(28.4 if outer else 19.8), RAIL+(13 if outer else 18))
def into(k, top, outer, dx=0, far=None):
    """Path from just outside a terminal of X1 into it: in front of the block, then straight back."""
    h = hole(k, top, outer); s = 1 if top else -1; z = far or (RAIL+28 if outer else RAIL+37.5); return [(h[0]+dx, h[1]+s*(7 if outer else 13), z-(3 if outer else 1)), (h[0]+dx, h[1]+s*1.5, z), (h[0], h[1], z-6), h]
slot = lambda v: round((v-5)/10)*10+5
# trunk cables: each kind of wire has its own depth in the duct, and each cable its own height, so none of them cross
LANE = (-76, -81.5, -87, -92.5)
def down(i, z, k):  # from a socket's wire clamp up into the duct. k: which of the five clamps
    a = (1.557, .3, 2.813, 4.07, 5.33)[k]; x_, z_ = XS[i]+3.9*math.cos(a), ZB+3.9*math.sin(a); d = (0, 1.3, -1.3, -1.3, 1.3)[k]; return [(x_, WALL+16.5, z_), (x_, WALL+27, z_), (XS[i]+d, -112, z), (XS[i]+d, LANE[i], z)]
def up(i, z, x0, x1): return [(x0, LANE[i], z), (x0, -66, z), (x1, -46, z), (x1, -30, z)]
KIND = (("shield", grey, 11.5, 4, [(1, 0), (2, 0), (3, 0), (4, 0)]), ("GND", black, 15.5, 3, [(1, 1), (2, 1), (3, 1), (4, 1)]), ("CANH", blue, 19.5, 1, [(5, 1), (5, 0), (6, 1), (6, 0)]), ("CANL", lblue, 23.5, 2, [(7, 1), (7, 0), (8, 1), (8, 0)]))
def spread(xs):  # the nearest slots of the duct, at most two wires side by side in each
    out, seen = [], {}
    for v in xs: s = slot(v); k = seen.get(s, 0); seen[s] = k+1; out.append((s, k))
    return [s+((k-(seen[s]-1)/2)*(2.3 if seen[s] < 3 else 1.65)) for s, k in out]
for what, c, z, k, ends in KIND:
    hx = []
    for q, outer in ends: both = sum(e[0] == q for e in ends) > 1; hx.append(X[q]+((-.87 if outer else .87) if both else 0))
    if what in ("shield", "GND"): hx = [v+(.87 if what == "shield" else -.87) for v in hx]  # the two share each block's lower side
    for i, ((q, outer), v, sx) in enumerate(zip(ends, hx, spread(hx))): tube("6", f"Trunk {i+1}, {what}: XS{i+1} pin {dict(shield=1, GND=3, CANH=4, CANL=5)[what]} to X1", c, .8, down(i, z, k)+up(i, z, sx, v)+into(q, 0, outer, v-X[q]), 4)
ROW = [Y0+45-9.9-4.95*i for i in range(8)]; FX = F-.6
vx = (126.2, 128.9, 131.6, 134.3); dz = 38
for i in range(4):
    z = 110.5+2.4*(3-i); sx = (123.8, 126.2, 133.8, 136.2)[i]
    tube("6", f"Trunk {i+1}, +24 V: F1 output {i+1} to XS{i+1} pin 2", red, .95, [(FX, ROW[i], RAIL+84), (FX, ROW[i], z), (vx[i], ROW[i], z), (vx[i], -36, z), (sx, -64, dz), (sx, LANE[i], dz)]+down(i, dz, 0)[::-1], 4.5)
# the bundle above the parts: each wire has its own depth
TOP = {}
def lane(i): return 97+3*(i % 3), 12+2.7*i
aw = lambda v: A-87.5+v; gx = lambda v: G+v
def from_top(x_, y_, z_, i, lead=7): y, z = lane(i); return [(x_, y_, z_), (x_, y_+lead+4, z_), (x_, y_+lead+14, z), (x_, y, z)]
TZ = RAIL+15.9
for i, (q, c, s, e) in enumerate(((42.5, black, "GND", (3, 0)), (47.58, lblue, "CANL", (8, 1)), (52.66, blue, "CANH", (5, 1)))):
    y, z = lane(i); v = X[e[0]]; tube("4" if s == "GND" else "5", f"CAN {s}: A1 to X1", c, .8, from_top(aw(q), Y0+41.5, TZ, i)+[(v+(k3 := .87 if s == "GND" else 0), y, z), (v+k3, 74, z)]+into(e[0], 1, e[1], k3), 4.5)
CH = -23.6  # the gap between the controller's case and the battery
for i, (q, c, s, e, zc, dx) in enumerate(((141.2, red, "+24 V", (0, 1), 38, 0), (146.28, black, "24 V −", (3, 1), 42, -.87), (83.6, black, "COM", (2, 0), 46, .87)), 3):
    y, z = lane(i); px = aw(q); v = X[e[0]]; yb = (-37, -41, -45)[i-3];
    tube("3" if c == red else "4", f"{s}: A1 to X1", c, .8, [(px, Y0-41.5, TZ), (px, yb, TZ), (px, yb, zc), (CH, yb, zc), (CH, 68, zc), (CH, 88, z), (CH, y, z), (v+dx, y, z), (v+dx, 74, z)]+into(e[0], 1, e[1], dx), 4.5)
GZ = RAIL+39.4; i = 6; y, z = lane(i)
tube("2", "+24 V: G1 output to F2", red, 1.1, from_top(gx(33.2), Y0+39, GZ, i, 9)+[(B, y, z), (B, 84, z), (B, 73, RAIL+31), (B, 66.5, RAIL+28), (B, Y0+42.6, RAIL+14)], 4)
i = 7; y, z = lane(i); ux = 138.4
tube("2", "+24 V: G1 output to F1", red, 1.3, from_top(gx(38.2), Y0+39, GZ, i, 9)+[(ux, y, z), (ux, 86, z), (ux, 86, 121.5), (ux, Y0+45-68.8, 121.5), (F+1.4, Y0+45-68.8, 121.5), (F+1.4, Y0+45-68.8, RAIL+84)], 7)
i = 8; y, z = lane(i)
tube("4", "24 V −: G1 output to X1", black, .8, from_top(gx(43.3), Y0+39, GZ, i, 9)+[(X[1]-.87, y, z), (X[1]-.87, 74, z)]+into(1, 1, 1, -.87), 4.5)
tube("4", "24 V −: F2 to X1", black, .8, [(B, Y0+33.6, RAIL+27), (B, Y0+36, RAIL+43), (B+2, 62, RAIL+52), (X[1]+.87, 60, RAIL+52), (X[1]+.87, 50, RAIL+40), (X[1]+.87, Y0+21.3, RAIL+37.5), (X[1], Y0+19.8, RAIL+31), hole(1, 1, 0)], 4)
tube("4", "24 V −: F1 to X1", black, .8, [(FX, ROW[6], RAIL+84), (FX, ROW[6], 107.6), (141.6, ROW[6], 107.6), (141.6, 78, 107.6), (X[2]-.87, 78, 62), (X[2]-.87, 62, RAIL+32)]+into(2, 1, 1, -.87)[1:], 5)
for i, (zt, c, s, q) in enumerate(((RAIL+24.2, red, "+24 V", -48.4), (RAIL+29.28, black, "24 V −", -43.3)), 9):
    y, _ = lane(i); z = (37.7, 42.78)[i-9]; w = gx(q); tube("1", f"{s}: T1 to G1", c, 1.2, [(T-4.4, Y0+58, zt), (T-4.4, y+1, zt), (w, y+1, zt), (w, Y0+62, zt), (w, Y0+52, GZ), (w, Y0+39, GZ)], 5)
# ground stud on the plate, and the terminals joined to it
put("stud", 106, 80, PLATE, "Ground stud: joins GND to the steel plate", r=rot("z", -90)); put("stud", GRD, -112, PLATE, "Ground stud: the wire to the house ground", r=rot("z", 180))
tube("4", "GND: X1 to the plate", green, .95, [(117, 80, PLATE+2.6), (X[4], 80, PLATE+2.6), (X[4], 70, 26)]+into(4, 1, 1), 4, ends=(0, 1))
tube("11", "Ground wire, to the house ground", green, 1.9, [(GRD, -122, PLATE+2.6), (GRD, -134, PLATE+2.6), (GRD, -144, ZB), (GRD, WALL-95, ZB)], 7, ends=(0, 0), sides=14)
# F2's output, the shed signal, the resistor
tube("3", "+24 V: F2 to X1", red, .8, [(B, Y0-54.6, RAIL+14), (B, Y0-57.5, RAIL+28), (X[0]-.75, Y0-61, RAIL+35), (X[0]-.75, Y0-40, RAIL+37), (X[0]-.75, Y0-21.3, RAIL+37.5), (X[0], Y0-19.8, RAIL+31), hole(0, 0, 0)], 4)
tube("8", "Shed signal: from X1 +, through the contact, to A1 input DI1", "#3a4247", 2.6, [(SIG, WALL-95, ZB), (SIG, -142, ZB)], ends=(0, 0), sides=16)
sz = 29; tube("8", "Shed signal, + side", red, .85, [(SIG-1, -143, ZB), (SIG-1, -134, ZB), (SIG-1.2, -112, sz), (SIG-1.2, -81, sz), (126.3, -81, sz), (126.3, -66, sz), (X[0]+.9, -46, sz), (X[0]+.9, -30, sz)]+into(0, 0, 1, .9), 4, ends=(0, 1))
di = A-3.9+5.08*9; tube("8", "Shed signal, back to input DI1", "#ef6c00", .85, [(SIG+1, -143, ZB), (SIG+1, -134, ZB), (SIG+1.2, -112, 33.5), (SIG+1.2, -87, 33.5), (-65, -87, 33.5), (-65, -60, 33.5), (di, -50, TZ), (di, Y0-41.5, TZ)], 4, ends=(0, 1))
h6, h7 = hole(6, 1, 1), hole(7, 1, 1); rz = RAIL+30; put("resistor", X[6], h6[1], rz, "120 ohm resistor: ends the CAN line at the base unit")
tube("5", "120 ohm resistor", "#c3cbd0", .3, [h6, (X[6], h6[1], rz+.2)], ends=(0, 0)); tube("5", "120 ohm resistor", "#c3cbd0", .3, [(X[6], h6[1], rz+6.1), (X[6], h6[1], rz+9), (X[7], h7[1], rz+9), h7], 1.6, ends=(0, 0))
# network cables. The plugs have no boots: a 6 mm cable then bends in front of the splitter without touching the door
JX, J = T-1.5, [Y0+52-v for v in (54.2, 88.5)]; JZ = RAIL+84.6; LEFT = rot("z", 90)
for v, s in zip(J, ("Plug of the network cable, in the PoE port", "Plug of the data cable")): put("rj45", JX, v, JZ, s, r=LEFT)
tube("9", "Network cable from the PoE switch: power and data", "#2f6f8f", 3, [(JX, J[0], JZ+5), (JX, J[0], 135.5), (150, -26, 135.5), (150, -60, 128), (POE-4, -128, ZB+8), (POE, -146, ZB), (POE, WALL-95, ZB)], 24, ends=(0, 0), sides=18)
ax = A+43.6; put("rj45", ax, Y0+46, RAIL+18.7, "Plug of the data cable", r=mul(rot("x", -90), I3))
tube("10", "Data cable, splitter to controller", "#f2b705", 2.6, [(JX, J[1], JZ+5), (JX, J[1], 131), (203.5, 20, 131), (203.5, 84, 100), (196, 124, 58), (ax+14, 124, 58), (ax, 108, 54), (ax, 90, RAIL+18.7), (ax, Y0+50, RAIL+18.7)], 20, ends=(0, 0), sides=18)
for q in (-125, -85, -40, 20, 74, 114): put("tie" if q > 0 else "tie1", q, 100, PLATE, "Cable tie on a base screwed to the plate")

# ----- printing on the parts, as SVG: 1 unit = 1 mm unless a viewBox says otherwise. Names are plain text, not the makers' logos
def decal(key, w, h, x, y, z, body, view=None, r=I3, name=""): DECALS.append(dict(k=key, w=w, h=h, p=(x, y, z), r=r, name=name, svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="{view or f"0 0 {w} {h}"}" font-family="Helvetica,Arial,sans-serif">{body}</svg>'))
def t(x, y, s, size, c="#fff", a="middle", w="bold", extra=""): return f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" text-anchor="{a}" font-weight="{w}" {extra}>{s}</text>'
def waveshare():
    g = "#7ae43a"; o = []; flip = lambda cx, cy: f'transform="rotate(180 {cx} {cy})"'
    for x0, x1, s, pins in ((248, 395, "RS485", ((272, "PE"), (321, "B−"), (370, "A+"))), (405, 555, "CAN", ((431, "⏚"), (480, "L"), (529, "H")))):
        o.append(f'<rect x="{x0}" y="226" width="{x1-x0}" height="112" rx="6" fill="{g}"/>'); o += [f'<circle cx="{p}" cy="265" r="21" fill="#111"/>'+t(p, 273, q, 22, "#fff", extra=flip(p, 265)) for p, q in pins]; o.append(t((x0+x1)/2, 325, s, 34, "#fff", extra=flip((x0+x1)/2, 313)))
    o += [f'<rect x="{567+48.5*i}" y="226" width="48.5" height="48" fill="none" stroke="#fff" stroke-width="3"/><circle cx="{591+48.5*i}" cy="253" r="10" fill="none" stroke="#fff" stroke-width="4"/>' for i in range(8)]+[t(591+48.5*i, 308, s, 18, extra=flip(591+48.5*i, 301)) for i, s in enumerate(("VCC", "GND", "SCL", "SDA", "TXD", "RXD", "IO0", "IO1"))]
    for x0, x1, s in ((1149, 1247, "USB"), (1269, 1384, "POE"), (1405, 1507, "ANT")): o.append(f'<rect x="{x0}" y="226" width="{x1-x0}" height="112" rx="6" fill="{g}"/><rect x="{x0+12}" y="238" width="{x1-x0-24}" height="52" rx="14" fill="#111"/>'+t((x0+x1)/2, 325, s, 30, extra=flip((x0+x1)/2, 314)))
    o += [t(867, 430, "WAVESHARE", 66), t(867, 472, "share awesome hardware", 28, w="normal"), f'<path d="M590 490H1140V480L1190 500H598zM1145 520H598V530L548 508H1145z" fill="{g}"/>', t(868, 578, "ESP32-S3-POE-ETH-8DI-8DO", 42, extra='font-style="italic"'), t(867, 634, "8CH Digital Inputs and 8CH Digital Outputs", 27, w="normal")]
    for x0, s in ((310, "Digital Outputs"), (848, "Digital Inputs")):
        o.append(t(x0+221, 726, s, 24, w="normal")+f'<path d="M{x0} 758V740H{x0+442}V758" fill="none" stroke="#fff" stroke-width="3"/>'); o += [t(x0+49.1*i, 777, n, 19)+f'<rect x="{x0-24.5+49.1*i}" y="796" width="49.1" height="42" fill="none" stroke="#fff" stroke-width="3"/><circle cx="{x0+49.1*i}" cy="817" r="10" fill="none" stroke="#fff" stroke-width="4"/>' for i, n in enumerate(("COM", "GND", *"87654321"))]
    o.append(f'<rect x="1351" y="741" width="146" height="98" rx="6" fill="{g}"/>'+t(1428, 777, "7~36V", 34)+"".join(f'<circle cx="{p}" cy="811" r="18" fill="#111"/>'+t(p, 821, q, 30) for p, q in ((1399, "+"), (1456, "−")))); return "".join(o)
decal("wave", 135, 65, A, Y0+.5, RAIL+39.1, '<rect x="232" y="221" width="1293" height="622" rx="6" fill="#16181a" stroke="#3a3f43" stroke-width="3"/>'+waveshare(), "232 221 1293 622.5")
k = "#30373c"
decal("ups", 106, 40, G, Y0, RAIL+67.1, t(3.2, 4.8, "PHOENIX CONTACT", 2.9, k, "start")+t(7, 34, "STEP DC-UPS", 3.4, k, "start", "normal", 'transform="rotate(-90 7 34)"')+"".join(t(84, y, s, 2.1, k, "end", "normal") for y, s in ((6.2, "Power in OK"), (9.6, "Overload"), (13.8, "Bat.-Mode"), (17.2, "Bat.-Charge"), (21.4, "Alarm"), (24.8, "Service/Bat.-Error")))+f'<path d="M43 4.2l1.3-2.2 1.3 2.2zM43 36l1.3 2.2 1.3-2.2z" fill="{k}"/><path d="M54.5 0V13.5L61 20V40M56 0V13L62.5 19.5V40" fill="none" stroke="#b9c0c3" stroke-width=".25"/>'
      +t(97.9, 25.9, "5", 1.9, k)+t(103.3, 29.6, "10", 1.9, k)+t(103, 38.2, "20", 1.9, k)+t(91.6, 30, "∞", 2.6, k)+t(93.4, 38.2, "Service", 1.9, k))
S = rot("x", -16); decal("upst", 106, 8, G, Y0+28.4, RAIL+52.5, t(8.4, 3, "Input DC", 2.3, k)+t(8.4, 6, "24V", 2.3, k)+t(94, 3, "Output DC", 2.3, k)+t(94, 6, "24V 3A", 2.3, k), r=S)
decal("upsb", 106, 8, G, Y0-28.4, RAIL+52.5, "".join(t(53+v, 7.4, s, 2, k, "start", "bold", f'transform="rotate(-90 {53+v} 7.4)"') for v, s in ((23.6, "R1"), (28.7, "R2"), (33.9, "Alarm"), (38.9, "Mode"), (43.9, "Charge"), (49, "GND"))), r=rot("x", 16))
decal("cbmc", 35, 88, F, Y0, RAIL+90.6, "".join(t(1.5, 10+15.07*i, i+1, 2.4, k) for i in range(4))+"".join(t(26, 9.7+4.95*i, s, 2.5, k) for i, s in enumerate((1, 2, 3, 4, 13, 14, 1, 2)))+f'<path d="M24.5 26.2H33M24.5 36.1H33" stroke="{k}" stroke-width=".4"/>'+t(31.5, 15, "OUT+", 2.6, k, extra='transform="rotate(-90 31.5 15)"')+t(31.5, 42, "IN−", 2.6, k, extra='transform="rotate(-90 31.5 42)"')+t(18.5, 53.5, "CBMC 1-4 A", 2.6, k, w="normal")+t(31, 68.5, 1, 2.5, k)+t(31, 76, 2, 2.5, k)+t(34, 72.5, "IN+", 2.6, k, extra='transform="rotate(-90 34 72.5)"')+t(6.7, 84.5, "PHOENIX", 2, k))
decal("split", 22.6, 95, T-.9, Y0+.5, RAIL+84.8, t(20.5, 2, "Industrial Gigabit PoE++ Splitter", 2, a="start", w="normal", extra='transform="rotate(90 20.5 2)"')+t(17.6, 2, "TI-SG104", 2, a="start", extra='transform="rotate(90 17.6 2)"')+'<circle cx="3.6" cy="4.5" r=".8" fill="#34c26a"/><circle cx="3.6" cy="9" r=".8" fill="#34c26a"/>'+t(2, 50, "PoE IN", 2, extra='transform="rotate(90 2 50)"')+t(2, 84.3, "DATA", 2, extra='transform="rotate(90 2 84.3)"')+'<rect x="3.2" y="40.9" width="15.2" height="17.6" fill="none" stroke="#1f9a8a" stroke-width=".8"/>'+t(19.3, 92.5, "TRENDNET", 2.1, a="end", extra='transform="rotate(90 19.3 92.5)"'))
def tag(s, x, y, z, w=11, h=5.5): decal("tag"+s, w, h, x, y, z, f'<rect width="{w}" height="{h}" rx=".8" fill="#fffef6" stroke="#333" stroke-width=".3"/>'+t(w/2, h*.77, s, h*.72, "#111"))
tag("A1", A-58, Y0+4, RAIL+39.3); tag("G1", G-28, Y0+1, RAIL+67.3, 13, 6.5); tag("F1", F-8.3, Y0-32.5, RAIL+90.9, 8, 4.4); tag("F2", 121.5, 78.5, PLATE+.3, 9, 5); tag("X1", 158, 60, PLATE+.3, 9, 5); tag("T1", T-1, Y0+21.3, RAIL+85, 9, 4.6)
for q, s in [(v, f"XS{i+1}") for i, v in enumerate(XS)]+[(SIG, "SIGNAL")]: tag(s, q+(15 if s != "SIGNAL" else -15), -142, PLATE+.3, 11 if s != "SIGNAL" else 16)
tag("⏚", GRD-9, -125, PLATE+.3, 6, 6); tag("PoE", 190, -142, PLATE+.3, 11)
LIST = [[k, v] for k, v in NAMES.items()]

def scene():
    f = f"{HERE}/part-models.json"
    if not os.path.exists(f): sys.exit("part-models.json is missing. Run get_models.sh, then make_models.py with FreeCAD")
    M = json.load(open(f)); return dict(models={k: M[k] for k in {i["m"] for i in ITEMS}} | {"box2d": [dict(q, c="#c9cdcf", a=1) for q in M["box2d"]]}, items=ITEMS, tubes=TUBES, decals=DECALS, list=LIST, door=DOOR)
if __name__ == "__main__":
    D = scene(); bad = [(w["name"], round(w["tight"]/w["r"], 1)) for w in TUBES if w.get("tight") and w["tight"] < (3.9 if w["r"] > 2 else 1.5)*w["r"]]
    print(f"{len(ITEMS)} parts, {sum('tight' in w for w in TUBES)} wires and cables. The rail holds {2*200.6:.0f} mm, {x+200.6:.1f} used"); [print("  tight bend:", *b) for b in bad]
    if "--json" in sys.argv: json.dump(D, open(sys.argv[-1], "w")); sys.exit()
    h = open(f"{HERE}/base-3d.template.html").read()
    for a, b in (("/*THREE*/", open(f"{HERE}/three.min.js").read()), ("/*DATA*/", "const D = "+json.dumps(D, separators=(",", ":")).replace("</", "<\\/")+";"), ("/*APP*/", open(f"{HERE}/base-3d.js").read())): assert h.count(a) == 1; h = h.replace(a, b.replace("</script", "<\\/script"))
    open(f"{HERE}/base-3d.html", "w").write(h); print(f"base-3d.html, {len(h)/1e6:.1f} MB")
