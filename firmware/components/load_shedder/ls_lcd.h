#pragma once
// When to talk to the door display: finds it, starts it, starts it again when it comes back, and redraws only when something changed.
// L is the driver: ESPHome's on the ESP32, a copy that sends the same bytes in the simulator.
#include "ls_util.h"
namespace ls {
template<class L> struct LcdLoop {
  Screen shown; bool lit = false, up = false; bool asked = false, seen = false; uint32_t ping_at = 0, init_at = 0, drawn_at = 0;
  LcdLoop() { shown.clear(); }
  bool draw_due(uint32_t now, const Screen &s, bool light) const { if (!up || now - drawn_at < 250) return false; if (light != lit) return true; for (int r = 0; r < ROWS; r++) if (!same(s.c[r], shown.c[r])) return true; return false; }
  // Read the display's I2C chip every 2 seconds, and right before every write, because writing hides that it lost power
  bool ping_due(uint32_t now, const Screen &s, bool light) { if (asked && now - ping_at < 2000 && !draw_due(now, s, light)) return false; asked = true; ping_at = now; return true; }
  // pins: what the chip answered. It starts with every pin high, and the driver always leaves R/W (2) and E (4) low
  void pinged(uint32_t now, bool there, uint8_t pins, bool light, L &lcd) {
    if (!there) { up = seen = false; return; }
    if (up && !(pins & 6) && now - init_at <= 600000) return;      // also every 10 minutes, in case static scrambled it
    if ((!up || pins & 6) && !seen) { up = false; seen = true; ping_at = now - 1900; return; }      // it needs 40 ms after power: look again in 100 ms
    lcd.setup(); init_at = now; shown.c[0][0] = 0; lit = !light; up = true; seen = false;
  }
  void step(uint32_t now, const Screen &s, bool light, L &lcd) {
    if (!draw_due(now, s, light)) return;
    if (light != lit) lit = light, light ? lcd.backlight() : lcd.no_backlight();
    for (int r = 0; r < ROWS; r++) if (!same(s.c[r], shown.c[r])) { shown = s; drawn_at = now; lcd.update(); return; }
  }
};
}  // namespace ls
