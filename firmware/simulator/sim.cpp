// The page's side of the pretend house. Built for WebAssembly without any library.
#include <stddef.h>

inline void *operator new(size_t, void *p) noexcept {
  return p;
}

extern "C" {
void *memset(void *d, int v, size_t n) {
  auto *p = (unsigned char *) d;
  while (n--) {
    *p++ = (unsigned char) v;
  }
  return d;
}

void *memcpy(void *d, const void *s, size_t n) {
  auto *p = (unsigned char *) d;
  auto *q = (const unsigned char *) s;
  while (n--) {
    *p++ = *q++;
  }
  return d;
}

void *memmove(void *d, const void *s, size_t n) {
  auto *p = (unsigned char *) d;
  auto *q = (const unsigned char *) s;
  if (p < q) {
    while (n--) {
      *p++ = *q++;
    }
  } else {
    while (n--) {
      p[n] = q[n];
    }
  }
  return d;
}

int __cxa_atexit(void (*)(void *), void *, void *) {
  return 0;
}
}

void operator delete(void *, size_t) noexcept {}

#include "screens.h"
using namespace ls;
alignas(16) static unsigned char mem[sizeof(House)];
static House &h = *reinterpret_cast<House *>(mem);
static char text[21];
#define OUT extern "C" __attribute__((visibility("default")))

OUT void init(int set_up_) {
  new (mem) House();
  set_up(h, set_up_);
  if (set_up_ > 4) {
    many_circuits(h, set_up_);
  } else if (set_up_ && set_up_ < 4) {
    h.box.set[K_CIRCUITS] = h.fitted = set_up_;
    h.reboot();
    h.run(120000);
  }
}

OUT void language(int fr) {  // before init
  first_language = (uint8_t) fr;
}

OUT void run(int ms) {
  h.run((uint32_t) ms);
}

OUT void button(int i, int down) {
  h.button[i] = down;
}

OUT void *glass() {  // what the display shows: 80 character codes, then the backlight
  static uint8_t g[145];
  for (int r = 0; r < ROWS; r++) {
    for (int i = 0; i < COLS; i++) {
      g[r * COLS + i] = h.door.plugged ? h.door.chip.at(r, i) : (uint8_t) ' ';
    }
  }
  g[80] = h.door.plugged && h.door.chip.light;
  for (int i = 0; i < 64; i++) {
    g[81 + i] = h.door.chip.cgram[i];
  }
  return g;
}

// Every screen, found a piece at a time. The live house is set aside meanwhile
using Finder = Screens<270>;
alignas(16) static unsigned char finder_[sizeof(Finder)], aside[sizeof(House)];
static bool begun = false;
static Finder &fd = *reinterpret_cast<Finder *>(finder_);

OUT const void *glyphs() {
  return GLYPH;
}

OUT int find(int steps) {
  if (!begun) {
    new (finder_) Finder(h);
    begun = true;
  }
  Finder::bytes(aside, mem);
  bool more = true;
  while (steps-- && more) {
    more = fd.step();
  }
  Finder::bytes(mem, aside);
  return more;
}

OUT int found() {
  return begun ? fd.n : 0;
}

OUT void *shot(int i) {
  return fd.shot[i].scr.c;
}

OUT const char *shot_name(int i) {
  return fd.shot[i].name;
}

OUT int shot_group(int i) {
  return fd.shot[i].group;
}

OUT void open_shot(int i) {
  fd.load(i);
}

OUT int get(int what, int i) {
  switch (what) {
    case 0:
      return h.ui.light;
    case 1:
      return (h.box.out.r >> 4) << 16 | (h.box.out.g >> 4) << 8 | h.box.out.b >> 4;
    case 2:
      return h.c[i].closed;
    case 3:
      return h.box.out.cmd[i];
    case 4:
      return h.rail;
    case 5:
      return h.base.shed;
    case 6:
      return h.base.shed ? -1 : h.base.wait_left();
    case 7:
      return h.base.box[0].accepted;
    case 8:
      return h.base.box[0].known;
    case 9:
      return h.box.fault_count();
    case 10:
      return h.base.permits >> i & 1;
    case 11:
      return h.c[i].load_w;
    case 12:
      return h.base.box[0].m[i].ok ? h.base.box[0].m[i].w : -99999;
    case 13:
      return (int) (h.t / 1000);
    case 14:
      return h.box.locked;
    case 15:
      return h.base.box[0].online;
    case 16:
      return (int) ((h.t - h.base_t0) % 4000);
  }
  if (what == 17) {
    return h.base.contact;
  }
  if (what == 18) {
    return h.cable;
  }
  if (what == 19) {
    return h.door.plugged;
  }
  if (what == 20) {
    return h.stalled;
  }
  if (what == 21) {
    return h.trunk_mv;
  }
  if (what == 22) {
    return h.temp;
  }
  if (what == 24) {
    return h.box.circuits();
  }
  if (what == 25) {
    return h.box.first_fault(i);
  }
  if (what == 26) {
    return h.base.limit * 100;
  }
  if (what == 27) {
    return h.base.box[0].priority[i] + 1;
  }
  if (what == 28) {
    return h.base.box[0].size[i] * 100;
  }
  if (what == 29) {
    return h.base.counted() * 100;
  }
  if (what == 23) {
    const Circuit &c = h.c[i];
    return c.welded         ? 1
           : c.coil_open    ? 2
           : c.relay_short  ? 3
           : c.meter_dead   ? 4
           : c.reversed     ? 5
           : c.output_stuck ? 6
           : c.load_off     ? 7
           : c.no_volts     ? 8
                            : 0;
  }
  return 0;
}

OUT void set(int what, int i, int v) {
  Circuit &c = h.c[i];
  switch (what) {
    case 0:
      h.base.contact = v;
      break;
    case 1:
      h.cable = v;
      break;
    case 2:
      h.base.accept(1);
      break;
    case 3:
      c.load_w = v;
      break;
    case 5:
      h.stalled = v;
      break;
    case 6:
      h.trunk_mv = v;
      break;
    case 7:
      h.temp = v;
      break;
    case 8:
      h.fitted = v;
      break;
    case 9:
      if (h.stalled) {
        h.reboot();
        break;
      }
      h.box.restart = true;
      h.ui.light = true;
      break;
    case 10:
      h.door.plug(v, h.t);
      break;
    case 11:
      h.door.scramble();
      break;
    case 4:
      c.welded = v == 1;
      c.coil_open = v == 2;
      c.relay_short = v == 3;
      c.meter_dead = v == 4;
      c.reversed = v == 5;
      c.output_stuck = v == 6;
      c.load_off = v == 7;
      c.no_volts = c.no_amps = v == 8;
      if (v == 8) {
        h.box.in.rd[i].dv = h.box.in.rd[i].ma = h.box.in.rd[i].dw = 0;
        h.box.cset[i][C_HAS_V] = h.box.cset[i][C_HAS_A] = 0;  // as if the wiring check had found none
      }
      break;
    case 12:
      h.base.limit = v / 100;
      break;
    case 13:
      h.base.box[0].priority[i] = (uint8_t) (v - 1);
      break;
    case 14:
      h.base.box[0].size[i] = (uint8_t) (v / 100);
      h.base.box[0].leg[i] = LEG_BOTH;  // the page has no choice of leg
      break;
    case 15:  // a power dip: the contactors let go, and the 24 V stays on
      for (auto &c : h.c) {
        c.coil_open = v;
      }
      break;
  }
}

OUT const char *name(int i) {
  copy(text, h.box.name[i], 20);
  return text;
}
