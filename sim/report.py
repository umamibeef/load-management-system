#!/usr/bin/env python3
"""Runs every simulation and writes sim/report.html, one page with everything in it (needs ngspice). Takes about a minute."""
import csv, html, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import transistors as T
H = T.HERE; os.makedirs(H+"/results", exist_ok=True)
INK, MUTE, GRID, COL = "var(--ink)", "var(--mute)", "var(--grid)", ("var(--c1)", "var(--c2)", "var(--c3)")

def wave(extra, vec, tran, wd="Vwd wd 0 3.3", vs="Vs s 0 27.5", temp=25):
    with tempfile.TemporaryDirectory() as d:
        p = T.deck(T.parts(), vs, wd, ("on",)*4, temp, (2700,)*4, 1, f"{extra}\n{tran}\n.control\nrun\nwrdata {d}/w {vec}\n.endc\n.end\n")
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
        a = T.op(T.parts(), 27.5, 3.3, ("on",)*4, temp, (r, 2700, 2700, 2700)); out.append((a["v(o1)"], a["i(vm1)"]*1e3))
    return sorted(out)

if __name__ == "__main__":
    ex = ThreadPoolExecutor(6); run = lambda f: subprocess.run([sys.executable, f"{H}/{f}"], capture_output=True, text=True)
    jt, jw = ex.submit(run, "transistors.py"), ex.submit(run, "watchdog.py"); jf = ex.submit(run, "supply_fault.py"); jm, jx = ex.submit(run, "metering_input.py"), ex.submit(run, "miswired_channel.py"); jn, jo, js = ex.submit(run, "chain.py"), ex.submit(run, "chain_output.py"), ex.submit(run, "can_star.py"); jc = [ex.submit(curve, t) for t in (-40, 25, 85)]
    sh = "Lw x1 y1 0.7u\nRw y1 z1 0.1\nSsh z1 0 c 0 SW\n.model SW SW(VT=0.5 RON=0.1 ROFF=1e9)\nVk c 0 PULSE(0 1 5u 10n 10n 100u 1m)"
    ws = ex.submit(wave, sh, "i(Vm1)", ".tran 2n 11u"); wo = ex.submit(wave, "", "v(o1)", ".tran 0.05u 80u", "Vwd wd 0 PULSE(0 3.3 10u 0.1u 0.1u 30u 1m)")
    chart("current_limit", "Current an output can deliver", list(zip(("-40 °C", "25 °C", "85 °C"), [j.result() for j in jc])), (0, 28), (0, 25), range(0, 29, 4), range(0, 26, 5), "Output voltage, V (0 is a dead short). Trunk at 28 V.", "Current, mA", ((14, 7.5, "The relay needs about 10 mA", "middle"),), (" V", " mA"))
    chart("short", "Current when one output is suddenly shorted, 25 °C", [("I", [(t*1e6, i*1e3) for t, i in ws.result()])], (4, 10), (0, 600), range(4, 11), range(0, 601, 100), "Time, microseconds. The short happens at 5.", "Current, mA", ((5.2, 500, "Peak lasts about 0.02 microseconds", "start"), (8, 50, "Settles to 19 mA", "middle")), (" µs", " mA"))
    chart("switching", "Output voltage as the watchdog turns on and off, 25 °C", [("V", [(t*1e6, v) for t, v in wo.result()])], (0, 80), (0, 30), range(0, 81, 10), range(0, 31, 5), "Time, microseconds. Watchdog on at 10, off at 40.", "Output voltage, V", (), (" µs", " V"))
    t, w = jt.result(), jw.result(); S = list(csv.DictReader(open(H+"/results/steady.csv"))); F = list(csv.DictReader(open(H+"/results/faults.csv"))); TM = list(csv.DictReader(open(H+"/results/timing.csv")))
    L = [l for l in t.stdout.splitlines()]; npass, nfail = sum("[PASS]" in l for l in L), sum("[FAIL]" in l for l in L)
    if not L or w.stderr: raise SystemExit(t.stderr + w.stderr)
    f = lambda r, k: float(r[k])
    esc = html.escape
    def table(head, rows): return '<div class="scroll"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table></div>"
    OK, BAD = '<span class="ok">&#10003; Pass</span>', '<span class="bad">&#10007; FAIL</span>'
    def ok(*words):   # pass only if every check whose line holds one of these words passed
        k = [l for l in L if l.startswith("[") and any(w in l for w in words)]
        if not k: raise SystemExit(f"no check matches {words}")
        return BAD if any("[FAIL]" in l for l in k) else OK
    span = lambda rows, k, d=0: f"{min(f(r, k) for r in rows):.{d}f} to {max(f(r, k) for r in rows):.{d}f}"
    lo = [r for r in S if r["rail V"] == "19.5"]; hot = max(min(f(r, "temp C"), 55) + 125*f(r, "short W") for r in S)
    tmo = re.search(r"timeout (\d+) to (\d+) ms, typical (\d+)", w.stdout).groups(); late = re.search(r"within (\d+) ms", w.stdout)[1]; stall = re.search(r"stall of (\d+)", w.stdout)[1]
    name = lambda r: f"{r['part']} {r['fault']}"
    keepcmd = [name(r) for r in F if f(r, "command off V") > 2]; keepwd = [name(r) for r in F if f(r, "heartbeat stopped V") > 2]
    P = sorted((r for r in F if f(r, "worst pin current mA") >= .05), key=lambda r: -f(r, "worst pin current mA"))
    state = lambda v, bad: ('<b class="on">on</b>' if bad else "on") if v > 2 else "off"
    faults = table(("Part", "Fault", "Normal, commanded on", "Command stopped", "Heartbeat stopped", "Both stopped"), [(r["part"], r["fault"]) + tuple(state(f(r, k), k != "on V") for k in ("on V", "command off V", "heartbeat stopped V", "both off V")) for r in F])
    corners = table(("Supply, V", "Temperature, °C", "Gain", "Relay voltage, V", "Short current, mA", "Short power, W", "Other outputs, V"), [(r["rail V"], r["temp C"], r["gain"], f"{f(r,'relay V'):.2f}", f"{f(r,'short mA'):.1f}", f"{f(r,'short W'):.2f}", f"{f(r,'other outputs V'):.2f}") for r in S])
    m, x = jm.result(), jx.result(); ML = m.stdout.splitlines(); mgood = m.returncode == 0 and ML and ML[-1] == "ALL PASS"; mok = sum(l.startswith("ok ") for l in ML)
    XR = [[c.strip() for c in re.split(r"\|", l)] for l in x.stdout.splitlines()[1:-1]]; xs = x.stdout.splitlines()[-1]; xgood = x.returncode == 0 and " 0 are missed" in xs
    if len(XR) != 24: raise SystemExit(f"expected 24 wire orders, got {len(XR)}: {x.stderr}")
    mt = re.search(r"worst with 5 % capacitors ([\d.]+) degrees = ([\d.]+) %", m.stdout).groups()
    nu, ou, cs = jn.result(), jo.result(), js.result(); NR = [[c.strip() for c in l.split("|")] for l in nu.stdout.splitlines()[1:-1]]; ns = nu.stdout.splitlines()[-1]; open(H+"/results/chain.txt", "w").write(nu.stdout); OU = [l for l in ou.stdout.splitlines() if l.startswith("[")]; CR = [[c.strip() for c in l.split("|")] for l in cs.stdout.splitlines()[1:-1]]
    if len(CR) != 14 or nu.stderr or ou.stderr or cs.stderr: raise SystemExit(nu.stderr+ou.stderr+cs.stderr)
    nc, sizes = ns.split(" cases")[0], re.search(r"boxes of (.*) modules", ns)[1]
    good = not nfail and w.returncode == 0 and mgood and xgood and nu.returncode == 0 and ou.returncode == 0 and cs.returncode == 0
    open(H+"/report.html", "w").write(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>LMS remote unit, simulation report</title>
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
</style></head><body><!--bar--><!--/bar--><main>
<h1>LMS remote unit, simulation report</h1>
<div class="sum"><b>{npass} of {npass+nfail} checks on the transistor circuits pass. The calculated watchdog timing is {'within' if w.returncode == 0 else 'OUTSIDE'} its 100 ms limit. The metering inputs {'pass' if mgood else 'FAIL'} all {mok} cases. {'Every' if xgood else 'NOT every'} wrong order of a module's contactor wires is caught. CAN at 50 kbit/s {'works' if cs.returncode == 0 else 'FAILS'} with a separate cable to each box.</b><br>These are simulations and calculations. No board has been built or measured.</div>
<ul>
<li>The relay gets at least {min(f(r, 'relay V') for r in lo):.1f} V with 20 V at J1. It needs 18.5 V.</li>
<li>A shorted output is held to {span(S, 'short mA')} mA, and the other three stay on.</li>
<li>If the processor hangs and no part has failed, the outputs are off within {late} ms.</li>
<li>No single failed part keeps an output on once its command and the heartbeat have both stopped.</li>
<li>{len(keepwd)} of the {len(F)} faults tried leave the master switch stuck on. If the processor then hangs with an output commanded on, that output stays on. The master switch test is there to find these faults first.</li>
</ul>
<h2>What was simulated</h2>
{table(("Circuit", "Method", "Limits"), [("Master switch and outputs", "ngspice, with Diodes Inc's models of the three transistor types", "The relay is modelled as 2.7 kΩ, which draws 9 mA at 24 V. Four modules are drawn in full, and twelve more are one load on the master switch. The MMBT5551 on the parts list is made by onsemi, so its model is a near match."), ("The chain to the modules", "Every bit of every message, for 1 to 16 modules", "Logic only. Slow edges and noise on the rail are not in it."), ("CAN cables", "ngspice, ideal cables with echoes and no loss", "Real cable loses some signal, which shortens the echoes. The driver and the cable are typical values, not measured."), ("Watchdog timing", "Worst-case calculation from TI's data for the same type of chip", "The chip itself is not simulated, so its behaviour at power-up is unknown.")])}
<p>The 3.3 V converter, the switchover between trunk and USB power, the button and feedback inputs, and surges on the trunk were not simulated. Faults in the watchdog chip, the 3.3 V supply and the processor were reviewed by hand. That review is in the design document.</p>
<h2>Outputs on, off and shorted</h2>
<p>Covers {len(S)} combinations of supply voltage, temperature from -40 to 85 °C, and weak or typical transistors.</p>
{table(("Check", "Worst result", "Limit", ""), [
 ("Relay voltage with 20 V at J1", f"{min(f(r, 'relay V') for r in lo):.2f} V", "18.5 V or more", ok("relay voltage at")),
 ("Current into a shorted output", span(S, "short mA") + " mA", "13 to 50 mA", ok("shorted output is held")),
 ("Voltage on the other outputs during a short", f"{min(f(r, 'other outputs V') for r in S):.2f} V", "18.5 V or more", ok("other outputs while")),
 ("Temperature inside the shorted transistor, in a 55 °C box, if it is never switched off", f"{hot:.0f} °C", "125 °C (the part is rated to 150 °C)", ok("shorted transistor")),
 ("Voltage on an output that is off", f"{max(f(r, 'off V') for r in S)*1e3:.1f} mV", "500 mV", ok("output voltage when off")), ("Voltage on an output with ALL OFF", f"{max(f(r, 'ALL OFF V') for r in S)*1e3:.1f} mV", "500 mV", ok("with ALL OFF")), ("Output check, output on", f"{min(f(r, 'sense on V') for r in S):.2f} V", "2.31 V or more", ok("output check"))])}
{CHARTS['current_limit']}
<details><summary>All {len(S)} combinations</summary><p class="note">The supply is measured after the input diode, about 0.5 V below J1. A gain of 0.4 is a weak transistor and 1 is a typical one.</p>{corners}</details>
<h2>Switching and sudden shorts</h2>
<p>The short is at the end of about 1 m of wire. The current spikes for a fraction of a microsecond before the limiter takes hold.</p>
{table(("Temperature", "Turns on in", "Turns off in", "Short: peak", "Peak lasts", "Short: settles to", "Other output", ""), [(f"{r['temp C']} °C", f"{f(r, 'on us'):.0f} µs", f"{f(r, 'off us'):.0f} µs", f"{f(r, 'short peak mA'):.0f} mA", f"{f(r, 'peak lasts us'):.2f} µs", f"{f(r, 'short settles mA'):.1f} mA", f"{f(r, 'other output V'):.1f} V", ok(f"] {int(r['temp C']):3} C: on in", f"] {int(r['temp C']):3} C: sudden")) for r in TM])}
{CHARTS['switching']}
{CHARTS['short']}
<h2>Power arriving with the processor dead</h2>
{table(("How the 24 V arrives", "Highest output voltage", ""), [(n, re.search(r"peaks at (.*)", next(l for l in L if k in l))[1], ok(k)) for n, k in (("Plugged in, rising in 10 µs", "fast plug-in"), ("Rising slowly over 10 ms", "(slow"))])}
<h2>One failed part at a time</h2>
<p>Every part of the controller's master switch and of one module's output was shorted and opened in turn, {len(F)} faults in all, at the highest trunk voltage and 25 °C. The other three outputs use the same circuit.</p>
{table(("What was stopped", "Faults that leave an output on", "Which"), [("The command and the heartbeat", str(sum(f(r, "both off V") > 2 for r in F)), ""), ("The command only", str(len(keepcmd)), ", ".join(keepcmd)), ("The heartbeat only", str(len(keepwd)), ", ".join(keepwd))])}
<p>The faults in the second row fail one output's own switch. Those in the third row fail the master switch. In both cases the matching check pin reads on when it should read off, so the firmware can report the fault.</p>
<details><summary>All {len(F)} faults</summary>{faults}</details>
<h2>Pins that read the 24 V</h2>
<p>The processor reads the master rail, and each module's chain chip reads its own output, through a divider. If the top resistor shorts, about 27 V reaches the middle of the divider. A 10 kΩ resistor in front of each pin (R93 on the controller, R29 on the module) keeps the current low. The limit used here is 3 mA. The pin's own protection is modelled as a generic diode to 3.3 V.</p>
{table(("Fault", "Current into the pin"), [(name(r), f"{f(r, 'worst pin current mA'):.2f} mA") for r in P])}
<p class="note">Every other fault puts less than 0.05 mA into a pin.</p>
<h2>Watchdog timing</h2>
{table(("What", "Calculated"), [("Time from the last heartbeat pulse to the watchdog timing out", f"{tmo[0]} to {tmo[1]} ms, {tmo[2]} ms typical"), ("Longest time until the outputs are off", f"{late} ms, against a limit of 100 ms"), ("Longest processor stall that never trips it", f"{stall} ms")])}
<h2>3.3 V supply failing high</h2>
<p>If the 3.3 V supply fails high, the processor is probably destroyed. The watchdog has its own clamp (R92, D11 and R98), so it survives and turns the outputs off.</p>
{table(("Case", "Calculated", ""), [(l.split(": ", 2)[1], l.split(": ", 2)[2], '<span class="ok">Pass</span>' if l.startswith("pass") else '<span class="bad">FAIL</span>') for l in jf.result().stdout.strip().splitlines()])}
<h2>A module's contactor wires in the wrong order</h2>
<p>The relay's two wires and the feedback contact's two wires were tried in all 24 orders. The last column is what the firmware's wiring check says.</p>
<p><b>{xs[:1].upper()+xs[1:]}.</b> In two of the orders the relay sits between COM and GND, so the load turns on with the output off.</p>
<details><summary>All 24 orders</summary>{table(("OUT, GND, COM, FB", "Output off", "Output on", "Wiring check"), [(", ".join(re.split(r"  +", a)), b_, c_, d_) for a, b_, c_, d_ in XR])}</details>
<h2>Voltage and current inputs of a module</h2>
<p>Both sensor inputs were run in normal use, with a grounded sensor, a 6 kV surge on the mains, 8 kV static, 28 V DC on the sensor terminals, wires swapped, and each part failing one at a time. {mok} cases were judged. {'All pass' if mgood else 'NOT all pass'}. The two inputs match in timing to {mt[0]} degrees at worst, which is {mt[1]} % in watts at a power factor of 0.5, before calibration.</p>
<details><summary>Every case</summary><pre style="overflow-x:auto;font-size:12px">{esc(m.stdout)}</pre></details>
<h2>The chain to the switching modules</h2>
<p>Commands go down from module to module, and each module's state comes back up, about once a millisecond. This simulation broke one thing at a time in boxes of {sizes} modules: loose contacts, shorts, stuck pins, missed clock pulses, a dead module and a wrong number of modules. ALL OFF is the wire that turns every module off at once. <b>{nc} cases, {'none' if nu.returncode == 0 else 'SOME'} missed.</b></p>
<p>"Harmless" means that the fault changed nothing in that box, so there was nothing to see. No wrong command lasted as long as the 4 ms that an output needs before it follows.</p>
{table(("What goes wrong", "Cases", "Caught", "Harmless", "Missed", "Longest wrong command, ms"), [(a[:1].upper()+a[1:], *q) for a, *q in NR])}
<h2>From the chain to the output</h2>
<p>Each output has two command bits, on for 1 and 0 only. The same transistor models were run at every combination of the bits.</p>
{table(("Check", ""), [(esc(l[7:])[:1].upper()+esc(l[7:])[1:], OK if "PASS" in l else BAD) for l in OU])}
<h2>CAN with a cable to each box</h2>
<p>The boxes sit where the appliance cables are, so the cables from the base unit can form a star, a chain or a mix of the two. Echoes come back from the ends of such cables. In every box, R1 and C32 absorb them. The table shows how long the line takes to settle after each bit, for the worst sender. At 50 kbit/s about 15 µs are available.</p>
{table(("Cables", "Settles within, µs", "Lowest signal, V", "20 kbit/s", "50 kbit/s", "125 kbit/s", "250 kbit/s"), CR)}
<h2>To measure on the first board</h2>
<ul><li>How long the outputs take to drop with the heartbeat stuck high, then stuck low</li><li>That the outputs stay off through power-up, reset and programming</li><li>Current and temperature of a shorted output, and that it recovers</li><li>The current the relay draws, and the voltage at which it drops out</li><li>CAN errors with the real cables, all boxes connected</li></ul>
<p class="note">To run everything again: <code>python3 sim/report.py</code>. The numbers are in <code>sim/results</code>. The transistor models belong to Diodes Inc and are not in the repository. Download BCX5316, MMBT5551 and MMBT5401 from diodes.com and save each one in <code>sim/models</code> as a <code>.txt</code> file.</p>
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
