#!/usr/bin/env python3
"""Makes the printable guides, one PDF each, from the .md files: python3 make_guides.py
Letter paper. Needs Node and the marked package (make_html.py downloads it), Chrome, and pdftotext from poppler to find the page numbers."""
import html, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.expanduser("~/.cache/lms-docs"); CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SITE = "https://umamibeef.github.io/load-management-system/docs/"
WORDS = {"en": dict(contents="Contents", drawings="Drawings", system="Load Management System", to="to"), "fr": dict(contents="Table des matières", drawings="Schémas", system="Système de gestion des charges", to="à")}
DRAW = {"en": [("diagram-base", "Base unit"), ("diagram-trunk", "24 V cable"), ("diagram-120v", "120 V load"), ("diagram-heating", "240 V heating load"), ("diagram-motor", "240 V motor load"), ("diagram-ev", "Car charger"), ("diagram-range", "Range or dryer")],
        "fr": [("diagram-base", "Unité de base"), ("diagram-trunk", "Câble de 24 V"), ("diagram-120v", "Charge de 120 V"), ("diagram-heating", "Charge de chauffage de 240 V"), ("diagram-motor", "Moteur de 240 V"), ("diagram-ev", "Borne de recharge"), ("diagram-range", "Cuisinière ou sécheuse")]}
# On paper, these links give the page of the drawing instead. {0}, {1}... are the pages of the drawings
PAPER = {"Installation guide": [("[base unit's wiring diagram](#base-unit)", "base unit's wiring diagram on page {0}"), ("They are also in [Drawings](#drawings).", "They are also on pages {2} to {6}."), ("[drawing of the cable](#24-v-cable)", "drawing of the cable on page {1}")],
         "Installation guide FR": [("[schéma de câblage de l'unité de base](#unité-de-base)", "schéma de câblage de l'unité de base, à la page {0}"), ("Ces schémas se trouvent aussi dans la section [Schémas](#schémas).", "Ces schémas se trouvent aussi aux pages {2} à {6}."), ("[schéma du câble](#câble-de-24-v)", "schéma du câble, à la page {1}")]}
# The line drawings (drawings/make_lines.sh). Where each label stands, as a part of the picture's width and height, and what it says
SPOTS = {"line-circuit": {"F1 F2": (.04, .28), "S1": (.14, .225), "G": (.24, .17), "N": (.34, .115), "LMS-C": (1.05, .07), "LMS-S": (1.07, .45), "K2": (.95, .68), "K1": (.83, .76), "T2": (.72, .85), "T3": (.6, .95), "T1": (.37, .97)},
         "line-base": {"A1": (.05, .24), "G1": (.17, .175), "F2": (.33, .095), "X1": (.46, .025), "T1": (1.02, .08), "F1": (.94, .7)}, "line-sockets": {"XS1": (.06, .78), "XS2": (.18, .84), "XS3": (.3, .9), "XS4": (.42, .96), "1": (.58, 1.01), "2": (.74, 1.03), "3": (.9, 1)},
         "line-mounted": {"1": (.14, .06), "2": (.56, 1), "3": (.9, .9), "4": (1.05, .28)}, "line-below": {"1": (.53, .95), "2": (.92, .93), "3": (.24, .93)}, "line-display": {"1": (1.1, .02), "4": (1.1, .56)}}
