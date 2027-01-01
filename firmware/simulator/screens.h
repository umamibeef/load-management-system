#pragma once
// Finds every screen of the display by pressing every button on every page, and by causing every fault.
#include "../test/house.h"

namespace ls {
struct Txt2 {  // a longer text, for where a screen is found
  char b[100];
  int n = 0;

  explicit Txt2(const char *s) {
    b[0] = 0;
    add(s, 99);
  }

  void add(const char *s, int max) {
    for (int i = 0; i < max && s[i] && n < 99; i++) {
      b[n++] = s[i];
    }
    b[n] = 0;
  }

  Txt2 &next(const char *s) {
    add(" > ", 3);
    add(s, 40);
    return *this;
  }

  void press(const char *row, bool last) {  // adds the words beside the button
    int a = 0, e = COLS;
    while (a < COLS - 1 && (((uint8_t) row[a] >= 0x80 && accent_at(row[a]) < 0) || row[a] == ' ')) {
      a++;
    }
    const int from = a;
    if (last) {
      while (e && row[e - 1] == ' ') {
        e--;
      }
      a = e;
      while (a && row[a - 1] != ' ') {
        a--;
      }
    } else {
      e = from;
      while (e < COLS && !(row[e] == ' ' && (e + 1 == COLS || row[e + 1] == ' ' || row[e + 1] == ARROW))) {
        e++;
      }
      if (e == from) {
        e = COLS;
        while (e && row[e - 1] == ' ') {
          e--;
        }
        a = e;
        while (a && row[a - 1] != ' ') {
          a--;
        }
      }
    }
    if (last && row[a] == tr("More")[0] && e - a == len(tr("More"))) {
      add(" +", 2);
      return;
    }
    add(" > ", 3);
    add(row + a, e - a);
  }
};

enum Group : uint8_t { G_HOME, G_FAULT, G_NEW, G_MENU, G_CODE, G_CHECK };

// Sees where the menu is, not what the values are, so that a changing number is not a new screen
struct Probe {
  static int page(const Ui &u) { return u.st_[u.depth_].p; }

  static int view(const Ui &u) { return u.view_(); }

  static int page_of(const Ui &u) { return u.page_now_(); }

  static int pages() { return Ui::P_HELP + 1; }

  static bool asking(const Ui &u) {
    return page(u) == Ui::P_ASK || (checking(u) && (u.b_.check == CK_ASK_ON || u.b_.check == CK_ASK_OFF));
  }

  static bool checking(const Ui &u) { return page(u) == Ui::P_CHECK; }

  static uint32_t key(const Ui &u, const Box &b) {
    const auto &l = u.st_[u.depth_];
    uint32_t k = 2166136261u;
    auto add = [&](uint32_t v) {
      k = (k ^ v) * 16777619u;
    };
    add(l.p);
    add(l.a);
    add(l.top);
    if (l.p == Ui::P_NUM) {
      add(u.ed_circ_);
      add((uint32_t) u.ed_ch_);
      add((uint32_t) u.ed_key_);
    }
    if (l.p == Ui::P_TEXT) {
      add(u.tx_what_);
      add((uint32_t) u.tx_ch_);
    }
    if (l.p == Ui::P_ASK) {
      add(u.act_);
      add((uint32_t) u.act_ch_);
    }
    if (l.p == Ui::P_NOTE) {
      for (auto &q : u.q_) {
        for (const char *c = q; *c; c++) {
          add((uint8_t) *c);
        }
      }
    }
    if (l.p == Ui::P_CHECK) {
      add(b.check);
      add(b.check_ok);
    }
    if (u.list_page()) {
      add((uint32_t) (b.circuits() ? 1 : 0));
    }
    return k;
  }

