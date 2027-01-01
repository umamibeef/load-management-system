#!/usr/bin/env python3
"""Makes the web pages of the PRD, both design documents and the guides in English and French, and checks the links of the whole site. Run: python3 make_html.py
To get pages with their pictures inside, one file each to send to someone: python3 make_html.py <folder>
The .md files are the originals. The front page is ../index.html. Needs Node (it downloads the marked and mermaid packages the first time), Chrome and macOS's sips."""
import base64, hashlib, html, os, re, struct, subprocess, sys, tempfile, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import make_guides
ROOT = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.expanduser("~/.cache/lms-docs"); CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DOCS = ("LMS PRD.md", "Remote unit design.md", "Switching module design.md", "Installation guide.md", "Installation guide FR.md", "Owner guide.md", "Owner guide FR.md", "My SolarEdge.md")
FR = {"Installation guide FR.md": "Guide d'installation", "Owner guide FR.md": "Guide du propriétaire"}  # the French pages, with their titles
CSS = """:root{--ink:#17191a;--soft:#4d5458;--line:#d5d8d6;--bg:#fff;--tint:#f4f5f4;--link:#0b5f82;--here:#ffc915;--on:#17191a}@media(prefers-color-scheme:dark){:root{--ink:#e6e8e7;--soft:#a5abae;--line:#3a3f42;--bg:#17191a;--tint:#212425;--link:#6cc3e6}}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 "Helvetica Neue",Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg)}a{color:var(--link);text-underline-offset:3px;text-decoration-thickness:1px}
.page{display:grid;grid-template-columns:280px minmax(0,1fr)}.side{position:sticky;top:0;height:100vh;overflow:auto;padding:22px 16px 40px;background:var(--tint);border-right:1px solid var(--line);font-size:14.5px;line-height:1.35}
.side summary{display:none}.side h4{font-size:12.5px;font-weight:600;color:var(--soft);margin:22px 0 4px;padding:0 10px}.side h4:first-of-type{margin-top:0}.side a{display:block;padding:6px 10px;color:inherit;text-decoration:none}.side a:hover{text-decoration:underline}
.side .here{background:var(--here);color:var(--on);font-weight:600}.side .in{border-left:2px solid var(--line);margin:4px 0 10px 10px}.side .in a{padding:3px 10px;font-size:13.5px}.side .in .h3{padding-left:22px;color:var(--soft)}
main{padding:34px clamp(18px,4vw,56px) 90px;max-width:1160px}h1{font-size:clamp(32px,4vw,44px);line-height:1.06;letter-spacing:-.02em;margin:0 0 20px}h2{margin:52px 0 12px;font-size:26px;line-height:1.15;letter-spacing:-.01em}h3{margin:32px 0 8px;font-size:19px;line-height:1.25}h1,h2,h3,h4{scroll-margin-top:16px}main>p,main>ul,main>ol,main>blockquote{max-width:76ch}main>p:has(img){max-width:none}
.top{display:flex;flex-wrap:wrap;gap:8px 20px;margin:-6px 0 24px}blockquote{margin:18px 0;padding:12px 16px;background:var(--tint);border-left:4px solid var(--here)}blockquote p{margin:0}
.t{overflow-x:auto;margin:16px 0}table{border-collapse:collapse;font-size:14.5px;line-height:1.45}th,td{border-bottom:1px solid var(--line);padding:9px 16px 9px 0;text-align:left;vertical-align:top}th{border-bottom:2px solid var(--ink)}img,svg{max-width:100%;height:auto;background:#fff}img{cursor:zoom-in}li{margin:6px 0}li:has(>input){list-style:none;margin-left:-22px}code{background:var(--tint);padding:1px 5px;font-size:.92em}pre{background:var(--tint);padding:14px 16px;overflow-x:auto;line-height:1.45}pre code{padding:0}
.lines{display:flex;flex-wrap:wrap;gap:28px 40px;align-items:flex-end;margin:22px 0 26px}figure.line{margin:0;max-width:100%}figure.line svg{display:block;max-width:100%;height:auto;padding:10px}figcaption{font-size:14px;line-height:1.5;margin-top:10px;max-width:640px}figcaption>b{display:block}figcaption span{display:flex;flex-wrap:wrap;gap:0 18px}figcaption i{font-style:normal}
dialog{border:0;padding:0;max-width:none;max-height:none;width:100vw;height:100vh;overflow:auto;background:#fff}dialog img{max-width:none;cursor:zoom-out}
@media(max-width:900px){.page{display:block}.side{position:static;height:auto;border-right:0;border-bottom:1px solid var(--line);padding:0 18px}.side summary{display:block;padding:14px 0;font-weight:600;cursor:pointer}.side details[open]{padding-bottom:18px}}@media print{.bar,.side{display:none}.page{display:block}main{max-width:none}img,tr{break-inside:avoid}}"""
# The bar at the top of every page of the site. The page that is open stays in it, marked
BAR = """.bar{display:flex;flex-wrap:wrap;align-items:center;gap:0 4px;min-height:48px;padding:0 max(10px,calc(5vw - 14px));background:#17191a;color:#fff;font:15px/1.2 "Helvetica Neue",Helvetica,Arial,sans-serif}.bar a{padding:15px 14px;color:#fff;text-decoration:none}.bar a:first-child{font-weight:700;margin-right:auto}.bar a:hover{text-decoration:underline;text-underline-offset:4px}.bar a[aria-current]{background:#ffc915;color:#17191a;font-weight:600}.bar a:focus-visible{outline:3px solid #ffc915;outline-offset:-3px}@media(max-width:620px){.bar{padding:0}.bar a{padding:12px 11px}.bar a:first-child{margin-right:0}}@media print{.bar{display:none}}"""
PLACES = (("index.html", "LMS", "LMS"), ("firmware/simulator.html", "Simulator", "Simulateur"), ("drawings/box-3d.html", "Remote unit in 3D", "Unité distante en 3D"), ("drawings/base-3d.html", "Base unit in 3D", "Unité de base en 3D"), ("index.html#documents", "Documents", "Documents"))

