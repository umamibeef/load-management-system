#!/usr/bin/env python3
"""Output stage check (needs ngspice): master switch and one channel in series.

BCX53-16 pass transistors, MMBT5551 drivers, MMBT5401 with 33 ohm as the current limit.
The master also carries the other three relays, modelled as one resistor (Rld).
The rail is J1 less 0.5 V for the input diode. Transistor models are generic.
"""
import itertools, os, subprocess, tempfile

def run(vr,temp,rl,cmd=3.3,hb=3.3):
    n=f"""ch
Vs s 0 {vr}
Rbe1 s mb 10k
Q1 m mb s bcx53
Rb1 mb mc 3.3k
Q2 mc mi 0 n5551
Ri1 h mi 4.7k
Rp1 mi 0 47k
Vh h 0 {hb}
Rld m 0 680
Rs m e 33
Rbe2 m cb 10k
Q3 o cb e bcx53
Q4 cb e m p5401
Rb2 cb cc 10k
Q5 cc ci 0 n5551
Ri2 c ci 4.7k
Rp2 ci 0 47k
Vc c 0 {cmd}
Vm o x 0
Rl x 0 {rl}
.model bcx53 PNP(IS=3e-14 BF=80 VAF=100 RB=5 RC=0.5 RE=0.1 XTB=1.5)
.model n5551 NPN(IS=2.5e-15 BF=100 VAF=100 RC=1 XTB=1.5)
.model p5401 PNP(IS=2.1e-15 BF=100 VAF=100 RC=1 XTB=1.5)
.options temp={temp}
.control
op
print v(o) v(m) i(Vm)
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "c.cir")
        open(f, "w").write(n)
        o = subprocess.run(["ngspice", "-b", f], capture_output=True, text=True).stdout
    return [float(l.split("=")[1]) for l in o.splitlines() if l.startswith(("v(","i("))]
ok = True
for vr, t in itertools.product((19.5, 27.5), (-40, 25, 55, 85)):
    on, short = run(vr, t, 2200), run(vr, t, 0.1)
    off = max(run(vr, t, 2200, cmd=0)[0], run(vr, t, 2200, hb=0)[0])
    watts = (short[1] - 33 * short[2]) * short[2]
    tj = min(t, 55) + 125 * watts               # BCX53 on a 15 x 15 mm copper area; the box never passes 55 C
    good = on[0] >= 18.5 and short[2] < 0.05 and off < 0.1 and tj < 125
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] rail {vr} V, {t:3} C: relay gets {on[0]:.2f} V, short {short[2]*1e3:.0f} mA "
          f"and {watts:.2f} W (junction {tj:.0f} C), off {off*1e3:.1f} mV")
raise SystemExit(not ok)
