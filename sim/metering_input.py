#!/usr/bin/env python3
"""Simulates the voltage and current inputs of a circuit module in ngspice. Run: python3 metering_input.py
ATM90E26 data sheet: up to 600 mV RMS between a pair of inputs to read correctly; each pin -1 V to VDD (3.3 V) at most.
The data sheet gives no safe current into a pin. ASSUMED here: outside that voltage range the chip's own protection diodes conduct, and 10 mA for a
short event or 1 mA continuously does no harm.
Voltage transformer: Magnelab SPT-0375-300, 230 V in, 0.333 V out. ASSUMED: 10 ohm at its output and 100 pF between its two sides. Measure a real one."""
import subprocess, tempfile, re, math, cmath
MOD = """.model t43 D(BV=47.8 IBV=1m RS=2.9 CJO=150p)
.model esd D(IS=1e-15 N=1 RS=5)
Vdd vdd 0 3.3
"""
def deck(vsrc, csrc, vals={}, analysis="tran 10u 100m", extra=""):
    v = {**{f"R{n}": x for n, x in ((1,"10k"),(2,"10k"),(3,"100k"),(4,"100k"),(5,"10k"),(6,"10k"),(7,"10k"),(8,"10k"))}, "C1": "3.3n", "C2": "3.3n", "C3": "3.3n", "C4": "3.3n", "D1":1, "D2":1, "D3":1, "D4":1}; v.update(vals)
    z = lambda n, a, m: f"Da{n} m{n} {a} {m}\nDb{n} m{n} 0 {m}\n" if v[f"D{n}"] else ""
    pin = lambda n: f"Vs{n} {n} x{n} 0\nDu{n} x{n} vdd esd\nDd{n} 0 x{n} esd\n"
    return f"* metering input\n{MOD}{vsrc}\n{csrc}\n{z(1,'va','t43')}{z(2,'vb','t43')}{z(3,'ca','t43')}{z(4,'cb','t43')}" + f"""R1 va vp {v['R1']}
R2 vb vn {v['R2']}
R3 vp 0 {v['R3']}
R4 vn 0 {v['R4']}
R5 ca 0 {v['R5']}
R6 cb 0 {v['R6']}
R7 ca ip {v['R7']}
R8 cb in {v['R8']}
C1 vp 0 {v['C1']}
C2 vn 0 {v['C2']}
C3 ip 0 {v['C3']}
C4 in 0 {v['C4']}
Rz1 vp 0 400k
Rz2 vn 0 400k
Rz3 ip 0 400k
Rz4 in 0 400k
""" + "".join(pin(n) for n in ("vp","vn","ip","in")) + f".control\n{analysis}\n{extra}\n.endc\n.end\n"
def run(d):
    with tempfile.TemporaryDirectory() as t:
        open(t+"/a.cir", "w").write(d); o = subprocess.run(["ngspice", "-b", t+"/a.cir"], capture_output=True, text=True); s = o.stdout + o.stderr
    r = {m[1]: float(m[2]) for m in re.finditer(r"^(\w+)\s+=\s+([-+0-9.eE]+)", s, re.M)}
    if "failed" in s or "abort" in s or not r: raise SystemExit(d+s)
    return r
PINS = ("vp","vn","ip","in")
PK = "\n".join(f"let i{p}=abs(i(vs{p}))\nmeas tran hi{p} MAX v({p})\nmeas tran lo{p} MIN v({p})\nmeas tran cu{p} MAX i{p}" for p in PINS)
RM = "let dv=v(vp)-v(vn)\nlet di=v(ip)-v(in)\nmeas tran rv RMS dv from=50m to=100m\nmeas tran ri RMS di from=50m to=100m"
def ac(mains, a="va", b="vb", gnd=""): return f"Vt t1 {b} SIN(0 {mains*.333/230*2**.5} 60)\nRt t1 {a} 10\nRfloat {b} 0 {'1m' if gnd else '100meg'}"
def ct(v, gnd=""): return f"Vc c1 cb SIN(0 {v*2**.5} 60)\nRc c1 ca 10" + ("\nRcg cb 0 1m" if gnd else "")
bad = 0
def row(name, vs, cs, vals={}, analysis="tran 10u 100m", limit=None, inside=False):
    """limit: mA allowed into a pin. inside: also needs the reading in range and every pin inside the data sheet voltages"""
    global bad; r = run(deck(vs, cs, vals, analysis, PK + ("\n"+RM if inside else ""))); hi = max(r["hi"+p] for p in PINS); lo = min(r["lo"+p] for p in PINS); mA = 1e3*max(r["cu"+p] for p in PINS)
    ok = (limit is None or mA <= limit) and (not inside or (hi <= 3.3 and lo >= -1 and max(r["rv"], r["ri"]) <= .6)); bad += not ok
    print(f"{'----' if limit is None else 'ok  ' if ok else 'FAIL'} {name:62s} pins {lo:6.2f} to {hi:5.2f} V, {mA:6.3f} mA into the chip" + (f"; reads {1e3*r['rv']:.0f} mV and {1e3*r['ri']:.0f} mV RMS" if inside else "")); return r
