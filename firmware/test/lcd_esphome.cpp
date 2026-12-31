// ESPHome's own LCD driver and the simulator's copy must send the same bytes at the same moments, and the simulated
// chip must show the text
#include "esphome/components/lcd_pcf8574/pcf8574_display.h"
#include "../simulator/lcd_chip.h"
std::vector<Sent> sent;
uint64_t clock_us = 0;

struct Rec {
  std::vector<Sent> b;
  uint64_t t = 0;

  void wait(uint32_t us) { t += us; }

  void write(uint8_t v) {
    t += 200;
    b.push_back({t, v});
  }
};

int main() {
  ls::Screen s;
  s.clear();
  s.put(0, 0, "Range    ON     6200W");
  s.put(1, 0, "Dryer    SHED");
  s.put(2, 0, "third line");
  s.put(3, 10, "the fourth");
  static uint8_t buf[80];
  esphome::lcd_pcf8574::PCF8574LCDDisplay d;
  d.set_dimensions(20, 4, buf);
  d.set_writer([&](auto &it) {
    for (int r = 0; r < 4; r++) {
      it.print(0, (uint8_t) r, s.c[r]);
    }
  });
  Rec w;
  ls::LcdDriver<Rec> mine(w, &s);
  auto both = [&](auto f) {
    f(d);
    f(mine);
  };
  both([](auto &x) { x.setup(); });
  both([](auto &x) { x.update(); });
  uint8_t heart[8] = {0, 10, 31, 31, 14, 4, 0, 0};
  both([&](auto &x) { x.loadchar(3, heart); });
  both([](auto &x) { x.no_backlight(); });
  both([](auto &x) { x.update(); });
  both([](auto &x) { x.backlight(); });
  both([](auto &x) { x.setup(); });
  both([](auto &x) { x.update(); });
  bool ok = sent.size() == w.b.size();
  for (size_t i = 0; ok && i < sent.size(); i++) {
    ok = sent[i].at == w.b[i].at && sent[i].v == w.b[i].v;
  }
  ls::LcdChip c;
  for (auto &b : sent) {
    c.port(b.v, b.at);
  }
  bool text = true;
  for (int r = 0; r < 4; r++) {
    for (int i = 0; i < 20; i++) {
      text &= c.at(r, i) == (uint8_t) s.c[r][i];
    }
  }
  printf(
      "%zu bytes from ESPHome's driver, %s the simulator's. The chip shows the text: %s. Commands sent too early: %d\n",
      sent.size(), ok ? "the same as" : "DIFFERENT from", text ? "yes" : "NO", c.early);
  return !(ok && text && !c.early);
}
