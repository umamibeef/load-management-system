// Runs the real firmware through power-up and every kind of power loss, and prints when each signal changes.
// drawings/make_power.py builds and runs this, and draws the timing charts from what it prints.
#include <cstdio>
#include <cstring>
#include <memory>
#include "house.h"
using namespace ls;

struct Run {
  std::unique_ptr<House> h{new House()};
  uint32_t t0 = 0, flips_at = 0;
  bool power = true, v33 = true, beat_was = false;  // power: the house has mains. v33: the box's own 3.3 V
  bool breaker[2] = {true, true};
  int last[16];
  char said[24] = "";

  explicit Run(const char *name) {
    printf("= %s\n", name);
    for (int &v : last) {
      v = -1;
    }
  }

  void see(int k, const char *name, int v) {
    if (last[k] != v) {
      last[k] = v;
      printf("%d %s %d\n", (int) (h->t - t0), name, v);
    }
  }

  void look() {
    House &x = *h;
    if (x.box.out.beat != beat_was) {
      beat_was = x.box.out.beat;
      flips_at = x.t;
    }
    see(0, "house", power);
    see(1, "contact", x.base.contact);
    see(2, "base", x.base_power);
    see(3, "trunk", x.trunk);
    see(4, "v33", v33);
    see(5, "beat", v33 && !x.stalled && x.t - flips_at < 4);
    see(6, "master", x.rail);
    see(7, "allow", v33 && x.box.out.allow && x.rail);
    see(8, "permit0", x.base_power && (x.base.permits & 1));
    see(9, "permit1", x.base_power && (x.base.permits >> 1 & 1));
    see(10, "out0", x.box.in.out_on[0] && x.rail);
    see(11, "out1", x.box.in.out_on[1] && x.rail);
    see(12, "load0", x.c[0].closed && power && breaker[0]);
    see(13, "load1", x.c[1].closed && power && breaker[1]);
    see(14, "heard", v33 && x.box.permit_ok());
    see(15, "locked", x.box.locked);
  }

  void run(uint32_t ms) {
    while (ms--) {
      for (int i = 0; i < 2; i++) {
        h->c[i].coil_open = !power || !breaker[i];
      }
      h->step();
      look();
    }
  }

  void setup() {  // two circuits, accepted and checked
    h->fitted = h->box.set[K_CIRCUITS] = 2;
    h->box.cset[0][C_CHECKED] = h->box.cset[1][C_CHECKED] = 1;
    while (h->t < 9000) {
      h->step();
    }
    h->base.accept(1);
  }

  void ready() {  // and both running for a while
    setup();
    while (h->t < 200000) {
      h->step();
    }
    zero();
  }

  void zero() {
    t0 = h->t;
    look();
  }

  void trunk(bool on) {  // 24 V at the box. The 3.3 V comes from it
    h->trunk = v33 = on;
    h->stalled = !on;
    if (on) {
      h->reboot();
    }
  }

  void base(bool on) {
    h->base_power = on;
    if (on) {  // the base unit starts again with what it saved
      uint8_t d[2048];
      const int n = h->base.save(d);
      const bool c = h->base.contact;
      h->base.~Base();
      new (&h->base) Base();
      h->base.load(d, n);
      h->base.contact = c;
    }
  }
};

int main() {
  {
    Run r("start");  // everything gets power at the same moment
    r.setup();
    r.trunk(false);
    r.base(false);
    r.run(3000);
    r.zero();
    r.trunk(true);
    r.base(true);
    r.run(80000);
  }
  {
    Run r("outage");  // the inverter takes over without a gap
    r.ready();
    r.run(2000);
    r.h->base.contact = false;
    r.run(20000);
    r.h->base.contact = true;
    r.run(80000);
  }
  {
    Run r("dark");  // no power at all for a while, then the inverter, then the grid
    r.ready();
    r.run(2000);
    r.power = false;
    r.h->base.contact = false;
    r.trunk(false);
    r.base(false);
    r.run(8000);
    r.power = true;
    r.trunk(true);
    r.base(true);
    r.run(15000);
    r.h->base.contact = true;
    r.run(80000);
  }
  {
    Run r("cable");  // one trunk cable unplugged, 24 V and data, then plugged in again
    r.ready();
    r.run(2000);
    r.h->cable = false;
    r.trunk(false);
    r.run(10000);
    r.h->cable = true;
    r.trunk(true);
    r.run(50000);
  }
  {
    Run r("blink");  // 24 V gone for a tenth of a second
    r.ready();
    r.run(2000);
    r.trunk(false);
    r.run(100);
    r.trunk(true);
    r.run(50000);
  }
  {
    Run r("flicker");  // the house power drops out, but the 24 V stays on
    r.ready();
    r.run(2000);
    r.power = false;
    r.run(150);
    r.power = true;
    r.run(50000);
  }
  {
    Run r("data");  // only the data wires cut
    r.ready();
    r.run(2000);
    r.h->cable = false;
    r.run(10000);
    r.h->cable = true;
    r.run(50000);
  }
  {
    Run r("hang");  // the remote unit's program stops. The chip restarts itself after 5 seconds
    r.ready();
    r.run(200);
    r.h->stalled = true;
    r.run(5000);
    r.h->stalled = false;
    r.h->reboot();
    r.run(50000);
  }
  {
    Run r("breaker");  // the breaker of circuit 0 turned off and on
    r.ready();
    r.run(2000);
    r.breaker[0] = false;
    r.run(10000);
    r.breaker[0] = true;
    r.run(50000);
  }
  {
    Run r("module");  // the module of circuit 1 fails or is pulled out, then put back, then a restart
    r.ready();
    r.run(2000);
    r.h->c[1].module_out = true;
    r.run(8000);
    r.h->c[1].module_out = false;
    r.run(8000);
    r.h->box.restart = true;
    r.run(50000);
  }
}
