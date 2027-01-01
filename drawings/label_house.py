"""Adds the sky, rain and labels to the renders of the house, and lays all five out on one sheet. make_house.sh runs it."""
import json, random, sys
D = sys.argv[1]; W, H = 2400, 1860
# name: title, two lines, how full the load bar is (.7 is the most the inverter can supply), the word beside it, what is on. With the grid on there is no bar: the inverter's limit does not matter
SCENES = {
    "grid-on": ("Grid on", "The grid and the solar panels power everything.", "", 0, "", ("Heat pump", "Hot water", "Air handler", "Range", "EV chargers")),
    "without-lms": ("Outage, without the LMS", "Everything runs from the inverter at once.", "It overloads, and the whole house can go dark.", 1, "Overloaded", ()),
    "with-lms": ("Outage, with the LMS", "The LMS turns the large loads off.", "Solar and the battery run the rest of the house.", .36, "Fine", ()),
    "cooking": ("Cooking in an outage", "Hold the range’s button for 3 seconds to turn it on.", "The heat pump and the other large loads stay off.", .6, "Fine", ("Range",)),
    "grid-back": ("Grid back", "The LMS turns the large loads on again, one at a time.", "The inverter supplies solar power, and the grid adds the rest.", 0, "", ("Heat pump", "Hot water", "Air handler"))}
ORDER = {"Hot water": 1, "Heat pump": 2, "Air handler": 2, "Range": 3, "EV chargers": 4}
#         middle of the label, width of the words
LABELS = {"Grid": (245, 1090, 100), "Heat pump": (368, 1262, 254), "Hot water": (790, 1562, 238), "Air handler": (1215, 1672, 262), "Range": (1668, 872, 154), "EV chargers": (2090, 846, 302)}
GREEN, GREY, RED = "#2e8b57", "#8b979f", "#d62f1f"
random.seed(2); rain = "".join(f"M{x+random.randint(-20, 20)} {y+random.randint(-16, 16)}l-12 36" for y in range(20, H, 84) for x in range(20, W, 92))
for n, (title, one, two, load, says, on) in SCENES.items():
    at = json.load(open(f"{D}/{n}.json")); day = n.startswith("grid"); lines = pills = ""
    for k, (x, y, w) in LABELS.items():
        plain = k == "Grid"; w += 60 if plain else 118; ink = GREEN if k in on else GREY
        if k in at: a, b = at[k][0]*W, at[k][1]*H; lines += f'<path d="M{x} {y}L{a:.0f} {b:.0f}" stroke="#fff" stroke-width="5"/><circle cx="{a:.0f}" cy="{b:.0f}" r="10" fill="#fff"/>'
        pills += f'<rect x="{x-w/2}" y="{y-40}" width="{w}" height="80" rx="40" fill="#fff"/>'+(f'<text x="{x}" y="{y+18}" text-anchor="middle">{k}</text>' if plain else f'<text x="{x-w/2+80}" y="{y+18}">{k}</text>')
        if plain: continue
        if n == "grid-back": pills += f'<circle cx="{x-w/2+42}" cy="{y}" r="25" fill="{ink}"/><text x="{x-w/2+42}" y="{y+13}" font-size="36" fill="#fff" text-anchor="middle">{ORDER[k]}</text>'
        else: pills += f'<circle cx="{x-w/2+44}" cy="{y}" r="15" fill="{ink}"/>'
    top, low = ("#9fd3f0", "#e6f4fb") if day else ("#2b3945", "#6d7f8b")
    open(f"{D}/{n}.html", "w").write(f'''<meta charset="utf-8"><body style="margin:0"><svg width="{W}" height="{H}" font-family="Helvetica,Arial" font-size="52" font-weight="600" fill="#17191a"><defs><linearGradient id="s" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{low}"/></linearGradient><linearGradient id="f" x2="0" y2="1"><stop offset=".42" stop-color="#fff"/><stop offset=".62"/></linearGradient><mask id="m"><rect width="{W}" height="{H}" fill="url(#f)"/></mask></defs>
<rect width="{W}" height="{H}" fill="url(#s)"/>{"" if day else f'<path d="{rain}" stroke="#93a7b5" stroke-width="3" stroke-linecap="round" opacity=".5" mask="url(#m)"/>'}<image href="{n}.png" width="{W}" height="{H}"/>{lines}{pills}</svg>''')
def panel(n):
    title, one, two, load, says, on = SCENES[n]; c = RED if load > .9 else GREEN
    top = f'<figure class="{n}"><h2>{title}</h2><p>{one}<br>{two}&nbsp;</p><img src="{n}.shot.png">'
    if n.startswith("grid"): return top+"</figure>"
    return top+f'<div class="t"><b>Load on the inverter</b><b style="color:{c}">{says}</b></div><div class="bar"><i style="width:{load*100}%;background:{c}"></i><u></u></div><small>the most it can supply</small></figure>'
open(f"{D}/why.html", "w").write('''<meta charset="utf-8"><style>body{margin:0;background:#fff;font:26px/1.35 Helvetica,Arial;color:#17191a;width:2000px;box-sizing:border-box;padding:24px;display:grid;grid-template-columns:1fr 1fr;gap:56px 40px}figure{margin:0}h2{margin:0;font-size:38px}p{margin:6px 0 16px}img{width:100%;display:block}.with-lms{grid-column:1/3}
.t{display:flex;justify-content:space-between;margin:16px 0 8px}.bar{height:26px;background:#e6ebee;position:relative}.bar i{position:absolute;inset:0 auto 0 0}.bar u{position:absolute;left:70%;top:-6px;bottom:-6px;width:4px;background:#17191a}small{display:block;margin-left:70%;transform:translateX(-50%);width:max-content;font-size:23px;padding-top:10px}</style>'''+"".join(map(panel, SCENES)))
