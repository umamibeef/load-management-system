#pragma once
// The door display's electronics: a PCF8574 on I2C, and the ST7066U controller of the Newhaven NHD-0420AZ-FSW-GBW-33V3
// behind it. Commands, times and addresses are from the display's data sheet. Commands that come too early are ignored,
// as in the real chip, and counted.
#include "../components/load_shedder/ls_lcd.h"

namespace ls {
struct LcdChip {
  uint8_t ddram[128], cgram[64];
  int ac = 0, shift = 0, inits = 0, early = 0;
  bool cg = false, four = false, half = false, inc = true, slide = false, on = false, cursor = false, blink = false,
       two = false, light = true;
  uint8_t hi = 0, pins = 0;
  uint64_t busy = 0;

  LcdChip() {
    for (auto &b : ddram) {
      b = ' ';
    }
    for (auto &b : cgram) {
      b = 0;
    }
  }

  void power(uint64_t us) {
    *this = LcdChip();
    pins = 0xff;
    busy = us + 40000;
  }

  // P0 RS, P1 R/W, P2 E, P3 backlight, P4 to P7 data. The chip reads on E's falling edge
  void port(uint8_t v, uint64_t us) {
    if (pins & 4 && !(v & 4) && !(v & 2)) {
      latch(v >> 4, v & 1, us);
    }
    light = v & 8;
    pins = v;
  }

  void latch(uint8_t n, bool rs, uint64_t us) {
    if (us < busy) {
      early++;
      return;
    }
    if (four && !half) {
      hi = n;
      half = true;
      return;
    }
    uint8_t b = four ? (uint8_t) (hi << 4 | n) : (uint8_t) (n << 4);
    half = false;
    rs ? data(b, us) : command(b, us);
  }

  void move(int d) {
    if (cg) {
      ac = (ac + d) & 63;
      return;
    }
    ac += d;
    if (ac == 0x28) {
      ac = 0x40;
    } else if (ac == 0x68) {
      ac = 0;
    } else if (ac < 0) {
      ac = 0x67;
    } else if (ac == 0x3f) {
      ac = 0x27;
    }
  }

  void data(uint8_t b, uint64_t us) {
    (cg ? cgram[ac & 63] : ddram[ac & 127]) = b;
    move(inc ? 1 : -1);
    if (slide && !cg) {
      shift += inc ? 1 : -1;
    }
    busy = us + 37;
  }

  void command(uint8_t b, uint64_t us) {
    busy = us + 37;
    if (b & 0x80) {
      ac = b & 0x7f;
      cg = false;
    } else if (b & 0x40) {
      ac = b & 0x3f;
      cg = true;
    } else if (b & 0x20) {
      four = !(b & 0x10);
      two = b & 8;
      if (!four) {
        busy = us + (++inits == 1 ? 5000 : 160);
      }
    } else if (b & 0x10) {
      int d = b & 4 ? 1 : -1;
      if (b & 8) {
        shift -= d;
      } else {
        move(d);
      }
    } else if (b & 8) {
      on = b & 4;
      cursor = b & 2;
      blink = b & 1;
    } else if (b & 4) {
      inc = b & 2;
      slide = b & 1;
    } else if (b & 2) {
      ac = shift = 0;
      cg = false;
      busy = us + 1520;
    } else if (b & 1) {
      for (auto &d : ddram) {
        d = ' ';
      }
      ac = shift = 0;
      cg = false;
      inc = true;
      busy = us + 1520;
    }
  }

  // The character code that place shows. Line 3 continues line 1, and line 4 continues line 2
  uint8_t at(int row, int col) const {
    static const uint8_t START[] = {0x00, 0x40, 0x14, 0x54};
    int a = START[row] + col, half_ = a & 0x40;
    return on && two ? ddram[half_ | (((a & 0x3f) + shift % 40 + 40) % 40)] : (uint8_t) ' ';
  }
};

// Sends the same bytes with the same pauses as ESPHome 2026.12.3's lcd_pcf8574. test/lcd_esphome.sh compares the two
template <class Wire>
struct LcdDriver {
  Wire &w;
  const Screen *s;
  uint8_t bl = 8;

