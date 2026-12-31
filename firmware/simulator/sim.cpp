// The page's side of the pretend house. Built for WebAssembly without any library.
#include <stddef.h>
inline void *operator new(size_t, void *p) noexcept { return p; }
extern "C" { void *memset(void *d, int v, size_t n) { auto *p = (unsigned char *) d; while (n--) *p++ = (unsigned char) v; return d; } void *memcpy(void *d, const void *s, size_t n) { auto *p = (unsigned char *) d; auto *q = (const unsigned char *) s; while (n--) *p++ = *q++; return d; } void *memmove(void *d, const void *s, size_t n) { auto *p = (unsigned char *) d; auto *q = (const unsigned char *) s; if (p < q) while (n--) *p++ = *q++; else while (n--) p[n] = q[n]; return d; } int __cxa_atexit(void (*)(void *), void *, void *) { return 0; } }
void operator delete(void *, size_t) noexcept {}
#include "../test/house.h"
using namespace ls;
alignas(16) static unsigned char mem[sizeof(House)]; static House &h = *reinterpret_cast<House *>(mem); static char text[21];
#define OUT extern "C" __attribute__((visibility("default")))
OUT void init(int set_up) {
  new (mem) House(); static const char *const N[] = {"Range", "Dryer", "Water heater", "Car charger"}; static const int W[] = {6200, 4800, 3800, 7200};
  for (int i = 0; i < CH; i++) h.c[i].load_w = W[i];
  if (!set_up) return;
  h.box.set[K_CIRCUITS] = 4; for (int i = 0; i < CH; i++) { h.box.cset[i][C_CHECKED] = 1; h.box.cset[i][C_BREAKER] = i == 3 ? 60 : 40; }
  h.run(6000); for (int i = 0; i < CH; i++) h.base.rename(1, i, N[i]); h.base.rename(1, 4, "Garage"); h.base.accept(1); h.run(90000);
}
OUT void run(int ms) { h.run((uint32_t) ms); }
OUT void button(int i, int down) { h.button[i] = down; }
OUT void *screen() { h.ui.draw(); return h.ui.scr.c; }
OUT int get(int what, int i) {
  switch (what) {
    case 0: return h.ui.light; case 1: return h.box.out.r << 16 | h.box.out.g << 8 | h.box.out.b; case 2: return h.c[i].closed; case 3: return h.box.out.cmd[i]; case 4: return h.rail; case 5: return h.base.shed; case 6: return h.base.shed ? -1 : h.base.wait_left();
    case 7: return h.base.box[0].accepted; case 8: return h.base.box[0].known; case 9: return h.box.fault_count(); case 10: return h.base.permits >> i & 1; case 11: return h.c[i].load_w; case 12: return h.base.box[0].m[i].ok ? h.base.box[0].m[i].w : -99999; case 13: return (int) (h.t / 1000); case 14: return h.box.locked; case 15: return h.base.box[0].online; case 16: return (int) ((h.t - h.base_t0) % 4000);
  }
  return 0;
}
OUT void set(int what, int i, int v) {
  Circuit &c = h.c[i];
  switch (what) {
    case 0: h.base.contact = v; break; case 1: h.cable = v; break; case 2: h.base.accept(1); break; case 3: c.load_w = v; break; case 5: h.stalled = v; break; case 6: h.trunk_mv = v; break; case 7: h.temp = v; break; case 8: h.fitted = v; break; case 9: h.reboot(); break;
    case 4: c.welded = v == 1; c.coil_open = v == 2; c.relay_short = v == 3; c.meter_dead = v == 4; c.reversed = v == 5; c.output_stuck = v == 6; c.load_off = v == 7; break;
  }
}
OUT const char *name(int i) { copy(text, h.box.name[i], 20); return text; }
