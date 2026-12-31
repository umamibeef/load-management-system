#!/usr/bin/env python3
"""SPICE check of a switching module's output at every combination of the two command bits, and against short wrong commands (needs ngspice and the models named in transistors.py). Run: python3 chain_output.py
The circuit is the one in transistors.py. Logic levels are taken as 3.0 to 3.45 V."""
import itertools, sys
from concurrent.futures import ThreadPoolExecutor
import transistors as T
bad = 0
def say(ok, s):
    global bad; bad += not ok; print(f"[{'PASS' if ok else 'FAIL'}] {s}")
def op(vr, v33, a, b, temp, gain, load=2700):
    """a, b: 0, 1 or None for disconnected"""
    pins = ("loose",) if a is None else ((a*v33, b*v33),)
    d = T.deck(T.parts(), f"Vs s 0 {vr}", "Vwd wd 0 2.9", pins*4, temp, (load,)*4, gain, ".control\nop\nprint v(m) v(o1) i(Vm1) v(eb1) v(db1)\n.endc\n.end\n")
    return T.spice(d.replace("Vp33 p33 0 3.3", f"Vp33 p33 0 {v33}"))
def tran(vr, v33, temp, gain, width):
    """a wrong command lasting `width` ms: returns the highest output"""
    d = T.deck(T.parts(), f"Vs s 0 {vr}", "Vwd wd 0 2.9", [(f"PULSE(0 {v33} 1m 1u 1u {width}m 1)", f"PULSE({v33} 0 1m 1u 1u {width}m 1)")]*4, temp, (2700,)*4, gain, f".control\ntran 20u {width+40}m\nmeas tran top MAX v(o1)\nmeas tran rise WHEN v(o1)=5 RISE=1\nmeas tran fall WHEN v(o1)=5 FALL=1\n.endc\n.end\n")
    return T.spice(d)
if __name__ == "__main__":
    C = list(itertools.product((19.0, 24.0, 28.0), (3.0, 3.45), (-40, 25, 85), (.5, 1)))
    with ThreadPoolExecutor(6) as ex:
        on = list(ex.map(lambda c: op(c[0], c[1], 1, 0, c[2], c[3]), C)); w = min(range(len(C)), key=lambda k: on[k]["v(o1)"]/C[k][0]); drop = max(c[0]-r["v(o1)"] for c, r in zip(C, on))
        say(drop < 1.2, f"on: the relay gets the supply less {drop:.2f} V at most, {len(C)} combinations")
        for name, a, b in (("both bits 0", 0, 0), ("both bits 1", 1, 1), ("off command", 0, 1), ("ALL OFF, chip disconnected", None, None)):
            r = max(x["v(o1)"] for x in ex.map(lambda c: op(c[0], c[1], a, b, c[2], c[3]), C)); say(r < .5, f"{name}: at most {r*1000:.0f} mV at the relay")
        sh = [abs(x["i(vm1)"])*1000 for x in ex.map(lambda c: op(c[0], c[1], 1, 0, c[2], c[3], 1), C)]; say(max(sh) < 30, f"output shorted to GND: {min(sh):.0f} to {max(sh):.0f} mA")
        H = [c for c in C if c[0] != 24]
        r = max(x["top"] for x in ex.map(lambda c: tran(*c, 4), H)); say(r < 2, f"a wrong command for 4 ms: the output reaches {r:.2f} V at most, and the relay needs far more to pull in")
        q = list(ex.map(lambda c: tran(*c, 100), H)); say(True, f"a real command: on after {min(x['rise'] for x in q)*1000-1:.0f} to {max(x['rise'] for x in q)*1000-1:.0f} ms, off after {min(x['fall'] for x in q)*1000-101:.0f} to {max(x['fall'] for x in q)*1000-101:.0f} ms")
    sys.exit(bool(bad))
