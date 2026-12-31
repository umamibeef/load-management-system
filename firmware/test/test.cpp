// Runs the real firmware against the pretend house. Build and run with ./test.sh
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <memory>
#include <random>
#include <set>
#include <fstream>
#include "../simulator/screens.h"
#include "../components/lms/lms_meter.h"
using namespace ls;
static int bad = 0, good = 0;
static const char *name_ = "";

static void check(bool ok, const char *what, int line) {
  ok ? good++ : bad++;
  if (!ok) {
    printf("FAIL line %d, %s: %s\n", line, name_, what);
  }
}

#define CHECK(x) check(x, #x, __LINE__)

static bool shows(House &h, const char *t) {
  h.ui.draw();
  for (auto &r : h.ui.scr.c) {
    if (strstr(r, t)) {
      return true;
    }
  }
  return false;
}

static void show(House &h, const char *t = "") {
  h.ui.draw();
  printf("  +--------------------+ %s\n", t);
  for (auto &r : h.ui.scr.c) {
    printf("  |%s|\n", r);
  }
}

static bool soon(House &h, const char *t, int ms = 9000) {
  for (int i = 0; i < ms; i += 50) {
    if (shows(h, t)) {
      return true;
    }
    h.run(50);
  }
  return false;
}

static void ready(House &h, int n = 4) {  // a box that is set up, accepted and running
  h.fitted = n;
  h.box.set[K_CIRCUITS] = n;
  for (int i = 0; i < CH; i++) {
    h.box.cset[i][C_CHECKED] = 1;
  }
  h.run(9000);
  h.base.accept(1);
  h.run(60000 + 5000 * n + 35000);
}

static int on(House &h) {
  int n = 0;
  for (auto &c : h.c) {
    n += c.closed;
  }
  return n;
}

// Presses the button beside the words, paging down when needed
static void pick(House &h, const char *t) {
  for (int p = 0; p < 9; p++) {
    h.ui.draw();
    for (int r = 0; r < 4; r++) {
      if (strstr(h.ui.scr.c[r], t)) {
        h.press(r);
        return;
      }
    }
    h.press(3);
  }
  printf("FAIL %s: no menu line \"%s\"\n", name_, t);
  show(h);
  bad++;
}

struct T {
  const char *n;
  void (*f)();
};

static std::vector<T> all;

struct Add {
  Add(const char *n, void (*f)()) { all.push_back({n, f}); }
};

#define TEST(id, text)         \
  static void id();            \
  static Add r_##id(text, id); \
  static void id()
#define NEW                            \
  auto hp = std::make_unique<House>(); \
  House &h = *hp

TEST(t1, "nothing turns on until set up, accepted and permitted") {
  NEW;
  h.run(5000);
  CHECK(on(h) == 0);
  CHECK(shows(h, "New box, not set up"));
  CHECK(h.box.number == 1);
  // Counted, not accepted, not checked
  h.press(3);
  CHECK(shows(h, "4 circuits?"));
  h.press(2);
  CHECK(h.box.circuits() == 4);
  h.run(90000);
  CHECK(on(h) == 0);
  h.base.accept(1);
  h.run(120000);
  CHECK(on(h) == 0);  // accepted, not checked
}

TEST(t2, "circuits come on one at a time after the 60 s wait") {
  NEW;
  h.fitted = 4;
  h.box.set[K_CIRCUITS] = 4;
  for (auto &c : h.box.cset) {
    c[C_CHECKED] = 1;
  }
  h.run(5000);
  h.base.accept(1);
  while (h.t < 59500) {
    h.step();
    if (on(h)) {
      break;
    }
  }
  CHECK(on(h) == 0);
  uint32_t at[5] = {0};
  int seen = 0;
  while (h.t < 120000) {
    h.step();
    if (on(h) > seen) {
      at[++seen] = h.t;
    }
  }
  CHECK(seen == 4);
  for (int i = 2; i <= 4; i++) {
    CHECK(at[i] - at[i - 1] >= 4900);
  }
}

TEST(t3, "shed opens every circuit within 0.2 s, and they wait 60 s") {
  NEW;
  ready(h);
  CHECK(on(h) == 4);
  h.base.contact = false;
  h.run(200);
  CHECK(on(h) == 0);
  CHECK(shows(h, "SHED"));
  h.base.contact = true;
  h.run(30000);
  h.base.contact = false;
  h.run(100);
  h.base.contact = true;
  h.run(59000);
  CHECK(on(h) == 0);
  h.run(20000);
  CHECK(on(h) == 4);
}

TEST(t4, "a circuit that ignores the shed signal stays on") {
  NEW;
  ready(h);
  h.base.box[0].follow[2] = false;
  h.base.contact = false;
  h.run(500);
  CHECK(on(h) == 1 && h.c[2].closed);
}

TEST(t5, "no permit for 3 s drops everything, forced on too") {
  NEW;
  ready(h);
  h.press(1, 3200);
  CHECK(h.box.mode[1] == M_ON);
  h.cable = false;
  uint32_t t0 = h.t;
  while (on(h) && h.t - t0 < 9000) {
    h.step();
  }
  CHECK(h.t - t0 <= 3300);
  CHECK(h.t - t0 > 1900);
  CHECK(shows(h, "BASE?"));
  h.cable = true;
  h.run(20000);
  CHECK(on(h) == 0);
  h.run(40000);
  CHECK(on(h) == 4);
}

TEST(t6, "a permit with a counter that stands still does not count") {
  NEW;
  ready(h);
  h.cable = false;
  Frame f;
  f.id = ID_PERMIT;
  f.n = 5;
  f.d[0] = 7;
  f.d[1] = 255;
  f.d[3] = FL_ACCEPT;
  for (int i = 0; i < 50; i++) {
    h.box.receive(f);
    h.run(100);
  }
  CHECK(on(h) == 0);
}

TEST(t7, "lost permits stay lost when the clock wraps after 49 days") {
  NEW;
  ready(h);
  h.cable = false;
  h.run(4000);
  CHECK(!h.box.permit_seen);
  h.box.now = 0;
  CHECK(!h.box.permit_ok());
}

TEST(t8, "tap, tap back, hold for forced on") {
  NEW;
  ready(h);
  h.press(0);
  h.run(100);
  CHECK(!h.c[0].closed && h.box.mode[0] == M_OFF && shows(h, "F-OFF"));
  h.press(0);
  CHECK(h.box.mode[0] == M_AUTO);
  CHECK(shows(h, "WAIT"));
  h.run(31000);
  CHECK(h.c[0].closed);
  h.base.contact = false;
  h.run(300);
  CHECK(on(h) == 0);
  h.press(0, 3200);
  CHECK(h.box.mode[0] == M_ON);
  h.run(31000);
  CHECK(on(h) == 1 && h.c[0].closed && shows(h, "F-ON"));
  h.press(0);
  h.run(100);
  CHECK(on(h) == 0 && h.box.mode[0] == M_AUTO);
}

TEST(t9, "two buttons together never switch a circuit") {
  NEW;
  ready(h);
  h.menu();
  CHECK(shows(h, "Live readings"));
  CHECK(on(h) == 4);
  for (auto m : h.box.mode) {
    CHECK(m == M_AUTO);
  }
  h.button[1] = true;
  h.run(30);
  h.button[2] = true;
  h.run(5000);
  h.button[1] = h.button[2] = false;
  h.run(200);
  for (auto m : h.box.mode) {
    CHECK(m == M_AUTO);
  }
}