  static bool many(const Ui &u, int k) {  // a row that only leads to the same pages for another circuit
    const auto &l = u.st_[u.depth_];
    int i = l.top + k, n = u.b_.circuits();
    if (k < 3 && (l.p == Ui::P_CIRCUITS || l.p == Ui::P_CHECK_PICK || l.p == Ui::P_LIVE)) {
      return i > 0 && i < n;
    }
    return l.p == Ui::P_LIVE_C && k == 0;
  }
};

inline void set_up(House &h, bool in_use) {
  static const char *const EN[] = {"Range", "Dryer", "Water heater", "Car charger"},
                           *const FR[] = {"Four", "Sécheuse", "Chauffe-eau", "Borne auto"};
  const char *const *N = first_language ? FR : EN;
  static const int W[] = {6200, 4800, 3800, 7200};
  for (int i = 0; i < 4; i++) {
    h.c[i].load_w = W[i];
  }
  if (!in_use) {
    return;
  }
  h.box.set[K_CIRCUITS] = 4;
  for (int i = 0; i < 4; i++) {
    h.box.cset[i][C_CHECKED] = 1;
    h.box.cset[i][C_BREAKER] = i == 3 ? 60 : 40;
    h.base.box[0].size[i] = (uint8_t) (W[i] / 100);
    h.base.box[0].leg[i] = LEG_BOTH;
  }
  h.run(6000);
  for (int i = 0; i < 4; i++) {
    h.base.rename(1, i, N[i]);
  }
  h.base.rename(1, CH, "Garage");
  h.base.accept(1);
  h.run(90000);
}

inline void many_circuits(House &h, int n) {
  static const char *const EN[] = {"Heat pump", "Air handler", "Hot tub",   "Sauna",    "Pool pump",  "Oven",
                                  "Freezer",   "Baseboard 1", "Baseboard 2", "Workshop", "Compressor", "Spare"},
                           *const FR[] = {"Thermopompe", "Ventilation", "Spa", "Sauna", "Piscine", "Cuisinière",
                                          "Congélateur", "Plinthe 1", "Plinthe 2", "Atelier", "Compresseur", "Libre"};
  const char *const *N = first_language ? FR : EN;
  h.box.set[K_CIRCUITS] = h.fitted = n;
  for (int i = 4; i < n; i++) {
    h.box.cset[i][C_CHECKED] = 1;
    h.box.cset[i][C_BREAKER] = 30;
    h.base.rename(1, i, N[i - 4]);
    h.base.box[0].size[i] = (uint8_t) (10 + i);
    h.base.box[0].leg[i] = LEG_BOTH;
    h.c[i].load_w = 1000 + 100 * i;
  }
  h.reboot();
  h.run(120000 + (uint32_t) n * 6000);
  h.press(0);  // the first press only stops the pages from turning
  while (Probe::page_of(h.ui)) {
    h.press(3);
  }
  h.run(300);
}

inline void busy_hour(House &h) {  // loads that come and go, for the graphs
  static const int W[4][10] = {{0, 0, 1800, 6200, 6200, 2400, 2400, 900, 0, 6200},
                                {4800, 4800, 4800, 600, 4800, 4800, 200, 0, 0, 4800},
                                {0, 3800, 3800, 3800, 0, 0, 0, 3800, 3800, 3800},
                                {7200, 7200, 7200, 7200, 7200, 5000, 3000, 1500, 7200, 7200}};
  for (int k = 0; k < 10; k++) {
    for (int c = 0; c < 4; c++) {
      h.c[c].load_w = W[c][k];
    }
    h.run(360000);
  }
}

struct Shot {
  Screen scr;
  char name[100];
  uint8_t group, page;
  int parent;
  uint32_t key;
};

template <int MAX>
struct Screens {
  House &h;
  bool every_circuit;
  Shot shot[MAX];
  int n = 0, done = 0, part = 0;
  bool full = false, new_box = false, seen_page[32] = {}, seen_fault[FAULTS] = {};
  alignas(16) unsigned char snap[MAX][sizeof(House)], base_[sizeof(House)];

  explicit Screens(House &house, bool every = false) : h(house), every_circuit(every) {}

  static void bytes(void *d, const void *s) {
    auto *a = (unsigned char *) d;
    auto *b = (const unsigned char *) s;
    for (unsigned i = 0; i < sizeof(House); i++) {
      a[i] = b[i];
    }
  }