KEYS = {"en": {"line-circuit": {"K1": "Contactor", "K2": "Relay", "F1 F2": "Fuses", "S1": "Override switch", "G": "Ground terminal", "N": "Neutral terminal", "T1": "Voltage sensor", "T2": "Current sensor, L1", "T3": "Current sensor, L2", "LMS-C": "Controller", "LMS-S": "Switching module"},
               "line-base": {"A1": "Controller", "G1": "Backup battery", "F1": "Protection of the 24 V cables", "F2": "Protection of the controller", "X1": "Terminals", "T1": "PoE splitter"}, "line-sockets": {"XS1": "to XS4: 24 V cables", "1": "Shed signal", "2": "Ground wire", "3": "Network cable"},
               "line-mounted": {"1": "From the breaker", "2": "To the load", "3": "24 V cables", "4": "Display and buttons"}, "line-below": {"1": "24 V cable in", "2": "24 V cable out", "3": "To the load"}, "line-display": {"1": "Top button", "4": "Bottom button"}},
        "fr": {"line-circuit": {"K1": "Contacteur", "K2": "Relais", "F1 F2": "Fusibles", "S1": "Commande manuelle", "G": "Borne de terre", "N": "Borne de neutre", "T1": "Transformateur de tension", "T2": "Transformateur de courant, L1", "T3": "Transformateur de courant, L2", "LMS-C": "Contrôleur", "LMS-S": "Module de commutation"},
               "line-base": {"A1": "Contrôleur", "G1": "Batterie de secours", "F1": "Protection des câbles de 24 V", "F2": "Protection du contrôleur", "X1": "Bornes", "T1": "Séparateur PoE"}, "line-sockets": {"XS1": "à XS4 : câbles de 24 V", "1": "Signal de délestage", "2": "Fil de terre", "3": "Câble réseau"},
               "line-mounted": {"1": "Du disjoncteur", "2": "Vers la charge", "3": "Câbles de 24 V", "4": "Afficheur et boutons"}, "line-below": {"1": "Câble de 24 V, arrivée", "2": "Câble de 24 V, départ", "3": "Vers la charge"}, "line-display": {"1": "Bouton du haut", "4": "Bouton du bas"}}}
CAPTION = {"en": {"line-circuit": "Inside the box, range or dryer circuit", "line-base": "Inside the base unit", "line-sockets": "The base unit from below", "line-mounted": "The box on the wall", "line-below": "The box from below", "line-display": "The display and its buttons"},
           "fr": {"line-circuit": "L'intérieur du boîtier, circuit de cuisinière ou de sécheuse", "line-base": "L'intérieur de l'unité de base", "line-sockets": "L'unité de base vue de dessous", "line-mounted": "Le boîtier au mur", "line-below": "Le boîtier vu de dessous", "line-display": "L'afficheur et ses boutons"}}
INSTALL = {3: [("line-base", 98)], 4: [("line-mounted", 60)], 5: [("line-circuit", 104)], 6: [("line-sockets", 78), ("line-below", 78)]}; OWNER = {2: [("line-display", 42)]}   # number of the section: its drawings and their width in mm
GUIDES = [("Installation guide", "en", "For the electrician", "line-remote", INSTALL), ("Installation guide FR", "fr", "Pour l'électricien", "line-remote", INSTALL),
          ("Owner guide", "en", "For the people in the house", "line-mounted", OWNER), ("Owner guide FR", "fr", "Pour les propriétaires", "line-mounted", OWNER)]
LINES = json.load(open(HERE+"/images/lines.json"))
def picture(name, lang): return name+"-fr" if lang == "fr" and os.path.exists(f"{HERE}/images/{name}-fr.png") else name  # with the display in French
def drawing(name, lang, mm):
    """A line drawing with its labels, and the key below it"""
    w, h = LINES[name]["size"]; at = LINES[name]["at"]; u = w/mm; key = KEYS[lang][name]; box = lambda k: (max(7.2, 2.1*len(k)+3.2)*u, 5.6*u); spots = SPOTS[name]
    x0 = min([0]+[x*w-box(k)[0]/2 for k, (x, y) in spots.items()])-u; x1 = max([w]+[x*w+box(k)[0]/2 for k, (x, y) in spots.items()])+u; y0 = min([0]+[y*h-box(k)[1]/2 for k, (x, y) in spots.items()])-u; y1 = max([h]+[y*h+box(k)[1]/2 for k, (x, y) in spots.items()])+u; t = ""
    for k, (x, y) in spots.items():
        x, y, a, b, (p, q) = x*w, y*h, at[k][0]*w, at[k][1]*h, box(k)
        t += f'<path d="M{x:.0f} {y:.0f}L{a:.0f} {b:.0f}" stroke="#fff" stroke-width="{1.1*u:.1f}"/><path d="M{x:.0f} {y:.0f}L{a:.0f} {b:.0f}" stroke="#17191a" stroke-width="{.3*u:.1f}"/><circle cx="{a:.0f}" cy="{b:.0f}" r="{.8*u:.1f}" fill="#17191a" stroke="#fff" stroke-width="{.25*u:.1f}"/><rect x="{x-p/2:.0f}" y="{y-q/2:.0f}" width="{p:.0f}" height="{q:.0f}" fill="#fff" stroke="#17191a" stroke-width="{.35*u:.1f}"/><text x="{x:.0f}" y="{y+1.15*u:.0f}" font-size="{3.3*u:.1f}" font-weight="700" text-anchor="middle" fill="#17191a">{k}</text>'
    return f'<figure class="line"><svg viewBox="{x0:.0f} {y0:.0f} {x1-x0:.0f} {y1-y0:.0f}" style="width:{(x1-x0)/u:.1f}mm"><image href="images/{picture(name, lang)}.png" width="{w}" height="{h}"/>{t}</svg><figcaption><b>{CAPTION[lang][name]}</b><span>'+"".join(f"<i><b>{k}</b> {v}</i>" for k, v in key.items())+"</span></figcaption></figure>"