TEST(t10, "bounce, a stuck button and a button held at the start") {
  NEW;
  h.button[2] = true;
  ready(h);
  CHECK(h.box.mode[2] == M_AUTO);
  h.button[2] = false;
  h.run(200);
  CHECK(h.box.mode[2] == M_AUTO);
  for (int i = 0; i < 40; i++) {
    h.button[1] = i & 1;
    h.run(5);
  }
  h.button[1] = false;
  h.run(200);
  CHECK(h.box.mode[1] == M_AUTO);
}

TEST(t11, "the first press in the dark only turns the light on") {
  NEW;
  ready(h);
  h.run(301000);
  CHECK(!h.ui.light);
  h.press(0);
  CHECK(h.ui.light && h.box.mode[0] == M_AUTO);
  h.press(0);
  CHECK(h.box.mode[0] == M_OFF);
}

TEST(t12, "forced off survives a restart, forced on does not") {
  NEW;
  ready(h);
  h.press(0);
  h.press(1, 3200);
  h.reboot();
  h.run(1000);
  CHECK(h.box.mode[0] == M_OFF && h.box.mode[1] == M_AUTO);
  h.run(120000);
  CHECK(!h.c[0].closed && h.c[1].closed);
}

TEST(t13, "welded contactor and dead coil are told apart") {
  NEW;
  ready(h);
  h.c[1].welded = true;
  h.c[2].coil_open = true;
  h.run(1500);
  CHECK(h.box.active[F_STAYS_OFF][2]);
  CHECK(soon(h, "STAYS OFF"));
  h.base.contact = false;
  h.run(1500);
  CHECK(h.box.active[F_STUCK_ON][1]);
  CHECK(soon(h, "STUCK ON"));
  CHECK(h.box.out.r == 0 || h.box.out.r > 4000);
  h.c[1].welded = h.c[2].coil_open = false;
  h.run(1000);
  CHECK(h.box.active[F_STUCK_ON][1]);
  h.menu();
  pick(h, "Faults");
  pick(h, "Clear");
  h.press(2);
  h.run(500);
  CHECK(!h.box.active[F_STUCK_ON][1]);
}

TEST(t14, "a dead meter shows as missing and its circuit keeps switching") {
  NEW;
  ready(h);
  h.c[3].meter_dead = true;
  h.run(7000);
  CHECK(h.box.active[F_METER][3]);
  CHECK(h.c[3].closed);
  bool dash = false;
  for (int i = 0; i < 40; i++) {
    h.run(200);
    h.ui.draw();
    dash |= strstr(h.ui.scr.c[3], "--") != nullptr;
  }
  CHECK(dash);
  h.base.contact = false;
  h.run(300);
  CHECK(!h.c[3].closed);
  CHECK(!h.base.box[0].m[3].ok);
}

TEST(t15, "a missing or extra module at the start keeps every output off") {
  for (int k = 3; k <= 4; k++) {
    NEW;
    h.fitted = k;
    h.box.set[K_CIRCUITS] = 7 - k;
    for (auto &c : h.box.cset) {
      c[C_CHECKED] = 1;
    }
    h.run(5000);
    h.base.accept(1);
    h.run(120000);
    CHECK(on(h) == 0);
    CHECK(h.box.active[F_MODULES][0]);
    CHECK(shows(h, "SETUP"));
  }
}

TEST(t16, "an output stuck on stops the heartbeat and every circuit") {
  NEW;
  ready(h);
  h.base.contact = false;
  h.run(3000);
  h.c[2].output_stuck = true;
  h.run(3000);
  CHECK(h.box.active[F_OUTPUT][2] && h.box.locked && !h.rail && on(h) == 0);
  h.run(5000);
  CHECK(!h.box.active[F_LOW24][0]);
  h.base.contact = true;
  h.run(120000);
  CHECK(on(h) == 0);
}

TEST(t17, "a master switch that failed on is found at start and by the test") {
  {
    NEW;
    h.watchdog_stuck = true;
    ready(h);
    CHECK(h.box.active[F_MASTER][0] && on(h) == 0);
  }
  NEW;
  ready(h);
  h.watchdog_stuck = true;
  h.base.request(1, RQ_TEST);
  h.run(2000);
  CHECK(h.box.active[F_MASTER][0] && on(h) == 0);
}

TEST(t18, "the master switch test passes and the circuits come back") {
  NEW;
  ready(h);
  h.menu();
  pick(h, "Set up");
  pick(h, "Test master");
  h.press(2);
  h.run(200);
  CHECK(h.box.testing);
  h.run(1500);
  CHECK(!h.box.testing && h.box.test_ok);
  h.run(35000);
  CHECK(on(h) == 4);
}

TEST(t19, "a program that stops drops the outputs within 100 ms") {
  NEW;
  ready(h);
  h.stalled = true;
  h.run(100 + 26);
  CHECK(on(h) == 0);
}

TEST(t20, "a shorted relay wire is switched off and tried again each minute") {
  NEW;
  ready(h);
  h.c[0].relay_short = true;
  h.run(3000);
  CHECK(h.box.active[F_SHORT][0] && !h.box.out.cmd[0]);
  CHECK(on(h) == 3);
  h.run(20000);
  CHECK(!h.box.active[F_STAYS_OFF][0] && h.box.first_fault(0) == F_SHORT);
  h.run(60000);
  CHECK(!h.box.active[F_STAYS_OFF][0]);
  h.c[0].relay_short = false;
  h.run(70000);
  CHECK(h.c[0].closed && !h.box.active[F_SHORT][0]);
}

static void wiring(House &h, int c) {
  h.menu();
  pick(h, "Set up");
  pick(h, "Check wiring");
  h.ui.draw();
  pick(h, h.box.name[c]);
  h.press(2);
}

TEST(t21, "the wiring check, from the first power-up to a working circuit") {
  NEW;
  h.fitted = 2;
  h.run(4000);
  h.press(3);
  h.press(2);
  h.press(3);
  h.base.accept(1);
  h.run(2000);
  for (int c = 0; c < 2; c++) {
    wiring(h, c);
    CHECK(soon(h, "running now?", 45000));
    CHECK(h.c[c].closed && on(h) == 1);
    h.press(2);
    CHECK(soon(h, "Did it stop?"));
    h.press(2);
    CHECK(shows(h, "Wiring check: OK"));
    CHECK(h.box.cset[c][C_CHECKED]);
    h.press(3);
    h.run(61000);
  }
  h.run(70000);
  CHECK(on(h) == 2);
}

TEST(t22, "the wiring check finds each mistake") {
  struct {
    const char *say;
    void (*brk)(House &);
  } W[] = {{"Contactor stayed off", [](House &h) { h.c[0].coil_open = true; }},
           {"On before command", [](House &h) { h.c[0].welded = true; }},
           {"Amps on wrong meter",
            [](House &h) {
              h.c[0].ct_on = 1;
              h.c[1].ct_on = 0;
            }},
           {"Sensor is reversed", [](House &h) { h.c[0].reversed = true; }},
           {"Voltage is wrong", [](House &h) { h.c[0].volts = 120; }},
           {"Meter silent", [](House &h) { h.c[0].meter_dead = true; }}};

  for (auto &w : W) {
    NEW;
    h.fitted = 2;
    h.box.set[K_CIRCUITS] = 2;
    h.run(5000);
    h.base.accept(1);
    h.run(2000);
    w.brk(h);
    h.run(6000);
    wiring(h, 0);
    CHECK(soon(h, w.say, 60000));
    CHECK(!h.box.cset[0][C_CHECKED]);
    h.press(3);
    h.run(90000);
    CHECK(!h.box.out.cmd[0]);
  }
  NEW;
  h.fitted = 1;
  h.box.set[K_CIRCUITS] = 1;
  h.c[0].load_off = true;
  h.run(5000);
  h.base.accept(1);
  h.run(2000);
  wiring(h, 0);
  CHECK(soon(h, "running now?", 60000));
  h.press(2);
  CHECK(soon(h, "Did it stop?"));
  h.press(2);
  CHECK(shows(h, "no load seen"));
}

