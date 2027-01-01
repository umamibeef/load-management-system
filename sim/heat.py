#!/usr/bin/env python3
"""How warm the air in each box gets with every circuit on. Run: python3 heat.py
The rise is heat / (3.5 W/m2K x area): a plastic box on a wall, by the usual enclosure formula 1.4 HW + 1.8 HD + 1.8 WD."""
LIMIT = 55                      # C, warmest air allowed inside
K = 3.5                         # W/m2K, plastic. AutomationDirect's enclosure guide
BOX = {"One circuit": (.250, .350, .150, 1), "Two circuits": (.450, .350, .163, 2), "Four circuits": (.634, .534, .180, 4)}
def heat(n, amps, coil, pole, sensor, board):
    wire = 2*.45*1.55e-3        # ohm: two 6 AWG conductors, 0.45 m each, warm
    return n*(coil + 2*pole*amps**2 + wire*amps**2 + sensor) + board
def rise(q, b): h, w, d, _ = b; return q/(K*(1.4*h*w+1.8*h*d+1.8*w*d))
if __name__ == "__main__":
    print("Coil: 13 VA is ABB's figure for the DP60. Its watts, the contact resistance and the voltage sensor's heat are not published, so there are two guesses.")
    print(f"{'':15}{'high guess':^34}{'likely guess':^34}")
    print(f"{'48 A each':15}{'heat':>8}{'rise':>9}{'outside':>10}{'':7}{'heat':>8}{'rise':>9}{'outside':>10}")
    for name, b in BOX.items():
        row = ""
        for g in (dict(coil=13, pole=1e-3, sensor=2, board=4.8), dict(coil=6, pole=.5e-3, sensor=1, board=1.5+.4*b[3])):
            q = heat(b[3], 48, **g); r = rise(q, b); row += f"{q:6.0f} W{r:7.0f} K{LIMIT-r:8.0f} C{'':7}"
        print(f"{name:15}{row}")
    q = 2+4+3+7; print(f"\nThe base unit, with the whole system on: battery unit 2 W, protection up to 4 W, controller about 3 W, PoE splitter up to 7 W. {q} W makes it {rise(q, (.350, .450, .163, 1)):.0f} K warmer than the room")
