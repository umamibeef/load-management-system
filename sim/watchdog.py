#!/usr/bin/env python3
"""Worst-case timing of the 74HC123 safety cutoff: t = K * R * C.

K is 0.45 typical. TI's CD74HC123 data sheet gives 38.2 to 51.8 us for a 45 us
pulse at 5 V over temperature. K also shifts at 3.3 V, so 10 % is added on both
sides as an allowance. Confirm the time on the first board.
"""
K, R, C = 0.45, 110e3, 1e-6
KLO, KHI = 38.2/45*0.9, 51.8/45*1.1
RT, CT = 0.01, 0.25          # 1 % resistor; 10 % X7R capacitor plus 15 % temperature
LEAK = 0.10                  # chip input leakage, 1 uA maximum, against the charging current
SWITCH, EDGE = 5e-3, 2e-3    # master switch turn-off; time between trigger edges
typ = K*R*C
lo, hi = typ*KLO*(1-RT)*(1-CT)*(1-LEAK), typ*KHI*(1+RT)*(1+CT)*(1+LEAK)
print(f"timeout {lo*1e3:.0f} to {hi*1e3:.0f} ms, typical {typ*1e3:.0f} ms")
print(f"outputs off within {(hi+SWITCH)*1e3:.0f} ms of the last pulse (limit 100 ms)")
print(f"rides through a stall of {(lo-EDGE)*1e3:.0f} ms")
raise SystemExit(hi+SWITCH > 0.1)