def bar(page, fr=False):  # page: from the top of the repository
    at = os.path.dirname(page) or "."; here = page if any(page == p for p, *_ in PLACES) else "index.html#documents"
    def link(p, en, f):
        file, _, part = p.partition("#"); return f'<a href="{os.path.relpath(file, at) if file != page else ""}{"#"+part if part else "" if file != page else "#"}"{" aria-current=page" if p == here else ""}>{f if fr else en}</a>'
    return f'<!--bar--><style>{BAR}</style><nav class="bar">{"".join(link(*p) for p in PLACES)}</nav><!--/bar-->'

if not os.path.exists(LIB+"/node_modules/mermaid"):
    os.makedirs(LIB, exist_ok=True); subprocess.run(["npm", "i", "--prefix", LIB, "--ignore-scripts", "--no-audit", "--no-fund", "marked@15", "mermaid@11"], check=True)

ICON = """<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23ffc915'/%3E%3Cpath d='M18 3 7 18h7l-2 11 12-16h-7z' fill='%2317191a'/%3E%3C/svg%3E">"""
INLINE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
LISTS = (("Guides", "Guides", ("Installation guide.md", "Installation guide FR.md", "Owner guide.md", "Owner guide FR.md")), ("Design", "Conception", ("LMS PRD.md", "Remote unit design.md", "Switching module design.md", "My SolarEdge.md")))

def side(doc, toc):  # every document, with the headings of the open one under its name
    fr = doc in FR; out = ""
    for en, f, docs in LISTS:
        out += f"<h4>{f if fr else en}</h4>"
        for o in docs:
            t = html.escape(FR.get(o, o[:-3].replace("LMS PRD", "PRD"))); lang = ' lang="fr"' if o in FR and not fr else ' lang="en"' if fr and o not in FR else ""
            out += f'<a class="here" href="#" aria-current="page">{t}</a><div class="in">{toc}</div>' if o == doc else f'<a href="{urllib.parse.quote(o[:-3])}.html"{lang}>{t}</a>'
    if not fr: out += '<h4>Checks</h4><a href="../sim/report.html">Circuit simulations</a>'
    return f'<nav class="side"><details open><summary>{"Documents et sommaire" if fr else "Documents and contents"}</summary>{out}</details></nav>'