  // Always back to the same address, because the house points into itself
  void load(int i) { bytes(&h, snap[i]); }

  void look([[maybe_unused]] const char *where) {  // draws, and says what does not fit
#ifdef LMS_TEST
    const int was = Screen::lost;
    h.ui.draw();
    if (Screen::lost > was && told++ < 10) {
      printf("  does not fit: %s\n", where);
      for (auto &r : h.ui.scr.c) {
        printf("    |%s|\n", r);
      }
    }
  }
  int told = 0;
#else
    h.ui.draw();
  }
#endif

  void add(const Txt2 &name, Group g, int parent) {
    const uint32_t k = Probe::key(h.ui, h.box);
    const int p = Probe::page(h.ui);
    seen_page[p] = true;
    if (g == G_MENU || g == G_NEW || g == G_CODE) {
      if (h.ui.home() || h.box.restart) {
        return;
      }
      for (int i = 0; i < n; i++) {
        if (shot[i].key == k && shot[i].group > G_FAULT) {
          return;
        }
      }
    }
    if (n == MAX) {
      full = true;
      return;
    }
    look(name.b);
    Shot &s = shot[n];
    s.scr = h.ui.scr;
    copy(s.name, name.b, 99);
    s.group = g;
    s.page = (uint8_t) p;
    s.parent = parent;
    s.key = k;
    bytes(snap[n], &h);
    n++;
  }

  static bool has(const Screen &s, const char *t) {
    for (auto &r : s.c) {
      for (int i = 0; i < COLS; i++) {
        int k = 0;
        while (t[k] && i + k < COLS && r[i + k] == t[k]) {
          k++;
        }
        if (!t[k]) {
          return true;
        }
      }
    }
    return false;
  }

  bool until(const char *en, int ms) {
    const char *t = tr(en);
    for (; ms > 0; ms -= 50) {
      look(en);
      if (has(h.ui.scr, t)) {
        return true;
      }
      h.run(50);
    }
    return false;
  }

  void tap(const char *en) { tap_row(tr(en)); }

  void tap_row(const char *t) {
    for (int p = 0; p < 9; p++) {
      look(t);
      for (int r = 0; r < ROWS; r++) {
        Screen one;
        one.clear();
        one.put(0, 0, h.ui.scr.c[r]);
        if (has(one, t)) {
          h.press(r);
          return;
        }
      }
      h.press(3);
    }
  }

  // One piece of the work at a time, so a web page stays alive. False when everything is found
  bool step() {
    if (part == 0) {
      h.~House();
      new (&h) House();
      set_up(h, true);
      busy_hour(h);
      bytes(base_, &h);
      part = 1;
      return true;
    }
    if (part <= HOMES) {
      bytes(&h, base_);
      home(part - 1);
      part++;
      return true;
    }
    if (part <= HOMES + FAULTS) {
      bytes(&h, base_);
      fault(part - 1 - HOMES);
      part++;
      return true;
    }
    if (part == HOMES + FAULTS + 1) {
      bytes(&h, base_);
      h.menu();
      add(Txt2("Menu"), G_MENU, -1);
      bytes(&h, base_);
      h.box.set[K_CODE] = 1234;
      h.menu();
      add(Txt2("Menu code asked"), G_CODE, -1);
      part++;
      return true;
    }
    if (part <= HOMES + FAULTS + 1 + CHECKS) {
      bytes(&h, base_);
      mistake(part - HOMES - FAULTS - 2);
      part++;
      return true;
    }
    if (done >= n && !new_box) {  // last, so that it only adds what a box in use does not have
      new_box = true;
      h.~House();
      new (&h) House();
      set_up(h, false);
      h.run(4000);
      add(Txt2("Modules found"), G_HOME, -1);
      h.press(3);
      add(Txt2("New box > Set up"), G_NEW, -1);
      h.press(3);
      h.menu();
      add(Txt2("New box > Menu"), G_NEW, -1);
      return true;
    }
    if (done >= n) {
      return false;
    }
    const int i = done++;
    if (shot[i].group <= G_FAULT || shot[i].group == G_CHECK) {
      return true;
    }
    load(i);
    const bool check = Probe::checking(h.ui);
    for (int k = 0; k < (check ? 5 : 4); k++) {
      load(i);
      if (!every_circuit && k < 4 && Probe::many(h.ui, k)) {
        continue;
      }
      Txt2 t(shot[i].name);
      h.ui.draw();
      if (k == 4) {
        const Check c = h.box.check;
        for (int ms = 0; ms < 60000 && h.box.check == c; ms += 50) {
          h.run(50);
        }
        t.next(h.box.check == CK_ASK_ON    ? "Is it running?"
               : h.box.check == CK_ASK_OFF ? "Did it stop?"
               : h.box.check == CK_DONE    ? "Result"
                                           : "Testing");
      } else {
        if (Probe::asking(h.ui) && k > 1) {
          t.next(k == 2 ? "Yes" : "No");
        } else {
          t.press(h.ui.scr.c[k], k == 3);
        }
        h.press(k);
      }
      add(t, (Group) shot[i].group, i);
    }
    return true;
  }

