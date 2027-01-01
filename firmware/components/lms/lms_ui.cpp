// The menu: what each button does on each page
#include "lms_ui.h"

namespace ls {
// What the calibration page asks for
static constexpr Def CAL_V = {"Volts on meter", "V", 1000, 2600, 1, 2400, F_TENTH},
                     CAL_A = {"Amps on meter", "A", 10, 2000, 1, 100, F_TENTH};

// Settings by group. The groups are what the menu shows
struct Group {
  const char *name;
  int n;
  uint8_t key[8];
};

static constexpr Group GROUPS[] = {
    {"Display", 8, {K_LANG, K_SHOW, K_CYCLE, K_CYCLE_S, K_LIGHT, K_HOME, K_SCROLL, K_RGB}},
    {"Buttons", 3, {K_HOLD, K_FORCE_MAX, K_CODE}},
    {"Switching", 4, {K_PERMIT, K_REST, K_CONTACT, K_TEST_DAYS}},
    {"Warnings", 4, {K_LOW24, K_COLD, K_HOT, K_TEMP_ADJ}},
    {"Network", 1, {K_REPORT}},
};

void Ui::back() {
  if (depth_ && st_[depth_].p == P_CHECK && b_.check != CK_NONE) {
    if (b_.check == CK_DONE) {
      b_.answer_check(true);
    } else {
      b_.answer_check(false);
      return;
    }
  }
  if (depth_) {
    depth_--;
  }
  if (!depth_) {
    unlocked_ = false;
  }
}

bool Ui::turning_() const {
  return depth_ == 0 && paged_() && now_ - last_ > 10000 && !msg_[0] && b_.check == CK_NONE;
}

int Ui::page_now_() const {
  const int n = pages_(), page = page_ < n ? page_ : 0;
  if (!turning_()) {
    return page;
  }
  bool bad[(CH + 2) / 3] = {};
  int m = 0;
  for (int c = 0; c < b_.circuits(); c++) {
    if (b_.first_fault(c) >= 0 && !bad[c / 3]) {
      bad[c / 3] = true;
      m++;
    }
  }
  int turn = (int) ((now_ - last_ - 10000) / 5000);
  if (!m) {
    return (page + turn) % n;
  }
  turn %= m;
  for (int p = 0; p < n; p++) {
    if (bad[p] && !turn--) {
      return p;
    }
  }
  return page;
}

int Ui::circuit_at_(int k) const {
  if (!paged_()) {
    return k < b_.circuits() ? k : -1;
  }
  const int c = page_now_() * 3 + k;
  return k < 3 && c < b_.circuits() ? c : -1;
}

// 25 ms without a change before a press or a release counts. Returns how many are down
int Ui::read_buttons_(const bool d[BTNS]) {
  int n = 0;
  for (int i = 0; i < BTNS; i++) {
    if (d[i] != raw_[i]) {
      raw_[i] = d[i];
      since_[i] = now_;
    }
    bool was = down_[i];
    if (now_ - since_[i] >= 25) {
      down_[i] = raw_[i];
    }
    // The first press in the dark only turns the light on, and with another view on the glass it only brings the
    // circuits back
    if (down_[i] && !was) {
      down_at_[i] = now_;
      done_[i] = false;
      if (turning_()) {
        page_ = page_now_();
        dark_press_ = true;
      }
      if (!light || splash_ || (depth_ == 0 && view_())) {
        dark_press_ = true;
      }
      splash_ = false;
      light = true;
      last_ = now_;
      rep_ = 0;
    }
    n += down_[i];
  }
  return n;
}

// Top and bottom together open the menu
void Ui::both_buttons_(int n) {
  if (n >= 2) {
    if (!chord_) {
      both_ = now_;
    }
    chord_ = true;
  }
  if (chord_ && n == 2 && down_[0] && down_[3] && depth_ == 0 && now_ - both_ >= 2000) {
    chord_ = true;
    both_ = now_ + 0x40000000;
    if (b_.set[K_CODE] && !unlocked_) {
      text(TX_CODE_ENTER, 0, "0000", 4, true);
    } else {
      go(P_MENU);
    }
  }
}

// A new box: what it found is most likely what it has
void Ui::offer_count_() {
  const int m = b_.in.modules;
  if (m > 0) {
    act_ch_ = m;
    ask(A_COUNT, Txt().s(tr("This box has")).b, Txt().d(m).s(m > 1 ? tr(" circuits?") : tr(" circuit?")).b);
  }
}

void Ui::let_go_(int i) {
  if (depth_) {
    press(i, false);
  } else if (paged_() && i == 3) {
    page_ = (page_now_() + 1) % pages_();
  } else if (circuit_at_(i) >= 0) {
    b_.tap(circuit_at_(i));
  } else if (!b_.circuits() && i == 3 && b_.in.scanned) {
    offer_count_();
  }
}

// Held: once after a while, or again and again for + and -
void Ui::act_on_buttons_() {
  for (int i = 0; i < BTNS; i++) {
    bool quiet = chord_ || dark_press_ || dead_[i];
    uint32_t t = now_ - down_at_[i];
    if (down_[i] && !quiet) {
      if (depth_ == 0 && !done_[i] && t >= (uint32_t) b_.set[K_HOLD] * 1000) {
        done_[i] = true;
        hold(i);
      } else if (depth_ && i == 3 && !done_[i] && t >= 800) {
        done_[i] = true;
        press(i, true);
      } else if (depth_ && i == 2 && st_[depth_].p == P_TEXT && !done_[i] && t >= 800) {
        done_[i] = true;
        press(i, true);
      }
      // Held + and - run on
      else if (depth_ && i < 2 && (st_[depth_].p == P_NUM || st_[depth_].p == P_TEXT) && t >= 500 &&
               now_ - rep_ >= (t > 2500 ? 40u : 150u)) {
        rep_ = now_;
        done_[i] = true;
        press(i, false);
      }
    }
    if (!down_[i] && since_[i] == now_ - 25 && !quiet && !done_[i] && down_at_[i]) {
      done_[i] = true;
      let_go_(i);
    }
    // A button held at the start, or stuck, does nothing until it is let go
    if (!down_[i] && now_ - since_[i] >= 25) {
      dead_[i] = false;
    }
    if (down_[i] && t > 30000) {
      dead_[i] = true;
    }
  }
}

// A fault, a message or a finger keeps the circuits on the glass
void Ui::watch_calm_(bool any) {
  bool calm = depth_ == 0 && !any && now_ - last_ > 5000 && now_ > 8000 && !msg_[0] && b_.check == CK_NONE &&
              !b_.testing && b_.accepted() && !b_.fault_count();
  for (int c = 0; calm && c < b_.circuits(); c++) {
    const Why w = b_.why(c);
    calm = w == W_ON || w == W_FORCED_ON || w == W_FORCED_OFF || w == W_SHED;
  }
  if (calm && !calm_) {
    calm_at_ = now_;
  }
  calm_ = calm;
}

void Ui::tick(uint32_t now, const bool d[BTNS]) {
  now_ = now;
  speak(b_.set[K_LANG]);
  if (!b_.loading) {
    splash_ = false;
  }
  record_();
  if (b_.restart) {
    return;  // on its way out: buttons do nothing
  }
  const int n = read_buttons_(d);
  const bool any = n > 0;
  both_buttons_(n);
  act_on_buttons_();
  if (!any && now - last_ > 30) {
    chord_ = dark_press_ = false;
  }
  if (any) {
    last_ = now;
  }
  if (depth_ && st_[depth_].p != P_CHECK && now - last_ > (uint32_t) b_.set[K_HOME] * 1000) {
    depth_ = 0;
    unlocked_ = false;
  }
  if (b_.set[K_LIGHT] && now - last_ > (uint32_t) b_.set[K_LIGHT] * 60000 && b_.check == CK_NONE) {
    light = false;
  }
  if (msg_[0] && now - msg_at_ > 2500) {
    msg_[0] = 0;
  }
  watch_calm_(any);
}

void Ui::hold(int k) {
  k = circuit_at_(k);
  if (k < 0) {
    return;
  }
  b_.force_on(k);
  Txt t;
  if (!b_.cset[k][C_FORCE]) {
    t.s(tr("Forcing on is off"));
  } else if (b_.why(k) == W_NOT_READY) {
    t.s(tr("Not set up yet"));
  } else if (!b_.permit_ok()) {
    t.s(tr("No permit: stays off"));
  } else if (!b_.accepted()) {
    t.s(tr("Accept box at base"));
  } else {
    return;
  }
  copy(msg_, t.b, 20);
  msg_at_ = now_;
}

int Ui::active(int i, int &f, int &c) const {
  int n = 0;
  for (f = 0; f < FAULTS; f++) {
    for (c = 0; c < CH; c++) {
      if (b_.active[f][c] && n++ == i) {
        return n;
      }
    }
  }
  return 0;
}

bool Ui::list_page() const {
  switch (st_[depth_].p) {
    case P_MENU:
    case P_LIVE:
    case P_FAULTS:
    case P_CIRCUITS:
    case P_CIRCUIT:
    case P_CAL:
    case P_SETTINGS:
    case P_GROUP:
    case P_SETUP:
    case P_CHECK_PICK:
      return true;
    default:
      return false;
  }
}

int Ui::items() const {
  const Level &l = st_[depth_];
  switch (l.p) {
    case P_MENU:
      return 6;
    case P_LIVE:
      return b_.circuits() + (b_.circuits() > 1 ? 2 : 1);
    case P_FAULTS:
      return b_.fault_count() + 2;
    case P_CIRCUITS:
    case P_CHECK_PICK:
      return b_.circuits();
    case P_CIRCUIT:
      return 10;
    case P_CAL:
      return 3;
    case P_SETTINGS:
      return 5;
    case P_GROUP:
      return GROUPS[l.a].n;
    case P_SETUP:
      return 7;
    default:
      return 0;
  }
}

Txt Ui::item(int i, bool &open) const {
  const Level &l = st_[depth_];
  Txt t;
  open = true;
  int f, c;
  auto setting = [&](const Def &d, int32_t v) {
    open = false;
    Txt s = show_value(d, v);
    return t.s(tr(d.name)).pad(19 - s.n).s(s.b);
  };
  switch (l.p) {
    case P_MENU: {
      static const char *const M[] = {"Live readings", "Faults", "Circuits", "Settings", "Set up the box", "Help"};
      static const uint8_t G[] = {I_CHART, I_WARN, I_PLUG, I_GEAR, I_HOUSE, I_SMILE};
      t.c(icon(G[i])).c(' ').s(tr(M[i]));
      if (i == 1) {
        t.s(" (").d(b_.fault_count()).c(')');
      }
      return t;
    }
    case P_LIVE:
      return i < b_.circuits() ? t.s(b_.name[i], 18) : t.s(i == b_.circuits() && i > 1 ? tr("All circuits") : tr("The box"));
    case P_FAULTS:
      if (i < b_.fault_count()) {
        active(i, f, c);
        return t.s(tr(FAULT_TEXT[f].brief)).s(FAULT_TEXT[f].ch ? " " : "").s(FAULT_TEXT[f].ch ? b_.name[c] : "", 6);
      }
      return t.s(i == b_.fault_count() ? tr("History") : tr("Clear"));
    case P_CIRCUITS:
    case P_CHECK_PICK:
      t.s(b_.name[i], 14);
      if (l.p == P_CHECK_PICK) {
        t.pad(16).c(icon(b_.cset[i][C_CHECKED] ? I_CHECK : I_CROSS));
      }
      return t;
    case P_CIRCUIT: {
      static const uint8_t K[] = {C_MODE, 255, C_FORCE, C_VOLTS, C_SENSOR, C_BREAKER, C_REVERSE};
      if (i == 0) {
        open = false;
        const char *m = tr(b_.mode[l.a] == M_AUTO ? "automatic" : b_.mode[l.a] == M_OFF ? "forced off" : "forced on");
        return t.s(tr("Mode")).pad(19 - len(m)).s(m);
      }
      if (i == 1) {
        return t.s(tr("Name"));
      }
      if (i < 7) {
        return setting(CIRC_DEF[K[i]], b_.cset[l.a][K[i]]);
      }
      static const char *const M[] = {"Check wiring", "Calibrate meter", "Zero the kWh"};
      return t.s(tr(M[i - 7]));
    }
    case P_CAL: {
      if (i == 2) {
        return t.s(tr("Calibrate now"));
      }
      open = false;
      Txt v = show_value(i ? CAL_A : CAL_V, i ? cal_a_ : cal_v_);
      return t.s(i ? tr("Real amps") : tr("Real volts")).pad(19 - v.n).s(v.b);
    }
    case P_SETTINGS: {
      static const uint8_t G[] = {I_SCREEN, I_BUTTON, I_BOLT, I_WARN, I_MAST};
      return t.c(icon(G[i])).c(' ').s(tr(GROUPS[i].name));
    }
    case P_GROUP: {
      int k = GROUPS[l.a].key[i];
      if (k == K_CODE) {
        open = false;
        const char *m = b_.set[k] ? tr("on", "code on") : tr("none");
        return t.s(tr("Menu code")).pad(19 - len(m)).s(m);
      }
      return setting(BOX_DEF[k], b_.set[k]);
    }
    case P_SETUP: {
      if (i == 0) {
        return setting(BOX_DEF[K_CIRCUITS], b_.circuits());
      }
      static const char *const M[] = {"Check wiring",      "Box name", "Test master switch",
                                      "Forget box number", "Restart",  "Factory reset"};
      return t.s(tr(M[i - 1]));
    }
    default:
      return t;
  }
}

void Ui::edit(bool circ, int ch, int key) {
  ed_circ_ = circ;
  ed_ch_ = ch;
  ed_key_ = key;
  val_ = circ ? b_.cset[ch][key] : b_.set[key];
  go(P_NUM);
}

void Ui::text(uint8_t what, int ch, const char *s, int max, bool digits) {
  tx_what_ = what;
  tx_ch_ = ch;
  tx_max_ = max;
  digits_ = digits;
  pos_ = 0;
  for (char &c : buf_) {
    c = 0;
  }
  copy(buf_, s, max);
  for (int i = len(buf_); i < max; i++) {
    buf_[i] = ' ';
  }
  go(P_TEXT);
}

void Ui::ask(Act a, const char *q1, const char *q2, const char *q3) {
  act_ = a;
  fit(q_[0], q1, 20);
  fit(q_[1], q2, 20);
  fit(q_[2], q3, 15);
  go(P_ASK);
}

void Ui::pick_circuit_(int c, int i) {
  act_ch_ = c;
  switch (i) {
    case 0:
      b_.set_mode(c, b_.mode[c] == M_AUTO ? M_OFF : b_.mode[c] == M_OFF && b_.cset[c][C_FORCE] ? M_ON : M_AUTO);
      break;
    case 1:
      text(TX_NAME, c, b_.name[c], NAME, false);
      break;
    case 7:
      ask(A_CHECK, b_.name[c], tr("will turn on. Others"), tr("turn off. OK?"));
      break;
    case 8:
      if (!b_.present(c)) {
        note(tr("Meter not answering"));
        break;
      }
      if (!b_.watts_ok(c)) {
        note(b_.no_sensors(c) ? tr("No sensors connected") : tr("No reading to adjust"));
        break;
      }
      cal_v_ = clampi(b_.in.rd[c].dv, CAL_V.lo, CAL_V.hi);
      cal_a_ = clampi(div_round(b_.in.rd[c].ma, 100), CAL_A.lo, CAL_A.hi);
      go(P_CAL, c);
      break;
    case 9:
      ask(A_ZERO, tr("Set used and sent"), tr("energy to zero?"));
      break;
    default: {
      static const uint8_t K[] = {C_FORCE, C_VOLTS, C_SENSOR, C_BREAKER, C_REVERSE};
      edit(true, c, K[i - 2]);
    }
  }
}

void Ui::pick_calibrate_(int i) {
  Level &l = st_[depth_];
  if (i == 2) {
    act_ch_ = l.a;
    ask(A_CAL, tr("Use a plain heater"), tr("load, over 20% of"), tr("its rating. Go?"));
  } else {
    ed_circ_ = false;
    ed_key_ = i ? NUM_CAL_A : NUM_CAL_V;
    val_ = i ? cal_a_ : cal_v_;
    go(P_NUM);
  }
}

void Ui::pick_setting_(int k) {
  if (k == K_CODE) {
    Txt t;
    for (int32_t d = 1000; d; d /= 10) {
      t.c((char) ('0' + b_.set[k] / d % 10));
    }
    text(TX_CODE_SET, 0, t.b, 4, true);
  } else {
    edit(false, 0, k);
  }
}

void Ui::pick_setup_(int i) {
  switch (i) {
    case 0:
      edit(false, 0, K_CIRCUITS);
      break;
    case 1:
      if (b_.circuits()) {
        go(P_CHECK_PICK);
      } else {
        note(tr("Set the number of"), tr("circuits first"));
      }
      break;
    case 2:
      text(TX_NAME, CH, b_.name[CH], NAME, false);
      break;
    case 3:
      ask(A_TEST, tr("All circuits turn"), tr("off for 30 seconds."), tr("OK?"));
      break;
    case 4:
      ask(A_FORGET, tr("Forget the number?"), tr("All circuits go off"));
      break;
    case 5:
      ask(A_RESTART, tr("Restart? All"), tr("circuits go off"));
      break;
    case 6:
      ask(A_FACTORY, tr("Erase every setting,"), tr("name and kWh?"));
      break;
  }
}

void Ui::pick(int i) {
  Level &l = st_[depth_];
  int f, c;
  switch (l.p) {
    case P_MENU: {
      static const Page P[] = {P_LIVE, P_FAULTS, P_CIRCUITS, P_SETTINGS, P_SETUP, P_HELP};
      if (i == 2 && !b_.circuits()) {
        note(tr("No circuits yet"), tr("See Set up the box"));
      } else {
        go(P[i]);
      }
      break;
    }
    case P_LIVE:
      if (i < b_.circuits()) {
        go(P_LIVE_C, (uint8_t) i);
      } else {
        go(i == b_.circuits() && i > 1 ? P_TOTAL : P_LIVE_BOX);
      }
      break;
    case P_FAULTS:
      if (i < b_.fault_count()) {
        active(i, f, c);
        go(P_FAULT, (uint16_t) (f * CH + c));
      } else if (i == b_.fault_count()) {
        go(P_LOG);
      } else {
        ask(A_CLEAR, tr("Clear the faults"), tr("that have ended?"));
      }
      break;
    case P_CIRCUITS:
      go(P_CIRCUIT, (uint8_t) i);
      break;
    case P_CHECK_PICK:
      act_ch_ = i;
      ask(A_CHECK, b_.name[i], tr("will turn on. Others"), tr("turn off. OK?"));
      break;
    case P_CIRCUIT:
      pick_circuit_(l.a, i);
      break;
    case P_CAL:
      pick_calibrate_(i);
      break;
    case P_SETTINGS:
      go(P_GROUP, (uint8_t) i);
      break;
    case P_GROUP:
      pick_setting_(GROUPS[l.a].key[i]);
      break;
    case P_SETUP:
      pick_setup_(i);
      break;
    default:
      break;
  }
}

void Ui::act() {
  Act a = act_;
  back();
  switch (a) {
    case A_CHECK:
      if (b_.start_check(act_ch_)) {
        go(P_CHECK);
      } else {
        note(tr("Cannot check now"), b_.accepted() ? tr("Modules or a test") : tr("No permit from base"));
      }
      break;
    case A_TEST:
      note(b_.start_test() ? tr("Testing. Look at") : tr("Cannot test now"), tr("Live, The box"));
      break;
    case A_RESTART:
      b_.restart = true;
      break;
    case A_FACTORY:
      forget_all = true;
      break;
    case A_CLEAR:
      b_.clear_faults();
      break;
    case A_ZERO:
      b_.used[act_ch_] = b_.sent[act_ch_] = 0;
      b_.dirty = true;
      break;
    case A_FORGET:
      b_.number = 0;
      b_.dirty = true;
      note(tr("Waiting for the base"), tr("to give a number"));
      break;
    case A_CAL:
      b_.cal_dv = cal_v_;
      b_.cal_ma = cal_a_ * 100;
      b_.cal_ch = (uint8_t) act_ch_;
      note(tr("Calibrating..."), tr("Compare the readings"));
      break;
    case A_COUNT:
      b_.change(false, 0, K_CIRCUITS, act_ch_);
      note(tr("Saved. Next: Check"), tr("wiring, in the menu"));
      break;
    default:
      break;
  }
}

void Ui::finish_text() {
  int e = tx_max_;
  while (e && buf_[e - 1] == ' ') {
    e--;
  }
  int32_t code = 0;
  for (int i = 0; digits_ && i < 4; i++) {
    code = code * 10 + (buf_[i] - '0');
  }
  buf_[e] = 0;
  back();
  if (tx_what_ == TX_NAME) {
    if (e) {
      b_.rename(tx_ch_, buf_, true);
    } else {
      note(tr("A name needs at"), tr("least one letter"));
    }
  } else if (tx_what_ == TX_CODE_SET) {
    b_.change(false, 0, K_CODE, code);
  } else if (code == b_.set[K_CODE]) {
    unlocked_ = true;
    go(P_MENU);
  } else {
    copy(msg_, tr("Wrong code"), 20);
    msg_at_ = now_;
  }
}

// What the number page is changing
const Def &Ui::editing_() const {
  if (ed_key_ == NUM_CAL_V) {
    return CAL_V;
  }
  if (ed_key_ == NUM_CAL_A) {
    return CAL_A;
  }
  return ed_circ_ ? CIRC_DEF[ed_key_] : BOX_DEF[ed_key_];
}

void Ui::press_list_(int k, bool held) {
  Level &l = st_[depth_];
  int n = items();
  if (l.top >= n) {
    l.top = 0;
  }
  if (k < 3) {
    if (l.top + k < n) {
      pick(l.top + k);
    }
  } else if (held || n <= 3) {
    back();
  } else {
    l.top = (uint8_t) (l.top + 3 >= n ? 0 : l.top + 3);
  }
}

// The bottom button: the next page, or back when it is held
void Ui::turn_page_(int k, bool leave, int n, int step) {
  Level &l = st_[depth_];
  if (k != 3) {
    return;
  }
  if (leave) {
    back();
  } else {
    l.top = (uint8_t) (l.top + step >= n ? 0 : l.top + step);
  }
}

void Ui::press_check_(int k) {
  if (b_.check == CK_NONE) {
    depth_--;
  } else if (b_.check == CK_DONE) {
    if (k == 3) {
      back();
    }
  } else if (b_.check == CK_ASK_ON || b_.check == CK_ASK_OFF) {
    if (k == 2) {
      b_.answer_check(true);
    } else if (k == 3) {
      b_.answer_check(false);
    }
  } else if (k == 3) {
    b_.answer_check(false);
  }
}

void Ui::press_number_(int k) {
  const Def &d = editing_();
  if (k == 0) {
    val_ = val_ + d.step > d.hi ? d.hi : val_ + d.step;
  } else if (k == 1) {
    val_ = val_ - d.step < d.lo ? d.lo : val_ - d.step;
  } else {
    if (k == 2) {
      if (ed_key_ == NUM_CAL_V) {
        cal_v_ = val_;
      } else if (ed_key_ == NUM_CAL_A) {
        cal_a_ = val_;
      } else {
        b_.change(ed_circ_, ed_ch_, ed_key_, val_);
      }
    }
    back();
  }
}

void Ui::press_text_(int k, bool held) {
  static const char SET[] = " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-/.&'";
  const char *set = digits_ ? "0123456789" : SET;
  int n = len(set), i = 0;
  while (i < n && set[i] != buf_[pos_]) {
    i++;
  }
  if (k < 2) {
    buf_[pos_] = set[((i < n ? i : 0) + (k == 0 ? 1 : n - 1)) % n];
  } else if (k == 2) {
    pos_ = held ? (pos_ + tx_max_ - 1) % tx_max_ : (pos_ + 1) % tx_max_;
  } else if (held) {
    back();
  } else {
    finish_text();
  }
}

void Ui::press(int k, bool held) {
  Level &l = st_[depth_];
  if (list_page()) {
    press_list_(k, held);
    return;
  }
  switch (l.p) {
    case P_LIVE_C:
      if (k == 0) {
        l.a = (uint8_t) ((l.a + 1) % (b_.circuits() ? b_.circuits() : 1));
      } else {
        turn_page_(k, held, 5);
      }
      break;
    case P_LIVE_BOX:
      turn_page_(k, held, 4);
      break;
    case P_TOTAL:
      turn_page_(k, held, 2);
      break;
    case P_LOG:
      turn_page_(k, held || !b_.logged, b_.logged > 24 ? 24 : b_.logged, 3);
      break;
    case P_HELP:
      turn_page_(k, held || l.top == 3, 4);
      break;
    case P_FAULT:
    case P_NOTE:
      if (k == 3) {
        back();
      }
      break;
    case P_ASK:
      if (k == 2) {
        act();
      } else if (k == 3) {
        back();
      }
      break;
    case P_CHECK:
      press_check_(k);
      break;
    case P_NUM:
      press_number_(k);
      break;
    case P_TEXT:
      press_text_(k, held);
      break;
    default:
      break;
  }
}

}  // namespace ls
