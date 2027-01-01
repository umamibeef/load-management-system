#!/usr/bin/env python3
"""Draws the timing charts of power-up and power loss: docs/images/power-*.svg.
The times come from the real firmware: this builds and runs firmware/test/power.cpp and draws what it prints. A few seconds."""
import glob, os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); FW, OUT = HERE+"/../firmware", HERE+"/../docs/images"
INK, GREY, LINE = "#1f2933", "#66737c", "#d5dcdf"
SUPPLY, SIGNAL, LOAD = "#d98200", "#0b6a8f", "#c0392b"
NAMES = {"house": ("Power in the house", SUPPLY), "trunk": ("24 V at the box", SUPPLY), "v33": ("3.3 V in the box", SUPPLY), "master": ("24 V for the outputs", SUPPLY),
         "contact": ("Shed contact closed", SIGNAL), "heard": ("Permit messages arrive", SIGNAL), "beat": ("Heartbeat", SIGNAL), "allow": ("ALL OFF released", SIGNAL),
         "permit0": ("Permit, circuit 0", SIGNAL), "permit1": ("Permit, circuit 1", SIGNAL), "out0": ("Output 0", SIGNAL), "out1": ("Output 1", SIGNAL),
         "load0": ("Circuit 0", LOAD), "load1": ("Circuit 1", LOAD)}
