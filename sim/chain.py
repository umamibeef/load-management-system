#!/usr/bin/env python3
"""The chain that carries commands to the switching modules and their state back, for 1 to 16 modules. Run: python3 chain.py
Each module has a 74HC595 (commands, passed down from module to module) and a 74HC165 (state, passed back up). CLK and LATCH are shared by all of them.
A frame is always 17 bytes, one more than the largest box has modules, to find one too many. LATCH low loads the 165s, and its rising edge puts the shifted bits on the outputs of the 595s.
The driver transistor sits between two command bits, so an output needs ON_A = 1 and ON_B = 0. All ones or all zeros is off.
State byte: 1, 0, ON_A, ON_B, output on, contactor closed, meter chosen, 1. The far end of the chain reads 0, so the controller can count the modules.
ALL OFF is one more wire to every module. High or loose, a module lets go of its command pins and resistors pull them to off. At the start the controller keeps it high and tells every module to turn on: none may.
The controller's rule: a frame that differs from what it sent, or from the number of modules set up, counts as bad. Two bad frames in a row, or three in the last 20, turn the master switch off for good.
FILTER is the least time a wrong command must last before the output follows it, in frames. See the RC in chain_output.py."""
import random, sys
from concurrent.futures import ProcessPoolExecutor
DOWN = ("a", "b", "meter", 0, 0, 0, 0, 0); FILTER = 4; MAX = 16
class Module:
    def __init__(s): s.sr = [random.getrandbits(1) for _ in range(8)]; s.q = [0]*8; s.up = [0]*8; s.clk = 1; s.lat = 1; s.live = True; s.wrong = 0; s.on = False
class Box:
    """fault: (kind, module, detail), present from frame `start`"""
    def __init__(s, n, fault=None, start=0): s.n = n; s.m = [Module() for _ in range(n)]; s.f = fault; s.start = start; s.t = 0; s.master = True; s.allow = True
    def bad(s, kind, i=None): return s.f and s.t >= s.start and s.f[0] == kind and (i is None or s.f[1] == i) and s.f
    def shared(s, wire, i, v):
        """what module i sees on a shared wire"""
        for k in ("open", "stuck"):
            f = s.bad(k+" "+wire)
            if f and (k == "stuck" or f[1] == i): return f[2]
        return v
    def link(s, way, i, v):
        f = s.bad(way, i); return f[2] if f else v
    def q(s, i):
        q = list(s.m[i].q)
        if s.shared("ALL_OFF", i, int(not s.allow)) and not s.bad("deaf", i): q = [0, 1]+[0]*6
        f = s.bad("595 output", i)
        if f: q[f[2][0]] = f[2][1]
        return q
    def state(s, i):
        q = s.q(i); f = s.bad("state pin", i); b = [1, 0, q[0], q[1], int(s.drive(i)), int(s.drive(i)), q[2], 1]
        if f: b[f[2][0]] = f[2][1]
        return b
    def drive(s, i):
        q = s.q(i); f = s.bad("driver", i); on = q[0] == 1 and q[1] == 0
        if f: on = f[2]
        return bool(on and s.master and not s.bad("dead", i))
    def edge(s, clk, lat, d):
        """one change of the shared wires. Every chip reads its neighbour's old value"""
        n = s.n; dn = [s.m[i].sr[7] if not s.bad("dead", i) else 0 for i in range(n)]; up = [s.m[i].up[7] if not s.bad("dead", i) else 0 for i in range(n)]
        for i, m in enumerate(s.m):
            c, l = s.shared("CLK", i, clk), s.shared("LATCH", i, lat); rise = c and not m.clk
            if s.bad("lost clock", i) and rise and random.random() < .02: rise = False
            if rise:
                m.sr = [s.link("down", i, d if i == 0 else dn[i-1])] + m.sr[:7]
                if l: m.up = [s.link("up", i, up[i+1] if i+1 < n else 0)] + m.up[:7]
            if l and not m.lat: m.q = list(m.sr)
            if not l: m.up = s.state(i)[::-1]      # bit 0 of the state leaves first
            m.clk, m.lat = c, l
    def top(s): return s.link("read", 0, 0 if s.bad("dead", 0) else s.m[0].up[7])
    def frame(s, words):
        """sends one frame and returns the states the modules had when it began"""
        s.edge(0, 1, 0); s.edge(0, 0, 0); s.edge(0, 1, 0)     # LATCH: load the states, and act on the frame before
        got = []; bits = [b for w in reversed(words) for b in reversed(w)]; bits = [0]*(8*(MAX+1)-len(bits)) + bits
        for b in bits: s.edge(0, 1, b); got.append(s.top()); s.edge(1, 1, b)
        s.t += 1; return [got[8*i:8*i+8] for i in range(MAX+1)]