  static constexpr int HOMES = 33, CHECKS = 7;

  void mistake(int i) {  // one wiring mistake each, found by the wiring check
    Circuit &c = h.c[1];
    if (i == 0) {
      c.meter_dead = true;
    }
    if (i == 1) {
      c.welded = true;
    }
    if (i == 2) {
      c.coil_open = true;
    }
    if (i == 3) {
      c.volts = 120;
    }
    if (i == 4) {
      c.ct_on = 2;
      h.c[2].ct_on = 1;
    }
    if (i == 5) {
      c.reversed = true;
    }
    h.menu();
    tap("Set up the box");
    tap("Check wiring");
    tap_row(h.box.name[1]);
    tap("Yes");
    for (int k = 0; k < 2400 && h.box.check != CK_DONE; k++) {
      h.run(50);
      if (h.box.check == CK_ASK_ON) {
        c.welded = i == 6;
        h.press(2);
      }
    }
    static const char *const M[] = {
        "Meter not connected",     "Contactor welded",        "Coil wire off",   "120 V circuit set as 240 V",
        "Current sensors swapped", "Current sensor reversed", "Contactor sticks"};
    add(Txt2(M[i]), G_CHECK, -1);
  }

  void home(int i) {
    switch (i) {
      case 0:
        add(Txt2("All on"), G_HOME, -1);
        break;
      case 1:
        h.base.contact = false;
        h.run(1000);
        add(Txt2("Shed"), G_HOME, -1);
        break;
      case 2:
        h.press(0);
        h.press(1, 3300);
        h.run(900);
        add(Txt2("Forced off and forced on"), G_HOME, -1);
        break;
      case 3:
        h.press(0);
        h.press(0);
        h.run(500);
        add(Txt2("Waiting before it may turn on again"), G_HOME, -1);
        break;
      case 4:
        h.base.contact = false;
        h.run(2000);
        h.base.contact = true;
        h.run(66000);
        add(Txt2("Coming back one at a time"), G_HOME, -1);
        break;
      case 5:
        h.reboot();
        h.run(1500);
        add(Txt2("Starting"), G_HOME, -1);
        h.run(2000);
        add(Txt2("Just started"), G_HOME, -1);
        break;
      case 6:
        h.base.box[0].accepted = false;
        h.run(2500);
        until("Accept box at base", 9000);
        add(Txt2("Not accepted yet"), G_HOME, -1);
        break;
      case 7:
        h.box.set[K_SHOW] = 1;
        h.run(300);
        add(Txt2("Showing amps"), G_HOME, -1);
        break;
      case 8:
        h.box.set[K_SHOW] = 2;
        h.run(300);
        add(Txt2("Showing volts"), G_HOME, -1);
        break;
      case 9:
        h.box.cset[1][C_CHECKED] = 0;
        h.run(1500);
        add(Txt2("One circuit not checked"), G_HOME, -1);
        break;
      case 10:
        h.box.cset[0][C_FORCE] = 0;
        h.press(0, 3300);
        add(Txt2("Forcing on is not allowed"), G_HOME, -1);
        break;
      case 11:
        h.box.start_test();
        h.run(1500);
        until("Testing master sw.", 9000);
        add(Txt2("Master switch test"), G_HOME, -1);
        break;
      case 12:
        h.box.set[K_CIRCUITS] = 2;
        h.fitted = 2;
        h.reboot();
        h.run(110000);
        h.base.contact = false;
        h.run(1000);
        add(Txt2("Two circuits, shed"), G_HOME, -1);
        break;
      case 15:
        h.box.set[K_CIRCUITS] = 2;
        h.fitted = 2;
        h.reboot();
        h.run(120000);
        add(Txt2("Two circuits, on"), G_HOME, -1);
        break;
      case 16:
      case 17:
      case 18:
      case 19:
      case 20:
      case 21:
      case 22:
      case 23:
        alone(i - 16);
        break;
      case 24:
        h.box.set[K_CYCLE] = 1;
        h.box.set[K_CYCLE_S] = 5;
        h.run(9000);
        {
          static const char *const N = "Taking turns: the big total";
          for (int k = 0; k < 400 && !Probe::view(h.ui); k++) {
            h.run(50);
          }
          add(Txt2(N), G_HOME, -1);
        }
        break;
      case 25:
        h.box.set[K_CYCLE] = 2;
        h.box.set[K_CYCLE_S] = 5;
        h.run(9000);
        for (int k = 0; k < 400 && !Probe::view(h.ui); k++) {
          h.run(50);
        }
        add(Txt2("Taking turns: the graph"), G_HOME, -1);
        break;
      case 26:
        h.box.set[K_CIRCUITS] = 2;
        h.fitted = 2;
        h.reboot();
        h.run(120000);
        h.press(0);
        add(Txt2("Two circuits, one forced off"), G_HOME, -1);
        break;
      case 27:
        h.box.set[K_CIRCUITS] = 3;
        h.fitted = 3;
        h.reboot();
        h.run(120000);
        add(Txt2("Three circuits, on"), G_HOME, -1);
        break;
      case 28:
        h.box.restart = true;
        h.run(400);
        add(Txt2("Restarting"), G_HOME, -1);
        break;
      case 29:
      case 30:
        h.box.set[K_CIRCUITS] = h.fitted = i - 28;
        for (int c = 0; c < CH; c++) {
          h.c[c].no_volts = h.c[c].no_amps = true;
          h.box.cset[c][C_HAS_V] = h.box.cset[c][C_HAS_A] = 0;
        }
        h.reboot();
        h.run(120000);
        add(Txt2(i == 29 ? "One circuit, no sensors" : "Two circuits, no sensors"), G_HOME, -1);
        break;
      case 31:
      case 32:
        many_circuits(h, i == 31 ? 8 : 16);
        if (i == 31) {
          add(Txt2("Eight circuits, the first page"), G_HOME, -1);
          h.press(3);
          h.press(3);
          h.run(100);
          add(Txt2("Eight circuits, the last page"), G_HOME, -1);
        } else {
          h.press(3);
          h.run(100);
          add(Txt2("Sixteen circuits, the second page"), G_HOME, -1);
          h.c[10].coil_open = true;
          h.run(50000);
          until("Coil fuse? Breaker?", 9000);
          add(Txt2("Sixteen circuits, one with a fault"), G_HOME, -1);
        }
        break;
      case 13:
        h.box.set[K_CODE] = 1234;
        h.menu();
        h.press(3);
        h.run(100);
        add(Txt2("Wrong menu code"), G_HOME, -1);
        break;
      case 14:
        h.~House();
        new (&h) House();
        set_up(h, false);
        h.fitted = 0;
        h.run(4000);
        add(Txt2("New box without modules"), G_HOME, -1);
        break;
    }
  }