CSS = """@page{size:Letter;margin:19mm 19mm 20mm;@bottom-left{content:"TITLE";font:8.5pt Helvetica,Arial,sans-serif;color:#4d5458}@bottom-right{content:counter(page);font:bold 9.5pt Helvetica,Arial,sans-serif;color:#17191a}}
@page cover{margin:0;@bottom-left{content:none}@bottom-right{content:none}}@page wide{size:Letter landscape;margin:12mm 12mm 14mm}
*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}body{margin:0;font:10.5pt/1.5 "Helvetica Neue",Helvetica,Arial,sans-serif;color:#17191a}a{color:inherit}
.cover{page:cover;height:11in;background:#ffc915;padding:20mm 19mm 16mm;display:flex;flex-direction:column;break-after:page;overflow:hidden}.cover small{font-size:12pt;font-weight:600}.cover h1{font-size:43pt;line-height:1;letter-spacing:-.03em;margin:5mm 0 4mm}.cover p{font-size:15pt;margin:0}
.cover .pic{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;margin:8mm 0}.cover .pic img{max-width:100%;max-height:100%}.cover .draft{font-size:10.5pt;border-top:.6mm solid #17191a;padding-top:3mm}
.toc{break-after:page}.toc h2{margin-top:0}.toc a{display:flex;gap:4mm;align-items:baseline;text-decoration:none;padding:2.1mm 0;border-bottom:.2mm solid #d5d8d6;font-size:12pt}.toc a i{font-style:normal;font-weight:700;width:7mm}.toc a span{flex:1}.toc a b{font-variant-numeric:tabular-nums}.toc .sub{font-size:10.5pt;padding:1.3mm 0 1.3mm 11mm;color:#4d5458}
h2{font-size:20pt;line-height:1.15;letter-spacing:-.015em;margin:9mm 0 4mm;padding-top:3mm;border-top:.9mm solid #17191a;break-after:avoid}h2 i{font-style:normal;background:#ffc915;padding:0 2.2mm;margin-right:3mm}h3{font-size:13pt;margin:7mm 0 2mm;break-after:avoid}p{margin:0 0 3mm;orphans:3;widows:3}.lead{break-after:avoid}main>h2:first-child{margin-top:0}
ul{margin:0 0 4mm;padding:0;list-style:none}ul li{position:relative;padding:0 0 1.8mm 5.5mm;break-inside:avoid}ul li:before{content:"";position:absolute;left:0;top:1.35mm;width:2.5mm;height:2.5mm;background:#ffc915;border:.25mm solid #17191a}
ol{margin:0 0 4mm;padding:0;list-style:none;counter-reset:s}ol li{counter-increment:s;position:relative;padding:2.3mm 0 2.3mm 11mm;border-bottom:.2mm solid #d5d8d6;break-inside:avoid;min-height:10mm}ol li:before{content:counter(s);position:absolute;left:0;top:2mm;width:6.6mm;height:6.6mm;line-height:6.6mm;text-align:center;font-weight:700;font-size:10pt;background:#17191a;color:#fff}
.tick ol li{padding-right:11mm}.tick ol li:after{content:"";position:absolute;right:0;top:2.6mm;width:5mm;height:5mm;border:.35mm solid #17191a}
table{border-collapse:collapse;width:100%;margin:2mm 0 5mm;font-size:10pt;line-height:1.4;break-inside:avoid}th{background:#17191a;color:#fff;text-align:left;padding:1.8mm 3mm}td{padding:1.9mm 3mm;border-bottom:.2mm solid #b9bfbc;vertical-align:top}td:first-child{width:36%}tr:nth-child(even) td{background:#f4f5f3}.owner{font-size:10pt;line-height:1.42}.owner td{padding:1.3mm 3mm}.owner table{font-size:9.6pt}.owner h2{margin-top:5.5mm;margin-bottom:3mm}.owner th{padding:1.3mm 3mm}.owner td:first-child strong{display:inline-block;font:700 9.5pt Menlo,monospace;background:#d5dcd6;padding:.2mm 1.6mm;margin:.3mm 0}
code{font:9.5pt Menlo,monospace}.warn{border:.7mm solid #d98200;border-left-width:3.2mm;background:#fff8e6;padding:3.2mm 4.5mm;margin:4mm 0 5mm;break-inside:avoid}.warn p{margin:0}
figure{margin:3mm 0 5mm;break-inside:avoid}figure img{display:block;width:100%}figcaption{font-size:9pt;color:#4d5458;margin-top:1.5mm}.lines{display:flex;justify-content:space-evenly;align-items:flex-end;gap:6mm;margin:3mm 0 6mm;break-inside:avoid}figure.line{margin:0;display:flex;flex-direction:column;align-items:center}figure.line svg{display:block;max-width:100%}
figure.line figcaption{color:#17191a;margin-top:3mm;border-top:.2mm solid #17191a;padding-top:1.5mm;width:100%}figure.line figcaption>b{display:block;margin-bottom:.8mm}figure.line figcaption span{display:flex;flex-wrap:wrap;gap:.3mm 5mm}figure.line i{font-style:normal;white-space:nowrap}
.draw{page:wide;break-before:page}.draw p{font-size:11pt;font-weight:700;margin:0 0 2.5mm}.draw img{display:block;max-width:100%;max-height:174mm;margin:0 auto}"""