def diagram(src):  # kept in the cache, because each one takes seconds to draw
    kept = f"{LIB}/{hashlib.sha256(src.encode()).hexdigest()[:20]}.svg"
    if not os.path.exists(kept):
        svg = draw(src)
        with open(kept, "w") as f: f.write(svg)
    return open(kept).read()

def draw(src):
    with tempfile.TemporaryDirectory() as d:
        open(d+"/m.html", "w").write(f'<meta charset="utf-8"><pre class="mermaid">{html.escape(src)}</pre><script src="file://{LIB}/node_modules/mermaid/dist/mermaid.min.js"></script><script>mermaid.initialize({{startOnLoad:true,state:{{nodeSpacing:90,rankSpacing:60}},theme:"neutral"}})</script>')
        t = subprocess.run([CHROME, "--headless", "--disable-gpu", "--allow-file-access-from-files", f"--user-data-dir={d}/c", "--virtual-time-budget=8000", "--dump-dom", f"file://{d}/m.html"], capture_output=True, text=True).stdout
    return re.search(r"<svg.*?</svg>", t, re.S)[0]

def picture(path):  # JPEG when that is smaller
    if path.endswith(".svg"): return "data:image/svg+xml;base64,"+base64.b64encode(open(path, "rb").read()).decode()
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "82", path, "--out", d+"/p.jpg"], check=True, capture_output=True); p, j = open(path, "rb").read(), open(d+"/p.jpg", "rb").read()
    return "data:image/jpeg;base64,"+base64.b64encode(j).decode() if len(j) < len(p) else "data:image/png;base64,"+base64.b64encode(p).decode()

def image(path):
    if INLINE: return f'src="{picture(path)}"'
    size = struct.unpack(">II", open(path, "rb").read(24)[16:]) if path.endswith(".png") else None
    if path.endswith(".svg"): size = re.search(r'<svg[^>]* width="(\d+)" height="(\d+)"', open(path).read(2000)); size = size and size.groups()
    return f'src="{urllib.parse.quote(path)}" loading="lazy"' + (f' width="{size[0]}" height="{size[1]}"' if size else "")

