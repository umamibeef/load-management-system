#!/usr/bin/env python3
"""Checks every box in box-3d.html for parts or wires that run into each other. Run: python3 check_fit.py
Chrome lays out each box, then Blender compares the shapes. Things that are meant to touch, such as a wire and its terminal, are skipped. Low-voltage wires may touch each other."""
import html, json, math, os, re, subprocess, sys
VERSIONS = {"neutral": 225.6, "240": 225.6, "120": 225.6, "two240": 319, "two120": 319, "mixed": 319, "four240": 492.5, "four120": 492.5, "four": 492.5}
if "bpy" not in sys.modules and "--" not in sys.argv:
    import tempfile
    here = os.path.dirname(os.path.abspath(__file__)); chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; blender = "/Applications/Blender.app/Contents/MacOS/Blender"
    def run(v, d):
        f = f"{d}/{v}.html"
        with open(f, "w") as o: subprocess.run([chrome, "--headless", "--use-angle=metal", "--allow-file-access-from-files", f"--user-data-dir={d}/{v}", "--virtual-time-budget=8000", "--dump-dom", f"file://{here}/box-3d.html#v={v}&dump=1&on=door"], stdout=o, stderr=subprocess.DEVNULL, check=True)
        r = subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", v, f], capture_output=True, text=True); hits = [l for l in r.stdout.splitlines() if l.startswith("HIT")]
        if r.returncode or "CHECKED" not in r.stdout: return v, ["check did not run: " + r.stderr[-300:]]
        return v, hits
    from concurrent.futures import ThreadPoolExecutor
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(5) as ex: R = list(ex.map(lambda v: run(v, d), VERSIONS))
    for v, h in R: print(f"{v}: {'clear' if not h else ''}"); [print("  " + l) for l in h]
    sys.exit(any(h for _, h in R))
v_, f = sys.argv[-2:]; HH = VERSIONS[v_]
from mathutils.bvhtree import BVHTree
from mathutils import Vector
s=open(f,errors='replace').read(); i=s.index('['); D=json.JSONDecoder().raw_decode(html.unescape(s[s.index('<body'):][s[s.index('<body'):].index('>')+1:].lstrip()))[0]
G={}
for name,inst,p,ix,ends in D:
    if not name: name='(unnamed)'
    V=[p[k:k+3] for k in range(0,len(p),3)]; ix=ix or list(range(len(V))); F=[ix[k:k+3] for k in range(0,len(ix),3)]
    if ends: key='WIRE '+name[:38]+' @%d,%d'%(ends[0][0],ends[0][1])
    elif inst: key=inst+' '+name[:30]
    elif re.match('Controller$|Switching module.*board$',name): key=name.split(':')[0]
    else:
        key=name[:34]+' #%d'%len(G) if not re.match('DIN rail,',name) else name[:20]
    g=G.setdefault(key,[[],[],ends,name]); o=len(g[0]); g[0].extend(V); g[1].extend([[a+o for a in t] for t in F])
K=list(G); T={}
for k in K:
    v,t,*_=G[k]; T[k]=(BVHTree.FromPolygons(v,t,epsilon=0.0),[min(q[i] for q in v) for i in range(3)],[max(q[i] for q in v) for i in range(3)])
def skip(a,b):
    A,B=G[a][3],G[b][3]; j=A+'|'+B
    if re.search('Clear door|display|Button \(',A) and re.search('Clear door|display|Button \(',B): return 1
    P=lambda x,y:(re.search(x,A) and re.search(y,B)) or (re.search(x,B) and re.search(y,A))
    if P('^Box',r'gland|cable|socket|plug|^\d+\. '): return 1
    if P('gland|Original','gland|Original|^\\d+\\. |M12'): return 1
    if P('Trunk','Trunk|^13'): return 1
    if P('unnamed','.*'): return 1
    if P('Nylon','Clear cover|Steel back'): return 1
    if P('push-on','^\\d+\\. |^Contactor'): return 1
    if P('Wiring duct','Wiring duct|Partition'): return 1
    if P('^Switching module|^Controller','^Switching module|^Controller|^Bus|^(9|1\\d)\\. |^DIN rail') or P(' plug: ','^Controller|^(9|1\\d)\\. ') or P('^Bus','^DIN rail|^End bracket'): return 1   # a board inside its case, wires in their terminals, plugs in their sockets
    if P('^Box','Clear door') or P('Partition|Wiring duct|Grommet',r'^(9|1\d)\. ') or P('^DIN rail,','file|Override|relay|KN-P4') or P('^Feedback','^Contactor'): return 1
    lo=r'^(9|1\d)\. '; hv=r'^[123]\. '
    if re.search(lo,A) and re.search(lo,B): return 1
    if P('^Steel back','^Ground terminal|^Box|^Voltage sensor'): return 1  # touching faces; the clamp foot is drawn open in the maker's file; the plate rests on the box
    return 0
from collections import defaultdict
R=[]
for i,a in enumerate(K):
    for b in K[i+1:]:
        ta,tb=T[a],T[b]
        if any(ta[1][c]>tb[2][c] or tb[1][c]>ta[2][c] for c in range(3)) or skip(a,b): continue
        if not (G[a][2] or G[b][2]) and min(min(ta[2][c],tb[2][c])-max(ta[1][c],tb[1][c]) for c in range(3))<.35: continue
        o=ta[0].overlap(tb[0])
        if not o: continue
        w=a if G[a][2] else b if G[b][2] else None; pts=[]
        for x,y in o:
            q=[Vector(G[a][0][n]) for n in G[a][1][x]] if (w==a or not w) else [Vector(G[b][0][n]) for n in G[b][1][y]]
            c=(q[0]+q[1]+q[2])/3
            if w and not (G[a][2] and G[b][2]):
                if min((c-Vector(e)).length for e in G[w][2])<17: continue
            if re.search(r'^[123]\. ',G[a][3]) and re.search(r'^[123]\. ',G[b][3]) and not 24<c[1]<HH-24: continue
            pts.append(c)
        if pts:
            lo=[min(p[c] for p in pts) for c in range(3)]; hi=[max(p[c] for p in pts) for c in range(3)]; R.append((a,b,lo,hi,len(pts)))
for a,b,lo,hi,n in R: print('HIT',a,'|',b,'| x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f'%(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]),n)
print('CHECKED', len(K), 'things')