TEST(t23, "every setting changes from the menu, keeps to its limits, and is saved") {
  NEW;
  ready(h);
  const char *G[] = {"Display", "Buttons", "Switching", "Warnings", "Network"};
  int seen = 0;
  static const uint8_t K[5][8] = {{K_SHOW, K_CYCLE, K_CYCLE_S, K_LIGHT, K_HOME, K_SCROLL, K_RGB},
                                  {K_HOLD, K_FORCE_MAX},
                                  {K_PERMIT, K_REST, K_CONTACT, K_TEST_DAYS},
                                  {K_LOW24, K_COLD, K_HOT, K_TEMP_ADJ},
                                  {K_REPORT}};
  const int N[] = {7, 2, 4, 4, 1};
  for (int g = 0; g < 5; g++) {
    for (int i = 0; i < N[g]; i++) {
      int k = K[g][i];
      const Def &d = BOX_DEF[k];
      for (int dir = 0; dir < 2; dir++) {
        h.menu();
        pick(h, "Settings");
        pick(h, G[g]);
        pick(h, d.name);
        h.press(dir, 25000);
        h.press(2);
        int32_t want = dir ? d.lo : d.hi;
        if (h.box.set[k] != want) {
          printf("  %s: %d, expected %d\n", d.name, h.box.set[k], want);
        }
        CHECK(h.box.set[k] == want);
        for (int b = 0; b < 4 && !h.ui.home(); b++) {
          h.press(3, 900);
        }
        if (k == K_HOME) {
          h.box.set[k] = 60;
        }
        if (k == K_LIGHT) {
          h.box.set[k] = 0;
        }
      }
      h.box.set[k] = d.def;
      seen++;
    }
  }
  // The other two are the number of circuits and the menu code
  CHECK(seen == BOX_KEYS - 2);
  CHECK(!h.box.change(false, 0, K_PERMIT, 4));
  CHECK(!h.box.change(false, 0, K_REST, 29));
  CHECK(!h.box.change(true, 0, C_CHECKED, 1));
  for (int k : {C_FORCE, C_BREAKER, C_REVERSE, C_VOLTS, C_SENSOR}) {
    h.menu();
    pick(h, "Circuits");
    h.press(1);
    pick(h, CIRC_DEF[k].name);
    int32_t was = h.box.cset[1][k];
    h.press(was == CIRC_DEF[k].hi ? 1 : 0);
    h.press(2);
    CHECK(h.box.cset[1][k] != was);
    while (!h.ui.home()) {
      h.press(3, 900);
    }
  }
  uint8_t d[512];
  h.box.set[K_REST] = 90;
  int n = h.box.save(d);
  Box b;
  CHECK(b.load(d, n));
  CHECK(b.set[K_REST] == 90 && b.cset[1][C_VOLTS] == 120 && b.number == 1);
}

TEST(t24, "names change at the box and at the base unit") {
  NEW;
  ready(h);
  h.menu();
  pick(h, "Circuits");
  h.press(0);
  pick(h, "Name");
  h.press(0);
  h.press(2);
  h.press(1);
  h.press(3);
  CHECK(!strcmp(h.box.name[0], "Dhrcuit 0"));
  h.run(500);
  CHECK(!strcmp(h.base.box[0].name[0], "Dhrcuit 0"));
  h.base.rename(1, 0, "Basement clothes dry");
  h.run(300);
  CHECK(!strcmp(h.box.name[0], "Basement clothes dry"));
  h.base.rename(1, 4, "Garage");
  h.run(300);
  CHECK(!strcmp(h.box.name[4], "Garage"));
}

TEST(t25, "menu code, and the menu closes by itself") {
  NEW;
  ready(h);
  h.box.set[K_CODE] = 1200;
  h.menu();
  CHECK(shows(h, "Enter the code"));
  h.press(3);
  CHECK(shows(h, "Wrong code"));
  h.menu();
  h.press(0);
  h.press(2);
  h.press(0);
  h.press(0);
  h.press(3);
  CHECK(shows(h, "Live readings"));
  h.run(61000);
  CHECK(h.ui.home());
}

TEST(t26, "live readings, energy and reverse power") {
  NEW;
  h.c[0].load_w = 3600;
  ready(h);
  h.menu();
  pick(h, "Live");
  h.press(0);
  CHECK(shows(h, "240.0 V") && shows(h, "15.00 A") && shows(h, "3600W") && shows(h, "37%"));
  uint64_t e = h.box.used[0];
  h.run(3600000);
  int32_t wh = (int32_t) ((h.box.used[0] - e) / 36000000);
  CHECK(wh > 3590 && wh < 3610);
  h.box.cset[1][C_REVERSE] = 1;
  h.c[1].reversed = true;
  h.run(5000);
  CHECK(!h.box.active[F_REVERSED][1] && h.box.sent[1] > 0);
  h.c[0].reversed = true;
  h.run(3000);
  CHECK(h.box.active[F_REVERSED][0]);
  CHECK(h.base.box[0].m[1].w < 0 && h.base.box[0].m[0].dv == 2400);
}

TEST(t27, "overload, low 24 V, temperature and CAN faults") {
  NEW;
  h.c[0].load_w = 9000;
  h.box.cset[0][C_BREAKER] = 40;
  ready(h);
  h.run(70000);
  CHECK(h.box.active[F_OVERLOAD][0] && h.c[0].closed);
  h.trunk_mv = 19000;
  h.run(2500);
  CHECK(h.box.active[F_LOW24][0]);
  h.temp = 60;
  h.run(50);
  CHECK(h.box.active[F_TEMP][0]);
  h.box.in.bus_off = true;
  h.run(50);
  CHECK(soon(h, "CAN bus fault", 30000) || h.box.active[F_CAN][0]);
}

TEST(t28, "numbers, replacement and two new boxes") {
  NEW;
  ready(h, 2);
  h.base.rename(1, 0, "Range");
  h.run(3000);
  Box spare;
  for (int i = 0; i < 6; i++) {
    spare.serial[i] = (uint8_t) (9 - i);
  }
  spare.in = h.box.in;
  h.cable = false;
  h.run(6000);
  CHECK(!h.base.box[0].online);
  auto both = [&](int ms) {
    while (ms--) {
      h.step();
      spare.tick(h.t);
      Frame f;
      while (spare.tx.pop(f)) {
        h.base.receive(f);
      }
    }
  };
  both(5000);
  CHECK(h.base.has_waiting && spare.number == 0);
  CHECK(h.base.replace(1));
  Frame f;
  bool got = false;
  h.base.tx.pop(f);
  spare.receive(f);
  got = spare.number == 1;
  CHECK(got);
  CHECK(!strcmp(h.base.box[0].name[0], "Range"));
  // The old box gives its number up when it sees the new owner
  h.box.receive(f);
  CHECK(h.box.number == 0);
}

TEST(t29, "test requests go out once a month, one box at a time") {
  NEW;
  ready(h, 1);
  h.base.box[0].test_day = 0;
  for (int d = 0; d < 3; d++) {
    h.run(1000);
  }
  uint32_t before = h.box.test_at;
  h.base.box[0].test_day = 0u - 40u;
  h.run(301000);
  CHECK(h.box.test_at > before);
  h.run(1000);
  CHECK(h.base.box[0].test_day == h.base.day);
}