def marked(s): return subprocess.run(["node", "-e", f"const {{marked}}=require({LIB+'/node_modules/marked'!r});let s='';process.stdin.on('data',d=>s+=d).on('end',()=>process.stdout.write(marked.parse(s,{{gfm:true}})))"], input=s, capture_output=True, text=True, check=True).stdout

def page(name, lang, who, cover, figures, found):
    w = WORDS[lang]; inst = name in PAPER; draw = DRAW[lang] if inst else []; src = open(f"{HERE}/{name}.md").read()
    title = re.match(r"# (.+)", src)[1]; draft = re.search(r"^> \*\*(?:Draft|Version préliminaire)\.\*\* .+$", src, re.M)[0]; src = src[src.index("\n## "):]
    if inst: src = src[:src.index(f"\n## {w['drawings']}\n")]  # the drawings get pages of their own, turned sideways
    at = lambda k: found.get(k, 0)
    for a, b in PAPER.get(name, []):
        assert src.count(a) == 1, f"{name}: text changed: {a}"; src = src.replace(a, b.format(*[at(f"d{i}") for i in range(len(draw))]))
    h = marked(src); assert "Remote%20unit" not in h, f"{name}: a link that does not work on paper"
    h = re.sub(r'href="([^":#]+)\.md"', lambda m: f'href="{SITE}{m[1]}.pdf"', h); heads = []
    def head(m): heads.append(m[1]); return f'<h2 id="s{len(heads)}"><i>{len(heads)}</i>{m[1]}</h2>'
    h = re.sub(r"<h2>(.*?)</h2>", head, h); h = re.sub(r"<blockquote>(.*?)</blockquote>", r'<div class="warn">\1</div>', h, flags=re.S)
    h = re.sub(r'<p><img src="([^"]+)" alt="([^"]*)"></p>', r'<figure><img src="\1" alt="\2"></figure>', h); h = re.sub(r"<p>((?:(?!</p>).)*:)</p>", r'<p class="lead">\1</p>', h)
    for n, row in figures.items():
        h, k = re.subn(rf'(<h2 id="s{n}">.*?</h2>\s*(?:<p>.*?</p>)?)', lambda m: m[1]+'<div class="lines">'+"".join(drawing(p, lang, mm) for p, mm in row)+"</div>", h, count=1, flags=re.S); assert k, (name, n)
    h = re.sub(r'<p>((?:(?!</p>).)*)</p>(?=\s*<(?:table|ol|div class="lines"))', r'<p class="lead">\1</p>', h, flags=re.S)
    toc = "".join(f'<a href="#s{i}"><i>{i}</i><span>{t}</span><b>{at(f"s{i}")}</b></a>' for i, t in enumerate(heads, 1))
    if draw: toc += f'<a href="#d0"><i></i><span>{w["drawings"]}</span><b></b></a>'+"".join(f'<a class="sub" href="#d{i}"><span>{t}</span><b>{at(f"d{i}")}</b></a>' for i, (_, t) in enumerate(draw))
    back = "".join(f'<div class="draw" id="d{i}"><p>{w["drawings"][:-1]} {i+1}. {t}</p><img src="images/{f}.svg" alt=""></div>' for i, (f, t) in enumerate(draw))
    marks = {**{f"s{i}": f"{i} {html.unescape(re.sub('<.*?>', '', t))}" for i, t in enumerate(heads, 1)}, **{f"d{i}": f"{w['drawings'][:-1]} {i+1}. {t}" for i, (_, t) in enumerate(draw)}}
    return f"""<!doctype html><html lang="{lang}"><meta charset="utf-8"><base href="file://{HERE}/"><title>{title}</title><style>{CSS.replace("TITLE", f"LMS · {title}")}</style>
<div class="cover"><small>{w["system"]}</small><h1>{title}</h1><p>{who}</p><div class="pic"><img src="images/{picture(cover, lang)}.png" alt=""></div><div class="draft">{re.sub("</?p>", "", marked(draft[2:]))}</div></div>
<div class="toc"><h2>{w["contents"]}</h2>{toc}</div><main class="{"tick" if inst else "owner"}">{h}</main>{back}</html>""", marks

