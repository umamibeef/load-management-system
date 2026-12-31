#!/usr/bin/env python3
"""SPICE check of every transistor circuit on the board, using Diodes Inc's own models (needs ngspice).

Circuit: the controller's master switch (controller/safety.kicad_sch), four switching modules (switching/output.kicad_sch) and the CAN light.
Each module's command arrives through its 74HC4052 selector, taken as 200 ohm.
Relay: 2.7 k (9 mA at 24 V) with a freewheel diode. This is an estimate, not a Phoenix model.
Run:  python3 sim/transistors.py
"""
import csv, itertools, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
if not os.path.isdir(f"{HERE}/models"): sys.exit("Download the SPICE models of BCX5316, MMBT5551 and MMBT5401 from diodes.com and save them as sim/models/<name>.txt")
MODELS = "".join(open(f"{HERE}/models/{n}.txt").read().replace("\r", "") + "\n" for n in ("BCX5316", "MMBT5551", "MMBT5401"))
BF = {"BCX5316": 300, "MMBT5551": 110, "MMBT5401": 130}
LED = ".model LED D(IS=1e-18 N=1.9 RS=8)\n.model DW D(IS=1e-9 N=1.8 RS=0.5)\n"

def parts():
    """name -> [kind, nodes, value]"""
    p = {"Q1": ["Q", "m mb s", "BCX5316"], "R15": ["R", "s mb", 10e3], "R16": ["R", "mb md", 3300], "Q7": ["Q", "md mdb 0", "MMBT5551"],
         "R17": ["R", "wd mdb", 4700], "R18": ["R", "mdb 0", 47e3], "R19": ["R", "m mv", 100e3], "R20": ["R", "mv 0", 10e3], "R93": ["R", "mv ms", 10e3], "C16": ["C", "ms 0", 100e-9]}
    for i in "1234":
        for n, k, nodes, v in (("Rsense", "R", "m e", 33), ("Qlimit", "Q", "b e m", "MMBT5401"), ("Qswitch", "Q", "o b e", "BCX5316"),
                               ("Rbe", "R", "m b", 10e3), ("Rbase", "R", "b d", 10e3), ("Qdriver", "Q", "d db 0", "MMBT5551"),
                               ("Rmux", "R", "cmd cm", 200), ("Rcmd", "R", "cm db", 4700), ("Rpull", "R", "db 0", 47e3), ("Rtop", "R", "o ov", 100e3), ("Rbot", "R", "ov 0", 12e3), ("Rpin", "R", "ov os", 10e3),
                               ("Rled", "R", "o l", 22e3), ("Dled", "D", "l 0", "LED")):
            p[n+i] = [k, " ".join(x if x in "m0" else x+i for x in nodes.split()), v]
    return p

def deck(p, vs, wd, cmd, temp, load, gain, extra=""):
    s = f"outputs\n{vs}\n{wd}\n" + "\n".join(f"Vc{i} cmd{i} 0 {c}" for i, c in zip("1234", cmd)) + "\n"
    for n, (k, nodes, v) in p.items(): s += (f"{k}{n} {nodes} {v}\n")
    for i, r in zip("1234", load): s += f"Vm{i} o{i} x{i} 0\nRL{i} x{i} 0 {r}\nDf{i} 0 x{i} DW\nCw{i} x{i} 0 1n\n"
    for i, n in enumerate(("ms", "os1", "os2", "os3", "os4")): s += f"Dpin{i} {n} pc{i} DW\nVpin{i} pc{i} p33 0\n"   # each reading pin clamps to 3.3 V
    s += "Vp33 p33 0 3.3\n"
    m = MODELS
    for t, b in BF.items(): m = re.sub(rf"(MODEL {t} .*? BF=){b}\b", lambda k: k[1] + str(b*gain), m)
    return s + LED + m + f".options temp={temp}\n{extra}"

def spice(text):
    with tempfile.TemporaryDirectory() as d:
        open(d+"/c.cir", "w").write(text); r = subprocess.run(["ngspice", "-b", d+"/c.cir"], capture_output=True, text=True)
    out = {}
    for l in r.stdout.splitlines():
        m = re.match(r"\s*([\w()#.\-]+)\s*=\s*([-+0-9.eE]+)", l)
        if m: out[m[1].lower()] = float(m[2])
    if not out: raise SystemExit("ngspice gave nothing:\n" + r.stdout[-1500:] + r.stderr[-1500:])
    return out

