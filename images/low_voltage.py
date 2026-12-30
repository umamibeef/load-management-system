"""The low-voltage parts that all three box drawings share: the control board, the metering cases, and where their wires go. Positions are in mm."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); BOARD = json.load(open(HERE+"/../hardware/connectors.json")); BW, BH = BOARD["size"]; RAIL_Y = BOARD["rail"]
CW, CH = 17.8, 89.7   # Phoenix Contact BC 17,8: width along the rail, height
LINK = (("#111111", "GND"), ("#e53935", "3V3"), ("#1e88e5", "SDA"), ("#fbc02d", "SCL"))   # the colours of a Qwiic cable
UPPER, LOWER = 53.5, 37.5   # how far from the back wall the wires go into the case's two steps
# where each wire enters a case: from its left edge and its top edge, and the depth. Sensors at the bottom end, LINK at the top end
PIN = {"V+": (4, CH-9.5, UPPER), "V-": (13.4, CH-9.5, UPPER), "C+": (5.2, CH-1, LOWER), "C-": (14.6, CH-1, LOWER), "3V3": (4, 9.5, UPPER), "GND": (13.4, 9.5, UPPER), "SDA": (5.2, 1, LOWER), "SCL": (14.6, 1, LOWER)}
def pin(at, name): x, y, z = PIN[name]; return at[0]+x, at[1]+y
def plug(board, ref, k): x, y = BOARD[ref][k]; return board[0]+x, board[1]+y
def plugs(board, used):
    """the plugs that go into the control board: shape, x, y, name"""
    out = []
    for ref, key, name in [("J1", "plug5", "Trunk plug: Phoenix MC 1,5/5-ST-3,81")]+[(f"J{10+i}", "plug4", f"CHANNEL {i} plug: Phoenix MC 1,5/4-ST-3,81") for i in used]+[("J3", "kk5", "Buttons plug: Molex KK 254, 5-way"), ("J4", "kk4", "Display plug: Molex KK 254, 4-way"), ("J6", "qwiic", "Qwiic plug to the first metering case")]:
        q = BOARD[ref]; out.append((key, board[0]+sum(p[0] for p in q)/len(q), board[1]+(2.2 if ref == "J6" else sum(p[1] for p in q)/len(q)), name))
    return out
def draw_board(o, X, Y, S, at): o.append(f'<image href="board-top.png" x="{X(at[0]):.1f}" y="{Y(at[1]):.1f}" width="{BW*S:.1f}" height="{BH*S:.1f}" preserveAspectRatio="none"/>')
def draw_cases(o, X, Y, S, at, numbers=True):
    def r(x, y, w, h, f, c="#333"): o.append(f'<rect x="{X(x):.1f}" y="{Y(y):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" rx="2" fill="{f}" stroke="{c}" stroke-width="1.4"/>')
    def s(x, y, a, z, c="#fff", rot=0): o.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="{z}" text-anchor="middle" font-weight="bold" fill="{c}"' + (f' transform="rotate(-90 {X(x):.1f} {Y(y):.1f})"' if rot else "") + f'>{a}</text>')
    for i, (x, y) in enumerate(at):
        r(x, y, CW, CH, "#4a5358")
        for a, b in ((1, 11.5), (13, 10), (CH-23, 10), (CH-12.5, 11.5)): r(x+1.2, y+a, CW-2.4, b, "#2e7d32")
        r(x+1.2, y+24.5, CW-2.4, CH-49, "#eef3f5"); cx = x+CW/2
        s(cx+1.2, y+CH/2+3, f"METER {i+1}" if numbers else "METER", 2.6*S, "#222", 1); o.append(f'<circle cx="{X(cx):.1f}" cy="{Y(y+31):.1f}" r="{3.4*S:.1f}" fill="#fff" stroke="#222" stroke-width="1.5"/>'); s(cx, y+32.1, i+1, 3*S, "#222")
