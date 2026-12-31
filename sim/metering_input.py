#!/usr/bin/env python3
"""Simulates the voltage and current inputs of a switching module in ngspice. Run: python3 metering_input.py
MCP39F521 data sheet: up to 600 mV peak between a pair of inputs and 1 V on each pin to read correctly; 2 V on any sensor pin is the absolute limit.
Each pin has a BAV199 to GND, one diode each way. ASSUMED from its data sheet: at most 0.9 V at 1 mA and 1.0 V at 10 mA at 25 C ("stiff"), and a leakier part for the reading error.
Voltage transformer: Magnelab SPT-0375-300, 230 V in, 0.333 V out. ASSUMED: 10 ohm at its output and 100 pF between its two sides. Measure a real one."""
import subprocess, tempfile, re, math, cmath
MOD = """.model t43 D(BV=47.8 IBV=1m RS=2.9 CJO=150p)
.model stiff D(IS=1e-12 N=1.68 RS=3 EG=1.11 CJO=2p)
.model leaky D(IS=4.6e-11 N=1.6 RS=1 EG=1.11 CJO=2p)
"""
def deck(vsrc, csrc, vals={}, analysis="tran 10u 100m", extra="", temp=25, dio="stiff"):
    v = {**{f"R{n}": x for n, x in ((k, "4.7k" if k in (3, 4, 5, 6) else "10k") for k in range(1, 9))}, **{f"C{k}": "10n" for k in range(1, 5)}, **{f"D{k}": 1 for k in (1, 2, 3, 4, 6, 7, 8, 9)}}; v.update(vals)
    z = lambda n, a, m: f"Da{n} m{n} {a} {m}\nDb{n} m{n} 0 {m}\n" if v[f"D{n}"] else ""
    pin = lambda n, k: f"Du{n} {n} 0 {dio}\nDd{n} 0 {n} {dio}\n" if v[f"D{k}"] else ""
    return f"* metering input\n{MOD}.temp {temp}\n{vsrc}\n{csrc}\n{z(1,'va','t43')}{z(2,'vb','t43')}{z(3,'ca','t43')}{z(4,'cb','t43')}" + f"""R1 va vp {v['R1']}
R2 vb vn {v['R2']}
R3 vp 0 {v['R3']}
R4 vn 0 {v['R4']}
R5 ip 0 {v['R5']}
R6 in 0 {v['R6']}
R7 ca ip {v['R7']}
R8 cb in {v['R8']}
C1 vp 0 {v['C1']}
C2 vn 0 {v['C2']}
C3 ip 0 {v['C3']}
C4 in 0 {v['C4']}
Rz1 vp vn 232k
Rz3 ip in 232k
""" + "".join(pin(n, k) for n, k in zip(("vp","vn","ip","in"), (6, 7, 8, 9))) + f".control\n{analysis}\n{extra}\n.endc\n.end\n"
def run(d):
    with tempfile.TemporaryDirectory() as t:
        open(t+"/a.cir", "w").write(d); o = subprocess.run(["ngspice", "-b", t+"/a.cir"], capture_output=True, text=True); s = o.stdout + o.stderr
    r = {m[1]: float(m[2]) for m in re.finditer(r"^(\w+)\s+=\s+([-+0-9.eE]+)", s, re.M)}
    if "failed" in s or "abort" in s or not r: raise SystemExit(d+s)
    return r
PINS = ("vp","vn","ip","in")
PK = "\n".join(f"meas tran hi{p} MAX v({p})\nmeas tran lo{p} MIN v({p})" for p in PINS)
RM = "let dv=v(vp)-v(vn)\nlet di=v(ip)-v(in)\nmeas tran rv RMS dv from=50m to=100m\nmeas tran ri RMS di from=50m to=100m\nmeas tran pv MAX dv from=50m to=100m\nmeas tran pi MAX di from=50m to=100m"
def ac(mains, a="va", b="vb", gnd=""): return f"Vt t1 {b} SIN(0 {mains*.333/230*2**.5} 60)\nRt t1 {a} 10\nRfloat {b} 0 {'1m' if gnd else '100meg'}"
def ct(v, gnd=""): return f"Vc c1 cb SIN(0 {v*2**.5} 60)\nRc c1 ca 10" + ("\nRcg cb 0 1m" if gnd else "")
bad = 0
def row(name, vs, cs, vals={}, analysis="tran 10u 100m", inside=False):
    """every pin must stay within 2 V. inside: also within 1 V, with at most 600 mV peak between a pair. Tried with the clamp diodes at -40 and +85 C; the worse result is shown"""
    global bad; rs = [run(deck(vs, cs, vals, analysis, PK + ("\n"+RM if inside else ""), T)) for T in (-40, 85)]; hi = max(r["hi"+p] for r in rs for p in PINS); lo = min(r["lo"+p] for r in rs for p in PINS); r = rs[0]; top = max(hi, -lo)
    ok = top <= 2 and (not inside or (top <= 1 and max(q[k] for q in rs for k in ("pv", "pi")) <= .6)); bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name:72s} pins {lo:6.2f} to {hi:5.2f} V" + (f"; reads {1e3*r['rv']:.0f} mV and {1e3*r['ri']:.0f} mV RMS" if inside else "")); return r