for doc in DOCS:
    os.chdir(os.path.join(ROOT, os.path.dirname(doc))); name = os.path.basename(doc)
    h = subprocess.run(["node", "-e", f"const {{marked}}=require({LIB+'/node_modules/marked'!r});let s='';process.stdin.on('data',d=>s+=d).on('end',()=>process.stdout.write(marked.parse(s,{{gfm:true}})))"], input=open(name).read(), capture_output=True, text=True, check=True).stdout
    h = re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>', lambda m: diagram(html.unescape(m[1])), h, flags=re.S)
    for guide, lang, _, _, figures in make_guides.GUIDES:  # the line drawings of the PDF, under the same headings
        if guide != name[:-3]: continue
        parts = re.split(r"(?=<h2>)", h)
        for n, row in figures.items(): parts[n] = re.sub(r"(<h2>.*?</h2>\s*(?:<p>.*?</p>)?)", lambda m: m[1]+'<div class="lines">'+"".join(make_guides.drawing(f, lang, mm) for f, mm in row)+"</div>", parts[n], count=1, flags=re.S)
        h = "".join(parts)
        if INLINE: h = re.sub(r'<image href="([^"]+)"', lambda m: f'<image href="{picture(m[1])}"', h)
    toc, used = [], {}
    def head(m):
        plain = re.sub("<.*?>", "", m[2]); k = re.sub(r"[^\w\- ]", "", html.unescape(plain).lower()).replace(" ", "-"); used[k] = used.get(k, -1)+1; k += f"-{used[k]}" if used[k] else ""
        if m[1] in "23": toc.append(f'<a class="h{m[1]}" href="#{k}">{plain}</a>')
        return f'<h{m[1]} id="{k}">{m[2]}</h{m[1]}>'
    h = re.sub(r"<h(\d)>(.*?)</h\1>", head, h, flags=re.S); h = h.replace("<table>", '<div class="t"><table>').replace("</table>", "</table></div>")
    h = re.sub(r'<img src="([^"]+)"', lambda m: "<img "+image(urllib.parse.unquote(m[1])), h); h = re.sub(r'(href="(?!https?:)[^"#]*)\.md\b', r"\1.html", h)
    for a in re.findall(r'href="#([^"]+)"', h):
        if a not in used and a not in re.findall(r'id="([^"]+)"', h): print("broken link in", name, a)
    for a in re.findall(r'href="(?!https?:|#|data:|mailto:)([^"#]+)', h):
        if not os.path.exists(urllib.parse.unquote(a)) and not a.endswith(".html"): print("missing file in", name, a)
    fr = doc in FR; h = h.replace("</h1>", "</h1><p class=\"top\">@</p>", 1); top = []
    other = re.search(r"</p>\s*<p>(<a [^>]*>(?:English|Français)</a>)</p>", h)
    if other: top.append(other[1]); h = h.replace(f"<p>{other[1]}</p>", "", 1)
    if os.path.exists(name[:-3]+".pdf") and not INLINE: top.append(f'<a href="{urllib.parse.quote(name[:-3])}.pdf">{"Version à imprimer (PDF)" if fr else "Print version (PDF)"}</a>')
    h = h.replace('<p class="top">@</p>', f'<p class="top">{"".join(top)}</p>' if top else "", 1)
    nav = f'<nav class="side"><details open><summary>Contents</summary>{"".join(toc)}</details></nav>' if INLINE else side(doc, "".join(toc))
    out = os.path.join(INLINE or "", name[:-3]+".html"); open(out, "w").write(f'<!doctype html><html lang="{"fr" if doc in FR else "en"}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{FR.get(doc, name[:-3])}</title>{ICON}<style>{CSS}</style>{"" if INLINE else bar("docs/"+name[:-3]+".html", fr)}<div class="page">{nav}<main>{h}</main></div><dialog></dialog><script>const d=document.querySelector("dialog");document.querySelectorAll("main img").forEach(i=>i.onclick=()=>{{d.replaceChildren(i.cloneNode());d.showModal()}});d.onclick=()=>d.close();if(innerWidth<=900)document.querySelector(".side details").open=false</script></html>')
    print(out, round(os.path.getsize(out)/1e6, 1), "MB,", len(toc), "headings")

if not INLINE:  # every link between the pages must lead to a file, spelled the same: GitHub tells capitals apart
    os.chdir(os.path.dirname(ROOT))
    for page in ("index.html", "firmware/simulator.html", "drawings/box-3d.html", "drawings/base-3d.html", "sim/report.html"):
        t = open(page, encoding="utf-8").read(); n = re.sub(r"<!--bar-->.*?<!--/bar-->", lambda m: bar(page), t, count=1, flags=re.S); assert "<!--bar-->" in t, page
        if n != t: open(page, "w", encoding="utf-8").write(n)
    kept = set(subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True).stdout.split("\0")); bad = 0
    for page in ["index.html", "README.md", "drawings/box-3d.html", "drawings/base-3d.html", "sim/report.html", "firmware/simulator.html"]+[f"docs/{d[:-3]}.html" for d in DOCS]:
        t = open(page).read()
        for a in re.findall(r'\]\(([^)\s]+)\)' if page.endswith(".md") else r'(?:href|src)="([^"$]+)"', t):
            p = urllib.parse.unquote(a.split("#")[0])
            if p and not re.match(r"[a-z]+:", a) and os.path.normpath(os.path.join(os.path.dirname(page), p)) not in kept: bad += 1; print("broken link in", page, a)
    print("site links:", "all good" if not bad else f"{bad} broken"); sys.exit(bad > 0)
