#!/usr/bin/env python3
"""Makes the web pages of the PRD, both design documents and both guides, and checks the links of the whole site. Run: python3 make_html.py
To get pages with their pictures inside, one file each to send to someone: python3 make_html.py <folder>
The .md files are the originals. The front page is ../index.html. Needs Node (it downloads the marked and mermaid packages the first time), Chrome and macOS's sips."""
import base64, hashlib, html, os, re, struct, subprocess, sys, tempfile, urllib.parse
ROOT = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.expanduser("~/.cache/lms-docs"); CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DOCS = ("LMS PRD.md", "Remote unit design.md", "Switching module design.md", "Installation guide.md", "Owner guide.md", "My SolarEdge.md")
CSS = """:root{--ink:#1f2933;--soft:#5b6770;--line:#d9e0e4;--bg:#fff;--tint:#f4f7f8;--link:#0b6a8f}@media(prefers-color-scheme:dark){:root{--ink:#e3e8eb;--soft:#a3b0b8;--line:#37434b;--bg:#161c20;--tint:#1f272c;--link:#6cc3e6}}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 -apple-system,'Segoe UI',Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg)}a{color:var(--link)}
nav{position:fixed;inset:0 auto 0 0;width:290px;overflow:auto;padding:22px 18px;background:var(--tint);border-right:1px solid var(--line);font-size:14px;line-height:1.35}nav a{display:block;padding:4px 6px;color:var(--ink);text-decoration:none;border-radius:4px}nav a:hover{background:var(--line)}nav .h3{padding-left:20px;color:var(--soft)}nav .doc{color:var(--link)}nav .h2:first-of-type,nav .doc+.h2{margin-top:14px}
main{margin-left:290px;padding:30px 44px 90px;max-width:1240px}h1{font-size:30px;line-height:1.2}h2{margin-top:46px;padding-top:14px;border-top:1px solid var(--line);font-size:24px}h3{margin-top:30px;font-size:19px}h1,h2,h3,h4{scroll-margin-top:12px}
.t{overflow-x:auto;margin:16px 0}table{border-collapse:collapse;font-size:14.5px;line-height:1.45}th,td{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}th{background:var(--tint)}img,svg{max-width:100%;height:auto;background:#fff;border-radius:4px}img{cursor:zoom-in}li{margin:5px 0}li:has(>input){list-style:none;margin-left:-22px}code{background:var(--tint);padding:1px 5px;border-radius:4px;font-size:.92em}
dialog{border:0;padding:0;max-width:none;max-height:none;width:100vw;height:100vh;overflow:auto;background:#fff}dialog img{max-width:none;cursor:zoom-out}
@media(max-width:900px){nav{position:static;width:auto;max-height:44vh;border-right:0;border-bottom:1px solid var(--line)}main{margin:0;padding:18px}}@media print{nav{display:none}main{margin:0;max-width:none}img,tr{break-inside:avoid}}"""
if not os.path.exists(LIB+"/node_modules/mermaid"):
    os.makedirs(LIB, exist_ok=True); subprocess.run(["npm", "i", "--prefix", LIB, "--ignore-scripts", "--no-audit", "--no-fund", "marked@15", "mermaid@11"], check=True)

ICON = """<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23ffc915'/%3E%3Cpath d='M18 3 7 18h7l-2 11 12-16h-7z' fill='%2317191a'/%3E%3C/svg%3E">"""
INLINE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else None
SITE = (("../index.html", "LMS"), ("../firmware/simulator.html", "Try the display"), ("../drawings/box-3d.html", "The box in 3D"), ("../drawings/base-3d.html", "The base unit in 3D"), ("../sim/report.html", "Circuit simulations"))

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
    return f'src="{urllib.parse.quote(path)}" loading="lazy"' + (f' width="{size[0]}" height="{size[1]}"' if size else "")

for doc in DOCS:
    os.chdir(os.path.join(ROOT, os.path.dirname(doc))); name = os.path.basename(doc)
    h = subprocess.run(["node", "-e", f"const {{marked}}=require({LIB+'/node_modules/marked'!r});let s='';process.stdin.on('data',d=>s+=d).on('end',()=>process.stdout.write(marked.parse(s,{{gfm:true}})))"], input=open(name).read(), capture_output=True, text=True, check=True).stdout
    h = re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>', lambda m: diagram(html.unescape(m[1])), h, flags=re.S)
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
    links = "".join(f'<a class="doc" href="{urllib.parse.quote(os.path.relpath(os.path.join(ROOT, o), os.getcwd())[:-3])}.html">Open {html.escape(os.path.basename(o)[:-3])}</a>' for o in DOCS if o != doc)
    if not INLINE: links = "".join(f'<a class="doc" href="{a}">{t}</a>' for a, t in SITE[:1]) + links + "".join(f'<a class="doc" href="{a}">{t}</a>' for a, t in SITE[1:])
    out = os.path.join(INLINE or "", name[:-3]+".html"); open(out, "w").write(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{name[:-3]}</title>{ICON}<style>{CSS}</style><nav>{links}{"".join(toc)}</nav><main>{h}</main><dialog></dialog><script>const d=document.querySelector("dialog");document.querySelectorAll("main img").forEach(i=>i.onclick=()=>{{d.replaceChildren(i.cloneNode());d.showModal()}});d.onclick=()=>d.close()</script></html>')
    print(out, round(os.path.getsize(out)/1e6, 1), "MB,", len(toc), "headings")

if not INLINE:  # every link between the pages must lead to a file, spelled the same: GitHub tells capitals apart
    os.chdir(os.path.dirname(ROOT)); kept = set(subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True).stdout.split("\0")); bad = 0
    for page in ["index.html", "README.md"]+[f"docs/{d[:-3]}.html" for d in DOCS]:
        t = open(page).read()
        for a in re.findall(r'\]\(([^)\s]+)\)' if page.endswith(".md") else r'(?:href|src)="([^"$]+)"', t):
            p = urllib.parse.unquote(a.split("#")[0])
            if p and not re.match(r"[a-z]+:", a) and os.path.normpath(os.path.join(os.path.dirname(page), p)) not in kept: bad += 1; print("broken link in", page, a)
    print("site links:", "all good" if not bad else f"{bad} broken"); sys.exit(bad > 0)