# file: case, title, zero (ms), rows, parts of the time axis (from, to, width, tick, all in ms from zero), moments (ms, words)
CHARTS = {
 "power-up-box": ("start", "Power-up: inside the remote unit, from the moment its program starts", 0, "trunk v33 beat master allow heard out0", [(-60, 560, 820, 100)], [
    (1, "The 24 V is there and the program starts. Every output is held off by ALL OFF, by the master switch and by its own command."),
    (5, "The program tries every output with ALL OFF still on, and none may turn on. It counts the modules, then stops the heartbeat."),
    (216, "The 24 V for the outputs was off for 0.2 s without a heartbeat, as it must be. The heartbeat starts, and the master switch closes."),
    (416, "Every output stayed off for another 0.2 s. ALL OFF is released. The box is ready, and waits for a permit.")]),
 "power-up-system": ("start", "Power-up: the whole system", 0, "trunk master contact permit0 permit1 load0 load1", [(-2000, 4000, 220, 2000), (57000, 70000, 600, 5000)], [
    (1, "The base unit and the boxes get power together. Each box checks itself in half a second."),
    (60021, "The shed contact has been closed for 60 seconds. The base unit permits the first circuit."),
    (65021, "Five seconds later, the next one. This goes on until all are on.")]),
 "power-loss-outage": ("outage", "Outage, and the inverter takes over at once", 2001, "house trunk contact permit0 permit1 load0 load1", [(-1000, 1500, 260, 500), (18000, 22000, 140, 2000), (78000, 87000, 420, 5000)], [
    (0, "The grid fails and the contact opens. Both circuits are off within a tenth of a second. The boxes keep their power."),
    (20000, "The grid is back and the contact closes. The 60 seconds begin."),
    (80020, "The first circuit returns."), (85020, "The next one follows 5 seconds later.")]),
 "power-loss-dark": ("dark", "Outage, and the whole house goes dark first", 2001, "house trunk contact permit0 permit1 load0 load1", [(-1000, 1500, 140, 1000), (7000, 9500, 200, 1000), (22000, 24000, 90, 1000), (81000, 90000, 390, 5000)], [
    (0, "The contactors open by themselves, because their coils are fed by the circuits they switch. The network switch's backup power keeps the LMS running, and the contact opens."),
    (8000, "The inverter starts. The contact is still open, so the large loads stay off."),
    (23000, "The grid is back and the contact closes. The 60 seconds begin."),
    (83020, "The first circuit returns, then the next one 5 seconds later.")]),
 "power-loss-cable": ("cable", "One trunk cable unplugged: 24 V and data", 2001, "trunk v33 master heard permit0 permit1 load0 load1", [(-1000, 1500, 150, 1000), (3000, 5000, 100, 1000), (9000, 11500, 150, 1000), (38000, 47000, 420, 5000)], [
    (0, "The box has no power, so its contactors open at once. Boxes on other cables carry on."),
    (4022, "The base unit has not heard from the box for 5 seconds. It takes back the permits and reports the box as missing."),
    (10000, "The cable is plugged in again. The box checks itself, then rests its circuits for 30 seconds."),
    (40001, "The first circuit returns, then the next one 5 seconds later.")]),
 "power-loss-blink": ("blink", "24 V gone for a tenth of a second", 2001, "trunk v33 beat master heard load0 load1", [(-200, 1200, 420, 200), (28000, 37000, 400, 5000)], [
    (0, "The box does not store enough charge to keep running. The contactors open and the program stops."),
    (100, "The 24 V is back. The box starts from the beginning, with every check."),
    (30101, "After the 30 second rest, the circuits return one at a time.")]),
 "power-loss-flicker": ("flicker", "House power drops out for a moment, and the 24 V stays on", 2001, "house trunk out0 out1 load0 load1", [(-100, 300, 400, 100), (28000, 40000, 420, 5000)], [
    (0, "The contactors open, because their coils are fed by the circuits they switch. The box notices within 0.05 second and turns its outputs off."),
    (150, "Power is back. The contactors stay open, so the loads do not all start together."),
    (30041, "After the 30 second rest, the circuits return one at a time, by priority, across all boxes.")]),
 "power-loss-data": ("data", "Data wires cut, and the 24 V stays", 2001, "trunk master heard permit0 permit1 load0 load1", [(-1000, 5000, 330, 1000), (9000, 11500, 110, 1000), (38000, 47000, 380, 5000)], [
    (0, "No more messages arrive. The last permit still counts."),
    (2021, "Three seconds after the last permit, the box opens its circuits, forced on ones too. The same happens when the base unit's program stops."),
    (10000, "Messages are back. The base unit waits 30 seconds before it permits anything on this box."),
    (40022, "The first circuit returns, then the next one 5 seconds later.")]),
 "power-loss-hang": ("hang", "The controller's program hangs", 201, "trunk beat master out0 load0 load1", [(-100, 300, 300, 100), (4600, 6000, 210, 500), (33000, 41000, 310, 5000)], [
    (0, "The heartbeat stops. The program can no longer turn anything off."),
    (60, "The watchdog chip opens the master switch, 92 ms after the last beat at the latest. The contactors open."),
    (5000, "The processor restarts itself and makes every check again."),
    (35001, "After the 30 second rest, the circuits return one at a time.")]),
 "power-loss-breaker": ("breaker", "The breaker of one circuit turned off", 2001, "trunk out0 out1 load0 load1", [(-2000, 14000, 420, 2000), (28000, 36000, 400, 2000)], [
    (0, "Circuit 0 has no power, and its contactor opens, because its coil is fed by the same breaker. The box reports it and turns the output off. Circuit 1 carries on."),
    (10000, "The breaker is back on. The circuit rests."),
    (30041, "The output turns on and the contactor closes. If the breaker were still off, the box would try again after 1 minute, and after three tries every 5 minutes.")]),
 "power-loss-module": ("module", "One switching module fails or is pulled out", 2001, "trunk allow master out0 out1 load0 load1", [(-100, 300, 240, 100), (7000, 9000, 90, 1000), (15000, 18500, 190, 1000), (45000, 54000, 290, 5000)], [
    (0, "The module of circuit 1 stops answering. The box turns everything off, circuit 0 too, and locks."),
    (8000, "The module is back. The box stays locked, because it cannot know what was wrong."),
    (16800, "Someone restarts the box from its menu or from the base unit. It makes every check again."),
    (46802, "After the 30 second rest, the circuits return one at a time.")]),
}

def record():
    """Runs the firmware. {case: {signal: [(ms, value), ...]}}"""
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor() as ex:
        src = [FW+"/test/power.cpp", *sorted(glob.glob(FW+"/components/lms/lms_*.cpp"))]; obj = [f"{d}/{i}.o" for i in range(len(src))]
        list(ex.map(lambda so: subprocess.run(["c++", "-std=c++17", "-DLMS_TEST", "-O1", "-c", "-o", so[1], so[0]], check=True), zip(src, obj)))
        subprocess.run(["c++", "-o", d+"/power", *obj], check=True); text = subprocess.run([d+"/power"], check=True, capture_output=True, text=True).stdout
    cases = {}
    for l in text.splitlines():
        if l.startswith("= "): now = cases[l[2:]] = {}
        else: t, name, v = l.split(); now.setdefault(name, []).append((int(t), int(v)))
    # the set-up of the first case comes before its own zero
    cases["start"] = {k: [(-10**6, 0)]+[(t, v) for t, v in s if t < 9000 or t > 9001] for k, s in cases["start"].items()}; cases["start"]["contact"] = [(-10**6, 0), (1, 1)]
    return cases