  LcdDriver(Wire &wire, const Screen *screen) : w(wire), s(screen) {}

  void nibble(uint8_t v) {
    v |= bl;
    w.write(v);
    w.write(v | 4);
    w.wait(1);
    w.write(v);
    w.wait(100);
  }

  void send(uint8_t v, bool rs) {
    nibble((v & 0xf0) | rs);
    nibble((uint8_t) (v << 4) | rs);
  }

  void setup() {
    bl = 8;
    w.write(bl);
    nibble(0x30);
    w.wait(5000);
    nibble(0x30);
    w.wait(5000);
    nibble(0x30);
    w.wait(150);
    nibble(0x20);
    send(0x28, false);
    send(0x0c, false);
    send(0x01, false);
    w.wait(2000);
    send(0x06, false);
    send(0x02, false);
    w.wait(2000);
  }

  void update() {
    static const uint8_t ROW[] = {0, 2, 1, 3};
    for (int i = 0; i < ROWS; i++) {
      if (i == 0) {
        send(0x80, false);
      }
      if (i == 2) {
        send(0xc0, false);
      }
      for (int c = 0; c < COLS; c++) {
        send((uint8_t) s->c[ROW[i]][c], true);
      }
    }
  }

  void loadchar(uint8_t k, const uint8_t *d) {
    send((uint8_t) (0x40 | k << 3), false);
    for (int i = 0; i < 8; i++) {
      send(d[i], true);
    }
  }

  void backlight() {
    bl = 8;
    w.write(bl);
  }

  void no_backlight() {
    bl = 0;
    w.write(bl);
  }
};

// The I2C bus: two bytes with start and stop take 0.2 ms at 100 kHz. Keeps the bytes until their moment has come
struct LcdWire {
  struct B {
    uint64_t at;
    uint8_t v;
  } q[1200];

  int n = 0, k = 0;
  uint64_t clock = 0;

  void wait(uint32_t us) { clock += us; }

  void write(uint8_t v) {
    clock += 200;
    if (n < 1200) {
      q[n++] = {clock, v};
    }
  }
};

// Everything between the firmware's text and the glass
struct Door {
  LcdChip chip;
  LcdWire wire;
  LcdLoop<LcdDriver<LcdWire>> loop;
  LcdDriver<LcdWire> drv{wire, &loop.shown};
  bool plugged = true, there = true;

  void plug(bool in, uint32_t ms) {
    if (in && !plugged) {
      chip.power((uint64_t) ms * 1000);
    }
    plugged = in;
  }

  void scramble() {
    chip.half = !chip.half;
    for (int i = 0; i < 80; i += 3) {
      chip.ddram[i < 40 ? i : i + 24] = (uint8_t) (0x21 + i * 7 % 90);
    }
  }

  void restart(uint32_t ms) {
    loop = LcdLoop<LcdDriver<LcdWire>>();
    wire.n = wire.k = 0;
    wire.clock = (uint64_t) ms * 1000;
  }

  // Every millisecond. Returns whether the firmware misses the display
  bool tick(uint32_t ms, const Screen &s, bool light) {
    const uint64_t us = (uint64_t) ms * 1000;
    while (wire.k < wire.n && wire.q[wire.k].at <= us) {
      if (plugged) {
        chip.port(wire.q[wire.k].v, wire.q[wire.k].at);
      }
      wire.k++;
    }
    if (wire.k < wire.n || wire.clock > us) {
      return !there;  // the driver is still sending
    }
    wire.n = wire.k = 0;
    wire.clock = us;
    if (loop.ping_due(ms, s, light)) {
      there = plugged;
      loop.pinged(ms, there, chip.pins, light, drv);
    }
    loop.step(ms, s, light, drv);
    return !there;
  }
};
}  // namespace ls