TEST(t30, "requests over CAN read and change settings") {
  NEW;
  ready(h, 1);
  h.base.request(1, RQ_SET, K_REST, 255, 120);
  h.run(100);
  CHECK(h.box.set[K_REST] == 120 && h.base.answer.ok);
  h.base.request(1, RQ_SET, K_PERMIT, 255, 9);
  h.run(100);
  CHECK(!h.base.answer.ok && h.box.set[K_PERMIT] == 3);
  h.base.request(1, RQ_GET, C_SENSOR, 0);
  h.run(100);
  CHECK(h.base.answer.ok && h.base.answer.value == 50);
  h.base.request(1, RQ_MODE, 0, 0, M_OFF);
  h.run(200);
  CHECK(!h.c[0].closed);
}

TEST(t31, "metering chip frames match the data sheet") {
  uint8_t f[40];
  CHECK(frame_read(f, 0x02, 32) == 8 && f[7] == 0x5E);
  uint8_t d[28] = {0};
  put16(d, 16);
  put16(d + 4, 2401);
  put16(d + 6, 60000);
  put16(d + 8, 700);
  put16(d + 10, 32767);
  put32(d + 12, 250000);
  put32(d + 16, 600250);
  Reading r;
  decode(d, 50, r);
  CHECK(r.dv == 2401 && r.ma == 12500 && r.dw == 30012 && r.out_on && r.pf == 999);
  put16(d, 0);
  decode(d, 50, r);
  CHECK(r.dw == -30012);
  uint8_t a[31];
  a[0] = 6;
  a[1] = 31;
  for (int i = 0; i < 28; i++) {
    a[2 + i] = d[i];
  }
  a[30] = frame_sum(a, 30);
  CHECK(frame_good(a, 28));
  a[9] ^= 1;
  CHECK(!frame_good(a, 28));
  CHECK(new_gain(33480, 1000, 2300) == 0 && new_gain(33480, 1000, 920) == 36391);
}

struct Mem : Flash {
  std::vector<uint8_t> m;
  int cut = -1, erased = 0;

  explicit Mem(uint32_t n) : m(n, 0xff) {}

  bool read(uint32_t a, uint8_t *d, uint32_t n) override {
    memcpy(d, &m[a], n);
    return true;
  }

  bool write(uint32_t a, const uint8_t *d, uint32_t n) override {
    for (uint32_t i = 0; i < n; i++) {
      if (cut == 0) {
        return false;
      }
      if (cut > 0) {
        cut--;
      }
      m[a + i] &= d[i];
    }
    return true;
  }

  bool erase(uint32_t a) override {
    erased++;
    memset(&m[a], 0xff, SECTOR);
    return true;
  }
};

TEST(t32, "settings survive a power cut at every byte of a save") {
  for (int cut = 0; cut <= 512; cut++) {
    Mem f(4 * SECTOR);
    Store<512> s;
    s.begin(&f, 4 * SECTOR);
    uint8_t a[300], b[300], o[500];
    memset(a, 1, 300);
    memset(b, 2, 300);
    for (int i = 0; i < 5; i++) {
      s.add(a, 300);
    }
    f.cut = cut;
    s.add(b, 300);
    f.cut = -1;
    Store<512> t;
    CHECK(t.begin(&f, 4 * SECTOR));
    CHECK(t.load(o) == 300 && o[0] == o[299] && (o[0] == 1 || o[0] == 2));
    CHECK(t.add(b, 300));
    CHECK(t.load(o) == 300 && o[0] == 2);
  }
  Mem f(8 * SECTOR);
  Store<512> s;
  s.begin(&f, 8 * SECTOR);
  uint8_t o[500];
  int32_t v = 0;
  for (int day = 0; day < 400; day++) {
    for (int i = 0; i < 9; i++) {
      put32(o, ++v);
      if (!s.add(o, 4)) {
        while (s.make_room()) {
        }
        CHECK(s.add(o, 4));
      }
    }
    if (day % 7 == 0) {
      Store<512> t;
      t.begin(&f, 8 * SECTOR);
      t.load(o);
      CHECK(get32(o) == v);
      s = t;
    }
  }
  CHECK(f.erased > 100);
}

TEST(t33, "no screen writes past its 20 columns, whatever is pressed") {
  NEW;
  ready(h, 3);
  uint32_t r = 7;
  for (int i = 0; i < 20000; i++) {
    r = r * 1103515245u + 12345u;
    int b = r >> 16 & 3;
    if ((r >> 20) % 40 == 0) {
      h.menu();
    } else {
      h.press(b, (r >> 22) % 12 == 0 ? 900 : 60);
    }
    if ((r >> 24) % 50 == 0) {
      h.run(3000);
    }
    h.ui.draw();
    for (auto &row : h.ui.scr.c) {
      if (strlen(row) != 20) {
        CHECK(!"row length");
        return;
      }
      for (int k = 0; k < 20; k++) {
        if (!((row[k] >= 32 && row[k] <= 126) || is_glyph(row[k]) || row[k] == DEGREE || row[k] == SOLID)) {
          CHECK(!"character");
          return;
        }
      }
    }
    CHECK(h.box.set[K_PERMIT] <= 3 && h.box.set[K_REST] >= 30);
  }
}

TEST(t34, "every fault text fits the display") {
  for (auto &f : FAULT_TEXT) {
    CHECK(f.brief && strlen(f.brief) <= 11);
    CHECK(strlen(f.full) <= 20 && strlen(f.tip) <= 20);
  }
  for (auto &d : BOX_DEF) {
    CHECK(strlen(d.name) <= 14);
  }
  for (auto &d : CIRC_DEF) {
    CHECK(strlen(d.name) <= 14);
  }
}

TEST(t35, "a box that hears its own number goes silent, and its circuits go off") {
  NEW;
  ready(h);
  Frame f;
  f.id = ID_STATE + 1;
  f.n = 8;
  h.box.receive(f);
  h.run(6000);
  CHECK(h.box.active[F_CLASH][0] && !h.base.box[0].online && on(h) == 0);
  h.box.clear_faults();
  h.run(60000);
  CHECK(on(h) == 4);
}

TEST(t36, "the base unit's history reads as dates and sentences") {
  char t[48];
  day_text(20818, t, 48);
  CHECK(!strcmp(t, "2026-12-31"));
  day_text(20819, t, 48);
  CHECK(!strcmp(t, "2027-01-01"));
  day_text(21243, t, 48);
  CHECK(!strcmp(t, "2028-02-29"));
  day_text(3, t, 48);
  CHECK(!strcmp(t, "day 3"));
  event_text({1, EV_SWITCH, 2, 0}, t, 48);
  CHECK(!strcmp(t, "Contactor off"));
  event_text({1, EV_TEST, 0, 1}, t, 48);
  CHECK(!strcmp(t, "Master switch test: passed"));
  CHECK(event_has_circuit({1, EV_SWITCH, 2, 0}) && !event_has_circuit({1, EV_ONLINE, 0, 1}));
  for (int c = 0; c < 256; c++) {
    CHECK(event_text({1, (uint8_t) c, 0, 1}, t, 48) < 48);
  }
}

static bool on_glass(House &h, const char *t) {
  char g[COLS + 1] = {};
  for (int r = 0; r < ROWS; r++) {
    for (int i = 0; i < COLS; i++) {
      g[i] = (char) h.door.chip.at(r, i);
    }
    if (strstr(g, t)) {
      return true;
    }
  }
  return false;
}