def op(p, vr, wd, cmd, temp=25, load=(2700,)*4, gain=1):
    v = "v(m) v(s) v(e1) v(ms) " + " ".join(f"v(o{i}) v(os{i}) i(Vm{i})" for i in "1234") + " " + " ".join(f"i(Vpin{i})" for i in range(5))
    return spice(deck(p, f"Vs s 0 {vr}", f"Vwd wd 0 {wd}", cmd, temp, load, gain, f".control\nop\nprint {v}\n.endc\n.end\n"))

# one module's parts as named on its schematic. The others are on the controller
REF = {k: "module "+v for k, v in dict(Rsense1="R14", Qlimit1="Q2", Qswitch1="Q1", Rbe1="R15", Rbase1="R16", Qdriver1="Q3", Rmux1="U3", Rcmd1="R17", Rpull1="R18", Rtop1="R19", Rbot1="R20", Rpin1="R21", Rled1="R22", Dled1="LED2").items()}
fails = 0
def say(good, msg):
    global fails; fails += not good; print(f"[{'PASS' if good else 'FAIL'}] {msg}")

if __name__ == "__main__":
    # 1. steady state.  WD_OK is taken as 2.9 V and the command as 2.7 V, both worst-case lows on a 3.2 V rail
    print("1. On, off and shorted. Gain x0.4 is a weak transistor, x1 typical")
    def corner(k):
        vr, t, g = k
        a = op(parts(), vr, 2.9, (2.7,)*4, t, gain=g); b = op(parts(), vr, 2.9, (2.7,)*4, t, (0.1, 2700, 2700, 2700), g)
        c = op(parts(), vr, 2.9, (0,)*4, t, gain=g); d = op(parts(), vr, 0, (2.7,)*4, t, gain=g)
        w = (b["v(e1)"] - b["v(o1)"]) * b["i(vm1)"]
        return (vr, t, g, a["v(o1)"], b["i(vm1)"]*1e3, w, b["v(o2)"], max(c["v(o1)"], d["v(o1)"]), a["v(os1)"], b["v(os1)"])
    pool = ThreadPoolExecutor(4); rows = list(pool.map(corner, itertools.product((19.5, 24, 27.5), (-40, 25, 55, 85), (0.4, 1))))
    os.makedirs(f"{HERE}/results", exist_ok=True)
    def save(name, head, data):
        with open(f"{HERE}/results/{name}.csv", "w", newline="") as f: csv.writer(f, lineterminator="\n").writerows([head] + [[f"{x:.5g}" if isinstance(x, float) else x for x in d] for d in data])
    save("steady", ["rail V", "temp C", "gain", "relay V", "short mA", "short W", "other outputs V", "off V", "sense on V", "sense shorted V"], rows)
    say(min(r[3] for r in rows if r[0] == 19.5) >= 18.5, f"relay voltage at the lowest trunk voltage: {min(r[3] for r in rows):.2f} V (needs 18.5)")
    say(max(r[4] for r in rows) < 50 and min(r[4] for r in rows) > 13, f"shorted output is held to {min(r[4] for r in rows):.0f} to {max(r[4] for r in rows):.0f} mA (relay needs about 10)")
    hot = max(min(r[1], 55) + 125*r[5] for r in rows); say(hot < 125, f"shorted transistor if never switched off: about {hot:.0f} C at worst, in a 55 C box (own limit 125, part limit 150)")
    say(min(r[6] for r in rows) >= 18.5, f"other outputs while one is shorted: {min(r[6] for r in rows):.2f} V or more")
    say(max(r[7] for r in rows) < 0.5, f"output voltage when off: {max(r[7] for r in rows)*1e3:.1f} mV")
    say(min(r[8] for r in rows) > 1.8 and max(r[8] for r in rows) < 3.2 and max(r[9] for r in rows) < 1.2, f"output check pin: {min(r[8] for r in rows):.2f} to {max(r[8] for r in rows):.2f} V when on, {max(r[9] for r in rows):.2f} V or less when shorted (firmware's line is 1.5 V, allow 0.3 V each side; the chip measures up to its 3.3 V supply)")
    print(f"       check pin: {min(r[8] for r in rows):.2f} to {max(r[8] for r in rows):.2f} V on, {max(r[9] for r in rows):.2f} V shorted")

    # 2. timing
    print("2. Turning on and off, a sudden short, and power-up")
    def tran(vs, wd, cmd, tstop, meas, load=(2700,)*4, temp=25, extra="", step="1u"):
        return spice(deck(parts(), vs, wd, cmd, temp, load, 1, extra + f"\n.tran {step} {tstop}\n.control\nrun\n{meas}\n.endc\n.end\n"))
    timing = []
    for t in (-40, 25, 85):
        k = r = tran("Vs s 0 24", "Vwd wd 0 PULSE(0 3.3 1m 1u 1u 5m 100m)", (3.3,)*4, "12m",
                 "meas tran ton trig v(wd) val=1.6 rise=1 targ v(o1) val=18.5 rise=1\nmeas tran toff trig v(wd) val=1.6 fall=1 targ v(o1) val=2 fall=1", temp=t)
        say(0 < r.get("ton", 9) < 1e-3 and 0 < r.get("toff", 9) < 5e-3, f"{t:3} C: on in {r.get('ton',9)*1e6:.0f} us, off in {r.get('toff',9)*1e6:.0f} us after the watchdog changes")
        # the short is at the far end of about 1 m of wire: 0.7 uH and 0.1 ohm
        x = "Lw x1 y1 0.7u\nRw y1 z1 0.1\nSsh z1 0 c 0 SW\n.model SW SW(VT=0.5 RON=0.1 ROFF=1e9)\nVk c 0 PULSE(0 1 1m 100n 100n 2m 100m)"
        r = tran("Vs s 0 27.5", "Vwd wd 0 3.3", (3.3,)*4, "3m", "meas tran ipk max i(Vm1) from=1.02m to=2.9m\nmeas tran imin min i(Vm1) from=1.02m to=2.9m\nmeas tran qpk max i(Vm1) from=0.99m to=1.02m\nmeas tran tpk trig i(Vm1) val=0.1 rise=1 targ i(Vm1) val=0.1 fall=1\nmeas tran qc integ i(Vm1) from=1m to=1.02m\nmeas tran v2 min v(o2) from=0.99m to=2.9m", temp=t, extra=x, step="5n")
        say(r["ipk"] - r["imin"] < 2e-3 and r["v2"] > 18.5, f"{t:3} C: sudden short settles to {r['ipk']*1e3:.1f} mA without oscillating (ripple {(r['ipk']-r['imin'])*1e3:.2f} mA), peak {r['qpk']*1e3:.0f} mA, above 100 mA for {r.get('tpk',9)*1e6:.2f} us; output 2 stays at {r['v2']:.1f} V")
        timing.append((t, k["ton"]*1e6, k["toff"]*1e6, r["qpk"]*1e3, r["tpk"]*1e6, r["ipk"]*1e3, r["v2"]))
    save("timing", ["temp C", "on us", "off us", "short peak mA", "peak lasts us", "short settles mA", "other output V"], timing)
    for name, rise in (("fast plug-in", "10u"), ("slow", "10m")):
        r = tran(f"Vs s 0 PWL(0 0 1m 0 {1.01 if rise=='10u' else 11}m 27.5 20m 27.5)", "Vwd wd 0 0", (0,)*4, "20m", "meas tran vpk max v(o1)\nmeas tran mpk max v(m)")
        say(r["vpk"] < 1, f"24 V arriving ({name}, {rise}) with the processor dead: output peaks at {r['vpk']*1e3:.0f} mV")

    # 3. every single part, open and shorted
    print("3. One failed part at a time: can output 1 stay on?")
    P = parts(); faults = []
    for n, (k, nodes, v) in P.items():
        if re.match(r"[RQCD][a-z]+[234]$", n): continue
        ns = nodes.split()
        if k == "Q":
            c, b, e = ns
            faults += [(n, "C-E short", ("short", c, e)), (n, "C-B short", ("short", c, b)), (n, "B-E short", ("short", b, e)), (n, "all shorted", ("short3", c, b, e)),
                       (n, "collector open", ("pin", 0)), (n, "base open", ("pin", 1)), (n, "emitter open", ("pin", 2))]
        else: faults += [(n, "shorted", ("short", *ns)), (n, "open", ("cut",))]
    faults += [("CMD1", "pin stuck high", ("cmd",)), ("WD_OK", "stuck high", ("wd",))]
    def apply(n, f):
        p = {k: list(v) for k, v in parts().items()}
        if f[0] == "short": p["Xf"] = ["R", f"{f[1]} {f[2]}", 0.05]; p["Rfault"] = p.pop("Xf")
        if f[0] == "short3": p["Rfa"] = ["R", f"{f[1]} {f[2]}", 0.05]; p["Rfb"] = ["R", f"{f[2]} {f[3]}", 0.05]
        if f[0] == "cut": del p[n]
        if f[0] == "pin":
            ns = p[n][1].split(); old = ns[f[1]]; ns[f[1]] = "open"; p[n][1] = " ".join(ns); p["Rfo"] = ["R", f"open {old}", 1e9]
        return p
    bad, by_cmd, by_wd, table = [], [], [], []
    def one(k):
        n, what, f = k
        p = apply(n, f); hi = 27.5; sc = f[0] == "cmd"; sw = f[0] == "wd"
        cmdoff = op(p, hi, 3.3, (3.3 if sc else 0, 3.3, 3.3, 3.3)); wdoff = op(p, hi, 3.3 if sw else 0, (3.3,)*4)
        both = op(p, hi, 3.3 if sw else 0, (3.3 if sc else 0, 0, 0, 0)); on = op(p, hi, 3.3, (3.3,)*4)
        return n, what, cmdoff, wdoff, both, on
    for n, what, cmdoff, wdoff, both, on in pool.map(one, faults):
        A, B, C = (max(x[f"v(o{i})"] for i in k) for x, k in ((cmdoff, "1"), (wdoff, "1234"), (both, "1234"))); n = REF.get(n, n); tag = f"{n} {what}"
        table.append((n, what, on["v(o1)"], A, B, C, on["v(os1)"], cmdoff["v(os1)"], wdoff["v(ms)"], min(on[f"v(o{i})"] for i in "234"), max(x[f"i(vpin{i})"] for x in (on, cmdoff, wdoff, both) for i in range(5))*1e3))
        if C > 2: bad.append(f"{tag}: {C:.1f} V")
        if A > 2: by_cmd.append((tag, A, cmdoff["v(os1)"]))
        if B > 2: by_wd.append((tag, B, wdoff["v(ms)"]))
        if A > 2 and B > 2: bad.append(f"{tag}: neither switch alone clears it")
    save("faults", ["part", "fault", "on V", "command off V", "heartbeat stopped V", "both off V", "sense on V", "sense command off V", "master sense heartbeat stopped V", "other outputs on V", "worst pin current mA"], table)
    worst = max(table, key=lambda r: r[-1]); say(worst[-1] < 3, f"highest current into any reading pin in any fault: {worst[-1]:.2f} mA ({worst[0]} {worst[1]})")
    say(not bad, f"{len(faults)} faults tried; with both the command and the heartbeat removed, none leaves an output on" if not bad else "; ".join(bad))
    print("   Faults the command alone cannot clear (stopping the heartbeat does), and what the output's check pin reads:")
    for t, v, s in by_cmd: print(f"     {t:28} {v:5.1f} V   sense {s:.2f} V")
    print("   Faults the heartbeat alone cannot clear (the command does), and what the master sense pin reads:")
    for t, v, s in by_wd: print(f"     {t:28} {v:5.1f} V   sense {s:.2f} V")

    # 4. CAN light
    print("4. CAN light")
    for t in (-40, 25, 85):
        r = {x: spice(f"can\nVs s 0 3.3\nVr rx 0 {v}\nR13 rx b 10k\nQ6 c b s MMBT5401\nR14 c l 1k\nD1 l 0 LED\n{LED}{MODELS}.options temp={t}\n.control\nop\nprint i(Vs) v(c)\n.endc\n.end\n") for x, v in (("on", 0.4), ("off", 3.2))}   # the CAN chip drives this pin almost unloaded, so it sits near 3.3 V
        i = {k: v["v(c)"] for k, v in r.items()}
        ma = -r["on"]["i(vs)"]*1e3; off = -r["off"]["i(vs)"]*1e6; say(0.5 < ma < 5 and off < 20, f"{t:3} C: {ma:.1f} mA on, {off:.2f} uA off")
    raise SystemExit(bool(fails))
