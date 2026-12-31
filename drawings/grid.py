"""Drawing on a grid. Positions are in squares of 20 px. Wires, terminals and boxes must sit on whole or half squares, and wires run straight across or up and down. All corners are square.
save() stops with an error if a text touches a wire, the edge of a box, a terminal or another text, or leaves the page."""
from PIL import ImageFont
U = 20
FONT = {b: ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 100, index=b) for b in (0, 1)}
INK = "#1f2933"

class Page:
    def __init__(s, w, h): s.w, s.h, s.o, s.texts, s.lines, s.spots, s.fills = w, h, [], [], [], [], []
    def on(s, *v):
        for q in v: assert 2*q == int(2*q), f"not on the grid: {v}"
    def raw(s, x): s.o.append(x)
    def text(s, x, y, t, z=16, a="start", c=INK, w="normal", check=True):
        plain = t.replace("&#160;", " "); L = FONT[w == "bold"].getlength(plain)*z/100; X, Y = x*U, y*U; l = X-{"start": 0, "middle": L/2, "end": L}[a]
        s.raw(f'<text x="{X:g}" y="{Y:g}" font-size="{z}" text-anchor="{a}" fill="{c}" font-weight="{w}">{t}</text>')
        if check: s.texts.append((l, Y-z*.74, l+L, Y+z*.2, plain))
    def style(s, c, w, dash, thin=False): return f'stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{"5 5" if thin else "9 6"}"' if dash else "")
    def wire(s, c, *q, w=2.5, dash=False):
        for p in q: s.on(*p)
        for a, b in zip(q, q[1:]): assert a[0] == b[0] or a[1] == b[1], f"slanted: {a} {b}"; s.lines.append((min(a[0], b[0])*U-w/2, min(a[1], b[1])*U-w/2, max(a[0], b[0])*U+w/2, max(a[1], b[1])*U+w/2, f"wire {a} {b}"))
        s.raw(f'<polyline points="{" ".join(f"{x*U},{y*U}" for x, y in q)}" fill="none" {s.style(c, w, dash)} stroke-linejoin="miter"/>')
    def mark(s, c, *q, w=2.5): s.raw(f'<polyline points="{" ".join(f"{x*U:g},{y*U:g}" for x, y in q)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="miter"/>')  # inside a symbol, off the grid
    def box(s, x, y, X, Y, f="#fff", c=INK, w=2, dash=False, edge=True):
        s.on(x, y, X, Y); s.raw(f'<rect x="{x*U}" y="{y*U}" width="{(X-x)*U}" height="{(Y-y)*U}" fill="{f}" {s.style(c, w if c != "none" else 0, dash)}/>')
        s.fills.append((x*U, y*U, X*U, Y*U, len(s.lines)))  # hides the wires drawn before it
        if edge and c != "none":
            for a, b, A, B in ((x, y, X, y), (x, Y, X, Y), (x, y, x, Y), (X, y, X, Y)): s.lines.append((a*U-w/2, b*U-w/2, A*U+w/2, B*U+w/2, f"edge of box {x, y, X, Y}"))
    def term(s, x, y, r=6): s.on(x, y); s.raw(f'<circle cx="{x*U}" cy="{y*U}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="2"/>'); s.spots.append((x*U-r-1, y*U-r-1, x*U+r+1, y*U+r+1, f"terminal {x, y}"))
    def dot(s, x, y, c=INK): s.on(x, y); s.raw(f'<circle cx="{x*U}" cy="{y*U}" r="5" fill="{c}"/>')
    def coil(s, x, y, t, r=20): s.on(x, y); s.raw(f'<circle cx="{x*U}" cy="{y*U}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="2"/>'); s.text(x, y+.3, t, 16, "middle", w="bold", check=False); s.spots.append((x*U-r, y*U-r, x*U+r, y*U+r, f"coil {t}"))
    def contact(s, x, y, c=INK, vert=False, nc=False, g=.45, h=.75):  # two bars. nc: with a slash
        s.on(x, y); T = (lambda a, b: (x+b, y+a)) if vert else (lambda a, b: (x+a, y+b)); a, b = T(-g, -h), T(g, h)
        gap = [q*U for q in (*T(-g, -.35), *T(g, .35))]; s.raw(f'<rect x="{min(gap[0], gap[2]):g}" y="{min(gap[1], gap[3]):g}" width="{abs(gap[2]-gap[0]):g}" height="{abs(gap[3]-gap[1]):g}" fill="#fff"/>')
        s.mark(c, T(-g, -h), T(-g, h), w=3.5); s.mark(c, T(g, -h), T(g, h), w=3.5)
        if nc: s.mark(c, T(-g-.35, h), T(g+.35, -h))
        s.spots.append((min(a[0], b[0])*U, min(a[1], b[1])*U, max(a[0], b[0])*U, max(a[1], b[1])*U, f"contact {x, y}"))
    def fuse(s, x, y, X, c, n):  # terminals half a square outside the body, so wires can leave them up or down
        s.on(x, y, X); m = (x+X)/2; s.mark(c, (x, y), (X, y)); s.box(x+.5, y-.5, X-.5, y+.5, "#fff", c); s.mark(c, (x+.5, y), (m-.65, y)); s.mark(c, (m+.65, y), (X-.5, y)); s.text(m, y+.3, n, 16, "middle", w="bold", check=False); s.term(x, y, 5); s.term(X, y, 5)
    def connector(s, x, y): s.raw(f'<rect x="{x*U-11}" y="{y*U-11}" width="22" height="22" fill="#ffe0b2" stroke="{INK}" stroke-width="2"/>'); s.term(x, y); s.spots.append((x*U-12, y*U-12, x*U+12, y*U+12, f"connector {x, y}"))
    def ground(s, x, y, c): [s.mark(c, (x-a, y+b), (x+a, y+b), w=3) for a, b in ((.7, 0), (.45, .3), (.2, .6))]; s.spots.append(((x-.7)*U, y*U, (x+.7)*U, (y+.6)*U, "ground"))
    def save(s, name):
        hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]; bad = []
        for i, t in enumerate(s.texts):
            seen = max([f[4] for f in s.fills if f[0] <= t[0] and f[1] <= t[1] and f[2] >= t[2] and f[3] >= t[3]], default=0)
            bad += [f"'{t[4]}' touches {q[4]}" for q in s.lines[seen:]+s.spots+s.texts[i+1:] if hit(t, q)]
            if t[0] < 0 or t[2] > s.w*U: bad.append(f"'{t[4]}' leaves the page")
        for q in s.spots:  # a symbol must also keep off the edges of boxes, except where a terminal sits on one
            if q[4].startswith(("contact", "coil", "connector")): bad += [f"{q[4]} touches {l[4]}" for l in s.lines if l[4].startswith("edge") and hit(q, l)]
        wires, edges = ([l for l in s.lines if l[4].startswith(k)] for k in ("wire", "edge"))
        for w in wires:  # a wire may cross an edge to reach a terminal, but not run along one
            up = w[3]-w[1] > w[2]-w[0]; a, b = (0, 1) if up else (1, 0)
            for e in edges:
                if (e[3]-e[1] > e[2]-e[0]) == up and abs((w[a]+w[a+2])/2-(e[a]+e[a+2])/2) < .45*U and min(w[b+2], e[b+2])-max(w[b], e[b]) > 6: bad.append(f"{w[4]} runs along {e[4]}")
        assert not bad, name+":\n  "+"\n  ".join(bad)
        W, H = s.w*U, s.h*U; open(name, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Helvetica, Arial, sans-serif">\n<rect width="{W}" height="{H}" fill="#fff"/>' + "\n".join(s.o) + "</svg>\n")