TEST(t37, "the glass follows a button within half a second, light included") {
  NEW;
  set_up(h, true);
  CHECK(on_glass(h, "Range    ") && h.door.chip.light);
  h.button[0] = true;
  h.run(80);
  h.button[0] = false;
  int ms = 0;
  while (!on_glass(h, "F-OFF") && ms < 2000) {
    h.run(10);
    ms += 10;
  }
  CHECK(ms <= 500);
  h.run(301000);
  CHECK(!h.door.chip.light);
  h.press(1);
  h.run(300);
  CHECK(h.door.chip.light && h.door.chip.early == 0);
}

TEST(t38, "the display comes back after its cable was out, and after static scrambled it") {
  NEW;
  set_up(h, true);
  h.door.plug(false, h.t);
  h.run(2500);
  CHECK(h.box.active[F_DISPLAY][0] && on(h) == 4);
  h.door.plug(true, h.t);
  CHECK(!on_glass(h, "Range"));
  h.run(3000);
  CHECK(!h.box.active[F_DISPLAY][0] && on_glass(h, "Range    "));
  h.door.scramble();
  h.run(1000);
  CHECK(!on_glass(h, "Range    "));
  h.run(601000);
  h.press(0);
  h.press(0);
  h.run(700);
  CHECK(on_glass(h, "Range    F-OFF") || on_glass(h, "Range    WAIT"));
  h.reboot();
  h.run(1500);
  CHECK(on_glass(h, "Garage #1"));
}

TEST(t43, "the display comes back after a loose plug, however short") {
  for (int out : {1, 20, 100, 600, 1500, 1999, 3000}) {
    for (int at : {0, 130, 700, 1900}) {
      NEW;
      set_up(h, true);
      h.menu();
      pick(h, "Live readings");
      pick(h, "Range");
      h.run(at);
      while (h.door.wire.n) {
        h.run(1);
      }
      h.door.plug(false, h.t);
      h.run(out);
      h.door.plug(true, h.t);
      h.run(2700);
      CHECK(on_glass(h, "240.0 V") && h.door.chip.early == 0);
    }
  }
}

TEST(t39, "every screen reaches the glass unchanged") {
  NEW;
  auto sp = std::make_unique<Screens<700>>(h, true);
  auto &s = *sp;
  while (s.step()) {
  }
  CHECK(!s.full);
  for (int f = 0; f < FAULTS; f++) {
    CHECK(s.seen_fault[f]);
    if (!s.seen_fault[f]) {
      printf("  fault never seen: %s\n", FAULT_TEXT[f].full);
    }
  }
  for (int i = 0; i < Probe::pages(); i++) {
    CHECK(s.seen_page[i]);
    if (!s.seen_page[i]) {
      printf("  page never seen: %d\n", i);
    }
  }
  Door d;
  LcdChip &c = d.chip;
  uint32_t ms = 0;
  auto settle = [&](const Screen &x) {
    for (int k = 0; k < 700; k++) {
      d.tick(++ms, x, true);
    }
  };
  Screen e;
  e.clear();
  settle(e);
  for (int i = 0; i < s.n; i++) {
    const Screen &x = s.shot[i].scr;
    settle(x);
    bool ok = true, plain = true;
    for (int r = 0; r < ROWS; r++) {
      for (int k = 0; k < COLS; k++) {
        const uint8_t v = (uint8_t) x.c[r][k], g = c.at(r, k);
        if (is_glyph(x.c[r][k])) {
          ok &= g < 16;
          for (int y = 0; y < 8; y++) {
            ok &= c.cgram[(g & 7) * 8 + y] == GLYPH[v - 0x80][y];
          }
        } else {
          ok &= g == v;
          plain &= (v >= 0x20 && v < 0x7f && v != 0x5c) || v == 0xdf || v == 0xff;
        }
      }
    }
    CHECK(ok);
    CHECK(plain);
    if (!ok) {
      printf("  %s\n", s.shot[i].name);
    }
  }
  CHECK(c.early == 0 && Screen::lost == 0);
  if (Screen::lost) {
    printf("  %d letters cut off or written over\n", Screen::lost);
  }
  printf("      %d screens\n", s.n);
  if (getenv("SHOW")) {
    for (int i = 0; i < s.n; i++) {
      printf("--- %s\n", s.shot[i].name);
      for (auto &r : s.shot[i].scr.c) {
        printf("|%s|\n", r);
      }
    }
  }
}

TEST(t42, "the master test line keeps its gap after days") {
  NEW;
  set_up(h, true);
  h.menu();
  pick(h, "Live readings");
  pick(h, "The box");
  for (int i = 0; i < 3; i++) {
    h.press(3);
  }
  for (uint32_t s : {5u, 700u, 90000u, 3000000u}) {
    h.box.test_at = h.box.now - s * 1000;
    int was = Screen::lost;
    h.ui.draw();
    CHECK(Screen::lost == was && shows(h, "Master test "));
  }
}

TEST(t41, "every setting's name and value fit on one line with a gap") {
  auto fits = [](const Def &d) {
    for (int32_t v = d.lo; v <= d.hi; v += d.step) {
      if (len(d.name) + show_value(d, v).n + 1 > 19) {
        printf("  %s %s\n", d.name, show_value(d, v).b);
        return false;
      }
    }
    return true;
  };
  for (auto &d : BOX_DEF) {
    CHECK(fits(d));
  }
  for (auto &d : CIRC_DEF) {
    CHECK(fits(d));
  }
}

TEST(t44, "the base unit's page: every setting can be read and changed by name") {
  NEW;
  ready(h, 1);
  Editor e;
  auto wait = [&] {
    h.run(100);
    auto &a = h.base.answer;
    if (a.fresh) {
      a.fresh = false;
      e.heard(a.box, a.key, a.ch, a.ok, a.value);
    }
  };
  char s[120];
  for (int k = 0; k < BOX_KEYS + CIRC_KEYS; k++) {
    const bool ob = k < BOX_KEYS;
    const int key = ob ? k : k - BOX_KEYS;
    const Def &d = ob ? BOX_DEF[key] : CIRC_DEF[key];
    if (!ob && (key <= C_CHECKED || key >= C_HAS_V)) {  // the last two are found, not set
      continue;
    }
    const int32_t was = ob ? h.box.set[key] : h.box.cset[2][key];
    auto live = [&] {
      return ob ? h.box.set[key] : h.box.cset[2][key];
    };
    e.choose(1, 2, d.name, h.base);
    wait();
    CHECK(e.known && e.value == was && e.of_box == ob && e.key == key);
    for (int32_t v : {d.lo, d.hi, was}) {
      CHECK(e.set(show_value(d, v).b, h.base));
      wait();
      CHECK(live() == v && e.value == v && !e.refused && !e.sending);
    }
    CHECK(!e.set("banana", h.base) && e.refused);
    CHECK(!e.set(Txt().d(d.hi + d.step, d.fmt == F_TENTH).b, h.base));
    wait();
    CHECK(live() == was);
    e.text(s, 120);
    CHECK(strlen(s) < 110);
  }
  int32_t v = 0;
  CHECK(Editor::parse(BOX_DEF[K_LOW24], "19", v) && v == 190);
  CHECK(Editor::parse(BOX_DEF[K_LOW24], " 19.5 v ", v) && v == 195);
  CHECK(Editor::parse(BOX_DEF[K_CODE], "None", v) && v == 0);
  CHECK(!Editor::parse(BOX_DEF[K_REST], "33", v));
  CHECK(!Editor::parse(BOX_DEF[K_REST], "", v));
  CHECK(!Editor::parse(BOX_DEF[K_REST], "3", v));
  h.cable = false;
  e.choose(1, 0, "Rest time", h.base);
  wait();
  e.text(s, 120);
  CHECK(strstr(s, "waiting"));
  FILE *f = fopen("../base-tools.yaml", "r");
  CHECK(f);
  if (f) {
    static char y[20000];
    y[fread(y, 1, sizeof(y) - 1, f)] = 0;
    fclose(f);
    auto in = [&](const char *n) {
      char q[40];
      snprintf(q, sizeof(q), "\"%s\"", n);
      return strstr(y, q) != nullptr;
    };
    for (auto &d : BOX_DEF) {
      CHECK(in(d.name));
    }
    for (int k = C_CHECKED + 1; k < C_HAS_V; k++) {
      CHECK(in(CIRC_DEF[k].name));
    }
  }
}