print("-- normal: pins inside the data sheet range, readings within the chip's range")
row("120 V circuit, CT at full rating", ac(120), ct(.333), inside=True)
row("240 V circuit, CT at 2.5 x rating", ac(240), ct(.8325), inside=True)
row("299 V (the sensor's limit), CT at 2.5 x rating", ac(299), ct(.8325), inside=True)
row("240 V, sensor grounded on one side", ac(240, gnd=1), ct(.333), inside=True)
row("240 V, wires the other way round, grounded", ac(240, "vb", "va", 1), ct(.333), inside=True)
row("CT grounded on one side", ac(240), ct(.333, 1), inside=True)
print("-- surges and static: every pin within 2 V")
for g in ("", 1): row(f"6 kV mains surge between the two input wires{', grounded' if g else ', floating'}", f"Vt t1 vb EXP(0 {6180*.333/230} 0 0.4u 0 68u)\nRt t1 va 10\nRf vb 0 {'1m' if g else '100meg'}", ct(.333), analysis="tran 0.05u 400u uic")
row("6 kV mains surge on both input wires together, through 100 pF", "Vt s 0 EXP(0 6180 0 0.4u 0 68u)\nCt s vb 100p\nRt vb va 10", ct(.333), analysis="tran 0.05u 400u uic")
esd = lambda n: f"Ce e 0 150p IC=8000\nRe e {n} 330"
row("8 kV static discharge into a CT terminal", ac(240), esd("ca")+"\nRc ca cb 10", analysis="tran 0.5n 100u uic")
row("8 kV static discharge into a voltage terminal", esd("va")+"\nRf vb 0 100meg", ct(.333), analysis="tran 0.5n 100u uic")
row("CT giving 20 V RMS during a short circuit", ac(240), ct(20))
print("-- wired wrongly: every pin within 2 V")
row("trunk 28 V DC on a voltage input", "Vt va vb 28\nRf vb 0 1m", ct(.333))
row("trunk 28 V DC, reversed", "Vt va vb -28\nRf vb 0 1m", ct(.333))
row("trunk 28 V DC on a current input", ac(240), "Vz ca cb 28\nRg cb 0 1m")
row("trunk 28 V DC on a current input, reversed", ac(240), "Vz ca cb -28\nRg cb 0 1m")
row("trunk 28 V DC on every sensor wire", "Vt va 0 28\nVu vb 0 28", "Vx ca 0 28\nVy cb 0 28")
row("28 V across the two terminals, voltage + to current -", "Vt va 0 28\nRf vb 0 100meg", "Vx cb 0 1m\nRc ca cb 10")
row("sensors swapped: CT on the voltage input, voltage sensor on the CT input", "Vt va vb SIN(0 .47 60)\nRf vb 0 100meg", ct(.347), inside=True)
print("-- one part failed, 240 V, grounded sensor, full current: every pin within 2 V")
for p in [f"R{n}" for n in range(1, 9)]+[f"C{n}" for n in (1,2,3,4)]:
    for how in ("open", "short"):
        x = {p: "1e12" if how == "open" else "0.01"} if p[0] == "R" else {p: "1f"} if how == "open" else {{"C1":"R3","C2":"R4","C3":"R5","C4":"R6"}[p]: "0.01"}
        row(f"{p} {how}", ac(240, gnd=1), ct(.333), x)
for d in ("D1","D2","D3","D4","D6","D7","D8","D9"): row(f"{d} open", ac(240, gnd=1), ct(.333), {d: 0})
print("-- reading error caused by the clamp diodes: leakiest part at 85 C against no diodes")
for name, m, c in (("240 V, CT at full rating", 240, .333), ("299 V, CT at 1.5 x rating", 299, .5), ("for information, 299 V, CT at 2.5 x rating", 299, .8325), ("120 V, CT at 1 % of rating", 120, .00333)):
    a, b = (run(deck(ac(m, gnd=1), ct(c, 1), v, "tran 10u 100m", RM, 85, "leaky")) for v in ({}, {f"D{k}": 0 for k in (6, 7, 8, 9)})); e = [100*(a[k]/b[k]-1) for k in ("rv", "ri")]; info = name[:3] == "for"; ok = max(map(abs, e)) < .5; bad += not ok and not info; print(f"{'----' if info else 'ok  ' if ok else 'FAIL'} {name}: volts {e[0]:+.3f} %, amps {e[1]:+.3f} %")
print("-- timing match between voltage and current, and noise")
w = 2*math.pi
def h(a, b, c, f): y = 1/b+1/116e3+1j*w*f*c; return (1/y)/(a+1/y)
ph = lambda x: math.degrees(cmath.phase(x)); H = lambda c=10e-9, f=60, a=10e3, b=4.7e3: h(a, b, c, f)
wc = max(abs(ph(H(10e-9*a))-ph(H(10e-9*b))) for a in (.95,1.05) for b in (.95,1.05)); print(f"nominal 0 degrees: both inputs are the same circuit\nworst with 5 % capacitors {wc:.3f} degrees = {100*abs(math.cos(math.pi/3+math.radians(wc))/.5-1):.2f} % in watts at PF 0.5, before calibration")
for f in (1e4, 1e5, 1e6): print(f"{f:9.0f} Hz: {20*math.log10(abs(H(f=f)/H())):6.1f} dB against 60 Hz")
print("ALL PASS" if not bad else f"{bad} FAILED"); raise SystemExit(bool(bad))
