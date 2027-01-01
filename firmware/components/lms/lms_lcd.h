#pragma once
// When to talk to the display: finds it, starts it, starts it again when it comes back, and redraws only when
// something changed. L is the driver: ESPHome's on the ESP32, a copy that sends the same bytes in the simulator.
#include "lms_glyph.h"

namespace ls {
template <class L>
struct LcdLoop {
  Screen shown, want;
  uint8_t slot[8];
  bool lit = false, up = false;
  bool asked = false, seen = false;
  uint32_t ping_at = 0, init_at = 0, drawn_at = 0;

  LcdLoop() {
    shown.clear();
    want.clear();
    for (auto &g : slot) {
      g = GLYPHS;
    }
  }

  bool draw_due(uint32_t now, const Screen &s, bool light) const {
    if (!up || now - drawn_at < 250) {
      return false;
    }
    if (light != lit) {
      return true;
    }
    for (int r = 0; r < ROWS; r++) {
      if (!same(s.c[r], want.c[r])) {
        return true;
      }
    }
    return false;
  }

  // Read the display's I2C chip every 2 seconds, and right before every write, because writing hides that it lost power
  bool ping_due(uint32_t now, const Screen &s, bool light) {
    if (asked && now - ping_at < 2000 && !draw_due(now, s, light)) {
      return false;
    }
    asked = true;
    ping_at = now;
    return true;
  }

  // pins: what the chip answered. It starts with every pin high, and the driver always leaves R/W (2) and E (4) low
  void pinged(uint32_t now, bool there, uint8_t pins, bool light, L &lcd) {
    if (!there) {
      up = seen = false;
      return;
    }
    // Also every 10 minutes, in case static scrambled it
    if (up && !(pins & 6) && now - init_at <= 600000) {
      return;
    }
    // It needs 40 ms after power: look again in 100 ms
    if ((!up || pins & 6) && !seen) {
      up = false;
      seen = true;
      ping_at = now - 1900;
      return;
    }
    lcd.setup();
    init_at = now;
    want.c[0][0] = 0;
    for (auto &g : slot) {
      g = GLYPHS;
    }
    lit = !light;
    up = true;
    seen = false;
  }

  void step(uint32_t now, const Screen &s, bool light, L &lcd) {
    if (!draw_due(now, s, light)) {
      return;
    }
    if (light != lit) {
      lit = light;
      light ? lcd.backlight() : lcd.no_backlight();
    }
    for (int r = 0; r < ROWS; r++) {
      if (!same(s.c[r], want.c[r])) {
        want = s;
        drawn_at = now;
        glyphs(lcd);
        lcd.update();
        return;
      }
    }
  }

  // Puts the screen's own characters into the controller's 8 places. It prefers a place that nothing on the glass uses,
  // so no old character changes shape
  void glyphs(L &lcd) {
    bool on_glass[8] = {}, keep[8] = {};
    const char *w = want.c[0], *o = shown.c[0];
    constexpr int N = (int) sizeof(want.c);
    for (int i = 0; i < N; i++) {
      if (o[i] >= 1 && o[i] <= 8) {
        on_glass[o[i] & 7] = true;
      }
      if (is_glyph(w[i]) && accent_at(w[i]) < 0) {
        for (int k = 0; k < 8; k++) {
          keep[k] |= slot[k] == (uint8_t) w[i] - 0x80;
        }
      }
    }
    Screen out = want;
    char *t = out.c[0];
    // Symbols first, then letters, which can do without their accent
    for (int n = 0; n < 2 * N; n++) {
      const int i = n % N, accent = accent_at(w[i]);
      if (is_glyph(w[i]) && (accent >= 0) == (n >= N)) {
        const uint8_t g = (uint8_t) ((uint8_t) w[i] - 0x80);
        int k = 0;
        while (k < 8 && slot[k] != g) {
          k++;
        }
        if (k == 8) {
          for (k = 0; k < 8 && (keep[k] || on_glass[k]); k++) {
          }
          if (k == 8) {
            for (k = 0; k < 8 && keep[k]; k++) {
            }
          }
          if (k == 8) {
            Screen::lose(accent < 0);
            t[i] = accent < 0 ? '*' : ACCENT[accent].plain;
            continue;
          }
          slot[k] = g;
          uint8_t d[8];
          for (int r = 0; r < 8; r++) {
            d[r] = GLYPH[g][r];
          }
          lcd.loadchar((uint8_t) k, d);
        }
        keep[k] = true;
        t[i] = (char) (k ? k : 8);  // 8 shows the same as 0, which would end the text
      }
    }
    shown = out;
  }
};
}  // namespace ls