TEST(t45, "the base unit's history pages: newest first, older, newer, and from a day") {
  for (int total : {0, 7, 10, 95, 3000}) {
    Mem f(8 * SECTOR);
    Store<64> log;
    log.begin(&f, 8 * SECTOR);
    const int places = 8 * SECTOR / 64;
    Pages<Store<64>> p;
    auto go = [&] {
      for (int i = 0; i < 40 && p.busy; i++) {
        p.step(log, 100);
      }
      CHECK(!p.busy);
    };
    auto num = [&](int i) {
      return get32(p.line[i].raw + 13);
    };
    for (int i = 0; i < total; i++) {
      uint8_t b[9] = {(uint8_t) (i % 5 == 4 ? 2 : 1)};
      put32(b + 1, i / 4);
      put32(b + 5, i);
      if (!log.add(b, 9)) {
        log.make_room();
        CHECK(log.add(b, 9));
      }
    }
    p.open(log, places, UINT32_MAX);
    go();
    int want = total - 1, seen = 0, pages = 0;
    if (want % 5 == 4) {
      want--;
    }
    if (!total) {
      CHECK(p.n == 0);
      continue;
    }
    CHECK(num(0) == want);
    int32_t top = num(0), second = -1;
    for (;;) {
      for (int i = 0; i < p.n; i++) {
        CHECK(num(i) == want);
        want--;
        if (want % 5 == 4) {
          want--;
        }
        seen++;
      }
      if (++pages == 2 && p.n) {
        second = num(0);
      }
      if (p.last) {
        break;
      }
      p.older();
      go();
    }
    CHECK(total > 400 ? seen > 300 : seen == total - total / 5);
    while (!p.first) {
      p.newer();
      go();
    }
    CHECK(num(0) == top && p.n == (seen < 10 ? seen : 10));
    if (second >= 0) {
      p.older();
      go();
      CHECK(num(0) == second);
    }
    p.energy = true;
    p.open(log, places, UINT32_MAX);
    go();
    for (int i = 0; i < p.n; i++) {
      CHECK(num(i) % 5 == 4);
    }
    p.energy = false;
    if (total == 95) {
      p.open(log, places, 10);
      go();
      CHECK(num(0) == 43);
    }
  }
}

TEST(t47, "one circuit without word from the base says so, and never asks to be accepted") {
  NEW;
  h.box.set[K_CIRCUITS] = 1;
  h.fitted = 1;
  for (auto &c : h.box.cset) {
    c[C_CHECKED] = 1;
  }
  h.run(6000);
  h.base.accept(1);
  h.run(120000);
  CHECK(on(h) == 1);
  h.cable = false;
  h.run(4000);
  CHECK(soon(h, "No word from base"));
  CHECK(!soon(h, "Accept box"));
  CHECK(on(h) == 0);
}

TEST(t48, "the light breathes smoothly in the right colour: 2 s in, 3 s out, never dark") {
  NEW;
  ready(h);
  auto breathes = [&](bool r, bool g, bool b, int top) {
    int lo = 9999, hi = 0, step = 0, was = -1, up = 0, down = 0, still = 0, longest = 0;
    bool pure = true;
    for (int i = 0; i < 1000; i++) {
      h.run(10);
      auto &o = h.box.out;
      const int v = r ? o.r : g ? o.g : o.b;
      pure &= o.r == (r ? v : 0) && o.g == (g ? v : 0) && o.b == (b ? v : 0);
      if (was >= 0) {
        step = std::max(step, abs(v - was));
        up += v > was;
        down += v < was;
        still = v == was ? still + 1 : 0;
        longest = std::max(longest, still);
      }
      was = v;
      lo = std::min(lo, v);
      hi = std::max(hi, v);
    }
    CHECK(pure);
    CHECK(lo > 0 && lo <= top * 4 / 100 + 1);
    CHECK(hi >= top - top / 50 - 1 && hi <= top);
    CHECK(step <= top / 60 + 2);
    CHECK(longest < 60);
    if (top > 4000) {
      CHECK(down > up * 13 / 10 && down < up * 17 / 10);
    }
  };
  breathes(true, true, true, 4095);
  h.press(0);
  breathes(true, true, false, 4095);
  h.press(0);
  h.box.set[K_RGB] = 10;
  breathes(true, true, true, 409);
  h.box.set[K_RGB] = 100;
  h.cable = false;
  h.run(5000);
  breathes(false, false, true, 4095);
  h.cable = true;
  h.run(40000);
  h.c[1].coil_open = true;
  h.run(60000);
  int lit = 0;
  for (int i = 0; i < 400; i++) {
    h.run(10);
    CHECK(!h.box.out.g && !h.box.out.b);
    lit += h.box.out.r == 4095;
  }
  CHECK(lit > 180 && lit < 220);
}

TEST(t49, "restarting and loading are purple and never show the last fault") {
  NEW;
  ready(h);
  h.c[0].coil_open = true;
  h.run(3000);
  CHECK(h.box.active[F_STAYS_OFF][0]);
  h.c[0].coil_open = false;
  h.box.restart = true;
  h.run(5);
  h.button[1] = true;
  auto purple = [&] {
    auto &o = h.box.out;
    return o.r == 4095 && !o.g && o.b == 4095;
  };
  auto glass = [&](const char *w) {
    char t[81];
    for (int k = 0; k < 80; k++) {
      uint8_t q = h.door.chip.at(k / 20, k % 20);
      t[k] = q < 32 || q > 126 ? ' ' : (char) q;
    }
    t[80] = 0;
    return strstr(t, w) != nullptr;
  };
  bool said = false;
  for (int i = 0; i < 780; i++) {
    h.run(1);
    if (i == 300) {
      h.button[1] = false;
    }
    CHECK(purple());
    said |= glass("Restarting");
  }
  CHECK(said);
  CHECK(on(h) == 0);
  CHECK(h.box.mode[1] == M_AUTO);
  int dark = 0;
  for (int i = 0; i < 2400; i++) {
    h.run(1);
    dark += !purple();
    CHECK(!glass("STAYS") && !glass("Coil fuse"));
  }
  CHECK(dark < 5);
  CHECK(!strcmp(h.box.reset_reason, "restart"));
  CHECK(glass("LMS REMOTE UNIT"));
  h.run(2000);
  CHECK(h.box.out.r && h.box.out.r == h.box.out.g && h.box.out.g == h.box.out.b);
  h.run(120000);
  CHECK(on(h) == 4 && h.box.fault_count() == 0);
}

