"""Small helper that writes KiCad schematics, for both boards. Units: 1 u = 2.54 mm, y down.
Every circuit stands in a titled box with a few words on what it does. render() reports anything that overlaps."""
import math, re, uuid, os
SYM = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/"
FPS = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/"
NS = uuid.UUID("5d1f9d0e-7f0a-4f0e-9d1c-3a3f6a0b1c2d")
U = 2.54
DX, DY = 3, 4   # everything moves in from the page border
def uid(*a): return str(uuid.uuid5(NS, "/".join(map(str, a))))
def block(t, i):
    d = 0; q = False
    for k in range(i, len(t)):
        c = t[k]
        if c == '"' and t[k-1] != "\\": q = not q
        if q: continue
        d += (c == "(") - (c == ")")
        if d == 0 and c == ")": return t[i:k+1]
def raw(lib, n):
    t = open(SYM + lib + ".kicad_sym").read()
    return block(t, t.index(f'\n\t(symbol "{n}"') + 2)
def std(lib, n, new=None):
    """A KiCad symbol, flattened if it extends another one, renamed to `new`."""
    b = raw(lib, n); m = re.search(r'\(extends "([^"]+)"\)', b); base = n
    if m: base = m[1]; b = raw(lib, base)
    assert "(extends" not in b
    new = new or n
    b = b.replace(f'(symbol "{base}"', f'(symbol "{new}"', 1)
    return re.sub(rf'\(symbol "{re.escape(base)}_(\d+_\d+)"', lambda k: f'(symbol "{new}_{k[1]}"', b)
def setprop(b, k, v):
    new, c = re.subn(rf'(\(property "{k}" )"[^"]*"', lambda m: m[1] + f'"{v}"', b, count=1)
    if c: return new
    p = f'\n\t\t(property "{k}" "{v}" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27))))'
    i = b.index("\n\t\t(symbol ") if "\n\t\t(symbol " in b else b.index("(symbol ", 5)
    return b[:i] + p + b[i:]
def pins(b):
    """{unit: {number: (x, y, angle, name)}}"""
    out = {}
    for m in re.finditer(r'\(symbol "[^"]*_(\d+)_(\d+)"', b):
        if m[2] not in "01": continue
        s = block(b, m.start())
        for p in re.finditer(r'\(pin \w+ \w+', s):
            q = block(s, p.start())
            x, y, a = re.search(r'\(at ([-\d.]+) ([-\d.]+) (\d+)\)', q).groups()
            out.setdefault(int(m[1]), {})[re.search(r'\(number "([^"]*)"', q)[1]] = (float(x), float(y), int(a), re.search(r'\(name "([^"]*)"', q)[1])
    return out
def custom(name, ref, w, h, plist):
    """A plain box symbol. plist: (number, name, type, x, y, angle)"""
    f = "(effects (font (size 1.27 1.27)))"
    s = f'(symbol "{name}" (exclude_from_sim no) (in_bom yes) (on_board yes)\n\t\t(property "Reference" "{ref}" (at {-w} {h+1.27} 0) {f})\n\t\t(property "Value" "{name}" (at {w} {h+1.27} 0) {f})\n\t\t(property "Footprint" "" (at 0 0 0) (hide yes) {f})\n\t\t(property "Datasheet" "" (at 0 0 0) (hide yes) {f})'
    s += f'\n\t\t(symbol "{name}_0_1" (rectangle (start {-w} {h}) (end {w} {-h}) (stroke (width 0.254) (type default)) (fill (type background))))\n\t\t(symbol "{name}_1_1"'
    for n, nm, t, x, y, a in plist: s += f'\n\t\t\t(pin {t} line (at {x} {y} {a}) (length 2.54) (name "{nm}" {f}) (number "{n}" {f}))'
    return s + "))"

