#!/usr/bin/env python3
"""Simulates the two inputs of the metering board in ngspice. Run: python3 metering_input.py
ATM90E26 data sheet: up to 600 mV RMS between a pair of inputs to read correctly; each pin -1 V to VDD (3.3 V) at most.
The data sheet gives no safe current into a pin. ASSUMED here: outside that voltage range the chip's own protection diodes conduct, and 10 mA for a
short event or 1 mA continuously does no harm.
ASSUMED transformer: 10 to 1, 1.9 mH and 0.7 ohm of leakage seen at its output (about 5 %). Measure a real one."""
import subprocess, tempfile, re, math, cmath
MOD = """.model t43 D(BV=47.8 IBV=1m RS=2.9 CJO=150p)
.model t5 D(BV=6.4 IBV=10m RS=0.06 CJO=2n)
.model esd D(IS=1e-15 N=1 RS=5)
Vdd vdd 0 3.3
"""
def deck(vsrc, csrc, vals={}, analysis="tran 10u 100m", extra=""):
    v = {**{f"R{n}": x for n, x in ((1,"100k"),(2,"100k"),(3,"1k"),(4,"1k"),(5,"10k"),(6,"10k"),(7,"1k"),(8,"1k"))}, **{f"C{n}": "33n" for n in (1,2,3,4)}, "D1":1, "D2":1, "D3":1, "D4":1}; v.update(vals)
    z = lambda n, a, m: f"Da{n} m{n} {a} {m}\nDb{n} m{n} 0 {m}\n" if v[f"D{n}"] else ""
    pin = lambda n: f"Vs{n} {n} x{n} 0\nDu{n} x{n} vdd esd\nDd{n} 0 x{n} esd\n"
    return f"* metering input\n{MOD}{vsrc}\n{csrc}\n{z(1,'va','t43')}{z(2,'vb','t43')}{z(3,'ca','t5')}{z(4,'cb','t5')}" + f"""R1 va vp {v['R1']}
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
def ac(rms, a="va", b="vb", gnd=""): return f"Vt t1 {b} SIN(0 {rms*2**.5} 60)\nLt t1 t2 1.9m\nRt t2 {a} 0.7\nRfloat {b} 0 {'1m' if gnd else '100meg'}"
def ct(v, gnd=""): return f"Vc c1 cb SIN(0 {v*2**.5} 60)\nRc c1 ca 10" + ("\nRcg cb 0 1m" if gnd else "")
bad = 0
def row(name, vs, cs, vals={}, analysis="tran 10u 100m", limit=None, inside=False):
    """limit: mA allowed into a pin. inside: also needs the reading in range and every pin inside the data sheet voltages"""
    global bad; r = run(deck(vs, cs, vals, analysis, PK + ("\n"+RM if inside else ""))); hi = max(r["hi"+p] for p in PINS); lo = min(r["lo"+p] for p in PINS); mA = 1e3*max(r["cu"+p] for p in PINS)
    ok = (limit is None or mA <= limit) and (not inside or (hi <= 3.3 and lo >= -1 and max(r["rv"], r["ri"]) <= .6)); bad += not ok
    print(f"{'----' if limit is None else 'ok  ' if ok else 'FAIL'} {name:62s} pins {lo:6.2f} to {hi:5.2f} V, {mA:6.3f} mA into the chip" + (f"; reads {1e3*r['rv']:.0f} mV and {1e3*r['ri']:.0f} mV RMS" if inside else "")); return r
print("-- normal: pins inside the data sheet range, readings under 600 mV RMS")
row("24 V AC, CT at full rating", ac(24), ct(.333), inside=True, limit=.01)
row("30 V AC (light load, high line), CT at 1.5 x rating", ac(30), ct(.5), inside=True, limit=.01)
row("30 V AC, transformer grounded on one side", ac(30, gnd=1), ct(.333), inside=True, limit=.01)
row("30 V AC, wires the other way round, grounded", ac(30, "vb", "va", 1), ct(.333), inside=True, limit=.01)
row("CT grounded on one side", ac(24), ct(.333, 1), inside=True, limit=.01)
print("-- surges and static: up to 10 mA into a pin")
for g in ("", 1): row(f"6 kV mains surge (600 V at the transformer){', grounded' if g else ', floating'}", f"Vt t1 vb EXP(0 618 0 0.4u 0 68u)\nLt t1 t2 1.9m\nRt t2 va 0.7\nRf vb 0 {'1m' if g else '100meg'}", ct(.333), analysis="tran 0.05u 400u uic", limit=10)
esd = lambda n: f"Ce e 0 150p IC=8000\nRe e {n} 330"
row("8 kV static discharge into a CT terminal", ac(24), esd("ca")+"\nRc ca cb 10", analysis="tran 0.5n 100u uic", limit=10)
row("8 kV static discharge into a voltage terminal", esd("va")+"\nRf vb 0 100meg", ct(.333), analysis="tran 0.5n 100u uic", limit=10)
row("CT giving 20 V RMS during a short circuit", ac(24), ct(20), limit=10)
print("-- wired wrongly: up to 10 mA into a pin")
row("trunk 28 V DC on a voltage input", "Vt va vb 28\nRf vb 0 1m", ct(.333), limit=10)
row("trunk 28 V DC, reversed", "Vt va vb -28\nRf vb 0 1m", ct(.333), limit=10)
row("wires swapped: 30 V AC on the CT input, CT on the voltage input", "Vt va vb SIN(0 .47 60)\nRf vb 0 100meg", ac(30, "ca", "cb").replace("Vt ","Vu ").replace("Lt ","Lu ").replace("Rt ","Ru ").replace("t1","u1").replace("t2","u2").replace("Rfloat","Rfl2"), limit=10)
print("-- one part failed, 30 V AC grounded, full current: up to 1 mA into a pin")
for p in [f"R{n}" for n in range(1, 9)]+[f"C{n}" for n in (1,2,3,4)]:
    for how in ("open", "short"):
        if p in ("R1","R2") and how == "short": continue
        x = {p: "1e12" if how == "open" else "0.01"} if p[0] == "R" else {p: "1f"} if how == "open" else {{"C1":"R3","C2":"R4","C3":"R5","C4":"R6"}[p]: "0.01"}
        row(f"{p} {how}", ac(30, gnd=1), ct(.333), x, limit=1)
for p, e in (("R1", ac(30, gnd=1)), ("R2", ac(30, "vb", "va", 1))): row(f"{p} short: kills the chip, not judged, resistors fail open", e, ct(.333), {p: "0.01"}, analysis="tran 10u 40m")
for d in ("D1","D2","D3","D4"): row(f"{d} open", ac(30, gnd=1), ct(.333), {d: 0}, limit=1)
print("-- timing match between voltage and current, and noise")
w = 2*math.pi
def h(a, b, c, f): y = (1/b if b else 0)+1/400e3+1j*w*f*c; return (1/y)/(a+1/y)
V, I = (100e3, 1e3), (1e3, 0); ph = lambda x: math.degrees(cmath.phase(x))
print(f"nominal {ph(h(*I,33e-9,60))-ph(h(*V,33e-9,60)):+.4f} degrees")
wc = max(abs(ph(h(*I,33e-9*a,60))-ph(h(*V,33e-9*b,60))) for a in (.95,1.05) for b in (.95,1.05)); print(f"worst with 5 % capacitors {wc:.3f} degrees = {100*abs(math.cos(math.pi/3+math.radians(wc))/.5-1):.2f} % in watts at PF 0.5, before calibration")
for f in (1e4, 1e5, 1e6): print(f"{f:9.0f} Hz: current input {20*math.log10(abs(h(*I,33e-9,f)/h(*I,33e-9,60))):6.1f} dB, voltage input {20*math.log10(abs(h(*V,33e-9,f)/h(*V,33e-9,60))):6.1f} dB against 60 Hz")
print("ALL PASS" if not bad else f"{bad} FAILED"); raise SystemExit(bool(bad))