def make(g):
    name = g[0]; out = f"{HERE}/{name}.pdf"; found = {}
    with tempfile.TemporaryDirectory() as d:
        for turn in range(3):  # the first turn finds the pages, the second prints them, the third checks that nothing moved
            t, marks = page(*g, found); open(d+"/g.html", "w").write(t.replace(f'<base href="file://{HERE}/">', "").replace('="images/', f'="file://{HERE}/images/'))
            subprocess.run([CHROME, "--headless", "--disable-gpu", "--allow-file-access-from-files", f"--user-data-dir={d}/c", "--no-pdf-header-footer", f"--print-to-pdf={d}/g.pdf", f"file://{d}/g.html"], check=True, capture_output=True)
            pages = [re.sub(r"[\s’']+", " ", p) for p in subprocess.run(["pdftotext", "-layout", d+"/g.pdf", "-"], capture_output=True, text=True, check=True).stdout.split("\f")]
            new = {k: next((i for i, p in enumerate(pages, 1) if i > 2 and re.sub(r"[\s’']+", " ", v) in p), 0) for k, v in marks.items()}; assert all(new.values()), (name, new)
            if new == found: break
            found = new
        else: raise SystemExit(f"{name}: page numbers do not settle")
        os.replace(d+"/g.pdf", out) if os.stat(d).st_dev == os.stat(HERE).st_dev else open(out, "wb").write(open(d+"/g.pdf", "rb").read())
    return f"{name}.pdf, {len(pages)-1} pages, {os.path.getsize(out)/1e6:.1f} MB"

if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex: print("\n".join(ex.map(make, GUIDES)))
