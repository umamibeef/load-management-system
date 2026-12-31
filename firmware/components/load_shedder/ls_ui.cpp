#include "ls_ui.h"
namespace ls {
static constexpr uint8_t NUM_CAL_V = 100, NUM_CAL_A = 101, TX_NAME = 0, TX_CODE_ENTER = 1, TX_CODE_SET = 2;
static constexpr Def CAL_V = {"Volts on meter", "V", 1000, 2600, 1, 2400, F_TENTH}, CAL_A = {"Amps on meter", "A", 10, 2000, 1, 100, F_TENTH};
// Settings by group. The groups are what the menu shows
struct Group { const char *name; int n; uint8_t key[8]; };
static constexpr Group GROUPS[] = {
  {"Display", 7, {K_SHOW, K_CYCLE, K_CYCLE_S, K_LIGHT, K_HOME, K_SCROLL, K_RGB}}, {"Buttons", 3, {K_HOLD, K_FORCE_MAX, K_CODE}},
  {"Switching", 4, {K_PERMIT, K_REST, K_CONTACT, K_TEST_DAYS}}, {"Warnings", 4, {K_LOW24, K_COLD, K_HOT, K_TEMP_ADJ}}, {"Network", 1, {K_REPORT}},
};
static const char *const WHY[] = {"On", "Forced on", "Forced off", "Shed", "Waiting", "No permit", "Not set up", "Shorted, retrying"};
static Txt time(uint32_t s) { Txt t; if (s >= 86400) return t.d((int32_t) (s / 86400)).s("d ").d((int32_t) (s % 86400 / 3600)).c('h'); if (s >= 3600) return t.d((int32_t) (s / 3600)).s("h ").d((int32_t) (s % 3600 / 60)).c('m'); if (s >= 60) return t.d((int32_t) (s / 60)).s("m ").d((int32_t) (s % 60)).c('s'); return t.d((int32_t) s).c('s'); }
static Txt age(uint32_t s) { return s >= 86400 ? Txt().d((int32_t) (s / 86400)).c('d') : s >= 3600 ? Txt().d((int32_t) (s / 3600)).c('h') : s >= 60 ? Txt().d((int32_t) (s / 60)).c('m') : Txt().d((int32_t) s).c('s'); }      // short, where room is tight
static int32_t round_(int32_t v, int32_t by) { return (v + (v < 0 ? -by / 2 : by / 2)) / by; }
static Txt watts(int32_t dw) { int32_t w = round_(dw, 10); Txt t; return w > 9999 || w < -999 ? t.d(round_(w, 100), 1).s("kW") : t.d(w).c('W'); }
static Txt watts5(int32_t dw) { int32_t w = round_(dw, 10); Txt t; return w > 9999 || w < -999 ? t.d(round_(w, 100), 1).c('k') : t.d(w).c('W'); }      // at most 5 places up to 99 kW
static Txt big_kw(int32_t dw) { return dw > -100000 && dw < 99950 ? Txt().d(round_(dw, 100), 2) : Txt().d(clampi(round_(dw, 1000), -999, 999), 1); }
static Txt kwh(uint64_t e) { return Txt().d((int32_t) (e / 360000000u), 2).s(" kWh"); }

void Ui::back() {
  if (depth_ && st_[depth_].p == P_CHECK && b_.check != CK_NONE) { if (b_.check == CK_DONE) b_.answer_check(true); else { b_.answer_check(false); return; } }
  if (depth_) depth_--; if (!depth_) unlocked_ = false;
}
void Ui::tick(uint32_t now, const bool d[CH]) {
  now_ = now; bool any = false; int n = 0; if (!b_.loading) splash_ = false; record_();
  if (b_.restart) return;      // on its way out: buttons do nothing
  for (int i = 0; i < CH; i++) {      // 25 ms without a change before a press or a release counts
    if (d[i] != raw_[i]) raw_[i] = d[i], since_[i] = now;
    bool was = down_[i]; if (now - since_[i] >= 25) down_[i] = raw_[i];
    if (down_[i] && !was) { down_at_[i] = now; done_[i] = false; if (!light || splash_ || (depth_ == 0 && view_())) dark_press_ = true; splash_ = false; light = true; last_ = now; rep_ = 0; }      // the first press in the dark only turns the light on, and with another view on the glass it only brings the circuits back
    any |= down_[i]; n += down_[i];
  }
  if (n >= 2) { if (!chord_) both_ = now; chord_ = true; }
  if (chord_ && n == 2 && down_[0] && down_[3] && depth_ == 0 && now - both_ >= 2000) { chord_ = true; both_ = now + 0x40000000; if (b_.set[K_CODE] && !unlocked_) text(TX_CODE_ENTER, 0, "0000", 4, true); else go(P_MENU); }
  for (int i = 0; i < CH; i++) {
    bool quiet = chord_ || dark_press_ || dead_[i]; uint32_t t = now - down_at_[i];
    if (down_[i] && !quiet) {
      if (depth_ == 0 && !done_[i] && t >= (uint32_t) b_.set[K_HOLD] * 1000) done_[i] = true, hold(i);
      else if (depth_ && i == 3 && !done_[i] && t >= 800) done_[i] = true, press(i, true);
      else if (depth_ && i == 2 && st_[depth_].p == P_TEXT && !done_[i] && t >= 800) done_[i] = true, press(i, true);
      else if (depth_ && i < 2 && (st_[depth_].p == P_NUM || st_[depth_].p == P_TEXT) && t >= 500 && now - rep_ >= (t > 2500 ? 40u : 150u)) rep_ = now, done_[i] = true, press(i, false);      // held + and - run on
    }
    if (!down_[i] && since_[i] == now - 25 && !quiet && !done_[i] && down_at_[i]) { done_[i] = true; if (depth_) press(i, false); else if (i < b_.circuits()) { b_.tap(i); } else if (!b_.circuits() && i == 3 && b_.in.scanned) { int m = 0; while (m < CH && b_.in.rd[m].answers) m++; if (m) act_ch_ = m, ask(A_COUNT, Txt().s("This box has").b, Txt().d(m).s(m > 1 ? " circuits?" : " circuit?").b); } }
    if (!down_[i] && now - since_[i] >= 25) dead_[i] = false;      // a button held at the start, or stuck, does nothing until it is let go
    if (down_[i] && t > 30000) dead_[i] = true;
  }
  if (!any && now - last_ > 30) chord_ = dark_press_ = false;
  if (any) last_ = now;
  if (depth_ && st_[depth_].p != P_CHECK && now - last_ > (uint32_t) b_.set[K_HOME] * 1000) depth_ = 0, unlocked_ = false;
  if (b_.set[K_LIGHT] && now - last_ > (uint32_t) b_.set[K_LIGHT] * 60000 && b_.check == CK_NONE) light = false;
  if (msg_[0] && now - msg_at_ > 2500) msg_[0] = 0;
  bool calm = depth_ == 0 && !any && now - last_ > 5000 && now > 8000 && !msg_[0] && b_.check == CK_NONE && !b_.testing && b_.accepted() && !b_.fault_count();      // a fault, a message or a finger keeps the circuits on the glass
  for (int c = 0; calm && c < b_.circuits(); c++) { const Why w = b_.why(c); calm = w == W_ON || w == W_FORCED_ON || w == W_FORCED_OFF || w == W_SHED; }
  if (calm && !calm_) calm_at_ = now; calm_ = calm;
}
void Ui::hold(int k) {
  if (k >= b_.circuits()) return;
  b_.force_on(k); Txt t; if (!b_.cset[k][C_FORCE]) t.s("Forcing on is off"); else if (b_.why(k) == W_NOT_READY) t.s("Not set up yet"); else if (!b_.permit_ok()) t.s("No permit: stays off"); else if (!b_.accepted()) t.s("Accept box at base"); else return;
  copy(msg_, t.b, 20); msg_at_ = now_;
}
int Ui::active(int i, int &f, int &c) const { int n = 0; for (f = 0; f < FAULTS; f++) for (c = 0; c < CH; c++) if (b_.active[f][c] && n++ == i) return n; return 0; }
bool Ui::list_page() const { switch (st_[depth_].p) { case P_MENU: case P_LIVE: case P_FAULTS: case P_CIRCUITS: case P_CIRCUIT: case P_CAL: case P_SETTINGS: case P_GROUP: case P_SETUP: case P_CHECK_PICK: return true; default: return false; } }
int Ui::items() const {
  const Level &l = st_[depth_];
  switch (l.p) {
    case P_MENU: return 6; case P_LIVE: return b_.circuits() + (b_.circuits() > 1 ? 2 : 1); case P_FAULTS: return b_.fault_count() + 2; case P_CIRCUITS: case P_CHECK_PICK: return b_.circuits();
    case P_CIRCUIT: return 10; case P_CAL: return 3; case P_SETTINGS: return 5; case P_GROUP: return GROUPS[l.a].n; case P_SETUP: return 7; default: return 0;
  }
}
Txt Ui::item(int i, bool &open) const {
  const Level &l = st_[depth_]; Txt t; open = true; int f, c;
  auto setting = [&](const Def &d, int32_t v) { open = false; Txt s = show_value(d, v); return t.s(d.name).pad(19 - s.n).s(s.b); };
  switch (l.p) {
    case P_MENU: { static const char *const M[] = {"Live readings", "Faults", "Circuits", "Settings", "Set up the box", "Help"}; static const uint8_t G[] = {I_CHART, I_WARN, I_PLUG, I_GEAR, I_HOUSE, I_SMILE}; t.c(icon(G[i])).c(' ').s(M[i]); if (i == 1) t.s(" (").d(b_.fault_count()).c(')'); return t; }
    case P_LIVE: return i < b_.circuits() ? t.s(b_.name[i], 18) : t.s(i == b_.circuits() && i > 1 ? "All circuits" : "The box");
    case P_FAULTS: if (i < b_.fault_count()) { active(i, f, c); return t.s(FAULT_TEXT[f].brief).s(FAULT_TEXT[f].ch ? " " : "").s(FAULT_TEXT[f].ch ? b_.name[c] : "", 6); } return t.s(i == b_.fault_count() ? "History" : "Clear");
    case P_CIRCUITS: case P_CHECK_PICK: t.s(b_.name[i], 14); if (l.p == P_CHECK_PICK) t.pad(16).c(icon(b_.cset[i][C_CHECKED] ? I_CHECK : I_CROSS)); return t;
    case P_CIRCUIT: { static const uint8_t K[] = {C_MODE, 255, C_FORCE, C_VOLTS, C_SENSOR, C_BREAKER, C_REVERSE}; if (i == 0) { open = false; return t.s("Mode").pad(b_.mode[l.a] == M_AUTO ? 10 : 9).s(b_.mode[l.a] == M_AUTO ? "automatic" : b_.mode[l.a] == M_OFF ? "forced off" : " forced on"); } if (i == 1) return t.s("Name"); if (i < 7) return setting(CIRC_DEF[K[i]], b_.cset[l.a][K[i]]); static const char *const M[] = {"Check wiring", "Calibrate meter", "Zero the kWh"}; return t.s(M[i - 7]); }
    case P_CAL: { if (i == 2) return t.s("Calibrate now"); open = false; Txt v = show_value(i ? CAL_A : CAL_V, i ? cal_a_ : cal_v_); return t.s(i ? "Real amps" : "Real volts").pad(19 - v.n).s(v.b); }
    case P_SETTINGS: { static const uint8_t G[] = {I_SCREEN, I_BUTTON, I_BOLT, I_WARN, I_MAST}; return t.c(icon(G[i])).c(' ').s(GROUPS[i].name); }
    case P_GROUP: { int k = GROUPS[l.a].key[i]; if (k == K_CODE) { open = false; return t.s("Menu code").pad(b_.set[k] ? 17 : 15).s(b_.set[k] ? "on" : "none"); } return setting(BOX_DEF[k], b_.set[k]); }
    case P_SETUP: { if (i == 0) return setting(BOX_DEF[K_CIRCUITS], b_.circuits()); static const char *const M[] = {"Check wiring", "Box name", "Test master switch", "Forget box number", "Restart", "Factory reset"}; return t.s(M[i - 1]); }
    default: return t;
  }
}
void Ui::edit(bool circ, int ch, int key) { ed_circ_ = circ; ed_ch_ = ch; ed_key_ = key; val_ = circ ? b_.cset[ch][key] : b_.set[key]; go(P_NUM); }
void Ui::text(uint8_t what, int ch, const char *s, int max, bool digits) { tx_what_ = what; tx_ch_ = ch; tx_max_ = max; digits_ = digits; pos_ = 0; for (char &c : buf_) c = 0; copy(buf_, s, max); for (int i = len(buf_); i < max; i++) buf_[i] = ' '; go(P_TEXT); }
void Ui::ask(Act a, const char *q1, const char *q2, const char *q3) { act_ = a; fit(q_[0], q1, 20); fit(q_[1], q2, 20); fit(q_[2], q3, 15); go(P_ASK); }
void Ui::pick(int i) {
  Level &l = st_[depth_]; int f, c;
  switch (l.p) {
    case P_MENU: { static const Page P[] = {P_LIVE, P_FAULTS, P_CIRCUITS, P_SETTINGS, P_SETUP, P_HELP}; if (i == 2 && !b_.circuits()) note("No circuits yet", "See Set up the box"); else go(P[i]); break; }
    case P_LIVE: if (i < b_.circuits()) go(P_LIVE_C, (uint8_t) i); else go(i == b_.circuits() && i > 1 ? P_TOTAL : P_LIVE_BOX); break;
    case P_FAULTS: if (i < b_.fault_count()) { active(i, f, c); go(P_FAULT, (uint8_t) (f << 2 | c)); } else if (i == b_.fault_count()) go(P_LOG); else ask(A_CLEAR, "Clear the faults", "that have ended?"); break;
    case P_CIRCUITS: go(P_CIRCUIT, (uint8_t) i); break;
    case P_CHECK_PICK: act_ch_ = i; ask(A_CHECK, b_.name[i], "will turn on. Others", "turn off. OK?"); break;
    case P_CIRCUIT: act_ch_ = l.a; switch (i) {
      case 0: b_.set_mode(l.a, b_.mode[l.a] == M_AUTO ? M_OFF : b_.mode[l.a] == M_OFF && b_.cset[l.a][C_FORCE] ? M_ON : M_AUTO); break;
      case 1: text(TX_NAME, l.a, b_.name[l.a], NAME, false); break;
      case 7: ask(A_CHECK, b_.name[l.a], "will turn on. Others", "turn off. OK?"); break;
      case 8: if (!b_.present(l.a)) { note("Meter not answering"); break; } cal_v_ = clampi(b_.in.rd[l.a].dv, CAL_V.lo, CAL_V.hi); cal_a_ = clampi(round_(b_.in.rd[l.a].ma, 100), CAL_A.lo, CAL_A.hi); go(P_CAL, l.a); break;
      case 9: ask(A_ZERO, "Set used and sent", "energy to zero?"); break;
      default: { static const uint8_t K[] = {C_FORCE, C_VOLTS, C_SENSOR, C_BREAKER, C_REVERSE}; edit(true, l.a, K[i - 2]); }
    } break;
    case P_CAL: if (i == 2) { act_ch_ = l.a; ask(A_CAL, "Use a plain heater", "load, over 20% of", "its rating. Go?"); } else { ed_circ_ = false; ed_key_ = i ? NUM_CAL_A : NUM_CAL_V; val_ = i ? cal_a_ : cal_v_; go(P_NUM); } break;
    case P_SETTINGS: go(P_GROUP, (uint8_t) i); break;
    case P_GROUP: { int k = GROUPS[l.a].key[i]; if (k == K_CODE) { Txt t; for (int32_t d = 1000; d; d /= 10) t.c((char) ('0' + b_.set[k] / d % 10)); text(TX_CODE_SET, 0, t.b, 4, true); } else edit(false, 0, k); break; }
    case P_SETUP: switch (i) {
      case 0: edit(false, 0, K_CIRCUITS); break; case 1: if (b_.circuits()) go(P_CHECK_PICK); else note("Set the number of", "circuits first"); break; case 2: text(TX_NAME, CH, b_.name[CH], NAME, false); break;
      case 3: ask(A_TEST, "All circuits turn", "off for 30 seconds.", "OK?"); break; case 4: ask(A_FORGET, "Forget the number?", "All circuits go off"); break; case 5: ask(A_RESTART, "Restart? All", "circuits go off"); break; case 6: ask(A_FACTORY, "Erase every setting,", "name and kWh?"); break;
    } break;
    default: break;
  }
}
void Ui::act() {
  Act a = act_; back();
  switch (a) {
    case A_CHECK: if (b_.start_check(act_ch_)) go(P_CHECK); else note("Cannot check now", b_.accepted() ? "Modules or a test" : "No permit from base"); break;
    case A_TEST: note(b_.start_test() ? "Testing. Look at" : "Cannot test now", "Live, The box"); break;
    case A_RESTART: b_.restart = true; break;
    case A_FACTORY: forget_all = true; break;
    case A_CLEAR: b_.clear_faults(); break;
    case A_ZERO: b_.used[act_ch_] = b_.sent[act_ch_] = 0; b_.dirty = true; break;
    case A_FORGET: b_.number = 0; b_.dirty = true; note("Waiting for the base", "to give a number"); break;
    case A_CAL: b_.cal_dv = cal_v_; b_.cal_ma = cal_a_ * 100; b_.cal_ch = (uint8_t) act_ch_; note("Calibrating...", "Compare the readings"); break;
    case A_COUNT: b_.change(false, 0, K_CIRCUITS, act_ch_); note("Saved. Next: Check", "wiring, in the menu"); break;
    default: break;
  }
}
void Ui::finish_text() {
  int e = tx_max_; while (e && buf_[e - 1] == ' ') e--; int32_t code = 0; for (int i = 0; digits_ && i < 4; i++) code = code * 10 + (buf_[i] - '0');
  buf_[e] = 0; back();
  if (tx_what_ == TX_NAME) { if (e) b_.rename(tx_ch_, buf_, true); else note("A name needs at", "least one letter"); }
  else if (tx_what_ == TX_CODE_SET) b_.change(false, 0, K_CODE, code);
  else if (code == b_.set[K_CODE]) unlocked_ = true, go(P_MENU); else { copy(msg_, "Wrong code", 20); msg_at_ = now_; }
}
void Ui::press(int k, bool held) {
  Level &l = st_[depth_];
  if (list_page()) {
    int n = items(); if (l.top >= n) l.top = 0;
    if (k < 3) { if (l.top + k < n) pick(l.top + k); } else if (held || n <= 3) back(); else l.top = (uint8_t) (l.top + 3 >= n ? 0 : l.top + 3);
    return;
  }
  switch (l.p) {
    case P_LIVE_C: if (k == 3) { if (held) back(); else l.top = (uint8_t) ((l.top + 1) % 5); } else if (k == 0) l.a = (uint8_t) ((l.a + 1) % (b_.circuits() ? b_.circuits() : 1)); break;
    case P_LIVE_BOX: if (k == 3) { if (held) back(); else l.top = (uint8_t) ((l.top + 1) % 4); } break;
    case P_TOTAL: if (k == 3) { if (held) back(); else l.top ^= 1; } break;
    case P_LOG: if (k == 3) { if (held || !b_.logged) back(); else { int n = b_.logged > 24 ? 24 : b_.logged; l.top = (uint8_t) ((l.top + 3) >= n ? 0 : l.top + 3); } } break;
    case P_HELP: if (k == 3) { if (held || l.top == 3) back(); else l.top++; } break;
    case P_FAULT: case P_NOTE: if (k == 3) back(); break;
    case P_ASK: if (k == 2) act(); else if (k == 3) back(); break;
    case P_CHECK:
      if (b_.check == CK_NONE) depth_--; else if (b_.check == CK_DONE) { if (k == 3) back(); } else if (b_.check == CK_ASK_ON || b_.check == CK_ASK_OFF) { if (k == 2) b_.answer_check(true); else if (k == 3) b_.answer_check(false); } else if (k == 3) b_.answer_check(false);
      break;
    case P_NUM: {
      const Def &d = ed_key_ == NUM_CAL_V ? CAL_V : ed_key_ == NUM_CAL_A ? CAL_A : ed_circ_ ? CIRC_DEF[ed_key_] : BOX_DEF[ed_key_];
      if (k == 0) val_ = val_ + d.step > d.hi ? d.hi : val_ + d.step; else if (k == 1) val_ = val_ - d.step < d.lo ? d.lo : val_ - d.step;
      else { if (k == 2) { if (ed_key_ == NUM_CAL_V) cal_v_ = val_; else if (ed_key_ == NUM_CAL_A) cal_a_ = val_; else b_.change(ed_circ_, ed_ch_, ed_key_, val_); } back(); }
      break;
    }
    case P_TEXT: {
      static const char SET[] = " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-/.&'"; const char *set = digits_ ? "0123456789" : SET; int n = len(set), i = 0; while (i < n && set[i] != buf_[pos_]) i++;
      if (k < 2) buf_[pos_] = set[((i < n ? i : 0) + (k == 0 ? 1 : n - 1)) % n]; else if (k == 2) pos_ = held ? (pos_ + tx_max_ - 1) % tx_max_ : (pos_ + 1) % tx_max_; else if (held) back(); else finish_text();
      break;
    }
    default: break;
  }
}
void Ui::bar_(int r, int x, int cells, int32_t v, int32_t full) {
  int px = v <= 0 || full <= 0 ? 0 : clampi((int32_t) (((int64_t) v * cells * 5 + full - 1) / full), 1, cells * 5);
  for (int i = 0; i < cells; i++, px -= 5) { char t[2] = {px <= 0 ? '_' : icon(BAR1 + (px > 5 ? 5 : px) - 1), 0}; scr.put(r, x + i, t); }
}
void Ui::big_(int r, int x, const Txt &t) {
  constexpr uint8_t _ = 254, F = 255, T = BIG_T, B = BIG_B, M = BIG_TB; static constexpr uint8_t D[10][6] = {{F, T, F, F, B, F}, {T, F, _, B, F, B}, {M, M, F, F, B, B}, {M, M, F, B, B, F}, {F, B, F, _, _, F}, {F, M, M, B, B, F}, {F, M, M, F, B, F}, {T, T, F, _, _, F}, {F, M, F, F, B, F}, {F, M, F, B, B, F}};
  for (const char *c = t.b; *c; c++) {
    if (*c == '.') { scr.put(r + 1, x++, "."); continue; } if (*c == '-') { scr.put(r, x++, "_"); continue; }
    for (int i = 0; i < 6; i++) { uint8_t g = D[*c - '0'][i]; char s[2] = {g == _ ? ' ' : g == F ? SOLID : icon(g), 0}; scr.put(r + i / 3, x + i % 3, s); } x += c[1] == '.' ? 3 : 4;
  }
}
int32_t Ui::total_() const { int32_t w = 0; for (int c = 0; c < b_.circuits(); c++) if (b_.present(c)) w += b_.in.rd[c].dw; return w; }
int32_t Ui::limit_() const { int32_t w = 0; for (int c = 0; c < b_.circuits(); c++) w += b_.cset[c][C_BREAKER] * b_.cset[c][C_VOLTS] * 10; return w; }
void Ui::record_() {
  if (now_ - took_at_ < 1000) return; took_at_ = now_;
  for (int c = 0; c <= CH; c++) sum_[c] += (c == CH ? total_() : b_.present(c) ? b_.in.rd[c].dw : 0) / 100;
  taken_++; for (int c = 0; c <= CH; c++) past_[c][PAST - 1] = (int16_t) clampi(sum_[c] / taken_, -32000, 32000);      // the last column is still filling
  if (taken_ < PAST_S) return;
  taken_ = 0; for (int c = 0; c <= CH; c++) { sum_[c] = 0; for (int i = 1; i < PAST; i++) past_[c][i - 1] = past_[c][i]; }
}
char Ui::icon_(int c) const {
  if (b_.first_fault(c) >= 0) return icon(I_WARN);
  switch (b_.why(c)) { case W_ON: return icon(I_BOLT); case W_FORCED_ON: case W_FORCED_OFF: return icon(I_LOCK); case W_SHED: return icon(I_SHED); case W_REST: return icon(now_ / 1000 & 1 ? I_SAND2 : I_SAND1); case W_NO_PERMIT: return b_.permit_ok() ? '?' : icon(I_MAST); case W_NOT_READY: return icon(I_GEAR); default: return icon(I_WARN); }
}
void Ui::splash_page_() {
  auto middle = [&](int r, const Txt &t) { scr.put(r, (COLS - t.n) / 2, t); }; middle(0, Txt().c(icon(I_BOLT)).s(" LOAD SHEDDER ").c(icon(I_BOLT)));
  Txt n; n.s(b_.name[CH], 16); if (b_.number) n.s(" #").d(b_.number); middle(1, n); bar_(2, 0, COLS, (int32_t) now_, 2300); middle(3, Txt().s("firmware ").s(version));
}
void Ui::graph_(int k, const char *name) {      // the last hour, two lines high
  int32_t top = 1; for (int16_t p : past_[k]) if (p > top) top = p;
  scr.put(0, 0, Txt().s(name, 7).s(" 1h")); scr.right(0, Txt().s("max ").s(top > 99 ? Txt().d(round_(top, 10), 1).c('k').b : Txt().d(top > 1 ? top * 10 : 0).c('W').b));
  for (int i = 0; i < PAST; i++) for (int h = past_[k][i] <= 0 ? 0 : clampi((past_[k][i] * 16 + top - 1) / top, 1, 16), r = 2; r > 0 && h > 0; r--, h -= 8) { char t[2] = {h >= 8 ? SOLID : icon(UP1 + h - 1), 0}; scr.put(r, i, t); }
}
void Ui::line_(int c) {      // one circuit on its own line
  const uint32_t t = now_ / 2000;
  const char *nm = b_.name[c]; int l = len(nm), off = 0; if (l > 8 && b_.set[K_SCROLL]) { int span = l - 8 + 6, p = (int) (now_ / 400) % span; off = clampi(p - 3, 0, l - 8); }
  scr.put(c, 0, Txt().c(icon_(c)).s(nm + off, 8)); int f = b_.first_fault(c);
  if (f >= 0 && t & 1) { scr.put(c, 10, FAULT_TEXT[f].brief); return; }
  Why w = b_.why(c); static const char *const S[] = {"ON", "F-ON", "F-OFF", "SHED", "WAIT", "BASE?", "SETUP", "SHORT"}; bool lost = !b_.permit_ok() && w == W_NO_PERMIT;
  if (w == W_ON && b_.present(c)) bar_(c, 10, 4, b_.in.rd[c].ma, b_.cset[c][C_BREAKER] * 1000);      // full = the breaker's rating
  else scr.put(c, 10, lost ? "BASE?" : w == W_NO_PERMIT ? "NEW" : S[w]);
  const Reading &r = b_.in.rd[c]; Txt v; int show = b_.set[K_SHOW]; if (show == 3) show = t >> 1 & 1;
  if (w == W_REST) v.d(b_.rest_left(c)).c('s'); else if (!b_.present(c)) v.s("--"); else if (show == 0) v = watts5(r.dw); else if (show == 1) v.d(round_(r.ma, 100), 1).c('A'); else v.d(round_(r.dv, 10)).c('V');
  if (v.n > 4 && scr.c[c][14] != ' ' && scr.c[c][10] != '_' && !is_glyph(scr.c[c][10])) v = show == 0 ? Txt().d(round_(r.dw, 1000), 1).c('k') : Txt();      // a five-letter word leaves four places
  scr.right(c, v);
}
void Ui::wide_bar_(int r, int32_t v, int32_t full) { bar_(r, 0, 15, v, full); scr.right(r, Txt().d(full > 0 ? clampi((int32_t) ((int64_t) v * 100 / full), 0, 999) : 0).c('%')); }
int Ui::view_() const {
  const int k = b_.set[K_CYCLE]; if (!k || !calm_ || !b_.circuits() || splash_) return 0;
  const uint32_t turn = (now_ - calm_at_) / ((uint32_t) b_.set[K_CYCLE_S] * 1000); return k == 3 ? (int) (turn % 3) : turn & 1 ? k : 0;
}
void Ui::one_() {      // a box with one circuit gives it the whole screen
  const Reading &r = b_.in.rd[0]; const Why w = b_.why(0); const bool lost = !b_.permit_ok() && w == W_NO_PERMIT, ok = b_.present(0); const int f = b_.first_fault(0); const uint32_t t = now_ / 2000;
  static const char *const S[] = {"ON", "F-ON", "F-OFF", "SHED", "WAIT", "BASE?", "SETUP", "SHORT"};
  static const char *const SAY[][2] = {{"", ""}, {"", ""}, {"Forced off here", "Tap for automatic"}, {"Off to save power", "Comes back by itself"}, {"", ""}, {"No word from base", "Check trunk cable"}, {"Not set up yet", "See menu: wiring"}, {"Relay wire shorted", "Retries each minute"}, {"Waits for a yes", "at the base unit"}, {"No reading, but the", "circuit still works"}};
  const char *st = lost ? "BASE?" : w == W_NO_PERMIT ? "NEW" : S[w]; scr.put(0, 0, Txt().c(icon_(0)).c(' ').s(b_.name[0], 17 - len(st))); scr.right(0, st);
  const bool on = w == W_ON || w == W_FORCED_ON;
  if (f >= 0 && t & 1) { scr.put(1, 0, FAULT_TEXT[f].full); scr.put(2, 0, FAULT_TEXT[f].tip); }
  else if (w == W_REST) { big_(1, 1, Txt().d(b_.rest_left(0))); scr.right(1, "seconds"); scr.right(2, "until on"); }
  else if (on && ok) {
    int show = b_.set[K_SHOW]; if (show == 3) show = t >> 1 & 1; const Txt a = Txt().d(round_(r.ma, 100), 1).c('A'), v = Txt().d(round_(r.dv, 10)).c('V');
    big_(1, 0, show == 0 ? big_kw(r.dw) : show == 1 ? Txt().d(round_(r.ma, 100), 1) : Txt().d(round_(r.dv, 10))); scr.put(2, 12, show == 0 ? "kW" : show == 1 ? "A" : "V"); scr.right(1, show == 2 ? watts5(r.dw) : v); scr.right(2, show == 1 ? watts5(r.dw) : a);
  } else { const auto &q = SAY[on ? 9 : lost ? W_NO_PERMIT : w == W_NO_PERMIT ? 8 : w]; scr.put(1, 0, q[0]); scr.put(2, 0, q[1]); }
  if (w == W_REST) wide_bar_(3, b_.set[K_REST] - b_.rest_left(0), b_.set[K_REST]); else if (ok) wide_bar_(3, r.ma, b_.cset[0][C_BREAKER] * 1000);
}
void Ui::home_() {
  if (splash_) return splash_page_();
  const uint32_t t = now_ / 2000; const int n = b_.circuits();
  if (!n) {
    int m = 0; for (auto &r : b_.in.rd) m += r.answers;
    scr.put(0, 0, "New box, not set up"); scr.put(1, 0, Txt().s("Modules found: ").d(m)); for (int i = 0; i < FAULTS; i++) if (i != F_MODULES && !FAULT_TEXT[i].ch && b_.active[i][0]) { scr.put(2, 0, FAULT_TEXT[i].full); break; }
    if (m && b_.in.scanned) scr.right(3, "Set up"); else scr.put(3, 0, "Clip in the modules"); return;
  }
  if (const int view = view_()) {
    if (view == 2) { graph_(CH, n > 1 ? "All" : b_.name[0]); scr.put(3, 0, "1h ago"); scr.right(3, Txt().s("now ").s(watts5(total_()).b)); return; }
    scr.put(0, 0, Txt().c(icon(I_HOUSE)).c(' ').s(n > 1 ? "All circuits" : b_.name[0], 16)); big_(1, 2, big_kw(total_())); scr.put(2, 16, "kW"); wide_bar_(3, total_() / 10, limit_() / 10); return;
  }
  if (n == 1) one_(); else for (int c = 0; c < n; c++) line_(c);
  Txt m; int f = -1; for (int i = 0; i < FAULTS && f < 0; i++) if (!FAULT_TEXT[i].ch && b_.active[i][0]) f = i;      // a fault of the whole box takes the bottom line one time in three, or an empty line
  const bool said = n == 1 && f == F_PERMIT;      // one circuit: its own lines say this already
  if (msg_[0]) m.s(msg_); else if (said) {} else if (now_ < 5000) m.s(b_.name[CH], 16).s(" #").d(b_.number); else if (b_.check != CK_NONE) m.s("Wiring check running"); else if (b_.testing) m.s("Testing master sw."); else if (f >= 0) m.c(icon(I_WARN)).s(len(FAULT_TEXT[f].full) > 18 ? "" : " ").s(FAULT_TEXT[f].full); else if (!b_.number) m.c(icon(I_WARN)).s(" No box number yet"); else if (!b_.accepted()) m.c(icon(I_WARN)).s(" Accept box at base"); else if (n < 4) { if (b_.permit_flags & FL_SIGNAL && n > 1) m.c(icon(I_SHED)).s(" Shedding now"); else if (b_.permit_flags & FL_WAITING) m.c(icon(now_ / 1000 & 1 ? I_SAND2 : I_SAND1)).s(" Back on in ").d(b_.permit_wait).c('s'); }
  if (m.n && (n < 4 || msg_[0] || now_ < 5000 || t % 3 == 2)) scr.blank(3), scr.put(3, 0, m);
  else if (n == 2) { big_(2, 0, big_kw(total_())); scr.right(2, "together"); scr.put(3, 13, "kW"); scr.right(3, Txt().d(limit_() > 0 ? clampi((int32_t) ((int64_t) total_() * 100 / limit_()), 0, 999) : 0).c('%')); }
  if (n == 3 || (n == 2 && m.n)) if (const int r = n == 3 ? 3 : 2; r == 2 || !m.n) { scr.put(r, 0, Txt().c(icon(I_HOUSE)).s("Together")); bar_(r, 10, 4, total_() / 10, limit_() / 10); scr.right(r, watts5(total_())); }
}
void Ui::draw() {
  scr.clear(); const Level &l = st_[depth_]; int f, c = l.a;
  if (b_.restart) { scr.put(1, 3, Txt().c(icon(I_SAND1)).s(" Restarting").b); return; }
  auto more = [&](const char *t = "hold: back") { scr.put(3, 0, t); scr.right(3, "More"); };
  if (list_page()) {
    int n = items(), top = l.top < n ? l.top : 0;
    for (int i = 0; i < 3 && top + i < n; i++) { bool open; Txt t = item(top + i, open); scr.put(i, 0, t); if (open) scr.right(i, Txt().c(ARROW)); }
    if (n > 3) more(); else scr.right(3, "Back"); return;
  }
  switch (l.p) {
    case P_HOME: home_(); break;
    case P_TOTAL: {
      more(); if (l.top) { graph_(CH, "All"); break; }
      scr.put(0, 0, "All circuits now"); big_(1, 2, big_kw(total_())); scr.put(2, 16, "kW"); break;
    }
    case P_LIVE_C: {
      const Reading &r = b_.in.rd[c]; bool ok = b_.present(c); more(); auto val = [&](Txt t) { return ok ? t : Txt().s("--"); }; 
      if (l.top == 1) { graph_(c, b_.name[c]); break; }
      scr.put(0, 0, Txt().c(icon_(c)).s(b_.name[c], 13)); if (b_.circuits() > 1) scr.right(0, "Next");
      if (l.top == 0) {
        const int32_t full = b_.cset[c][C_BREAKER] * 1000; scr.put(1, 0, val(Txt().d(r.dv, 1).s(" V"))); scr.right(1, val(Txt().d(round_(r.ma, 10), 2).s(" A")));
        if (!ok) { scr.put(2, 0, "--"); break; } bar_(2, 0, 9, r.ma, full); scr.put(2, 10, watts5(r.dw)); scr.right(2, Txt().d(clampi(r.ma / (full / 100), 0, 999)).c('%'));
      }
      else if (l.top == 2) { scr.put(1, 0, Txt().c(icon(I_IN)).s(" Used")); scr.right(1, kwh(b_.used[c])); scr.put(2, 0, Txt().c(icon(I_OUT)).s(" Sent")); scr.right(2, kwh(b_.sent[c])); }
      else if (l.top == 3) { Why w = b_.why(c); Txt t; t.s(WHY[w]); if (w == W_REST) t.c(' ').d(b_.rest_left(c)).c('s'); scr.put(1, 0, t); scr.put(2, 0, "Contactor"); scr.right(2, b_.contactor_on(c) ? "on" : "off"); }
      else { scr.put(1, 0, "Power factor"); scr.right(1, val(Txt().d(round_(r.pf, 10), 2))); scr.put(2, 0, "Frequency"); scr.right(2, val(Txt().d(round_(r.mhz, 100), 1).s(" Hz"))); }
      break;
    }
    case P_LIVE_BOX: {
      auto line = [&](int r, const char *a, const Txt &v) { scr.put(r, 0, a); scr.right(r, v); }; more(); uint8_t fl = b_.permit_flags;
      if (l.top == 0) { const int32_t tc = b_.in.temp + b_.set[K_TEMP_ADJ]; auto lead = [&](int r, int g, const char *a) { scr.put(r, 0, Txt().c(icon(g)).c(' ').s(a)); };
        lead(0, I_BOLT, "Supply"); bar_(0, 9, 4, b_.in.rail_mv - 18000, 7000); scr.right(0, Txt().d(round_(b_.in.rail_mv, 100), 1).s(" V")); lead(1, I_TEMP, "Inside"); bar_(1, 9, 4, tc + 30, 90); scr.right(1, Txt().d(tc).c(DEGREE).c('C')); lead(2, now_ / 1000 & 1 ? I_HEART2 : I_HEART, "Running"); scr.right(2, time(now_ / 1000)); }
      else if (l.top == 1) { line(0, "Shed signal", Txt().s(!b_.permit_ok() ? "--" : fl & FL_SIGNAL ? "shed" : fl & FL_WAITING ? "waiting" : "clear")); line(1, "Last permit", b_.permit_seen ? Txt().d((int32_t) ((now_ - b_.permit_at) / 100), 1).s(" s") : Txt().s("none")); line(2, "CAN", b_.in.bus_off ? Txt().s("fault") : Txt().d((int32_t) b_.rx_count).s(" msgs")); }
      else if (l.top == 2) { int m = 0; for (auto &r : b_.in.rd) m += r.answers; line(0, "Box number", b_.number ? Txt().d(b_.number) : Txt().s("none")); line(1, "Modules", Txt().d(m).s(" of ").d(b_.circuits())); line(2, "Accepted", Txt().s(b_.accepted() ? "yes" : "no")); }
      else { line(0, "Master test", b_.testing ? Txt().s("running") : Txt().s(b_.test_ok ? "ok " : "bad ").s(age((now_ - b_.test_at) / 1000).b)); Txt s; for (uint8_t x : b_.serial) s.hex(x, 2); line(1, "Serial", s); scr.put(2, 0, Txt().s(version).c(' ').s(b_.reset_reason, 13)); }
      break;
    }
    case P_FAULT: f = c >> 2; c &= 3; scr.put(0, 0, FAULT_TEXT[f].full); scr.put(1, 0, FAULT_TEXT[f].ch ? b_.name[c] : "The whole box"); scr.put(2, 0, FAULT_TEXT[f].tip); scr.put(3, 0, b_.active[f][c] ? Txt().c(icon(I_WARN)).s(" for ").s(time((now_ - b_.since[f][c]) / 1000).b) : Txt().c(icon(I_CHECK)).s(" over")); scr.right(3, "Back"); break;
    case P_LOG: {
      int n = b_.logged > 24 ? 24 : b_.logged; if (!n) { scr.put(0, 0, "Nothing yet"); scr.right(3, "Back"); break; }
      for (int i = 0; i < 3 && l.top + i < n; i++) { const LogEntry &e = b_.log[(b_.logged - 1 - l.top - i) % 24]; scr.put(i, 0, Txt().c(e.on ? '+' : '-').s(FAULT_TEXT[e.code].brief)); if (FAULT_TEXT[e.code].ch) scr.put(i, 12, Txt().d(e.ch)); scr.right(i, time((now_ - e.at) / 1000)); } more(); break;
    }
    case P_HELP: {
      auto say = [&](int r, int g, const char *t) { scr.put(r, 0, Txt().c(icon(g)).c(' ').s(t)); };
      if (l.top == 0) { scr.put(0, 0, "Tap: auto / off"); scr.put(1, 0, Txt().s("Hold ").d(b_.set[K_HOLD]).s(" s: force on")); scr.put(2, 0, "Top+bottom: menu"); }
      else if (l.top == 1) { say(0, I_BOLT, "on. Bar = load,"); scr.put(1, 0, "  full = breaker"); say(2, I_LOCK, "F-ON F-OFF forced"); }
      else if (l.top == 2) { say(0, I_SHED, "SHED told off"); say(1, I_SAND1, "WAIT resting first"); say(2, I_MAST, "BASE? no permit"); }
      else { say(0, I_GEAR, "SETUP not ready"); say(1, I_WARN, "fault: see menu"); scr.put(2, 0, "-- not measured"); scr.right(3, "Back"); break; }
      more(); break;
    }
    case P_NOTE: scr.put(0, 0, q_[0]); scr.put(1, 0, q_[1]); scr.right(3, "Back"); break;
    case P_ASK: scr.put(0, 0, q_[0]); scr.put(1, 0, q_[1]); scr.put(2, 0, q_[2]); scr.right(2, "Yes"); scr.right(3, "No"); break;
    case P_CHECK: {
      int k = b_.check_ch < 0 ? act_ch_ : b_.check_ch; scr.put(0, 0, b_.name[k]);
      switch (b_.check) {
        case CK_OFF: scr.put(1, 0, "Must be off. Testing"); if (b_.rest_left(k)) scr.put(2, 0, Txt().s("Resting ").d(b_.rest_left(k)).c('s')); b_.rest_left(k) ? bar_(3, 0, 14, b_.set[K_REST] - b_.rest_left(k), b_.set[K_REST]) : bar_(3, 0, 14, (int32_t) b_.check_age(), 3000); scr.right(3, "Stop"); break;
        case CK_ON: scr.put(1, 0, "Turned on. Measuring"); scr.put(2, 0, Txt().s(watts(b_.in.rd[k].dw).b).s("  ").d(round_(b_.in.rd[k].dv, 10)).c('V')); bar_(3, 0, 14, (int32_t) b_.check_age(), 5000); scr.right(3, "Stop"); break;
        case CK_ASK_ON: scr.put(1, 0, "Is it running now?"); scr.right(2, "Yes"); scr.right(3, "No"); break;
        case CK_OPENING: scr.put(1, 0, "Turning off"); bar_(3, 0, 14, (int32_t) b_.check_age(), 2000); break;
        case CK_ASK_OFF: scr.put(1, 0, "Did it stop?"); scr.right(2, "Yes"); scr.right(3, "No"); break;
        case CK_DONE: scr.put(1, 0, b_.check_ok ? "Wiring check: OK" : "Wiring check: FAILED"); if (b_.check_ok) scr.right(1, Txt().c(icon(I_SMILE))); scr.put(2, 0, b_.check_msg); scr.right(3, "Back"); break;
        default: scr.right(3, "Back");
      }
      break;
    }
    case P_NUM: {
      const Def &d = ed_key_ == NUM_CAL_V ? CAL_V : ed_key_ == NUM_CAL_A ? CAL_A : ed_circ_ ? CIRC_DEF[ed_key_] : BOX_DEF[ed_key_];
      scr.put(0, 0, d.name); scr.right(0, "+"); scr.put(1, 0, show_value(d, val_)); if (d.hi - d.lo > 3) bar_(1, 9, 8, val_ - d.lo, d.hi - d.lo); scr.right(1, "-"); if (d.hi - d.lo > 3) { Txt t; if (d.fmt == F_TENTH) t.d(d.lo, 1).s(" to ").d(d.hi, 1); else t.d(d.lo).s(" to ").d(d.hi); scr.put(2, 0, t); } scr.right(2, "Save"); scr.right(3, "Cancel"); break;
    }
    case P_TEXT: {
      int off = pos_ > 15 ? pos_ - 15 : 0; for (int i = 0; i < 17 && off + i < tx_max_; i++) scr.c[0][i] = buf_[off + i] == ' ' && off + i == pos_ ? '_' : off + i == pos_ && now_ % 800 < 250 ? '_' : buf_[off + i];
      scr.right(0, "+"); scr.put(1, 0, tx_what_ == TX_NAME ? Txt().s("Letter ").d(pos_ + 1).s(" of ").d(tx_max_) : Txt().s(tx_what_ == TX_CODE_SET ? "0000 = no code" : "Enter the code")); scr.right(1, "-"); scr.put(2, 0, "hold: before"); scr.right(2, "Next"); scr.put(3, 0, "hold: cancel"); scr.right(3, tx_what_ == TX_CODE_ENTER ? "OK" : "Save"); break;
    }
    default: break;
  }
}
}  // namespace ls
