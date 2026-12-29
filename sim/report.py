#!/usr/bin/env python3
"""Runs every simulation and writes sim/REPORT.md with its charts (needs ngspice). Takes about 20 seconds."""
import csv, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import transistors as T
H = T.HERE; os.makedirs(H+"/results", exist_ok=True)
INK, MUTE, GRID, COL = "#191919", "#666666", "#e6e6e6", ("#257de0", "#f47230", "#00b894")

def wave(extra, vec, tran, wd="Vwd wd 0 3.3", vs="Vs s 0 27.5", temp=25):
    with tempfile.TemporaryDirectory() as d:
        p = T.deck(T.parts(), vs, wd, (3.3,)*4, temp, (2700,)*4, 1, f"{extra}\n{tran}\n.control\nrun\nwrdata {d}/w {vec}\n.endc\n.end\n")
        open(d+"/c.cir", "w").write(p); subprocess.run(["ngspice", "-b", d+"/c.cir"], capture_output=True)
        return [tuple(map(float, l.split()[:2])) for l in open(d+"/w.data" if os.path.exists(d+"/w.data") else d+"/w")]

def chart(name, title, series, xr, yr, xt, yt, xl, yl, marks=()):
    W, HT, L, R, TP, B = 760, 360, 64, 24, 74, 50
    X = lambda v: L+(v-xr[0])/(xr[1]-xr[0])*(W-L-R); Y = lambda v: HT-B-(v-yr[0])/(yr[1]-yr[0])*(HT-B-TP)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {HT}" font-family="Helvetica,Arial,sans-serif" font-size="13" fill="{MUTE}"><rect width="{W}" height="{HT}" fill="#fff"/><text x="{L}" y="24" font-size="16" font-weight="bold" fill="{INK}">{title}</text>']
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
    open(f"{H}/results/{name}.svg", "w").write("\n".join(o)+"\n</svg>\n")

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
    chart("current_limit", "The current limit: what an output can deliver", list(zip(("-40 C", "25 C", "85 C"), [j.result() for j in jc])), (0, 28), (0, 25), range(0, 29, 4), range(0, 26, 5), "Output voltage, V (0 is a dead short). Trunk at 28 V.", "Current, mA", ((14, 7.5, "The relay needs about 10 mA", "middle"),))
    chart("short", "A sudden short on one output, 25 C", [("I", [(t*1e6, i*1e3) for t, i in ws.result()])], (4, 10), (0, 600), range(4, 11), range(0, 601, 100), "Time, microseconds. The short happens at 5.", "Current, mA", ((5.2, 500, "Peak lasts about 0.02 microseconds", "start"), (8, 50, "Settles to 19 mA", "middle")))
    chart("switching", "Turning on and off, 25 C", [("V", [(t*1e6, v) for t, v in wo.result()])], (0, 80), (0, 30), range(0, 81, 10), range(0, 31, 5), "Time, microseconds. Watchdog on at 10, off at 40.", "Output voltage, V")
    t, w = jt.result(), jw.result(); S = list(csv.DictReader(open(H+"/results/steady.csv"))); F = list(csv.DictReader(open(H+"/results/faults.csv")))
    L = [l for l in t.stdout.splitlines()]; npass, nfail = sum("[PASS]" in l for l in L), sum("[FAIL]" in l for l in L)
    if not L or w.stderr: raise SystemExit(t.stderr + w.stderr)
    f = lambda r, k: float(r[k]); on = lambda v: "on" if v > 2 else "off"
    def checks(a, b):
        i = next(k for k, l in enumerate(L) if l.startswith(a)); j = next((k for k, l in enumerate(L) if b and l.startswith(b)), len(L))
        return "\n".join("| " + ("Pass" if "[PASS]" in l else "**FAIL**") + " | " + (l.split("] ", 1)[1][0].upper() + l.split("] ", 1)[1][1:]).strip() + " |" for l in L[i:j] if l.startswith("["))
    HD = "| Result | Check |\n| --- | --- |\n"
    pin = [r for r in F if max(f(r, "sense on V"), f(r, "sense command off V"), f(r, "master sense heartbeat stopped V")) > 3.6]
    table = "\n".join(f"| {r['part']} | {r['fault']} | {on(f(r,'on V'))} | {on(f(r,'command off V'))} | {on(f(r,'heartbeat stopped V'))} | {on(f(r,'both off V'))} |" for r in F)
    corner = "\n".join(f"| {r['rail V']} | {r['temp C']} | {r['gain']} | {f(r,'relay V'):.2f} | {f(r,'short mA'):.1f} | {f(r,'short W'):.2f} | {f(r,'other outputs V'):.2f} |" for r in S)
    open(H+"/REPORT.md", "w").write(f"""# Simulation report

**{npass} of {npass+nfail} transistor checks pass{'' if nfail else ', none fail'}, and the watchdog timing is {'within' if w.returncode == 0 else 'OUTSIDE'} its limit. One open item is listed below.** Nothing here has been built or measured.

This file is written by `python3 sim/report.py`, which runs every simulation again. Do not edit it by hand.

## What was simulated

| Circuit | How | Not covered |
| --- | --- | --- |
| Master switch and four outputs | SPICE (ngspice) with Diodes Inc's models of all three transistors | The relay is an estimate: 2.7 k, or 9 mA at 24 V. The driver on the parts list is onsemi's MMBT5551, so its model is a close stand-in. |
| CAN light | SPICE, same models | The light itself is a generic model |
| Watchdog timing | Worst-case arithmetic from TI's data for the same type of chip | The chip is not simulated, including at power-up |

**Not simulated:** the 3.3 V converter, the switchover between trunk and USB power, the inputs, CAN signals, surges, and faults in the watchdog chip or the 3.3 V supply.

## Open item

{len({r['part'] for r in pin})} faults in the voltage-sensing resistors put more than 3.6 V on a processor pin: {', '.join(r['part'] + ' ' + r['fault'] for r in pin)}. The simulation leaves out the pin's own protection. R19 (the same fault on the master rail) does the same, but only shows while the outputs are on.

- **Open lower resistor:** the 100 k above it holds the current to about 0.25 mA, which should be harmless.
- **Shorted 100 k resistor:** nothing limits the current except the switch feeding it, so the processor could be destroyed and the 3.3 V supply pushed up. The watchdog runs from that supply too. Resistors rarely fail this way. A 10 k resistor in series with each of the five sense pins would hold it to about 2.5 mA.

## Outputs: on, off and shorted

{HD}{checks('1.', '2.')}

![Current limit](results/current_limit.svg)

<details><summary>All {len(S)} conditions</summary>

The voltage is after the input diode, about 0.5 V below J1. Gain 0.4 is a weak transistor, 1 is typical.

| Supply, V | Temp, C | Gain | Relay gets, V | Shorted, mA | Shorted, W | Other outputs, V |
| --- | --- | --- | --- | --- | --- | --- |
{corner}

</details>

## Outputs: timing, shorts and power-up

{HD}{checks('2.', '3.')}

![Turning on and off](results/switching.svg)

![Sudden short](results/short.svg)

The short is at the end of about 1 m of wire.

## One failed part at a time

{HD}{checks('3.', '4.')}

Each part of the master switch and of output 1 was failed in every way listed, at the highest trunk voltage and 25 C. An output needs both its command and the heartbeat, so a fault may defeat one of them but never both. When a fault does hold a switch on, the matching sense pin reads about 2.4 V instead of 0, so the firmware can report it.

<details><summary>All {len(F)} faults</summary>

Rsense1 to Dled1 are the parts of output 1. The last three columns should be off; "on" in one of the first two of them means the other switch has to do the job.

| Part | Fault | Commanded on | Command removed | Heartbeat stopped | Both removed |
| --- | --- | --- | --- | --- | --- |
{table}

</details>

## Watchdog timing

{chr(10).join('- ' + l[0].upper() + l[1:] for l in w.stdout.strip().splitlines())}

## CAN light

{HD}{checks('4.', None)}

## Still to measure on a real board

- Watchdog cut-off time, with the heartbeat stuck high and stuck low
- Outputs during power-up, reset and programming
- Shorted output: current, temperature and recovery
- The real relay's current and drop-out voltage

Raw numbers are in `results/steady.csv` and `results/faults.csv`. The models are in `models/`.
""")
    print(npass, "pass", nfail, "fail"); raise SystemExit(bool(nfail or w.returncode))