  void alone(int i) {  // a box with one circuit
    static const char *const N[] = {
        "on", "shown in amps", "shed", "waiting", "forced off", "forced on", "no word from base", "off, should be on"};
    h.box.set[K_CIRCUITS] = 1;
    h.fitted = 1;
    h.reboot();
    h.run(120000);
    if (i == 1) {
      h.box.set[K_SHOW] = 1;
    }
    if (i == 2) {
      h.base.contact = false;
    }
    if (i == 3) {
      h.press(0);
      h.press(0);
    }
    if (i == 4) {
      h.press(0);
    }
    if (i == 5) {
      h.press(0, 3300);
    }
    if (i == 6) {
      h.cable = false;
      h.run(4000);
    }
    if (i == 7) {
      h.c[0].coil_open = true;
      h.run(35000);
    }
    h.run(1000);
    if (i == 7) {
      until("Coil fuse? Breaker?", 9000);
    }
    char t[40] = "One circuit, ";
    copy(t + 13, N[i], 26);
    add(Txt2(t), G_HOME, -1);
  }

  void cause(int f) {
    switch (f) {
      case F_MASTER:
        h.watchdog_stuck = true;
        h.reboot();
        h.run(6000);
        break;
      case F_OUTPUT:
        h.c[1].output_stuck = true;
        h.base.contact = false;
        h.run(4000);
        break;
      case F_STUCK_ON:
        h.c[1].welded = true;
        h.base.contact = false;
        h.run(2000);
        break;
      case F_STAYS_OFF:
        h.c[1].coil_open = true;
        h.run(35000);
        break;
      case F_DROPPED:
        h.c[1].coil_open = true;
        h.run(1000);
        break;
      case F_SHORT:
        h.c[1].relay_short = true;
        h.run(3000);
        break;
      case F_CHAIN:
        h.c[2].module_out = true;
        h.run(500);
        break;
      case F_MODULES:
        h.fitted = 3;
        h.reboot();
        h.run(6000);
        break;
      case F_PERMIT:
        h.cable = false;
        h.run(5000);
        break;
      case F_CAN:
        h.box.in.bus_off = true;
        h.run(1000);
        break;
      case F_CLASH: {
        Frame x;
        x.id = ID_STATE + 1;
        x.n = 8;
        h.box.receive(x);
        h.run(8000);
        break;
      }
      case F_LOW24:
        h.trunk_mv = 19200;
        h.run(3000);
        break;
      case F_TEMP:
        h.temp = -28;
        h.run(3000);
        break;
      case F_OVERDUE:
        h.box.test_at -= 86400000u * 36;
        h.run(1000);
        break;
      case F_METER:
        h.c[1].meter_dead = true;
        h.run(7000);
        break;
      case F_OVERLOAD:
        h.c[1].load_w = 9000;
        h.run(65000);
        break;
      case F_REVERSED:
        h.c[1].reversed = true;
        h.run(3000);
        break;
      case F_CHECK:
        h.c[1].load_off = true;
        h.box.start_check(1);
        for (int i = 0; i < 1800 && h.box.check != CK_DONE; i++) {
          h.run(50);
          if (h.box.check == CK_ASK_ON) {
            h.box.answer_check(false);
          }
        }
        h.box.answer_check(true);
        h.run(1000);
        break;
      case F_SETTINGS:
        h.reboot();
        h.box.defaults();
        h.box.settings_bad = true;
        h.run(6000);
        break;
      case F_DISPLAY:
        h.door.plug(false, h.t);
        h.run(4000);
        break;
      case F_FULL:
        h.box.in.store_full = true;
        h.run(500);
        break;
    }
  }

  void fault(int f) {
    cause(f);
    for (auto a : h.box.active[f]) {
      seen_fault[f] |= a;
    }
    const FaultText &t = FAULT_TEXT[f];
    Txt2 name(t.full);
    if (f == F_DISPLAY) {
      h.door.plug(true, h.t);
      h.run(4000);
      h.menu();
      tap("Faults");
      tap("History");
      add(name.next("In the history, after it came back"), G_FAULT, -1);
      return;
    }
    until(t.ch ? t.brief : t.full, 9000);
    add(name, G_FAULT, -1);
    h.menu();
    tap("Faults");
    tap(t.brief);
    add(name.next("Details"), G_FAULT, -1);
  }
};
}  // namespace ls