def word(on, meter): return [{"a": int(on), "b": int(not on), "meter": int(meter)}.get(x, 0) for x in DOWN]
PROVE = 6; ON = 8      # frames: every module told to turn on while ALL OFF forbids it, and when the outputs get power
def run(n, want, fault=None, start=12, frames=22, setup=None):
    """returns (frame of the alarm or None, longest time a wrong output lasted, was anything visibly wrong)"""
    b = Box(n, fault, start); setup = setup or n; worst = 0; sus = 0; alarm = None; held = [0]*n; wrong = False; sent = before = None; recent = []; off = [0]*n
    for t in range(frames):
        words = [word(1 if t < PROVE else want[i] if i < len(want) else 0, i == t % max(1, setup)) for i in range(setup)]
        b.allow = b.master = t >= ON and alarm is None
        got = b.frame(words)
        for i in range(n):
            w = b.drive(i) and not (i < len(want) and want[i]); held[i] = held[i]+1 if w else 0; worst = max(worst, held[i])
            off[i] = off[i]+1 if t > ON and b.drive(i) != bool(i < len(want) and want[i] and b.master) else 0; wrong |= off[i] >= FILTER      # shorter than that and the next frame has put it right
        if t >= 2:      # a state read now was loaded before this frame's LATCH, so it answers the frame before the last one
            ok = True; go = t >= ON and alarm is None
            for i in range(MAX+1):
                g = got[i]
                if i < setup:
                    s_ = before[i] if go else [0, 1, 0]; ok &= g[:4] == [1, 0, s_[0], s_[1]] and g[6:] == [s_[2], 1]
                    if t > ON: ok &= g[4] == s_[0] and g[5] == s_[0]
                else: ok &= g == [0]*8
            sus = 0 if ok else sus+1
            recent = (recent+[not ok])[-20:]
            if (sus >= 2 or sum(recent) >= 3) and alarm is None: alarm = t; b.master = b.allow = False
        before, sent = sent, words
    return alarm, worst, wrong
def cases(n):
    for i in range(n):
        for w in ("CLK", "LATCH"):
            for v in (0, 1): yield "loose shared contact", (f"open {w}", i, v)
        for w in ("down", "up"):
            for v in (0, 1): yield "loose or shorted link", (w, i, v)
        yield "loose ALL OFF contact", ("open ALL_OFF", i, 1)
        yield "module that ignores ALL OFF", ("deaf", i, 0)
        yield "module without power", ("dead", i, 0)
        yield "missed clock pulses", ("lost clock", i, 0)
        for p in range(3):
            for v in (0, 1): yield "command pin stuck", ("595 output", i, (p, v))
        for p in range(8):
            for v in (0, 1): yield "state pin stuck", ("state pin", i, (p, v))
        yield "driver stuck on", ("driver", i, True); yield "driver stuck off", ("driver", i, False)
    for w in ("CLK", "LATCH"):
        for v in (0, 1): yield "shared wire shorted", (f"stuck {w}", 0, v)
    for v in (0, 1): yield "ALL OFF wire shorted", ("stuck ALL_OFF", 0, v)
    for v in (0, 1): yield "read wire shorted", ("read", 0, v)
SIZES = (1, 2, 3, 4, 8, 12, 16)
def part(job):
    """every fault for one box size and one pattern of circuits switched on"""
    n, p = job; random.seed(n*1000+sum(b << i for i, b in enumerate(p))); out = []
    def tally(kind, r, need=False):
        a, worst, wrong = r; quiet = a is None; out.append((kind, a is not None, quiet and not wrong and not need, quiet and (wrong or need), worst))
    tally("no fault", run(n, p))
    for kind, f in cases(n):
        for start in ((0, 12) if n in (1, 4) else (12,)): tally(kind, run(n, p, f, start, 64 if kind == "missed clock pulses" and n < 5 else 18))
    if all(p):
        for k in range(1, MAX+1):
            if k != n: a, w, _ = run(k, (1,)*n, setup=n, frames=12); tally("wrong number of modules", (a, w, False), True)
    return out
def main():
    jobs = []
    for n in SIZES: random.seed(n); jobs += [(n, p) for p in sorted({(1,)*n, (0,)*n, tuple(i % 2 for i in range(n)), tuple(random.getrandbits(1) for _ in range(n))})]
    tab = {}; fails = 0
    with ProcessPoolExecutor(10) as ex:
        for kind, *r in (x for o in ex.map(part, jobs[::-1]) for x in o):
            t = tab.setdefault(kind, [0, 0, 0, 0, 0]); t[0] += 1
            for i in (0, 1, 2): t[i+1] += r[i]
            t[4] = max(t[4], r[3])
    print("what goes wrong | cases | caught | not caught, but harmless | MISSED | longest wrong output, frames")
    for k, r in tab.items():
        print(" | ".join(map(str, [k]+r))); fails += r[3] + (k == "no fault" and r[1])
        if k != "driver stuck on" and r[4] >= FILTER: fails += 1; print("TOO LONG:", k)
    print(f"{sum(r[0] for r in tab.values())} cases, boxes of {', '.join(map(str, SIZES))} modules, {sum(r[3] for r in tab.values())} missed"); return bool(fails)
if __name__ == "__main__": sys.exit(main())