POWER = {"GND": "GND", "+3V3": "+3V3", "+24V": "+24V"}
DATE = "2026-12-31"
INK, SOFT, BLUE, LINE = "30 40 60", "70 76 84", "20 90 150", "120 130 145"     # titles, descriptions, notes at parts, boxes
CH = .9     # width of a letter, as a part of its height
def body(b):
    """The drawn part of a symbol, without its pins: left, right, top, bottom in u"""
    g = [(float(x)/U, -float(y)/U) for x, y in re.findall(r'\((?:start|end|xy|mid) ([-\d.]+) ([-\d.]+)\)', b)]
    for x, y, q in re.findall(r'\(circle\s+\(center ([-\d.]+) ([-\d.]+)\)\s+\(radius ([\d.]+)\)', b): g += [((float(x)+k*float(q))/U, (-float(y)+k*float(q))/U) for k in (-1, 1)]
    return min(x for x, _ in g), max(x for x, _ in g), min(y for _, y in g), max(y for _, y in g)
def esc(t): return t.replace("\\", "\\\\").replace('"', '\\"')
def wrap(t, w, size):
    n = int(w*U/(size*CH)); out = [""]
    for k in t.split(" "):
        if out[-1] and len(out[-1])+1+len(k) > n: out.append(k)
        else: out[-1] = (out[-1]+" "+k).strip()
    return out
class Project:
    def __init__(s, name): s.name, s.lib, s.sheets, s.truth, s.parts, s.pwr = name, {}, [], {}, [], 0; s.unfitted = {"J7"}; s.root = uid("root"); s.where = {}; s.bad = 0; s.flags = set()