def wrap(s, n=138):
    out = [""]
    for w in s.split():
        if len(out[-1])+len(w) >= n: out.append("")
        out[-1] = (out[-1]+" "+w).strip()
    return out
def clock(ms, tick):
    return "0" if not ms else f"{ms} ms" if tick < 500 else f"{ms/1000:g} s"

def chart(name, sig):
    case, title, zero, rows, parts, moments = CHARTS[name]; rows = rows.split(); L, W, GAP, TOP, ROW = 215, 1080, 22, 96, 38
    k = (W-L-25-GAP*(len(parts)-1))/sum(p[2] for p in parts); at, spans = L, []
    for a, b, w, tick in parts: spans.append((a, b, at, w*k, tick)); at += w*k+GAP
    X = lambda t: next((x+(t-a)/(b-a)*w for a, b, x, w, _ in spans if a <= t <= b), None); base = TOP+ROW*len(rows); o = []
    text = lambda x, y, s, size=14, weight="normal", fill=INK, anchor="start": o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>')
    text(20, 34, title, 22, "bold")
    ends = [s[2] for s in spans[1:]]+[W+99]
    for (a, b, x, w, tick), after in zip(spans, ends):  # the time axis, with a gap wherever it jumps
        o.append(f'<path d="M{x:.1f} {base+6}H{x+w:.1f}" stroke="{INK}" stroke-width="1.5"/>')
        t = -(-a//tick)*tick; space = w*tick/(b-a); skip = -(-(46 if tick < 500 else 36)//space)
        while t <= b:
            if (t//tick) % skip == 0 or space*skip > w:
                o.append(f'<path d="M{X(t):.1f} {base+6}v6" stroke="{INK}" stroke-width="1.5"/>'); text(X(t), base+27, clock(t, tick), 12, fill=GREY, anchor="middle") if X(t)+44 < after else None
            t += tick
    for (_, _, x, w, _), (_, _, x2, _, _) in zip(spans, spans[1:]):
        m = (x+w+x2)/2; o.append(f'<path d="M{m-5:.1f} {base+12}l4 -12M{m+1:.1f} {base+12}l4 -12" stroke="{INK}" stroke-width="1.5"/>')
    for i, r in enumerate(rows):
        label, col = NAMES[r]; y = TOP+ROW*i; hi, lo = y+7, y+ROW-9; text(L-14, y+25, label, 14, anchor="end")
        for a, b, x, w, _ in spans:
            s = [(t-zero, v) for t, v in sig[case][r]]; v = [v for t, v in s if t <= a][-1:] or [0]; v = v[0]; px, d, fill = x, f"M{x:.1f} {hi if v else lo}", []
            for t, n in s+[(b, None)]:
                if t <= a or t > b: continue
                q = X(t); fill += [(px, q)] if v else []; d += f"H{q:.1f}"
                if n is not None: d += f"V{hi if n else lo}"; v = n
                px = q
            o += [f'<rect x="{p:.1f}" y="{hi}" width="{q-p:.1f}" height="{lo-hi}" fill="{col}" fill-opacity="{.28 if col == LOAD else .16}"/>' for p, q in fill]; o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2.5"/>')
    y = base+58; last = -99; up = 0
    for n, (t, words) in enumerate(moments, 1):
        x = X(t); assert x is not None, (name, t); up = 24 if x-last < 24 and not up else 0; last = x; cy = TOP-14-up
        o.append(f'<path d="M{x:.1f} {cy+10}V{base+6}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="4 4"/><circle cx="{x:.1f}" cy="{cy}" r="10.5" fill="{INK}"/>'); text(x, cy+4.6, n, 13, "bold", "#fff", "middle")
        o.append(f'<circle cx="32" cy="{y-5}" r="10.5" fill="{INK}"/>'); text(32, y-.4, n, 13, "bold", "#fff", "middle")
        for l in wrap(words): text(54, y, l, 15); y += 20
        y += 10
    H = int(y); open(f"{OUT}/{name}.svg", "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Helvetica,Arial,sans-serif"><rect width="{W}" height="{H}" fill="#fff"/>\n'+"\n".join(o)+"\n</svg>\n")

if __name__ == "__main__":
    data = record()
    for n in CHARTS: chart(n, data)
    print(len(CHARTS), "charts")
