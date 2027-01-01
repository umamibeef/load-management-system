"""The low-voltage side that all three box drawings share. One DIN rail runs top to bottom: the controller on top, then one switching module for each channel.
They connect through the bus in the rail. Sensor wires go to the left end of each module, contactor wires to the right end. Positions are in mm."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); BOARD = json.load(open(HERE+"/../controller/connectors.json")); BW, BH = BOARD["size"]
CASE, CTRL_H, MOD_H = 89.7, 53.6, 17.8   # Phoenix Contact BC 53,6 and BC 17,8: length across the rail, and how much rail each one takes
TOP, BRK = 21.5, 9.5      # top of the controller, and the rail an end bracket takes
UPPER, LOWER = 53.5, 37.5   # how far from the back wall the wires go into a module's two steps
# terminals of a module: from its left edge, from its top edge, distance from the back wall
PIN = {"V1": (9.5, 3.4, UPPER), "V3": (9.5, 13.2, UPPER), "C1": (1, 4.7, LOWER), "C3": (1, 14.5, LOWER), "OUT": (CASE-9.5, 3.4, UPPER), "GND": (CASE-9.5, 13.2, UPPER), "COM": (CASE-1, 4.7, LOWER), "FB": (CASE-1, 14.5, LOWER)}
LEFT, RIGHT = ("V1", "V3", "C1", "C3"), ("OUT", "GND", "COM", "FB")
GREEN = "#2e7d32"

class Side:
    """px: left face of the partition. iw: inside width of the box. n: number of channels. duct: top edge of the wiring duct"""
    def __init__(s, px, iw, n, duct):
        s.n, s.duct = n, duct; s.l, s.r = px+2.4, iw; gap = s.r-s.l-CASE; s.x = s.l+gap*.62; s.cx = s.x+CASE/2
        s.case = (s.x, TOP); s.ctrl = (s.x+(CASE-BW)/2, TOP+(CTRL_H-BH)/2); s.met = [(s.x, TOP+CTRL_H+MOD_H*i) for i in range(n)]
        s.end = TOP+CTRL_H+MOD_H*n; s.rail = (s.cx, TOP-BRK-3, s.end+BRK+3); s.brackets = [TOP-BRK+1.2, s.end+.3]; s.m12 = (s.l+17, s.l+53); s.trunk = (s.l+2.8, s.l+5.2)   # the two trunk connectors: cable in, cable out
    def pin(s, i, name): x, y, z = PIN[name]; return s.met[i][0]+x, s.met[i][1]+y
    def lane(s, i, name):   # the way up beside the modules. The outermost wire goes to the highest terminal, so none of them cross
        left = name in LEFT; k = 4*i+{0: 0, 1: 2, 2: 1, 3: 3}[(LEFT if left else RIGHT).index(name)]; a, b = (s.l+7.4, s.x-.9) if left else (s.r-1.6, s.x+CASE+1.1); m = max(4*s.n-1, 1); return a+(b-a)*k/m
    def way(s, i, name):
        """from just above the duct to the terminal: points, and depths of the pieces between them"""
        x, y = s.pin(i, name); u = s.lane(i, name); return ((u, s.duct-2), (u, y), (x, y)), [PIN[name][2]-3*(s.n-1-i), PIN[name][2]]
    def tag(s, i, name): x, y = s.pin(i, name); return s.lane(i, name), y+5
    def trunk_way(s, ih, k):
        """the five wires of a trunk connector, from the wall to where they fan out below the plug. k: 0 for the cable in, 1 for the cable out"""
        y = s.duct+{1: -5, 2: 27, 4: 36}[s.n]-5*k; return ((s.m12[k], ih), (s.m12[k], y), (s.trunk[k], y), (s.trunk[k], s.ctrl[1]+BOARD["J1"][-1][1]+9))
    def trunks(s, wire, ih, w):
        for k in (0, 1): wire("#111", *s.trunk_way(ih, k), n="13", z=64+5.2*k, w=w, at=[(s.m12[k], ih-14)])
    def ports(s, o, X, Y, S, ih):
        for x, a in zip(s.m12, ("cable in", "cable out")):
            o.append(f'<rect x="{X(x-10):.1f}" y="{Y(ih)+5:.1f}" width="{20*S:.1f}" height="{4*S:.1f}" fill="#9aa5ab" stroke="#333" stroke-width="2"/><rect x="{X(x-6):.1f}" y="{Y(ih)+5+4*S:.1f}" width="{12*S:.1f}" height="{5*S:.1f}" fill="#cfd8dc" stroke="#333" stroke-width="2"/>')
            o.append(f'<text x="{X(x):.1f}" y="{Y(ih)+9*S+24:.1f}" font-size="15" text-anchor="middle" fill="#222">{a} (M12)</text>')
    def plugs(s):
        """the plugs that go into the controller: shape, x, y, name"""
        out = []
        for ref, key, name in (("J1", "plug5", "Trunk plug: Phoenix MC 1,5/5-ST-3,81"), ("J3", "kk5", "Buttons plug: Molex KK 254, 5-way"), ("J4", "kk4", "Display plug: Molex KK 254, 4-way")):
            q = BOARD[ref]; out.append((key, s.ctrl[0]+sum(p[0] for p in q)/len(q), s.ctrl[1]+sum(p[1] for p in q)/len(q), name))
        return out
    def leads(s):
        """single wires from both trunk connectors to the clamps of one plug, two in each clamp: colour, start, end, name. The colours are the usual DeviceNet ones"""
        return [(c, (s.trunk[k]+.45*(i-2), s.trunk_way(0, k)[-1][1]), (s.ctrl[0]+a, s.ctrl[1]+b+(.95 if k else -.95)), n+(", cable out" if k else ", cable in")) for k in (0, 1) for i, ((a, b), c, n) in enumerate(zip(BOARD["J1"], ("#9aa5ab", "#d32f2f", "#111111", "#ffffff", "#1976d2"), ("SHLD", "24V", "GND", "CANH", "CANL")))]
    def lids(s):
        """the two cables to the door: name, contacts of the plug"""
        return [(n, [(s.ctrl[0]+a, s.ctrl[1]+b) for a, b in BOARD[r]]) for r, n in (("J3", "Buttons"), ("J4", "Display"))]
    def draw(s, o, X, Y, S):
        def r(x, y, w, h, f, c="#333"): o.append(f'<rect x="{X(x):.1f}" y="{Y(y):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" rx="2" fill="{f}" stroke="{c}" stroke-width="1.4"/>')
        def t(x, y, a, z, c="#222", w="bold", h="middle"): o.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="{z}" text-anchor="{h}" font-weight="{w}" fill="{c}">{a}</text>')
        r(s.cx-17.5, s.rail[1], 35, s.rail[2]-s.rail[1], "#cfd8dc", "#78909c")
        for y in s.brackets: r(s.cx-20.1, y, 45.1, 8, "#d7d7d7"); t(s.cx+2.5, y+5.4, "End bracket", 13)
        # the controller in its case: black base, light grey top, a clear lid over the middle, and an open strip for the plugs at each end
        x, y = s.case; r(x, y, CASE, CTRL_H, "#23282b"); c = CASE/2; GREY = "#c6cbca"
        o.append(f'<clipPath id="open"><rect x="{X(x+c-20.6):.1f}" y="{Y(y+1.5):.1f}" width="{41.2*S:.1f}" height="{(CTRL_H-3)*S:.1f}"/>'+"".join(f'<rect x="{X(x+u):.1f}" y="{Y(y+1.5):.1f}" width="{11*S:.1f}" height="{(CTRL_H-3)*S:.1f}"/>' for u in (0, CASE-11))+'</clipPath>')
        for u, w in ((11.05, c-20.6-11.05), (c+20.6, c-20.6-11.05)): r(x+u, y+.2, w, CTRL_H-.4, GREY)
        o.append(f'<image href="board-top.png" x="{X(s.ctrl[0]):.1f}" y="{Y(s.ctrl[1]):.1f}" width="{BW*S:.1f}" height="{BH*S:.1f}" preserveAspectRatio="none" clip-path="url(#open)"/>')
        o.append(f'<rect x="{X(x+c-22.5):.1f}" y="{Y(y+.4):.1f}" width="{45*S:.1f}" height="{(CTRL_H-.8)*S:.1f}" rx="4" fill="#cfe6f2" fill-opacity=".16" stroke="#5d6b72" stroke-width="2"/>')
        for u, a, z, w in ((16.8, "CONTROLLER", 3.4, "bold"), (CASE-16.8, "Phoenix BC 53,6 case, clear lid", 2.3, "normal")): o.append(f'<text transform="translate({X(x+u):.1f} {Y(y+CTRL_H/2):.1f}) rotate(-90)" font-size="{z*S:.1f}" text-anchor="middle" dominant-baseline="central" font-weight="{w}" fill="#222">{a}</text>')
        # the plugs, pushed into their sockets, with their wires
        def w(c, *q, k=3):
            for col, e in (("#222" if c == "#ffffff" else "#fff", 1.6), (c, 0)): o.append(f'<polyline points="{" ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in q)}" fill="none" stroke="{col}" stroke-width="{k+e}" stroke-linejoin="round" stroke-linecap="round"/>')
        L = s.leads(); J = [(s.ctrl[0]+a, s.ctrl[1]+b) for a, b in BOARD["J1"]]; (px, y0), (_, y1) = J[0], J[-1]; r(px-5.55, y0-2.3, 11.1, y1-y0+4.6, "#3f9b4b", "#1b4d23")
        for b in J: r(b[0]+1.6, b[1]-1.35, 2.7, 2.7, "#c3cbd0", "#4c565b"); o.append(f'<line x1="{X(b[0]+2.0):.1f}" x2="{X(b[0]+3.9):.1f}" y1="{Y(b[1]):.1f}" y2="{Y(b[1]):.1f}" stroke="#4c565b" stroke-width="2"/>'); r(b[0]-3.4, b[1]-1.3, 3.6, 2.6, "#16351b", "#16351b")
        for j, (c, a, b, n) in enumerate(L): i = j % 5; u = x-7.6+1.5*i+.7*(j//5); w(c, a, (a[0], a[1]-1), (u, a[1]-3.4-.4*i), (u, b[1]), (b[0]-1.6, b[1]), k=2.4)
        for k, (n, q) in enumerate(s.lids()):
            u = x+CASE+3; down = q[0][1] < y+CTRL_H/2; r(q[0][0]-2.6, q[0][1]-1.27, 5.3, q[-1][1]-q[0][1]+2.54, "#eceae0", "#8b887a")
            for a, b in q: r(a-.8, b-.8, 1.6, 1.6, "#3b3a34", "#3b3a34"); w("#5b646a", (a, b), (u, b), k=1.6)
            w("#333333", (u, q[0 if down else -1][1]), (u, y+(18.2 if down else 35.2)), k=5)
        o.append(f'<text transform="translate({X(x+CASE+3):.1f} {Y(y+26.7):.1f}) rotate(-90)" font-size="{2*S:.1f}" text-anchor="middle" dominant-baseline="central" fill="#222"><tspan font-weight="bold">14</tspan> to the door</text>')
        for i, (x, y) in enumerate(s.met):
            r(x, y, CASE, MOD_H, "#4a5358"); r(x+27, y+1.3, CASE-54, MOD_H-2.6, "#eef3f5"); t(x+CASE/2, y+7.8, f"CHANNEL {i}", 2.9*S); t(x+CASE/2, y+13.2, "switching module", 2.3*S, w="normal")
            for a, w_ in ((.8, 10), (11.8, 13.5)):
                for u in (a, CASE-a-w_): r(x+u, y+1.2, w_, MOD_H-2.4, GREEN)
            for u, a in ((5.8, "CURRENT"), (CASE-5.8, "FEEDBACK")): t(x+u, y+9.8, a, 1.55*S, "#fff")
            for u, a, h in ((25, "VOLTAGE", "end"), (CASE-25, "COIL", "start")): t(x+u-(.8 if h == "end" else -.8), y+10, a, 1.75*S, "#fff", h=h)
    def scene(s): return dict(m12=s.m12, met=s.met, ctrl=s.ctrl, vrail=s.rail, brackets=s.brackets, ccase=s.case, end=s.end, plugs=s.plugs(), leads=s.leads(), doorc=s.lids())
