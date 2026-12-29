#!/usr/bin/env python3
"""Worst-case simulation of the heartbeat detector (needs ngspice).

GPIO --Rs--C1--+--D2-->|--+-- reservoir --> LM2903N --> master switch
               D1 to 0 V  Cres || Rb to 0 V

The comparator's thresholds come from a 1 % divider on the 3.3 V rail: 10 k to
3.3 V, 10 k to 0 V, 22 k feedback, 2.2 k pull-up. They follow the rail. The diode
model approximates a BAT85.
"""
import itertools, math, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

# C1 is two 2.2 uF in series and Rb is two 43 k in parallel, so that no single
# shorted capacitor or open resistor defeats the drop-out.
RS, C1, CRES, RB = 220, 1.1e-6, 2.2e-6, 21.5e3
if len(sys.argv) == 5:      # try other values: Rs C1 Cres Rb
    RS, C1, CRES, RB = map(float, sys.argv[1:])
PASS = 1e-3                 # control loop pass: the pin toggles once per pass
CTOL, RTOL = 0.25, 0.01     # X7R: 10 % tolerance plus 15 % temperature; 1 % resistor
ILEAK = 0.5e-6              # comparator bias limit is 0.25 uA; doubled for board leakage

def thresholds(vdd):
    """(falling min, falling max, rising max) over 1 % resistors, 15 mV offset, output low 0 to 0.4 V"""
    fall, rise = [], []
    for t, b, f in itertools.product((0.99, 1.01), repeat=3):
        gt, gb, gf = 1/(10e3*t), 1/(10e3*b), 1/(22e3*f)
        fall += [(vdd*gt + vol*gf)/(gt+gb+gf) for vol in (0, 0.4)]
        gf = 1/(22e3*f + 2.2e3)
        rise.append(vdd*(gt+gf)/(gt+gb+gf))
    return min(fall) - 0.015, max(fall) + 0.015, max(rise) + 0.015

STOP, END = 0.4, 0.9
LIMIT, SWITCH = 100, 5      # ms: R5, and an allowance for the switches to turn off

def run(c1=C1, cr=CRES, rb=RB, vdd=3.3, temp=25, ileak=0, stuck=0, tpass=PASS, extra="", d1=True, short_c1=False):
    net = f"""heartbeat
Vp p 0 PULSE(0 {vdd} 0 1u 1u {tpass-1e-6} {2*tpass})
Bg g 0 V = time < {STOP} ? V(p) : {vdd*stuck}
Rs g a {RS}
{'Rc1 a b 1' if short_c1 else f'C1 a b {c1} IC=0'}
{'D1 0 b dsch' if d1 else 'Rd1 b 0 1e9'}
D2 b r dsch
Cr r 0 {cr} IC=0
Rb r 0 {rb}
Il 0 r {ileak}
{extra}
.model dsch D(IS=2e-7 N=1.02 RS=5 BV=30 IBV=1e-4 CJO=10p EG=0.69 XTI=2)
.options temp={temp}
.tran 50u {END} 0 50u UIC
.control
run
wrdata OUT v(r)
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net.replace("OUT", f"{d}/o"))
        out = subprocess.run(["ngspice", "-b", f"{d}/n.cir"], capture_output=True, text=True)
        path = next((f"{d}/{f}" for f in os.listdir(d) if f.startswith("o")), None)
        assert path, out.stderr + out.stdout
        w = [tuple(map(float, l.split()[:2])) for l in open(path) if l.strip()]
    assert w[-1][0] > END * 0.99, "simulation stopped early"
    vtn_min, vtn_max, vtp_max = thresholds(vdd)
    before = min(v for t, v in w if STOP - 0.05 < t < STOP)
    def fall(th):
        """ms after the stop when the reservoir goes below th for good"""
        above = [t for t, v in w if t >= STOP and v > th]
        return (above[-1] - STOP) * 1e3 if above else 0.0
    return dict(before=before, drop=fall(vtn_min), hold=fall(vtn_max), on=w[-1][1] > vtn_min, margin=before - vtp_max)

def corners(tpass):
    keys = itertools.product((1-CTOL, 1+CTOL), (1-CTOL, 1+CTOL), (1-RTOL, 1+RTOL), (3.2, 3.4), (-40, 25, 85), (-ILEAK, ILEAK), (0, 1))
    jobs = [dict(c1=C1*a, cr=CRES*b, rb=RB*c, vdd=v, temp=t, ileak=i, stuck=s, tpass=tpass) for a, b, c, v, t, i, s in keys]
    with ThreadPoolExecutor(max(1, (os.cpu_count() or 4) - 2)) as ex:
        return list(zip(jobs, ex.map(lambda j: run(**j), jobs)))

ok = True
def check(name, passed, text):
    global ok; ok &= passed
    print(f"[{'PASS' if passed else 'FAIL'}] {name}: {text}")

for tpass in (PASS,):
    res = corners(tpass)
    print(f"\n{len(res)} corner runs, loop pass {tpass*1e3:.0f} ms")
    m = min(r["margin"] for _, r in res)
    check("turns on", m > 0.1, f"reservoir clears the turn-on threshold by at least {m:.2f} V")
    for s, n in ((0, "low"), (1, "high")):
        d = max(r["drop"] for j, r in res if j["stuck"] == s)
        check(f"stuck {n}", d + SWITCH <= LIMIT, f"slowest drop-out {d:.1f} ms + {SWITCH} ms for the switches, limit {LIMIT}")
    print(f"       rides through a stall of at least {min(r['hold'] for _, r in res):.1f} ms")

print("\nSingle part failures, nominal values, pin then stuck high / low:")
FAULTS = {"none": {}, "one C1 shorted": dict(c1=2*C1), "one Rb open": dict(rb=2*RB), "Cres open": dict(cr=1e-11),
          "D1 open": dict(d1=False), "D2 shorted": dict(extra="Rx b r 1"), "D1 shorted": dict(extra="Rx b 0 1"),
          "(both C1 shorted)": dict(short_c1=True), "(both Rb open)": dict(rb=1e9)}
for name, kw in FAULTS.items():
    rs = [run(stuck=s, **kw) for s in (1, 0)]
    off = not any(r["on"] for r in rs)
    if not name.startswith("("): ok &= off
    print(f"  {name:18} " + " / ".join("STAYS ON" if r["on"] else f"off {r['drop']:.0f} ms" for r in rs))
print("\nALL CHECKS PASS" if ok else "\nCHECKS FAILED"); raise SystemExit(not ok)