TEST(t46, "home takes turns with the big total and the graph, and a press never switches unseen") {
  for (int n = 1; n <= 4; n++) {
    for (int k = 0; k < 4; k++) {
      NEW;
      h.box.set[K_CIRCUITS] = n;
      h.fitted = n;
      for (auto &c : h.box.cset) {
        c[C_CHECKED] = 1;
      }
      h.box.set[K_CYCLE] = k;
      h.box.set[K_CYCLE_S] = 5;
      h.run(6000);
      h.base.accept(1);
      h.run(120000);
      CHECK(on(h) == n);
      bool seen[3] = {};
      for (int i = 0; i < 400; i++) {
        h.run(50);
        h.ui.draw();
        seen[Probe::view(h.ui)] = true;
      }
      CHECK(seen[0] && seen[1] == !!(k & 1) && seen[2] == !!(k & 2));
      if (k) {
        for (int i = 0; i < 400 && !Probe::view(h.ui); i++) {
          h.run(50);
        }
        h.press(0);
        CHECK(on(h) == n && h.box.mode[0] == M_AUTO && !Probe::view(h.ui));
        h.press(0);
        CHECK(on(h) == n - 1);
        h.press(0);
        h.run(2000);
        for (int i = 0; i < 100; i++) {
          h.run(100);
          CHECK(!Probe::view(h.ui));
        }
      }
      if (k == 3) {
        h.run(60000);
        h.c[0].welded = true;
        h.base.contact = false;
        h.run(3000);
        for (int i = 0; i < 300; i++) {
          h.run(100);
          CHECK(!Probe::view(h.ui));
        }
        CHECK(soon(h, "STUCK ON") || soon(h, "On, should be off"));
      }
    }
  }
}

TEST(t40, "names the display cannot draw are made plain") {
  char t[21];
  clean_name(t,
             "R\xc3\xa9"
             "chaud \xc3\x89t\xc3\xa9",
             20);
  CHECK(!strcmp(t, "Rechaud Ete"));
  clean_name(t,
             "L\xe2\x80\x99"
             "\xc5\x93uf \\ ~",
             20);
  CHECK(!strcmp(t, "L'oeuf / -"));
  clean_name(t, "\xf0\x9f\x94\xa5 Hot", 20);
  CHECK(!strcmp(t, "? Hot"));
  clean_name(t, "\xc3", 20);
  CHECK(strlen(t) == 1);
}

// ---- the state diagrams in the design document against the firmware
struct Peek : Box {
  static int stage(const Box &b) { return b.*(&Peek::stage_); }

  static bool on(const Box &b, int c) { return (b.*(&Peek::on_))[c]; }

  static bool shorted(const Box &b, int c) { return (b.*(&Peek::retry_))[c]; }
};

using Arrows = std::set<std::string>;

static std::vector<Arrows> diagrams() {
  std::ifstream f("../../docs/Remote unit design.md");
  std::string l;
  std::vector<Arrows> d;
  bool in = false;
  while (std::getline(f, l)) {
    if (l == "stateDiagram-v2") {
      in = true, d.push_back({});
    } else if (l == "```") {
      in = false;
    }
    size_t a = l.find(" --> ");
    if (in && a != std::string::npos && l.find("[*]") == std::string::npos) {
      size_t s = l.find_first_not_of(' '), e = l.find(':');
      d.back().insert(l.substr(s, a - s) + ">" + l.substr(a + 5, e == std::string::npos ? e : e - a - 5));
    }
  }
  return d;
}

TEST(t50, "the state diagrams in the design document are what the firmware does") {
  const auto doc = diagrams();
  CHECK(doc.size() == 8);
  if (doc.size() != 8) {
    return;
  }
  Arrows box, circ, wire, base;
  for (unsigned seed = 1; seed <= 6; seed++) {
    NEW;
    ready(h, 2);
    std::mt19937 r(seed);
    auto any = [&](int n) {
      return (int) (r() % (unsigned) n);
    };
    std::string b0, w0, s0, c0[2];
    auto step = [](Arrows &a, std::string &was, const char *is) {
      if (!was.empty() && was != is) {
        a.insert(was + ">" + is);
      }
      was = is;
    };
    auto look = [&] {
      static const char *const ST[] = {"ProveOff", "ProveOff", "ProveOn", "Running"}, *const CK[] = {
                                                                                          "Idle",       "MustBeOff",
                                                                                          "TurnedOn",   "AskOn",
                                                                                          "TurningOff", "AskOff",
                                                                                          "Result"};
      // A restart begins every diagram again
      const Box &b = h.box;
      if (Peek::stage(b) == 0) {
        w0 = c0[0] = c0[1] = "";
      }
      step(box, b0, b.restart ? "Restarting" : b.locked ? "LockedOut" : b.testing ? "Testing" : ST[Peek::stage(b)]);
      step(wire, w0, CK[b.check]);
      step(base, s0, h.base.shed ? "Shedding" : h.base.wait_left() ? "Waiting" : "Allowing");
      for (int c = 0; c < 2; c++) {
        step(circ, c0[c],
             Peek::on(b, c)        ? "On"
             : Peek::shorted(b, c) ? "Shorted"
             : b.why(c) == W_REST  ? "Waiting"
                                   : "Off");
      }
    };
    auto run = [&](int ms) {
      while (ms--) {
        h.run(1);
        look();
      }
    };
    for (int e = 0; e < 220; e++) {
      const int c = any(2);
      switch (any(16)) {
        case 0:
          h.box.tap(c);
          break;
        case 1:
          h.box.force_on(c);
          break;
        case 2:
          h.base.contact = !h.base.contact;
          break;
        case 3:
          h.base.contact = true;
          break;
        case 4:
          h.c[c].relay_short = true;
          break;
        case 5:
          h.box.start_test();
          break;
        case 6:
        case 7:
          h.box.start_check(c);
          break;
        case 8:
        case 9:
        case 10:
          h.box.answer_check(any(4));
          break;
        case 11:
          if (!any(4)) {
            h.box.restart = true;
          }
          break;
        case 12:
          h.cable = any(3);
          break;
        case 13:
          if (!any(3)) {
            h.c[c].output_stuck = true;
          }
          break;
        case 14:
          if (!any(3)) {
            h.watchdog_stuck = true;
          }
          break;
        case 15:
          (any(2) ? h.c[c].welded : h.c[c].coil_open) = true;
          break;
      }
      run(200 + any(9000));
      if (any(3) == 0) {
        for (auto &k : h.c) {
          k.relay_short = k.output_stuck = k.welded = k.coil_open = false;
        }
        h.watchdog_stuck = false;
        h.cable = true;
        if (any(2)) {
          h.box.answer_check(true);
        }
        if (h.box.locked) {
          h.watchdog_stuck = any(2);
          h.box.restart = true;
          run(3000);
          if (h.box.locked) {
            h.watchdog_stuck = false;
            h.box.restart = true;
          }
        }
        run(any(40000));
      }
      if (!h.box.accepted() && h.box.number) {
        h.base.accept(1);
      }
    }
  }
  // Said in words below the diagram
  for (const char *x : {"Testing>Restarting", "ProveOff>Restarting", "ProveOn>Restarting"}) {
    box.erase(x);
  }
  auto same_ = [&](const char *n, const Arrows &d, const Arrows &f) {
    for (auto &a : f) {
      if (!d.count(a)) {
        printf("  %s: the firmware does %s, the diagram does not have it\n", n, a.c_str());
      }
    }
    for (auto &a : d) {
      if (!f.count(a)) {
        printf("  %s: the diagram has %s, the firmware never did it\n", n, a.c_str());
      }
    }
    return d == f;
  };
  CHECK(same_("box", doc[0], box));
  CHECK(same_("circuit", doc[1], circ));
  CHECK(same_("wiring check", doc[3], wire));
  CHECK(same_("base unit", doc[5], base));
}

