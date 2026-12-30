"""Small helper that writes KiCad schematics. Units: 1 u = 2.54 mm, y down."""
import re, uuid, os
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
class Project:
    def __init__(s, name): s.name, s.lib, s.sheets, s.truth, s.parts, s.pwr = name, {}, [], {}, [], 0; s.unfitted = {"J7"}; s.root = uid("root")
class Sheet:
    def __init__(s, pr, name, title, paper="A3"):
        s.pr, s.name, s.title, s.paper, s.o, s.w, s.pt, s.used = pr, name, title, paper, [], [], [], set()
        pr.sheets.append(s); s.id = uid("sheet", name)
    def place(s, ref, sym, x, y, nets, rot=0, mir="", val=None, unit=1, quiet=(), fp=None, hide=False, tpos=None):
        """nets: pin number -> net name ('' = not connected). quiet: pins joined by drawn wires, so no label."""
        pr = s.pr; b = pr.lib[sym]; P = pins(b); mine = {**P.get(0, {}), **P.get(unit, {})}
        if val is None: val = re.search(r'\(property "Value" "([^"]*)"', b)[1]
        fpn = fp or re.search(r'\(property "Footprint" "([^"]*)"', b)[1]
        assert set(mine) == set(nets), (ref, sorted(set(mine) ^ set(nets)))
        X, Y = round((x+DX)*U, 4), round((y+DY)*U, 4); at = {}
        for n, (px, py, a, nm) in mine.items():
            if mir == "x": py, a = -py, (-a) % 360
            if mir == "y": px, a = -px, (180-a) % 360
            for _ in range(rot//90): px, py, a = -py, px, (a+90) % 360
            p = (round(X+px, 3), round(Y-py, 3)); at[n] = p; s.pt.append(p)
            net = nets[n]; pr.truth[(ref, n)] = net or None
            if net == "": 
                if (p, "nc") not in s.used: s.used.add((p, "nc")); s.o.append(f'(no_connect (at {p[0]} {p[1]}) (uuid "{uid(s.name,ref,n,"nc")}"))')
            elif n not in quiet and (p, net) not in s.used:
                s.used.add((p, net)); out = (a+180) % 360
                s.stub(p, out, net, f"{ref}.{n}")
        pr.parts.append((ref, sym)) if (ref, sym) not in pr.parts else None
        # text: beside the part
        xs = [q[0] for q in at.values()]; ys = [q[1] for q in at.values()]; tall = max(ys)-min(ys) > max(xs)-min(xs)
        if tpos: r, v = tpos; r = (X+r[0]*U, Y+r[1]*U); v = (X+v[0]*U, Y+v[1]*U); j = "left"
        elif len(mine) <= 3 and tall: r, v, j = (X+2.54, Y-1.27), (X+2.54, Y+1.27), "left"
        elif len(mine) == 2: r, v, j = (X, Y-3.4), (X, Y+3.4), None
        else: r, v, j = (min(xs)+2.54, min(ys)-6), (min(xs)+2.54, min(ys)-4), "left"
        if len(mine) == 3 and not tpos: r, v, j = (X+5.2, Y-1.27), (X+5.2, Y+1.27), "left"
        ta = 90 if rot in (90, 270) else 0
        def prop(k, t, q, hid=False):
            jj = f" (justify {j})" if j else ""
            if j and rot == 180: jj = " (justify right)"
            if j and rot == 180: jj = " (justify right)"
            if j and mir == "y": jj = " (justify right)"
            if j and ta: jj = " (justify right)" if rot == 90 else " (justify left)"
            return f'(property "{k}" "{t}" (at {q[0]:.3f} {q[1]:.3f} {ta}) {"(hide yes) " if hid else ""}(effects (font (size 1.27 1.27)){jj}))'
        extra = "".join(prop(k, v2, (X, Y), True) for k, v2 in re.findall(r'\(property "(MPN|LCSC)" "([^"]*)"', b))
        m = f" (mirror {mir})" if mir else ""
        s.o.append(f'(symbol (lib_id "LS-parts:{sym}") (at {X} {Y} {rot}){m} (unit {unit}) (exclude_from_sim no) (in_bom {"no" if ref[0]=="#" else "yes"}) (on_board yes) (dnp {"yes" if ref in pr.unfitted else "no"}) (uuid "{uid(s.name,ref,unit)}") '
            + prop("Reference", ref, r, hide) + prop("Value", val, v, hide) + prop("Footprint", fpn, (X, Y), True) + prop("Datasheet", "", (X, Y), True) + extra
            + "".join(f'(pin "{n}" (uuid "{uid(s.name,ref,unit,n)}"))' for n in mine)
            + f'(instances (project "{pr.name}" (path "/{pr.root}/{s.id}" (reference "{ref}") (unit {unit})))))')
        
    def stub(s, p, out, net, key):
        d = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[out]
        if net in POWER:
            want = 270 if net == "GND" else 90; q = p
            if out != want: q = (round(p[0]+d[0]*U, 3), round(p[1]+d[1]*U, 3)); s.line(p, q)
            s.power(net, q)
        else:
            q = (round(p[0]+d[0]*U, 3), round(p[1]+d[1]*U, 3)); s.line(p, q); s.label_mm(net, q, out)
    def power(s, net, q):
        s.pr.pwr += 1; ref = f"#PWR{s.pr.pwr:03d}"; dy = 5.08 if net == "GND" else -5.08; s.pt.append(q)
        s.o.append(f'(symbol (lib_id "LS-parts:{net}") (at {q[0]} {q[1]} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid(s.name,ref)}") (property "Reference" "{ref}" (at {q[0]} {q[1]} 0) (hide yes) (effects (font (size 1.27 1.27)))) (property "Value" "{net}" (at {q[0]} {q[1]+dy:.3f} 0) (effects (font (size 1.27 1.27)))) (property "Footprint" "" (at {q[0]} {q[1]} 0) (hide yes) (effects (font (size 1.27 1.27)))) (property "Datasheet" "" (at {q[0]} {q[1]} 0) (hide yes) (effects (font (size 1.27 1.27)))) (pin "1" (uuid "{uid(s.name,ref,1)}")) (instances (project "{s.pr.name}" (path "/{s.pr.root}/{s.id}" (reference "{ref}") (unit 1)))))')
    def pw(s, net, x, y): s.power(net, (round((x+DX)*U, 3), round((y+DY)*U, 3)))
    def label(s, net, x, y, out=0): s.label_mm(net, (round((x+DX)*U, 3), round((y+DY)*U, 3)), out)
    def label_mm(s, net, q, out):
        s.pt.append(q); j = "right" if out in (180, 270) else "left"
        s.o.append(f'(global_label "{net}" (shape passive) (at {q[0]} {q[1]} {out}) (effects (font (size 1.27 1.27)) (justify {j})) (uuid "{uid(s.name,"gl",net,q)}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at 0 0 0) (hide yes) (effects (font (size 1.27 1.27)))))')
    def line(s, a, b):
        if a != b: s.w.append((a, b))
    def wire(s, *pts):
        pts = [(round((x+DX)*U, 3), round((y+DY)*U, 3)) for x, y in pts]
        for a, b in zip(pts, pts[1:]): assert a[0] == b[0] or a[1] == b[1], (a, b); s.line(a, b)
    def text(s, t, x, y, size=2, bold=True):
        s.o.append(f'(text "{t}" (exclude_from_sim no) (at {(x+DX)*U:.3f} {(y+DY)*U:.3f} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) (justify left top)) (uuid "{uid(s.name,"t",t,x,y)}"))')
    def render(s, page):
        ends = {}
        for a, b in s.w:
            for q in (a, b): ends[q] = ends.get(q, 0)+1
        for q in s.pt: ends[q] = ends.get(q, 0)+1
        def inside(q, a, b): return q not in (a, b) and min(a[0], b[0]) <= q[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= q[1] <= max(a[1], b[1])
        js = [q for q, n in ends.items() if n + 2*sum(inside(q, a, b) for a, b in s.w) >= 3]
        w = [f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid "{uid(s.name,"w",a,b)}"))' for a, b in dict.fromkeys(s.w)]
        w += [f'(junction (at {q[0]} {q[1]}) (diameter 0) (color 0 0 0 0) (uuid "{uid(s.name,"j",q)}"))' for q in js]
        used = sorted(set(re.findall(r'lib_id "LS-parts:([^"]+)"', "".join(s.o))))
        lib = "\n".join(s.pr.lib[n].replace(f'(symbol "{n}"', f'(symbol "LS-parts:{n}"', 1) for n in used)
        return f'(kicad_sch (version 20250114) (generator "kisch") (generator_version "9.0") (uuid "{uid("file",s.name)}") (paper "{s.paper}")\n(title_block (title "{s.title}") (date "2026-12-29") (rev "0.1") (comment 1 "24 V DC Class 2. Not built or tested."))\n(lib_symbols\n{lib}\n)\n' + "\n".join(w + s.o) + f'\n(sheet_instances (path "/" (page "{page}")))\n)\n'
def write(pr, title):
    boxes = []
    for i, s in enumerate(pr.sheets):
        x, y = 30 + 80*(i % 3), 40 + 50*(i//3)
        boxes.append(f'(sheet (at {x} {y}) (size 60 25) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (stroke (width 0.15) (type solid)) (fill (color 0 0 0 0)) (uuid "{s.id}") (property "Sheetname" "{s.title}" (at {x} {y-1} 0) (effects (font (size 1.8 1.8)) (justify left bottom))) (property "Sheetfile" "{s.name}.kicad_sch" (at {x} {y+26} 0) (effects (font (size 1.27 1.27)) (justify left top))) (instances (project "{pr.name}" (path "/{pr.root}" (page "{i+2}")))))')
        open(s.name + ".kicad_sch", "w").write(s.render(i+2).replace(f'\n(sheet_instances (path "/" (page "{i+2}")))', ""))
    open(pr.name + ".kicad_sch", "w").write(f'(kicad_sch (version 20250114) (generator "kisch") (generator_version "9.0") (uuid "{pr.root}") (paper "A4") (title_block (title "{title}") (date "2026-12-29") (rev "0.1")) (lib_symbols)\n' + "\n".join(boxes) + '\n(sheet_instances (path "/" (page "1")))\n)\n')
    open("LS-parts.kicad_sym", "w").write('(kicad_symbol_lib (version 20241209) (generator "kisch") (generator_version "9.0")\n' + "\n".join(pr.lib[k] for k in sorted(pr.lib)) + "\n)\n")
    open("sym-lib-table", "w").write('(sym_lib_table (version 7) (lib (name "LS-parts")(type "KiCad")(uri "${KIPRJMOD}/LS-parts.kicad_sym")(options "")(descr "Every part on this board")))\n')
    open("fp-lib-table", "w").write('(fp_lib_table (version 7) (lib (name "LS-parts")(type "KiCad")(uri "${KIPRJMOD}/LS-parts.pretty")(options "")(descr "Every footprint on this board")))\n')
