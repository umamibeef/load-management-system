// The pages: what the display shows
#include "lms_ui.h"

namespace ls {
static const char *const WHY[] = {"On",      "Forced on", "Forced off", "Shed",
                                  "Waiting", "No permit", "Not set up", "Shorted, retrying"};

static Txt time(uint32_t s) {
  Txt t;
  if (s >= 86400) {
    return t.d((int32_t) (s / 86400)).s(tr("d")).c(' ').d((int32_t) (s % 86400 / 3600)).c('h');
  }
  if (s >= 3600) {
    return t.d((int32_t) (s / 3600)).s("h ").d((int32_t) (s % 3600 / 60)).c('m');
  }
  if (s >= 60) {
    return t.d((int32_t) (s / 60)).s("m ").d((int32_t) (s % 60)).c('s');
  }
  return t.d((int32_t) s).c('s');
}

// Short, where room is tight
static Txt age(uint32_t s) {
  return s >= 86400  ? Txt().d((int32_t) (s / 86400)).s(tr("d"))
         : s >= 3600 ? Txt().d((int32_t) (s / 3600)).c('h')
         : s >= 60   ? Txt().d((int32_t) (s / 60)).c('m')
                     : Txt().d((int32_t) s).c('s');
}

static Txt watts(int32_t dw) {
  int32_t w = div_round(dw, 10);
  Txt t;
  return w > 9999 || w < -999 ? t.d(div_round(w, 100), 1).s("kW") : t.d(w).c('W');
}

// At most 5 places up to 99 kW
static Txt watts5(int32_t dw) {
  int32_t w = div_round(dw, 10);
  Txt t;
  return w > 9999 || w < -999 ? t.d(div_round(w, 100), 1).c('k') : t.d(w).c('W');
}

static Txt big_kw(int32_t dw) {
  return dw > -100000 && dw < 99950 ? Txt().d(div_round(dw, 100), 2)
                                    : Txt().d(clampi(div_round(dw, 1000), -999, 999), 1);
}

static Txt kwh(uint64_t e) {
  return Txt().d((int32_t) (e / 360000000u), 2).s(" kWh");
}

void Ui::bar_(int r, int x, int cells, int32_t v, int32_t full) {
  int px = v <= 0 || full <= 0 ? 0 : clampi((int32_t) (((int64_t) v * cells * 5 + full - 1) / full), 1, cells * 5);
  for (int i = 0; i < cells; i++, px -= 5) {
    char t[2] = {px <= 0 ? '_' : icon(BAR1 + (px > 5 ? 5 : px) - 1), 0};
    scr.put(r, x + i, t);
  }
}

void Ui::big_(int r, int x, const Txt &t) {
  constexpr uint8_t _ = 254, F = 255, T = BIG_T, B = BIG_B, M = BIG_TB;
  static constexpr uint8_t D[10][6] = {{F, T, F, F, B, F}, {T, F, _, B, F, B}, {M, M, F, F, B, B}, {M, M, F, B, B, F},
                                       {F, B, F, _, _, F}, {F, M, M, B, B, F}, {F, M, M, F, B, F}, {T, T, F, _, _, F},
                                       {F, M, F, F, B, F}, {F, M, F, B, B, F}};
  for (const char *c = t.b; *c; c++) {
    if (*c == point) {
      const char p[2] = {point, 0};
      scr.put(r + 1, x++, p);
      continue;
    }
    if (*c == '-') {
      scr.put(r, x++, "_");
      continue;
    }
    for (int i = 0; i < 6; i++) {
      uint8_t g = D[*c - '0'][i];
      char s[2] = {g == _ ? ' ' : g == F ? SOLID : icon(g), 0};
      scr.put(r + i / 3, x + i % 3, s);
    }
    x += c[1] == point ? 3 : 4;
  }
}

int32_t Ui::total_() const {
  int32_t w = 0;
  for (int c = 0; c < b_.circuits(); c++) {
    if (b_.watts_ok(c)) {
      w += b_.in.rd[c].dw;
    }
  }
  return w;
}

// A total is only worth showing when every circuit has both sensors
bool Ui::whole_() const {
  for (int c = 0; c < b_.circuits(); c++) {
    if (!b_.cset[c][C_HAS_V] || !b_.cset[c][C_HAS_A]) {
      return false;
    }
  }
  return true;
}

int32_t Ui::limit_() const {
  int32_t w = 0;
  for (int c = 0; c < b_.circuits(); c++) {
    w += b_.cset[c][C_BREAKER] * b_.cset[c][C_VOLTS] * 10;
  }
  return w;
}

void Ui::record_() {
  if (now_ - took_at_ < 1000) {
    return;
  }
  took_at_ = now_;
  for (int c = 0; c <= CH; c++) {
    sum_[c] += (c == CH ? total_() : b_.watts_ok(c) ? b_.in.rd[c].dw : 0) / 100;
  }
  // The last column is still filling
  taken_++;
  for (int c = 0; c <= CH; c++) {
    past_[c][PAST - 1] = (int16_t) clampi(sum_[c] / taken_, -32000, 32000);
  }
  if (taken_ < PAST_S) {
    return;
  }
  taken_ = 0;
  for (int c = 0; c <= CH; c++) {
    sum_[c] = 0;
    for (int i = 1; i < PAST; i++) {
      past_[c][i - 1] = past_[c][i];
    }
  }
}

char Ui::icon_(int c) const {
  if (b_.first_fault(c) >= 0) {
    return icon(I_WARN);
  }
  switch (b_.why(c)) {
    case W_ON:
      return icon(I_BOLT);
    case W_FORCED_ON:
    case W_FORCED_OFF:
      return icon(I_LOCK);
    case W_SHED:
      return icon(I_SHED);
    case W_REST:
      return icon(now_ / 1000 & 1 ? I_SAND2 : I_SAND1);
    case W_NO_PERMIT:
      return b_.permit_ok() ? '?' : icon(I_MAST);
    case W_NOT_READY:
      return icon(I_GEAR);
    default:
      return icon(I_WARN);
  }
}

void Ui::splash_page_() {
  auto middle = [&](int r, const Txt &t) {
    scr.put(r, (COLS - t.n) / 2, t);
  };
  middle(0, Txt().c(icon(I_BOLT)).s(tr(" LMS REMOTE UNIT ")).c(icon(I_BOLT)));
  Txt n;
  n.s(b_.name[CH], 16);
  if (b_.number) {
    n.s(" #").d(b_.number);
  }
  middle(1, n);
  bar_(2, 0, COLS, (int32_t) now_, 2300);
  middle(3, Txt().s(tr("firmware ")).s(version));
}

void Ui::graph_(int k, const char *name) {  // the last hour, two lines high
  int32_t top = 1;
  for (int16_t p : past_[k]) {
    if (p > top) {
      top = p;
    }
  }
  scr.put(0, 0, Txt().s(name, 7).s(" 1h"));
  scr.right(0, Txt().s(tr("max ")).s(top > 99 ? Txt().d(div_round(top, 10), 1).c('k').b
                                          : Txt().d(top > 1 ? top * 10 : 0).c('W').b));
  for (int i = 0; i < PAST; i++) {
    for (int h = past_[k][i] <= 0 ? 0 : clampi((past_[k][i] * 16 + top - 1) / top, 1, 16), r = 2; r > 0 && h > 0;
         r--, h -= 8) {
      char t[2] = {h >= 8 ? SOLID : icon(UP1 + h - 1), 0};
      scr.put(r, i, t);
    }
  }
}

// What a circuit is doing, in five letters at most
const char *Ui::state_word_(Why w) const {
  static const char *const WORD[] = {"ON", "F-ON", "F-OFF", "SHED", "WAIT", "BASE?", "SETUP", "SHORT"};
  return w == W_NO_PERMIT && b_.permit_ok() ? tr("NEW") : tr(WORD[w]);
}

void Ui::line_(int row, int c) {  // one circuit on its own line
  const uint32_t t = now_ / 2000;
  const char *nm = b_.name[c];
  int l = len(nm), off = 0;
  if (l > 8 && b_.set[K_SCROLL]) {
    int span = l - 8 + 6, p = (int) (now_ / 400) % span;
    off = clampi(p - 3, 0, l - 8);
  }
  scr.put(row, 0, Txt().c(icon_(c)).s(nm + off, 8));
  int f = b_.first_fault(c);
  if (f >= 0 && t & 1) {
    scr.put(row, 10, tr(FAULT_TEXT[f].brief));
    return;
  }
  Why w = b_.why(c);
  // Full = the breaker's rating
  if (w == W_ON && b_.amps_ok(c)) {
    bar_(row, 10, 4, b_.in.rd[c].ma, b_.cset[c][C_BREAKER] * 1000);
  } else {
    scr.put(row, 10, state_word_(w));
  }
  const Reading &r = b_.in.rd[c];
  Txt v;
  int show = b_.set[K_SHOW];
  if (show == 3) {
    show = t >> 1 & 1;
  }
  if (show == 0 && !b_.watts_ok(c) && b_.amps_ok(c)) {
    show = 1;  // without volts there are no watts
  }
  if (w == W_REST) {
    v.d(b_.rest_left(c)).c('s');
  } else if (b_.no_sensors(c)) {
    // Nothing to show, and nothing missing
  } else if (!(show == 0 ? b_.watts_ok(c) : show == 1 ? b_.amps_ok(c) : b_.volts_ok(c))) {
    v.s("--");
  } else if (show == 0) {
    v = watts5(r.dw);
  } else if (show == 1) {
    v.d(div_round(r.ma, 100), 1).c('A');
  } else {
    v.d(div_round(r.dv, 10)).c('V');
  }
  // A five-letter word leaves four places
  if (v.n > 4 && scr.c[row][14] != ' ' && scr.c[row][10] != '_' && !is_glyph(scr.c[row][10])) {
    v = show == 0 ? Txt().d(div_round(r.dw, 1000), 1).c('k') : Txt();
  }
  scr.right(row, v);
}

void Ui::wide_bar_(int r, int32_t v, int32_t full) {
  bar_(r, 0, 15, v, full);
  scr.right(r, Txt().d(full > 0 ? clampi((int32_t) ((int64_t) v * 100 / full), 0, 999) : 0).c('%'));
}

int Ui::view_() const {
  const int k = b_.set[K_CYCLE];
  if (!k || !calm_ || !b_.circuits() || splash_) {
    return 0;
  }
  const uint32_t turn = (now_ - calm_at_) / ((uint32_t) b_.set[K_CYCLE_S] * 1000);
  return k == 3 ? (int) (turn % 3) : turn & 1 ? k : 0;
}

void Ui::one_() {  // a box with one circuit gives it the whole screen
  const Reading &r = b_.in.rd[0];
  const Why w = b_.why(0);
  const bool lost = !b_.permit_ok() && w == W_NO_PERMIT, has_v = b_.volts_ok(0), has_a = b_.amps_ok(0);
  const int f = b_.first_fault(0);
  const uint32_t t = now_ / 2000;
  static const char *const SAY[][2] = {{"", ""},
                                       {"", ""},
                                       {"Forced off here", "Tap for automatic"},
                                       {"Off to save power", "Comes back by itself"},
                                       {"", ""},
                                       {"No word from base", "Check trunk cable"},
                                       {"Not set up yet", "See menu: wiring"},
                                       {"Relay wire shorted", "Retries each minute"},
                                       {"Waits for a yes", "at the base unit"},
                                       {"No reading, but the", "circuit still works"},
                                       {"Switched on", "No sensors connected"}};
  const char *st = state_word_(w);
  scr.put(0, 0, Txt().c(icon_(0)).c(' ').s(b_.name[0], 17 - len(st)));
  scr.right(0, st);
  const bool on = w == W_ON || w == W_FORCED_ON;
  if (f >= 0 && t & 1) {
    scr.put(1, 0, tr(FAULT_TEXT[f].full));
    scr.put(2, 0, tr(FAULT_TEXT[f].tip));
  } else if (w == W_REST) {
    big_(1, 1, Txt().d(b_.rest_left(0)));
    scr.right(1, tr("seconds"));
    scr.right(2, tr("until on"));
  } else if (on && (has_v || has_a)) {
    int show = b_.set[K_SHOW];
    if (show == 3) {
      show = t >> 1 & 1;
    }
    // One sensor alone: show what it reads
    show = !has_v ? 1 : !has_a ? 2 : show;
    const Txt a = has_a ? Txt().d(div_round(r.ma, 100), 1).c('A') : Txt().s("-- A"),
              v = has_v ? Txt().d(div_round(r.dv, 10)).c('V') : Txt().s("-- V"),
              p = has_v && has_a ? watts5(r.dw) : Txt().s("-- W");
    big_(1, 0, show == 0 ? big_kw(r.dw) : show == 1 ? Txt().d(div_round(r.ma, 100), 1) : Txt().d(div_round(r.dv, 10)));
    scr.put(2, 12, show == 0 ? "kW" : show == 1 ? "A" : "V");
    scr.right(1, show == 2 ? p : v);
    scr.right(2, show == 1 ? p : a);
  } else {
    const auto &q = SAY[on ? (b_.no_sensors(0) ? 10 : 9) : lost ? W_NO_PERMIT : w == W_NO_PERMIT ? 8 : w];
    scr.put(1, 0, tr(q[0]));
    scr.put(2, 0, tr(q[1]));
  }
  if (w == W_REST) {
    wide_bar_(3, b_.set[K_REST] - b_.rest_left(0), b_.set[K_REST]);
  } else if (has_a) {
    wide_bar_(3, r.ma, b_.cset[0][C_BREAKER] * 1000);
  }
}

// A box without circuits: what it has found
void Ui::home_new_() {
  const int m = b_.in.modules;
  scr.put(0, 0, tr("New box, not set up"));
  scr.put(1, 0, Txt().s(tr("Modules found: ")).d(m));
  for (int i = 0; i < FAULTS; i++) {
    if (i != F_MODULES && !FAULT_TEXT[i].ch && b_.active[i][0]) {
      scr.put(2, 0, tr(FAULT_TEXT[i].full));
      break;
    }
  }
  if (m && b_.in.scanned) {
    scr.right(3, tr("Set up"));
  } else {
    scr.put(3, 0, tr("Clip in the modules"));
  }
}

// The big total or the graph, when it is their turn
void Ui::home_total_(int view) {
  const int n = b_.circuits();
  if (view == 2) {
    graph_(CH, n > 1 ? tr("All") : b_.name[0]);
    scr.put(3, 0, tr("1h ago"));
    scr.right(3, Txt().s(tr("now ")).s(watts5(total_()).b));
    return;
  }
  scr.put(0, 0, Txt().c(icon(I_HOUSE)).c(' ').s(n > 1 ? tr("All circuits") : b_.name[0], 17));
  big_(1, 2, big_kw(total_()));
  scr.put(2, 16, "kW");
  wide_bar_(3, total_() / 10, limit_() / 10);
}

// What the bottom line has to say about the whole box, or nothing
Txt Ui::box_line_() const {
  const int n = b_.circuits();
  Txt m;
  int f = -1;
  for (int i = 0; i < FAULTS && f < 0; i++) {
    if (!FAULT_TEXT[i].ch && b_.active[i][0]) {
      f = i;
    }
  }
  const bool said = n == 1 && f == F_PERMIT;  // one circuit: its own lines say this already
  if (msg_[0]) {
    m.s(msg_);
  } else if (said) {
  } else if (now_ < 5000) {
    m.s(b_.name[CH], 16).s(" #").d(b_.number);
  } else if (b_.check != CK_NONE) {
    m.s(tr("Wiring check running"));
  } else if (b_.testing) {
    m.s(tr("Testing master sw."));
  } else if (f >= 0) {
    m.c(icon(I_WARN)).s(len(tr(FAULT_TEXT[f].full)) > 18 ? "" : " ").s(tr(FAULT_TEXT[f].full));
  } else if (!b_.number) {
    m.c(icon(I_WARN)).s(tr(" No box number yet"));
  } else if (!b_.accepted()) {
    m.c(icon(I_WARN)).s(" ").s(tr("Accept box at base"));
  } else if (n < 4) {
    if (b_.permit_flags & FL_SIGNAL && n > 1) {
      m.c(icon(I_SHED)).s(tr(" Shedding now"));
    } else if (b_.permit_flags & FL_WAITING) {
      m.c(icon(now_ / 1000 & 1 ? I_SAND2 : I_SAND1)).s(tr(" Back on in ")).d(b_.permit_wait).c('s');
    }
  }
  return m;
}

void Ui::home_() {
  if (splash_) {
    splash_page_();
    return;
  }
  const int n = b_.circuits();
  if (!n) {
    home_new_();
    return;
  }
  if (const int view = whole_() ? view_() : 0) {
    home_total_(view);
    return;
  }
  if (n == 1) {
    one_();
  } else if (paged_()) {
    const int p = page_now_();
    for (int i = 0; i < 3 && p * 3 + i < n; i++) {
      line_(i, p * 3 + i);
    }
    scr.put(3, 0, Txt().s(tr("Page ")).d(p + 1).s(tr(" of ")).d(pages_()));
    scr.right(3, tr("More"));
  } else {
    for (int c = 0; c < n; c++) {
      line_(c, c);
    }
  }
  // With four circuits or more it shares the bottom line, one time in three
  const Txt m = box_line_();
  if (m.n && (n < 4 || msg_[0] || now_ < 5000 || now_ / 2000 % 3 == 2)) {
    scr.blank(3);
    scr.put(3, 0, m);
  } else if (n == 2 && whole_()) {
    big_(2, 0, big_kw(total_()));
    scr.right(2, tr("together"));
    scr.put(3, 13, "kW");
    scr.right(3, Txt().d(limit_() > 0 ? clampi((int32_t) ((int64_t) total_() * 100 / limit_()), 0, 999) : 0).c('%'));
  }
  if (whole_() && (n == 3 || (n == 2 && m.n))) {
    if (const int r = n == 3 ? 3 : 2; r == 2 || !m.n) {
      scr.put(r, 0, Txt().c(icon(I_HOUSE)).s(tr("Together")));
      bar_(r, 10, 4, total_() / 10, limit_() / 10);
      scr.right(r, watts5(total_()));
    }
  }
}

void Ui::draw_list_() {
  const Level &l = st_[depth_];
  int n = items(), top = l.top < n ? l.top : 0;
  for (int i = 0; i < 3 && top + i < n; i++) {
    bool open;
    Txt t = item(top + i, open);
    scr.put(i, 0, t);
    if (open) {
      scr.right(i, Txt().c(ARROW));
    }
  }
  if (n > 3) {
    more_();
  } else {
    scr.right(3, tr("Back"));
  }
}

void Ui::draw_total_() {
  const Level &l = st_[depth_];
  more_();
  if (!whole_()) {
    scr.put(0, 0, tr("No total: a circuit"));
    scr.put(1, 0, tr("has no sensors"));
    return;
  }
  if (l.top) {
    graph_(CH, tr("All"));
    return;
  }
  scr.put(0, 0, tr("All circuits now"));
  big_(1, 2, big_kw(total_()));
  scr.put(2, 16, "kW");
}

void Ui::draw_circuit_() {
  const Level &l = st_[depth_];
  const int c = l.a;
  const Reading &r = b_.in.rd[c];
  const bool has_v = b_.volts_ok(c), has_a = b_.amps_ok(c), has_w = has_v && has_a;
  more_();
  auto val = [](bool ok, Txt t) {
    return ok ? t : Txt().s("--");
  };
  if (l.top == 1) {
    graph_(c, b_.name[c]);
    return;
  }
  scr.put(0, 0, Txt().c(icon_(c)).s(b_.name[c], 13));
  if (b_.circuits() > 1) {
    scr.right(0, tr("Next"));
  }
  if (l.top == 0) {
    const int32_t full = b_.cset[c][C_BREAKER] * 1000;
    scr.put(1, 0, val(has_v, Txt().d(r.dv, 1).s(" V")));
    scr.right(1, val(has_a, Txt().d(div_round(r.ma, 10), 2).s(" A")));
    if (!has_a) {
      scr.put(2, 0, b_.no_sensors(c) ? tr("No sensors connected") : "--");
      return;
    }
    bar_(2, 0, 9, r.ma, full);
    scr.put(2, 10, val(has_w, watts5(r.dw)));
    scr.right(2, Txt().d(clampi(r.ma / (full / 100), 0, 999)).c('%'));
  } else if (l.top == 2) {
    scr.put(1, 0, Txt().c(icon(I_IN)).s(tr(" Used")));
    scr.right(1, kwh(b_.used[c]));
    scr.put(2, 0, Txt().c(icon(I_OUT)).s(tr(" Sent")));
    scr.right(2, kwh(b_.sent[c]));
  } else if (l.top == 3) {
    Why w = b_.why(c);
    Txt t;
    t.s(tr(WHY[w]));
    if (w == W_REST) {
      t.c(' ').d(b_.rest_left(c)).c('s');
    }
    scr.put(1, 0, t);
    scr.put(2, 0, tr("Contactor"));
    scr.right(2, b_.contactor_on(c) ? tr("on", "contactor on") : tr("off", "contactor off"));
  } else {
    scr.put(1, 0, tr("Power factor"));
    scr.right(1, val(has_w, Txt().d(div_round(r.pf, 10), 2)));
    scr.put(2, 0, tr("Frequency"));
    scr.right(2, val(has_v, Txt().d(div_round(r.mhz, 100), 1).s(" Hz")));
  }
}

void Ui::draw_box_() {
  const Level &l = st_[depth_];
  auto line = [&](int r, const char *a, const Txt &v) {
    scr.put(r, 0, a);
    scr.right(r, v);
  };
  more_();
  uint8_t fl = b_.permit_flags;
  if (l.top == 0) {
    const int32_t tc = b_.in.temp + b_.set[K_TEMP_ADJ];
    auto lead = [&](int r, int g, const char *a) {
      scr.put(r, 0, Txt().c(icon(g)).c(' ').s(a));
    };
    lead(0, I_BOLT, tr("Supply"));
    bar_(0, 9, 4, b_.in.rail_mv - 18000, 7000);
    scr.right(0, Txt().d(div_round(b_.in.rail_mv, 100), 1).s(" V"));
    lead(1, I_TEMP, tr("Inside"));
    bar_(1, 9, 4, tc + 30, 90);
    scr.right(1, Txt().d(tc).c(DEGREE).c('C'));
    lead(2, now_ / 1000 & 1 ? I_HEART2 : I_HEART, tr("Running"));
    scr.right(2, time(now_ / 1000));
  } else if (l.top == 1) {
    line(0, tr("Shed signal"),
         Txt().s(!b_.permit_ok()   ? "--"
                 : fl & FL_SIGNAL  ? tr("shed")
                 : fl & FL_WAITING ? tr("waiting")
                                   : tr("clear")));
    line(1, tr("Last permit"),
         b_.permit_seen ? Txt().d((int32_t) ((now_ - b_.permit_at) / 100), 1).s(" s") : Txt().s(tr("none")));
    line(2, tr("CAN"), b_.in.bus_off ? Txt().s(tr("fault")) : Txt().d((int32_t) b_.rx_count).s(tr(" msgs")));
  } else if (l.top == 2) {
    line(0, tr("Box number"), b_.number ? Txt().d(b_.number) : Txt().s(tr("none")));
    line(1, tr("Modules"), Txt().d(b_.in.modules).s(tr(" of ")).d(b_.circuits()));
    line(2, tr("Accepted"), Txt().s(b_.accepted() ? tr("yes") : tr("no")));
  } else {
    line(0, tr("Master test"),
         b_.testing ? Txt().s(tr("running")) : Txt().s(b_.test_ok ? tr("ok ") : tr("bad ")).s(age((now_ - b_.test_at) / 1000).b));
    Txt s;
    for (uint8_t x : b_.serial) {
      s.hex(x, 2);
    }
    line(1, tr("Serial"), s);
    scr.put(2, 0, Txt().s(version).c(' ').s(tr(b_.reset_reason), 13));
  }
}

void Ui::draw_fault_() {
  const Level &l = st_[depth_];
  const int f = l.a / CH, c = l.a % CH;
  scr.put(0, 0, tr(FAULT_TEXT[f].full));
  scr.put(1, 0, FAULT_TEXT[f].ch ? b_.name[c] : tr("The whole box"));
  scr.put(2, 0, tr(FAULT_TEXT[f].tip));
  scr.put(3, 0,
          b_.active[f][c] ? Txt().c(icon(I_WARN)).s(tr(" for ")).s(time((now_ - b_.since[f][c]) / 1000).b)
                          : Txt().c(icon(I_CHECK)).s(tr(" over")));
  scr.right(3, tr("Back"));
}

void Ui::draw_log_() {
  const Level &l = st_[depth_];
  int n = b_.logged > 24 ? 24 : b_.logged;
  if (!n) {
    scr.put(0, 0, tr("Nothing yet"));
    scr.right(3, tr("Back"));
    return;
  }
  for (int i = 0; i < 3 && l.top + i < n; i++) {
    const LogEntry &e = b_.log[(b_.logged - 1 - l.top - i) % 24];
    scr.put(i, 0, Txt().c(e.on ? '+' : '-').s(tr(FAULT_TEXT[e.code].brief)));
    if (FAULT_TEXT[e.code].ch) {
      scr.put(i, e.ch > 9 ? 11 : 12, Txt().d(e.ch));
    }
    scr.right(i, time((now_ - e.at) / 1000));
  }
  more_();
}

void Ui::draw_help_() {
  const Level &l = st_[depth_];
  auto say = [&](int r, int g, const char *t) {
    scr.put(r, 0, Txt().c(icon(g)).c(' ').s(t));
  };
  if (l.top == 0) {
    scr.put(0, 0, tr("Tap: auto / off"));
    scr.put(1, 0, Txt().s(tr("Hold ")).d(b_.set[K_HOLD]).s(tr(" s: force on")));
    scr.put(2, 0, tr("Top+bottom: menu"));
  } else if (l.top == 1) {
    say(0, I_BOLT, tr("on. Bar = load,"));
    scr.put(1, 0, tr("  full = breaker"));
    say(2, I_LOCK, tr("F-ON F-OFF forced"));
  } else if (l.top == 2) {
    say(0, I_SHED, tr("SHED told off"));
    say(1, I_SAND1, tr("WAIT resting first"));
    say(2, I_MAST, tr("BASE? no permit"));
  } else {
    say(0, I_GEAR, tr("SETUP not ready"));
    say(1, I_WARN, tr("fault: see menu"));
    scr.put(2, 0, tr("-- not measured"));
    scr.right(3, tr("Back"));
    return;
  }
  more_();
}

void Ui::draw_check_() {
  int k = b_.check_ch < 0 ? act_ch_ : b_.check_ch;
  scr.put(0, 0, b_.name[k]);
  switch (b_.check) {
    case CK_OFF:
      scr.put(1, 0, tr("Must be off. Testing"));
      if (b_.rest_left(k)) {
        scr.put(2, 0, Txt().s(tr("Resting ")).d(b_.rest_left(k)).c('s'));
        bar_(3, 0, 14, b_.set[K_REST] - b_.rest_left(k), b_.set[K_REST]);
      } else {
        bar_(3, 0, 14, (int32_t) b_.check_age(), CHECK_OFF_MS);
      }
      scr.right(3, tr("Stop"));
      break;
    case CK_ON:
      scr.put(1, 0, tr("Turned on. Measuring"));
      scr.put(2, 0, Txt().s(watts(b_.in.rd[k].dw).b).s("  ").d(div_round(b_.in.rd[k].dv, 10)).c('V'));
      bar_(3, 0, 14, (int32_t) b_.check_age(), CHECK_ON_MS);
      scr.right(3, tr("Stop"));
      break;
    case CK_ASK_ON:
      scr.put(1, 0, tr("Is it running now?"));
      scr.right(2, tr("Yes"));
      scr.right(3, tr("No"));
      break;
    case CK_OPENING:
      scr.put(1, 0, tr("Turning off"));
      bar_(3, 0, 14, (int32_t) b_.check_age(), CHECK_OPEN_MS);
      break;
    case CK_ASK_OFF:
      scr.put(1, 0, tr("Did it stop?"));
      scr.right(2, tr("Yes"));
      scr.right(3, tr("No"));
      break;
    case CK_DONE:
      scr.put(1, 0, b_.check_ok ? tr("Wiring check: OK") : tr("Wiring check: FAILED"));
      if (b_.check_ok) {
        scr.right(1, Txt().c(icon(I_SMILE)));
      }
      scr.put(2, 0, tr(b_.check_msg));
      scr.right(3, tr("Back"));
      break;
    default:
      scr.right(3, tr("Back"));
  }
}

void Ui::draw_number_() {
  const Def &d = editing_();
  scr.put(0, 0, tr(d.name));
  scr.right(0, "+");
  scr.put(1, 0, show_value(d, val_));
  if (d.hi - d.lo > 3) {
    bar_(1, 9, 8, val_ - d.lo, d.hi - d.lo);
  }
  scr.right(1, "-");
  if (d.hi - d.lo > 3) {
    Txt t;
    if (d.fmt == F_TENTH) {
      t.d(d.lo, 1).s(tr(" to ")).d(d.hi, 1);
    } else {
      t.d(d.lo).s(tr(" to ")).d(d.hi);
    }
    scr.put(2, 0, t);
  }
  scr.right(2, tr("Save"));
  scr.right(3, tr("Cancel"));
}

void Ui::draw_text_() {
  int off = pos_ > 15 ? pos_ - 15 : 0;
  for (int i = 0; i < 17 && off + i < tx_max_; i++) {
    scr.c[0][i] = buf_[off + i] == ' ' && off + i == pos_ ? '_'
                  : off + i == pos_ && now_ % 800 < 250   ? '_'
                                                          : buf_[off + i];
  }
  scr.right(0, "+");
  scr.put(1, 0,
          tx_what_ == TX_NAME ? Txt().s(tr("Letter ")).d(pos_ + 1).s(tr(" of ")).d(tx_max_)
                              : Txt().s(tx_what_ == TX_CODE_SET ? tr("0000 = no code") : tr("Enter the code")));
  scr.right(1, "-");
  scr.put(2, 0, tr("hold: before"));
  scr.right(2, tr("Next"));
  scr.put(3, 0, tr("hold: cancel"));
  scr.right(3, tx_what_ == TX_CODE_ENTER ? tr("OK") : tr("Save"));
}

void Ui::draw() {
  speak(b_.set[K_LANG]);
  scr.clear();
  if (b_.restart) {
    scr.put(1, 3, Txt().c(icon(I_SAND1)).s(tr(" Restarting")).b);
    return;
  }
  if (list_page()) {
    draw_list_();
    return;
  }
  switch (st_[depth_].p) {
    case P_HOME:
      home_();
      break;
    case P_TOTAL:
      draw_total_();
      break;
    case P_LIVE_C:
      draw_circuit_();
      break;
    case P_LIVE_BOX:
      draw_box_();
      break;
    case P_FAULT:
      draw_fault_();
      break;
    case P_LOG:
      draw_log_();
      break;
    case P_HELP:
      draw_help_();
      break;
    case P_CHECK:
      draw_check_();
      break;
    case P_NUM:
      draw_number_();
      break;
    case P_TEXT:
      draw_text_();
      break;
    case P_NOTE:
      scr.put(0, 0, q_[0]);
      scr.put(1, 0, q_[1]);
      scr.right(3, tr("Back"));
      break;
    case P_ASK:
      scr.put(0, 0, q_[0]);
      scr.put(1, 0, q_[1]);
      scr.put(2, 0, q_[2]);
      scr.right(2, tr("Yes"));
      scr.right(3, tr("No"));
      break;
    default:
      break;
  }
}
}  // namespace ls