TEST(t51, "sensors are optional: the wiring check passes without them and says what it found") {
  struct {
    bool no_volts, no_amps;
    const char *say;
  } W[] = {{false, false, "Passed"}, {false, true, "no load seen"}, {true, false, "no volts"}, {true, true, "no sensors"}};
  for (auto &w : W) {
    NEW;
    h.fitted = 1;
    h.box.set[K_CIRCUITS] = 1;
    h.c[0].no_volts = w.no_volts;
    h.c[0].no_amps = w.no_amps;
    h.run(5000);
    h.base.accept(1);
    h.run(2000);
    wiring(h, 0);
    CHECK(soon(h, "running now?", 60000));
    h.press(2);
    CHECK(soon(h, "Did it stop?"));
    h.press(2);
    CHECK(shows(h, w.say));
    h.press(3);
    h.run(100000);
    CHECK(h.c[0].closed && h.box.fault_count() == 0);
    CHECK(h.box.volts_ok(0) == !w.no_volts && h.box.amps_ok(0) == !w.no_amps);
    const auto &m = h.base.box[0].m[0];
    CHECK(m.has_v == !w.no_volts && m.has_a == !w.no_amps && m.ok == (!w.no_volts && !w.no_amps));
    CHECK(shows(h, w.no_volts && w.no_amps ? "No sensors connected" : w.no_volts ? "-- V" : w.no_amps ? "-- A" : "kW"));
    h.base.contact = false;
    h.run(300);
    CHECK(!h.c[0].closed);
  }
}

TEST(t52, "a sensor plugged in later is noticed and remembered, and one that is lost reads as missing") {
  NEW;
  h.c[1].no_volts = h.c[1].no_amps = true;
  ready(h, 2);
  CHECK(h.box.watts_ok(0) && h.box.no_sensors(1));
  h.ui.draw();
  CHECK(strstr(h.ui.scr.c[1], "ON") && !strstr(h.ui.scr.c[1], "--"));
  CHECK(!shows(h, "together"));  // one circuit alone is no total
  h.c[1].no_volts = h.c[1].no_amps = false;
  h.run(2000);
  CHECK(h.box.watts_ok(1) && shows(h, "together"));
  h.reboot();
  h.run(1500);
  CHECK(h.box.watts_ok(1));  // remembered while its circuit is still off
  h.run(60000);
  h.c[1].no_volts = true;
  h.run(2000);
  h.ui.draw();
  CHECK(h.c[1].closed && !h.box.watts_ok(1) && !h.base.box[0].m[1].ok);
  CHECK(!h.box.change(true, 0, C_HAS_V, 1) && !h.box.change(true, 0, C_HAS_A, 1));
}

// Four circuits with sizes in 100 W, the first one first
static void sized(House &h, int32_t limit, int a, int b, int c, int d) {
  ready(h);
  const int s[] = {a, b, c, d};
  for (int i = 0; i < CH; i++) {
    h.base.box[0].size[i] = (uint8_t) s[i];
  }
  h.base.limit = limit;
}

static std::string who(House &h) {
  std::string s;
  for (auto &c : h.c) {
    s += c.closed ? '1' : '0';
  }
  return s;
}

TEST(t53, "in an outage everything goes off, then what fits comes back by priority") {
  NEW;
  sized(h, 90, 60, 40, 30, 20);
  h.base.contact = false;
  h.run(200);
  CHECK(who(h) == "0000");
  h.run(59000);
  CHECK(who(h) == "0000");
  h.run(20000);
  CHECK(who(h) == "1010");  // 60 + 30. The 40 does not fit, and then nothing is left for the 20
  CHECK(h.base.counted() == 90);
  h.base.box[0].priority[0] = 9;
  h.run(60000);
  CHECK(who(h) == "0111");  // 40 + 30 + 20
  h.base.contact = true;
  h.run(30000);
  CHECK(who(h) == "0111");  // stays as it is during the wait
  h.run(60000);
  CHECK(who(h) == "1111");
}

TEST(t54, "holding a button in an outage makes room by turning off the lowest priorities") {
  NEW;
  sized(h, 90, 40, 30, 20, 60);
  h.base.contact = false;
  h.run(90000);
  CHECK(who(h) == "1110");
  h.press(3, 3300);
  // How long are more on than fit?
  int over = 0;
  for (int i = 0; i < 2000; i++) {
    h.run(1);
    over += h.base.counted() > 90;
  }
  CHECK(who(h) == "0101" && over == 0);
  h.press(3);
  h.run(60000);
  CHECK(who(h) == "1110");
  h.press(1);  // forced off: its place goes to nobody larger, and it does not come back by itself
  h.run(40000);
  CHECK(who(h) == "1010");
  h.press(1);
  h.run(40000);
  CHECK(who(h) == "1110");
}

TEST(t55, "no limit, no size, or a forced circuit of unknown size: nothing is assumed to fit") {
  {
    NEW;
    sized(h, 0, 10, 10, 10, 10);
    h.base.contact = false;
    h.run(200000);
    CHECK(who(h) == "0000");
  }
  NEW;
  sized(h, 90, 10, 0, 10, 0);
  h.base.contact = false;
  h.run(100000);
  CHECK(who(h) == "1010");
  h.press(3, 3300);
  h.run(500);
  CHECK(who(h) == "0001");
  h.press(3);
  h.base.box[0].follow[1] = false;  // not our business in an outage, but its size counts
  h.base.box[0].size[1] = 85;
  h.run(100000);
  CHECK(who(h) == "0100");
}

TEST(t56, "the outage limit holds whatever is pressed, and the new settings are saved") {
  NEW;
  sized(h, 90, 40, 30, 20, 60);
  std::mt19937 r(7);
  h.base.contact = false;
  h.run(500);
  int long_ = 0, over = 0;
  for (int i = 0; i < 400; i++) {
    const int c = (int) (r() % 4);
    r() % 5 ? h.box.tap(c) : h.box.force_on(c);
    if (r() % 9 == 0) {
      h.base.box[0].priority[c] = (uint8_t) (r() % 16);
    }
    for (int k = 0; k < 4000; k++) {
      h.run(1);
      int32_t forced = 0;
      for (int j = 0; j < CH; j++) {
        forced += h.box.mode[j] == M_ON ? h.base.box[0].size[j] : 0;
      }
      int32_t sum = 0;
      for (int j = 0; j < CH; j++) {
        sum += h.c[j].closed ? h.base.box[0].size[j] : 0;
      }
      over = sum > (forced > 90 ? forced : 90) ? over + 1 : 0;
      long_ = over > long_ ? over : long_;
    }
  }
  CHECK(long_ < 100);
  uint8_t d[500];
  const int n = h.base.save(d);
  Base b;
  CHECK(n <= 500 && b.load(d, n) && b.limit == 90 && b.box[0].size[3] == 60);
  CHECK(b.box[0].priority[2] == h.base.box[0].priority[2]);
}

int main(int argc, char **argv) {
  for (auto &t : all) {
    name_ = t.n;
    int b = bad;
    t.f();
    printf("%s  %s\n", bad == b ? "pass" : "FAIL", t.n);
  }
  printf("%zu tests, %d checks passed, %d failed\n", all.size(), good, bad);
  (void) argc;
  (void) argv;
  return bad != 0;
}