class Sheet:
    def __init__(s, pr, name, title, paper="A3"):
        s.pr, s.name, s.title, s.paper, s.o, s.w, s.pt, s.used, s.pin, s.lab, s.b, s.sec = pr, name, title, paper, [], [], [], set(), [], [], [], []; s.off = (0, 0)
        pr.sheets.append(s); s.id = uid("sheet", name)
    def mm(s, x, y): return round((x+DX+s.off[0])*U, 3), round((y+DY+s.off[1])*U, 3)
    def box(s, kind, x0, y0, x1, y1, what): s.b.append((kind, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), what))
    # ---- frames and words
    def rect(s, x, y, w, h, dashed=False, color=LINE, width=.25):
        a, b = s.mm(x, y), s.mm(x+w, y+h)
        s.o.append(f'(rectangle (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (stroke (width {width}) (type {"dash" if dashed else "solid"}) (color {color} 1)) (fill (type none)) (uuid "{uid(s.name,"rect",x,y,w,h)}"))')
        for x0, y0, x1, y1 in ((a[0], a[1], b[0], a[1]), (a[0], b[1], b[0], b[1]), (a[0], a[1], a[0], b[1]), (b[0], a[1], b[0], b[1])): s.box("frame", x0, y0, x1, y1, "frame")
    def section(s, x, y, w, h, title, text="", dashed=False):
        s.rect(x, y, w, h, dashed); s.sec.append((*s.mm(x, y), *s.mm(x+w, y+h), title)); s.text(title, x+1, y+.9, 2.2, True, INK)
        for i, l in enumerate(wrap(text, w-2, 1.5) if text else []): s.text(l, x+1, y+2.5+i, 1.5, False, SOFT)
    def group(s, x, y, w, h, title):
        """Parts inside a section that do one job together"""
        s.rect(x, y, w, h, True, BLUE, .15); s.text(title, x+.4, y+.3, 1.3, False, BLUE)
    def text(s, t, x, y, size=2, bold=True, color=INK, right=False):
        q = s.mm(x, y); L = len(t)*size*CH*(1.05 if bold else 1); s.box("text", q[0]-(L if right else 0), q[1]+.1*size, q[0]+(0 if right else L), q[1]+1.1*size, t)
        s.o.append(f'(text "{esc(t)}" (exclude_from_sim no) (at {q[0]} {q[1]} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""} (color {color} 1)) (justify {"right" if right else "left"} top)) (uuid "{uid(s.name,"t",t,x,y)}"))')
    def note(s, t, x, y, w=0, right=False, z=1.27):
        """What a part is for, beside the part"""
        for i, l in enumerate(wrap(t, w, z) if w else t.split("|")): s.text(l, x, y+.8*i*z/1.27, z, False, BLUE, right)
    def para(s, lines, x, y, w, z=1.5):
        for l in lines:
            for i, k in enumerate(wrap(l, w-1.2, z)): s.text(k, x+1.2, y, z, False, SOFT); i or s.text("-", x, y, z, False, SOFT); y += z/1.5
            y += .6
        return y
    def arrow(s, *pts, head=True):
        P = [s.mm(*p) for p in pts]; pl = lambda q, k: s.o.append(f'(polyline (pts {" ".join(f"(xy {a} {b})" for a, b in q)}) (stroke (width .35) (type solid) (color {BLUE} 1)) (fill (type none)) (uuid "{uid(s.name,"arrow",pts,k)}"))'); pl(P, 0)
        if head: (x0, y0), (x, y) = P[-2:]; d = math.hypot(x-x0, y-y0); ux, uy = (x-x0)/d, (y-y0)/d; pl([(round(x-2.4*ux+k*1.1*uy, 3), round(y-2.4*uy-k*1.1*ux, 3)) for k in (1,)]+[(x, y)]+[(round(x-2.4*ux+k*1.1*uy, 3), round(y-2.4*uy-k*1.1*ux, 3)) for k in (-1,)], 1)
    # ---- parts
    def place(s, ref, sym, x, y, nets, rot=0, mir="", val=None, unit=1, hide=False, tpos=None, plain=False, notes=None, hideval=False):
        """nets: pin number -> net name ('' = not connected). A pin that no drawn wire touches gets a label or a power symbol of its own.
        plain: power pins get a label too, for connectors. notes: pin number -> words beside its label"""
        pr = s.pr; b = pr.lib[sym]; P = pins(b); mine = {**P.get(0, {}), **P.get(unit, {})}
        if val is None: val = re.search(r'\(property "Value" "([^"]*)"', b)[1]
        fpn = re.search(r'\(property "Footprint" "([^"]*)"', b)[1]
        assert set(mine) == set(nets), (ref, sorted(set(mine) ^ set(nets)))
        def turn(px, py):
            if mir == "x": py = -py
            if mir == "y": px = -px
            for _ in range(rot//90): px, py = py, -px
            return px, py          # y down
        X, Y = s.mm(x, y); at = {}
        for n, (px, py, a, nm) in mine.items():
            if mir == "x": py, a = -py, (-a) % 360
            if mir == "y": px, a = -px, (180-a) % 360
            for _ in range(rot//90): px, py, a = -py, px, (a+90) % 360
            p = (round(X+px, 3), round(Y-py, 3)); at[n] = p; s.pt.append(p)
            net = nets[n]; pr.truth[(ref, n)] = net or None
            if net: pr.where.setdefault(net, set()).add(s.name)
            if net and plain: pr.flags.add(net)
            if net == "":
                if (p, "nc") not in s.used: s.used.add((p, "nc")); s.o.append(f'(no_connect (at {p[0]} {p[1]}) (uuid "{uid(s.name,ref,n,"nc")}"))')
            else: s.pin.append((p, (a+180) % 360, net, plain, (notes or {}).get(n), ref))
        pr.parts.append((ref, sym)) if (ref, sym) not in pr.parts else None
        l, r_, t, bt = body(b); c = [turn(i, j) for i in (l, r_) for j in (t, bt)]; L, R, TT, B = min(i for i, _ in c), max(i for i, _ in c), min(j for _, j in c), max(j for _, j in c)
        s.box("part", X+L*U, Y+TT*U, X+R*U, Y+B*U, ref)
        xs = [q[0] for q in at.values()]; ys = [q[1] for q in at.values()]; tall = max(ys)-min(ys) > max(xs)-min(xs); j = "left"
        if tpos: r, v = ((X+q[0]*U, Y+q[1]*U) for q in tpos)
        elif len(mine) <= 3 and tall and len(mine) == 2: r, v = (X+max(R*U+.8, 2), Y-1.2), (X+max(R*U+.8, 2), Y+1.2)
        elif len(mine) == 2: r, v, j = (X, Y+TT*U-1.4), (X, Y+B*U+1.5), None
        else: r, v = (X+R*U+1, Y-1.2), (X+R*U+1, Y+1.2)
        ta = 90 if rot in (90, 270) else 0
        def prop(k, t, q, hid=False):
            jj = f" (justify {j})" if j else ""
            if j and (rot == 180) != (mir == "y"): jj = " (justify right)"
            if j and ta: jj = " (justify right)" if rot == 90 else " (justify left)"
            if not hid: w = len(t)*1.27*CH; x0 = q[0]-(0 if j else w/2); s.box("text", x0, q[1]-.65, x0+w, q[1]+.65, f"{ref} {t}")
            return f'(property "{k}" "{esc(t)}" (at {q[0]:.3f} {q[1]:.3f} {ta}) {"(hide yes) " if hid else ""}(effects (font (size 1.27 1.27)){jj}))'
        extra = "".join(prop(k, v2, (X, Y), True) for k, v2 in re.findall(r'\(property "(MPN|LCSC)" "([^"]*)"', b))
        m = f" (mirror {mir})" if mir else ""
        s.o.append(f'(symbol (lib_id "LMS-parts:{sym}") (at {X} {Y} {rot}){m} (unit {unit}) (exclude_from_sim no) (in_bom {"no" if ref[0]=="#" else "yes"}) (on_board yes) (dnp {"yes" if ref in pr.unfitted else "no"}) (uuid "{uid(s.name,ref,unit)}") '
            + prop("Reference", ref, r, hide) + prop("Value", val, v, hide or hideval) + prop("Footprint", fpn, (X, Y), True) + prop("Datasheet", "", (X, Y), True) + extra
            + "".join(f'(pin "{n}" (uuid "{uid(s.name,ref,unit,n)}"))' for n in mine)
            + f'(instances (project "{pr.name}" (path "/{pr.root}/{s.id}" (reference "{ref}") (unit {unit})))))')
    def V(s, ref, sym, x, y, a, b, val=None, first="1", **k):
        """A two-pin part standing up: pin `first` at the top, at x, y"""
        flat = pins(s.pr.lib[sym])[1]["1"][1] == 0; s.place(ref, sym, x, y+1.5, {first: a, "12".replace(first, ""): b}, rot=(270 if first == "1" else 90) if flat else (0 if first == "1" else 180), val=val, **k)
        if sym[:3] == "LED" and b == "GND": s.wire((x, y+3), (x, y+3.5)); s.pw("GND", x, y+3.5)     # room for the rays
    def H(s, ref, sym, x, y, a, b, val=None, first="1", **k):
        """A two-pin part lying down: pin `first` on the left, at x, y"""
        flat = pins(s.pr.lib[sym])[1]["1"][1] == 0; s.place(ref, sym, x+1.5, y, {first: a, "12".replace(first, ""): b}, rot=(0 if first == "1" else 180) if flat else (90 if first == "1" else 270), val=val, **k)
    def flag(s, net, x, y): s.pr.pwr += 1; s.place(f"#FLG{s.pr.pwr:03d}", "PWR_FLAG", x, y, {"1": net}, hide=True)
    def pw(s, net, x, y): s.power(net, s.mm(x, y))
    def power(s, net, q):
        s.pr.pwr += 1; ref = f"#PWR{s.pr.pwr:03d}"; dy = 3.9 if net == "GND" else -3.7; s.pt.append(q); w = len(net)*1.27*CH/2
        s.box("part", q[0]-1, q[1], q[0]+1, q[1]+(2.5 if net == "GND" else -2.5), net); s.box("text", q[0]-w, q[1]+dy-.65, q[0]+w, q[1]+dy+.65, net)
        s.o.append(f'(symbol (lib_id "LMS-parts:{net}") (at {q[0]} {q[1]} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid(s.name,ref)}") (property "Reference" "{ref}" (at {q[0]} {q[1]} 0) (hide yes) (effects (font (size 1.27 1.27)))) (property "Value" "{net}" (at {q[0]} {q[1]+dy:.3f} 0) (effects (font (size 1.27 1.27)))) (property "Footprint" "" (at {q[0]} {q[1]} 0) (hide yes) (effects (font (size 1.27 1.27)))) (property "Datasheet" "" (at {q[0]} {q[1]} 0) (hide yes) (effects (font (size 1.27 1.27)))) (pin "1" (uuid "{uid(s.name,ref,1)}")) (instances (project "{s.pr.name}" (path "/{s.pr.root}/{s.id}" (reference "{ref}") (unit 1)))))')
    def label(s, net, x, y, out=0): s.lab.append((net, s.mm(x, y), out))
    def line(s, a, b):
        if a != b: s.w.append((a, b))
    def wire(s, *pts):
        pts = [s.mm(*p) for p in pts]
        for a, b in zip(pts, pts[1:]): assert a[0] == b[0] or a[1] == b[1], (a, b); s.line(a, b)
    # ---- labels: a flag for a net that goes to other sheets, plain words for one that stays here
    def put(s, net, q, out, wide=False):
        w = len(net)*1.27*CH; s.pt.append(q); far = s.far(net) or wide
        if far:
            w += 3; j = "right" if out in (180, 270) else "left"
            x0, y0, x1, y1 = {0: (0, -1.1, w, 1.1), 180: (-w, -1.1, 0, 1.1), 90: (-1.1, -w, 1.1, 0), 270: (-1.1, 0, 1.1, w)}[out]; s.box("text", q[0]+x0, q[1]+y0, q[0]+x1, q[1]+y1, net)
            s.o.append(f'(global_label "{net}" (shape passive) (at {q[0]} {q[1]} {out}) (effects (font (size 1.27 1.27)) (justify {j})) (uuid "{uid(s.name,"gl",net,q)}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27)))))')
        else:
            up, end = out in (90, 270), out in (180, 270); k = -1 if end else 1     # the words lie on the wire. out says which way they run from the point
            s.box("text", *((q[0]-1.7, q[1]-k*w, q[0]-.4, q[1]) if up else (q[0], q[1]-1.7, q[0]+k*w, q[1]-.4)), net)
            s.o.append(f'(label "{net}" (at {q[0]} {q[1]} {out}) (effects (font (size 1.27 1.27)) (justify {"right" if end else "left"} bottom)) (uuid "{uid(s.name,"ll",net,q)}"))')
    def far(s, net): return len(s.pr.where.get(net, ())) > 1 or net in s.pr.flags
    def finish(s):
        s.off = (0, 0)
        for net, q, out in s.lab: s.put(net, q, out)
        touched = lambda p: any(min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]) for a, b in s.w) or any(q == p for _, q, _ in s.lab)
        todo = [k for k in s.pin if not touched(k[0])]
        col = {}
        for p, out, net, plain, words, ref in todo:
            if (p, net) in s.used: continue
            s.used.add((p, net)); d = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[out]; far = s.far(net)
            step = lambda n: (round(p[0]+d[0]*n*U, 3), round(p[1]+d[1]*n*U, 3))
            if net in POWER and not plain:
                want = 270 if net == "GND" else 90; q = p if out == want else step(1); s.line(p, q); s.power(net, q); end = q
            elif far or plain: q = step(1); s.line(p, q); s.put(net, q, out, True); end = (q[0]+d[0]*(len(net)*1.27*CH+3), q[1])
            else: n = math.ceil(len(net)*1.27*CH/U+.6); q = step(n); s.line(p, q); s.put(net, q, (out+180) % 360); end = q
            if words: col.setdefault((ref, out), []).append((words, end))
        for (ref, out), L in col.items():     # the words of one side start in one column
            k = -1 if out == 180 else 1; x = max(k*e[0] for _, e in L)*k+k*2
            for words, e in L: s.note(words, x/U-DX, e[1]/U-DY-.3, right=out == 180)
    def check(s):
        """Reports words and parts that sit on each other, on a wire or on a frame"""
        W, H_ = (420, 297) if s.paper == "A3" else (297, 210); bad = []; g = .12
        for a, b in dict.fromkeys(s.w): s.box("wire", *a, *b, f"wire {a} {b}")
        hit = lambda p, q: p[1] < q[3]-g and q[1] < p[3]-g and p[2] < q[4]-g and q[2] < p[4]-g
        flat = lambda p, q: p[1]-.01 < q[3]-g and q[1]+g < p[3]+.01 and p[2]-.01 < q[4]-g and q[2]+g < p[4]+.01    # p is a line
        T = [k for k in s.b if k[0] == "text"]; P = [k for k in s.b if k[0] == "part"]; L = [k for k in s.b if k[0] in ("wire", "frame")]
        for i, a in enumerate(T):
            bad += [(a[5], b[5]) for b in T[i+1:] if hit(a, b)] + [(a[5], b[5]) for b in P if hit(a, b)] + [(a[5], b[5]) for b in L if flat(b, a)]
        bad += [(a[5], b[5]) for i, a in enumerate(P) for b in P[i+1:] if hit(a, b)] + [(a[5], b[5]) for a in P for b in L if b[0] == "frame" and flat(b, a)]
        for a in T+P:
            if s.sec and not any(q[0] <= a[1] and q[1] <= a[2] and a[3] <= q[2] and a[4] <= q[3] for q in s.sec): bad.append((a[5], "outside every section"))
            if a[1] < 11 or a[2] < 11 or a[3] > W-11 or a[4] > H_-11 or (a[3] > W-119 and a[4] > H_-44): bad.append((a[5], "off the page or on the title block"))
        for b in bad: print(f"  {s.name}: {b[0]}  <>  {b[1]}")
        s.pr.bad += len(bad)
    def render(s, page):
        s.finish(); s.check(); ends = {}
        for a, b in s.w:
            for q in (a, b): ends[q] = ends.get(q, 0)+1
        for q in set(s.pt): ends[q] = ends.get(q, 0)+1
        def inside(q, a, b): return q not in (a, b) and min(a[0], b[0]) <= q[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= q[1] <= max(a[1], b[1])
        named = {q for _, q, _ in s.lab}; js = [q for q, n in ends.items() if (n - (q in named)) + 2*sum(inside(q, a, b) for a, b in s.w) >= 3]
        w = [f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid(s.name,"w",a,b)}"))' for a, b in dict.fromkeys(s.w)]
        w += [f'(junction (at {q[0]} {q[1]}) (diameter 0) (color 0 0 0 0) (uuid "{uid(s.name,"j",q)}"))' for q in js]
        used = sorted(set(re.findall(r'lib_id "LMS-parts:([^"]+)"', "".join(s.o))))
        lib = "\n".join(s.pr.lib[n].replace(f'(symbol "{n}"', f'(symbol "LMS-parts:{n}"', 1) for n in used)
        return f'(kicad_sch (version 20250114) (generator "kisch") (generator_version "9.0") (uuid "{uid("file",s.name)}") (paper "{s.paper}")\n{block_(s.title)}\n(lib_symbols\n{lib}\n)\n' + "\n".join(w + s.o) + "\n)\n"
def block_(title): return f'(title_block (title "{title}") (date "{DATE}") (rev "A") (company "Load Management System (LMS)") (comment 1 "24 V DC, Class 2. Not built or tested."))'
def write(pr, title, cover):
    """cover: a function that draws the first page on a Sheet and returns where each sheet's box goes: name -> (x, y, w, h)"""
    c = Sheet(pr, "cover", title); pr.sheets.pop(); at = cover(c); boxes = []
    for i, s in enumerate(pr.sheets):
        x, y, w, h = at[s.name]; (x, y), (w, h) = c.mm(x, y), (w*U, h*U)
        boxes.append(f'(sheet (at {x} {y}) (size {w:.3f} {h:.3f}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (stroke (width 0.3) (type solid)) (fill (color 0 0 0 0)) (uuid "{s.id}") (property "Sheetname" "{s.title}" (at {x} {y-.8:.3f} 0) (effects (font (size 2.2 2.2) (bold yes)) (justify left bottom))) (property "Sheetfile" "{s.name}.kicad_sch" (at {x} {y+h+.8:.3f} 0) (effects (font (size 1.27 1.27)) (justify left top))) (instances (project "{pr.name}" (path "/{pr.root}" (page "{i+2}")))))')
        open(s.name + ".kicad_sch", "w").write(s.render(i+2))
    c.check()
    open(pr.name + ".kicad_sch", "w").write(f'(kicad_sch (version 20250114) (generator "kisch") (generator_version "9.0") (uuid "{pr.root}") (paper "A3") {block_(title)} (lib_symbols)\n' + "\n".join(boxes + c.o) + '\n(sheet_instances (path "/" (page "1")))\n)\n')
    open("LMS-parts.kicad_sym", "w").write('(kicad_symbol_lib (version 20241209) (generator "kisch") (generator_version "9.0")\n' + "\n".join(pr.lib[k] for k in sorted(pr.lib)) + "\n)\n")
    open("sym-lib-table", "w").write('(sym_lib_table (version 7) (lib (name "LMS-parts")(type "KiCad")(uri "${KIPRJMOD}/LMS-parts.kicad_sym")(options "")(descr "Every part on this board")))\n')
    open("fp-lib-table", "w").write('(fp_lib_table (version 7) (lib (name "LMS-parts")(type "KiCad")(uri "${KIPRJMOD}/LMS-parts.pretty")(options "")(descr "Every footprint on this board")))\n')
def verify(pr, cli):
    """KiCad must read the same circuit that was intended"""
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([cli, "sch", "export", "netlist", "-o", d+"/n.net", pr.name+".kicad_sch"], capture_output=True, text=True)
        if r.returncode: raise SystemExit(r.stdout + r.stderr)
        t = open(d+"/n.net").read()
    got = {}
    for m in re.finditer(r'\(net\s+\(code "?\d+"?\)\s+\(name "([^"]*)"\)', t):
        for a, b in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', block(t, m.start())): got[(a, b)] = m[1]
    want = {k: v for k, v in pr.truth.items() if k[0][0] != "#"}
    def groups(d):
        g = {}
        for k, v in d.items(): g.setdefault(v, set()).add(k)
        return g
    W, G = groups({k: v for k, v in want.items() if v}), groups({k: v for k, v in got.items() if not v.startswith("unconnected")})
    bad = [(n, sorted(p)) for n, p in W.items() if p not in G.values()] + [(n, sorted(p)) for n, p in G.items() if p not in W.values()]
    one = [n for n, p in W.items() if len(p) < 2]
    print(f"{len({k[0] for k in want})} parts, {len(want)} pins, {len(W)} nets, {len(bad)} connections differ from what was intended, {pr.bad} overlaps")
    for b in bad[:20]: print("  ", b)
    if one: print("nets with only one pin:", one)
    return bool(bad or one)