print("-- normal: pins inside the data sheet range, readings under 600 mV RMS")
row("120 V circuit, CT at full rating", ac(120), ct(.333), inside=True, limit=.01)
row("240 V circuit, CT at 1.5 x rating", ac(240), ct(.5), inside=True, limit=.01)
row("299 V (the sensor's limit), CT at 1.5 x rating", ac(299), ct(.5), inside=True, limit=.01)
row("240 V, sensor grounded on one side", ac(240, gnd=1), ct(.333), inside=True, limit=.01)
row("240 V, wires the other way round, grounded", ac(240, "vb", "va", 1), ct(.333), inside=True, limit=.01)
row("CT grounded on one side", ac(240), ct(.333, 1), inside=True, limit=.01)
print("-- surges and static: up to 10 mA into a pin")
for g in ("", 1): row(f"6 kV mains surge between the two input wires{', grounded' if g else ', floating'}", f"Vt t1 vb EXP(0 {6180*.333/230} 0 0.4u 0 68u)\nRt t1 va 10\nRf vb 0 {'1m' if g else '100meg'}", ct(.333), analysis="tran 0.05u 400u uic", limit=10)
row("6 kV mains surge on both input wires together, through 100 pF", "Vt s 0 EXP(0 6180 0 0.4u 0 68u)\nCt s vb 100p\nRt vb va 10", ct(.333), analysis="tran 0.05u 400u uic", limit=10)
esd = lambda n: f"Ce e 0 150p IC=8000\nRe e {n} 330"
row("8 kV static discharge into a CT terminal", ac(240), esd("ca")+"\nRc ca cb 10", analysis="tran 0.5n 100u uic", limit=10)
row("8 kV static discharge into a voltage terminal", esd("va")+"\nRf vb 0 100meg", ct(.333), analysis="tran 0.5n 100u uic", limit=10)
row("CT giving 20 V RMS during a short circuit", ac(240), ct(20), limit=10)
print("-- wired wrongly: up to 10 mA into a pin")
row("trunk 28 V DC on a voltage input", "Vt va vb 28\nRf vb 0 1m", ct(.333), limit=10)
row("trunk 28 V DC, reversed", "Vt va vb -28\nRf vb 0 1m", ct(.333), limit=10)
row("trunk 28 V DC on a current input", ac(240), "Vz ca cb 28\nRg cb 0 1m", limit=10)
row("trunk 28 V DC on a current input, reversed", ac(240), "Vz ca cb -28\nRg cb 0 1m", limit=10)
row("trunk 28 V DC on every sensor wire", "Vt va 0 28\nVu vb 0 28", "Vx ca 0 28\nVy cb 0 28", limit=10)
row("28 V across the two terminals, voltage + to current -", "Vt va 0 28\nRf vb 0 100meg", "Vx cb 0 1m\nRc ca cb 10", limit=10)
row("sensors swapped: CT on the voltage input, voltage sensor on the CT input", "Vt va vb SIN(0 .47 60)\nRf vb 0 100meg", ct(.347), inside=True, limit=.01)
print("-- one part failed, 240 V, grounded sensor, full current: up to 1 mA into a pin")
for p in [f"R{n}" for n in range(1, 9)]+[f"C{n}" for n in (1,2,3,4)]:
    for how in ("open", "short"):
        x = {p: "1e12" if how == "open" else "0.01"} if p[0] == "R" else {p: "1f"} if how == "open" else {{"C1":"R3","C2":"R4","C3":"R5","C4":"R6"}[p]: "0.01"}
        row(f"{p} {how}", ac(240, gnd=1), ct(.333), x, limit=1)
for d in ("D1","D2","D3","D4"): row(f"{d} open", ac(240, gnd=1), ct(.333), {d: 0}, limit=1)
print("-- timing match between voltage and current, and noise")
w = 2*math.pi
def h(a, b, c, f): y = (1/b if b else 0)+1/400e3+1j*w*f*c; return (1/y)/(a+1/y)
V, I = (10e3, 100e3), (10e3, 0); ph = lambda x: math.degrees(cmath.phase(x))
print(f"nominal {ph(h(*I,3.3e-9,60))-ph(h(*V,3.3e-9,60)):+.4f} degrees")
wc = max(abs(ph(h(*I,3.3e-9*a,60))-ph(h(*V,3.3e-9*b,60))) for a in (.95,1.05) for b in (.95,1.05)); print(f"worst with 5 % capacitors {wc:.3f} degrees = {100*abs(math.cos(math.pi/3+math.radians(wc))/.5-1):.2f} % in watts at PF 0.5, before calibration")
for f in (1e4, 1e5, 1e6): print(f"{f:9.0f} Hz: current input {20*math.log10(abs(h(*I,3.3e-9,f)/h(*I,3.3e-9,60))):6.1f} dB, voltage input {20*math.log10(abs(h(*V,3.3e-9,f)/h(*V,3.3e-9,60))):6.1f} dB against 60 Hz")
print("ALL PASS" if not bad else f"{bad} FAILED"); raise SystemExit(bool(bad))
