#!/usr/bin/env python3
"""What the watchdog chip sees if the 3.3 V supply fails high.

The rail clamp D7 (SMF5.0A) holds the rail between 6.4 V, where it starts to
conduct, and 9.2 V, its rated maximum. R92 and the 5.1 V zener D11 hold the
watchdog's own supply lower, and R98 limits what can come in through the
heartbeat pin. The 74HC123's absolute maximum supply is 7 V, and 20 mA into an input.
"""
R92, R98 = 220*.99, 1000*.99
VZ, IZ, ZZ = 5.4, 5e-3, 60     # BZT52C5V1: highest voltage at 5 mA, and its highest resistance
LIMIT, PIN = 7.0, 20e-3
def clamp(rail):
    # current from the supply through R92, and from a heartbeat pin stuck at the rail voltage through R98
    v = 5.0
    for _ in range(200):
        i = max(0, (rail-v)/R92) + max(0, (rail-v-.6)/R98)
        v += .2*(VZ + ZZ*(i-IZ) - v)
    return v, i, max(0, (rail-v-.6)/R98)
bad = 0
for rail in (6.4, 9.2):
    v, i, p = clamp(rail); ok = v < LIMIT and p < PIN; bad += not ok
    print(f"{'pass' if ok else 'FAIL'}: 3.3 V rail at {rail} V: watchdog supply {v:.1f} V (limit {LIMIT:.0f} V), {p*1e3:.1f} mA into its heartbeat pin (limit 20 mA), zener {v*i*1e3:.0f} mW, R92 {(rail-v)**2/R92*1e3:.0f} mW")
# normal running: enough supply left, and the heartbeat still reads as high
load = .16e-3 + (3.3-.65)/4.7e3 + 3.3/110e3*2; v = 3.3*.97 - load*R92*1.02; hb = 3.3*.97*10/(10+1.01)
ok = v > 2.7 and hb > .7*v; bad += not ok
print(f"{'pass' if ok else 'FAIL'}: normal running: watchdog supply {v:.2f} V, heartbeat {hb:.2f} V against {.7*v:.2f} V needed")
raise SystemExit(bad > 0)
