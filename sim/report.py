#!/usr/bin/env python3
"""Runs every simulation and writes sim/report.html, one page with everything in it (needs ngspice). Takes about 20 seconds."""
import csv, html, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import transistors as T
H = T.HERE; os.makedirs(H+"/results", exist_ok=True)
INK, MUTE, GRID, COL = "var(--ink)", "var(--mute)", "var(--grid)", ("var(--c1)", "var(--c2)", "var(--c3)")

def wave(extra, vec, tran, wd="Vwd wd 0 3.3", vs="Vs s 0 27.5", temp=25):
    with tempfile.TemporaryDirectory() as d:
        p = T.deck(T.parts(), vs, wd, (3.3,)*4, temp, (2700,)*4, 1, f"{extra}\n{tran}\n.control\nrun\nwrdata {d}/w {vec}\n.endc\n.end\n")
        open(d+"/c.cir", "w").write(p); subprocess.run(["ngspice", "-b", d+"/c.cir"], capture_output=True)
        return [tuple(map(float, l.split()[:2])) for l in open(d+"/w.data" if os.path.exists(d+"/w.data") else d+"/w")]

CHARTS = {}
def chart(name, title, series, xr, yr, xt, yt, xl, yl, marks=(), unit=("", "")):
    W, HT, L, R, TP, B = 760, 320, 64, 24, 34, 50
    X = lambda v: L+(v-xr[0])/(xr[1]-xr[0])*(W-L-R); Y = lambda v: HT-B-(v-yr[0])/(yr[1]-yr[0])*(HT-B-TP)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {HT}" font-family="Helvetica,Arial,sans-serif" font-size="13" fill="{MUTE}">']
    for v in yt: o.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{GRID}"/><text x="{L-8}" y="{Y(v)+4:.1f}" text-anchor="end">{v:g}</text>')
    for v in xt: o.append(f'<text x="{X(v):.1f}" y="{HT-B+18}" text-anchor="middle">{v:g}</text>')
    o.append(f'<text x="{(L+W-R)/2}" y="{HT-10}" text-anchor="middle">{xl}</text><text x="{L}" y="{TP-10}">{yl}</text>')
    if len(series) > 1:
        x = W-R-90*len(series)
        for (n, _), c in zip(series, COL): o.append(f'<line x1="{x}" x2="{x+18}" y1="{TP-14}" y2="{TP-14}" stroke="{c}" stroke-width="2"/><text x="{x+24}" y="{TP-10}" fill="{INK}">{n}</text>'); x += 90
    for (n, d), c in zip(series, COL):
        pts = []
        for x, y in d:
            if xr[0] <= x <= xr[1]:
                q = f"{X(x):.1f},{Y(min(max(y, yr[0]), yr[1])):.1f}"
                if not pts or q != pts[-1]: pts.append(q)
        o.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>')
    for x, y, t, a in marks: o.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" text-anchor="{a}" fill="{INK}">{t}</text>')
    o.append(f'<line class="cross" y1="{TP}" y2="{HT-B}" stroke="{MUTE}" stroke-dasharray="3 3" visibility="hidden"/>')
    keep = [[n, [[round(x, 4), round(y, 3)] for i, (x, y) in enumerate(p) if i % max(1, len(p)//600) == 0]] for n, d in series for p in [[q for q in d if xr[0] <= q[0] <= xr[1]]]]
    data = html.escape(json.dumps(dict(s=keep, xr=xr, L=L, R=R, W=W, u=unit)), quote=True)
    CHARTS[name] = f'<figure><figcaption>{title}</figcaption><div class="plot" data-c="{data}">' + "\n".join(o) + '</svg><div class="tip" hidden></div></div></figure>'

def curve(temp):
    out = []
    for r in (.1, 100, 300, 500, 700, 850, 1000, 1150, 1300, 1450, 1600, 1800, 2100, 2700, 4000, 8000, 50000):
        a = T.op(T.parts(), 27.5, 3.3, (3.3,)*4, temp, (r, 2700, 2700, 2700)); out.append((a["v(o1)"], a["i(vm1)"]*1e3))
    return sorted(out)

if __name__ == "__main__":
    ex = ThreadPoolExecutor(5); run = lambda f: subprocess.run([sys.executable, f"{H}/{f}"], capture_output=True, text=True)
    jt, jw = ex.submit(run, "transistors.py"), ex.submit(run, "watchdog.py"); jc = [ex.submit(curve, t) for t in (-40, 25, 85)]
    sh = "Lw x1 y1 0.7u\nRw y1 z1 0.1\nSsh z1 0 c 0 SW\n.model SW SW(VT=0.5 RON=0.1 ROFF=1e9)\nVk c 0 PULSE(0 1 5u 10n 10n 100u 1m)"
    ws = ex.submit(wave, sh, "i(Vm1)", ".tran 2n 11u"); wo = ex.submit(wave, "", "v(o1)", ".tran 0.05u 80u", "Vwd wd 0 PULSE(0 3.3 10u 0.1u 0.1u 30u 1m)")
    chart("current_limit", "The current limit: what an output can deliver", list(zip(("-40 C", "25 C", "85 C"), [j.result() for j in jc])), (0, 28), (0, 25), range(0, 29, 4), range(0, 26, 5), "Output voltage, V (0 is a dead short). Trunk at 28 V.", "Current, mA", ((14, 7.5, "The relay needs about 10 mA", "middle"),), (" V", " mA"))
    chart("short", "A sudden short on one output, 25 C", [("I", [(t*1e6, i*1e3) for t, i in ws.result()])], (4, 10), (0, 600), range(4, 11), range(0, 601, 100), "Time, microseconds. The short happens at 5.", "Current, mA", ((5.2, 500, "Peak lasts about 0.02 microseconds", "start"), (8, 50, "Settles to 19 mA", "middle")), (" us", " mA"))
    chart("switching", "Turning on and off, 25 C", [("V", [(t*1e6, v) for t, v in wo.result()])], (0, 80), (0, 30), range(0, 81, 10), range(0, 31, 5), "Time, microseconds. Watchdog on at 10, off at 40.", "Output voltage, V", (), (" us", " V"))
    t, w = jt.result(), jw.result(); S = list(csv.DictReader(open(H+"/results/steady.csv"))); F = list(csv.DictReader(open(H+"/results/faults.csv")))
    L = [l for l in t.stdout.splitlines()]; npass, nfail = sum("[PASS]" in l for l in L), sum("[FAIL]" in l for l in L)
    if not L or w.stderr: raise SystemExit(t.stderr + w.stderr)
    f = lambda r, k: float(r[k])
    esc = html.escape
    def table(head, rows): return '<div class="scroll"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table></div>"
    def checks(a, b):
        i = next(k for k, l in enumerate(L) if l.startswith(a)); j = next((k for k, l in enumerate(L) if b and l.startswith(b)), len(L)); out = []
        for l in L[i:j]:
            if l.startswith("["): m = l.split("] ", 1)[1].strip(); out.append(('<span class="ok">&#10003; Pass</span>' if "[PASS]" in l else '<span class="bad">&#10007; FAIL</span>', esc(m[0].upper() + m[1:])))
        return table(("Result", "Check"), out)
    P = sorted((r for r in F if f(r, "worst pin current mA") >= .05), key=lambda r: -f(r, "worst pin current mA"))
    state = lambda v: '<b class="on">on</b>' if v > 2 else "off"
    faults = table(("Part", "Fault", "Commanded on", "Command removed", "Heartbeat stopped", "Both removed"), [(r["part"], r["fault"]) + tuple(state(f(r, k)) for k in ("on V", "command off V", "heartbeat stopped V", "both off V")) for r in F])
    corners = table(("Supply, V", "Temp, C", "Gain", "Relay gets, V", "Shorted, mA", "Shorted, W", "Other outputs, V"), [(r["rail V"], r["temp C"], r["gain"], f"{f(r,'relay V'):.2f}", f"{f(r,'short mA'):.1f}", f"{f(r,'short W'):.2f}", f"{f(r,'other outputs V'):.2f}") for r in S])
    good = not nfail and w.returncode == 0
    open(H+"/report.html", "w").write(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Shed box controller: simulation report</title>
<style>
:root {{ color-scheme: light dark; --bg:#f9f9f9; --card:#fff; --ink:#191919; --mute:#666; --grid:#e6e6e6; --c1:#257de0; --c2:#f47230; --c3:#00b894; --ok:#006c10; --bad:#b52a2b }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#0b0b0b; --card:#191919; --ink:#efefef; --mute:#9c9c9c; --grid:#383838; --c1:#338ced; --c2:#e76624; --c3:#00a888; --ok:#0aac23; --bad:#eb6263 }} }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:16px/1.5 Helvetica,Arial,sans-serif }}
main {{ max-width:860px; margin:0 auto; padding:32px 16px 64px }}
h1 {{ font-size:28px; margin:0 0 8px }} h2 {{ font-size:20px; margin:40px 0 8px }} .note {{ color:var(--mute) }}
.sum {{ border-left:4px solid var({'--ok' if good else '--bad'}); background:var(--card); padding:12px 16px; margin:16px 0 }}
table {{ border-collapse:collapse; width:100%; background:var(--card); font-size:14px }} th,td {{ text-align:left; padding:7px 10px; border-bottom:1px solid var(--grid); vertical-align:top }} th {{ color:var(--mute); font-weight:600 }}
.scroll {{ overflow-x:auto; margin:12px 0 }} .ok {{ color:var(--ok); font-weight:600; white-space:nowrap }} .bad,.on {{ color:var(--bad); font-weight:600; white-space:nowrap }}
figure {{ margin:20px 0; background:var(--card); padding:14px }} figcaption {{ font-weight:600; margin-bottom:6px }} .plot {{ position:relative }} svg {{ width:100%; height:auto; display:block }}
.tip {{ position:absolute; top:34px; background:var(--card); border:1px solid var(--grid); padding:6px 9px; font-size:13px; pointer-events:none; white-space:nowrap }}
details {{ margin:12px 0 }} summary {{ cursor:pointer; font-weight:600 }} code {{ font-size:14px }}
</style></head><body><main>
<h1>Shed box controller: simulation report</h1>
<div class="sum"><b>{npass} of {npass+nfail} transistor checks pass, and the watchdog timing is {'within' if w.returncode == 0 else 'OUTSIDE'} its limit.</b><br>Nothing here has been built or measured.</div>
<h2>What was simulated</h2>
{table(("Circuit", "How", "Not covered"), [("Master switch and four outputs", "SPICE (ngspice) with Diodes Inc's models of all three transistors", "The relay is an estimate: 2.7 k, or 9 mA at 24 V. The driver on the parts list is onsemi's MMBT5551, so its model is a close stand-in."), ("CAN light", "SPICE, same models", "The light itself is a generic model"), ("Watchdog timing", "Worst-case arithmetic from TI's data for the same type of chip", "The chip is not simulated, including at power-up")])}
<p><b>Not simulated:</b> the 3.3 V converter, the switchover between trunk and USB power, the inputs, CAN signals, surges, and faults in the watchdog chip or the 3.3 V supply.</p>
<h2>Outputs: on, off and shorted</h2>
{checks('1.', '2.')}
{CHARTS['current_limit']}
<details><summary>All {len(S)} conditions</summary><p class="note">The supply is after the input diode, about 0.5 V below J1. Gain 0.4 is a weak transistor, 1 is typical.</p>{corners}</details>
<h2>Outputs: timing, shorts and power-up</h2>
{checks('2.', '3.')}
{CHARTS['switching']}
{CHARTS['short']}
<p class="note">The short is at the end of about 1 m of wire.</p>
<h2>One failed part at a time</h2>
{checks('3.', '4.')}
<p>Each part of the master switch and of output 1 was failed in every way listed, at the highest trunk voltage and 25 C. An output needs both its command and the heartbeat, so a fault may defeat one of them but never both. When a fault does hold a switch on, the matching sense pin reads about 2.4 V instead of 0, so the firmware can report it.</p>
<details><summary>All {len(F)} faults</summary><p class="note">Rsense1 to Dled1 are the parts of output 1. The last three columns should be off. Where one of the first two of them says "on", the other switch has to do the job.</p>{faults}</details>
<h2>Protecting the processor pins</h2>
<p>The processor reads each output, and the master rail, through a 100 k and 10 k divider. If a 100 k resistor shorted, about 27 V would reach the processor. A 10 k resistor in series with each of the five pins (R93 to R97) limits that. In these runs each pin clamps to 3.3 V through a generic diode, standing in for the processor's own protection.</p>
{table(("Fault", "Highest pin current, mA"), [(f"{r['part']} {r['fault']}", f"{f(r, 'worst pin current mA'):.2f}") for r in P])}
<p class="note">Every other fault puts less than 0.05 mA into a pin.</p>
<h2>Watchdog timing</h2>
<ul>{"".join("<li>" + esc(l[0].upper() + l[1:]) + "</li>" for l in w.stdout.strip().splitlines())}</ul>
<h2>CAN light</h2>
{checks('4.', None)}
<h2>Still to measure on a real board</h2>
<ul><li>Watchdog cut-off time, with the heartbeat stuck high and stuck low</li><li>Outputs during power-up, reset and programming</li><li>Shorted output: current, temperature and recovery</li><li>The real relay's current and drop-out voltage</li></ul>
<p class="note">Written by <code>python3 sim/report.py</code>, which runs every simulation again. Raw numbers are in <code>sim/results</code>, the transistor models in <code>sim/models</code>.</p>
</main><script>
document.querySelectorAll(".plot").forEach(p => {{
  const c = JSON.parse(p.dataset.c), svg = p.querySelector("svg"), line = p.querySelector(".cross"), tip = p.querySelector(".tip");
  p.addEventListener("pointermove", e => {{
    const b = svg.getBoundingClientRect(), k = c.W / b.width, px = Math.min(Math.max((e.clientX - b.left) * k, c.L), c.W - c.R), x = c.xr[0] + (px - c.L) / (c.W - c.L - c.R) * (c.xr[1] - c.xr[0]);
    line.setAttribute("x1", px); line.setAttribute("x2", px); line.setAttribute("visibility", "visible");
    const at = d => {{ for (let i = 1; i < d.length; i++) if (d[i][0] >= x) {{ const [a, b] = [d[i-1], d[i]], t = b[0] > a[0] ? (x - a[0]) / (b[0] - a[0]) : 0; return x < a[0] ? null : a[1] + t * (b[1] - a[1]); }} return null; }};
    const rows = c.s.map(([n, d]) => [n, at(d)]).filter(r => r[1] !== null);
    tip.innerHTML = "<b>" + x.toFixed(2) + c.u[0] + "</b>" + rows.map(([n, v]) => "<br>" + (c.s.length > 1 ? n + ": " : "") + v.toFixed(1) + c.u[1]).join("");
    tip.hidden = false; const left = px / k + 12; tip.style.left = (left + tip.offsetWidth > b.width ? px / k - tip.offsetWidth - 12 : left) + "px";
  }});
  p.addEventListener("pointerleave", () => {{ tip.hidden = true; line.setAttribute("visibility", "hidden"); }});
}});
</script></body></html>
""")
    print(npass, "pass", nfail, "fail"); raise SystemExit(bool(nfail or w.returncode))
