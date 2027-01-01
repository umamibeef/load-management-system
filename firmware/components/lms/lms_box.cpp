#include "lms_box.h"

namespace ls {
const FaultText FAULT_TEXT[FAULTS] = {
    {"MASTER SW", "Master switch stuck", "Replace controller", true, false},
    {"MODULE LINK", "Module link failed", "Reseat, then restart", true, false},
    {"OUTPUT BAD", "Output stuck on", "Replace the module", true, true},
    {"STUCK ON", "On, should be off", "Welded, or override", true, true},
    {"STAYS OFF", "Off, should be on", "Coil fuse? Breaker?", true, true},
    {"SHORT", "Relay wire shorted", "Retries each minute", false, true},
    {"MODULES", "Wrong module count", "Reseat or recount", false, false},
    {"NO PERMIT", "No word from base", "Check trunk cable", false, false},
    {"CAN OFF", "CAN bus fault", "Check trunk cable", false, false},
    {"SAME NUMBER", "Number used twice", "Forget one box", true, false},
    {"LOW 24V", "24 V is too low", "Check trunk supply", false, false},
    {"TEMPERATURE", "Too hot or too cold", "Check the box", false, false},
    {"TEST DUE", "Master test overdue", "Run it from the menu", false, false},
    {"NO METER", "Meter not answering", "Circuit still works", false, true},
    {"OVERLOAD", "Over 80% of breaker", "Reduce the load", false, true},
    {"REVERSED", "Power flows backward", "Swap sensor wires", false, true},
    {"CHECK FAIL", "Wiring check failed", "Fix and check again", true, true},
    {"SETTINGS", "Settings were lost", "Set the box up again", true, false},
    {"NO DISPLAY", "Display is missing", "Check its cable", false, false},
    {"SAVE FULL", "Cannot save now", "Saves when all off", false, false},
    {"DROPPED", "Contactor let go", "Power dip? Breaker?", false, true},
};

// A time that is never 0, because 0 means "not running"
static uint32_t mark(uint32_t t) {
  return t ? t : ~0u;
}

void Box::defaults() {
  for (int k = 0; k < BOX_KEYS; k++) {
    set[k] = BOX_DEF[k].def;
  }
  set[K_LANG] = first_language;
  speak(first_language);
  for (int c = 0; c < CH; c++) {
    for (int k = 0; k < CIRC_KEYS; k++) {
      cset[c][k] = CIRC_DEF[k].def;
    }
    copy(name[c], Txt().s(tr("Circuit ")).d(c).b, NAME);
  }
  copy(name[CH], tr("New box"), NAME);
  number = 0;
}

bool Box::modules_ok() const {
  return in.scanned && circuits() && in.modules == circuits();
}

void Box::fault(Fault f, int ch, bool on) {
  if (active[f][ch] == on) {
    return;
  }
  active[f][ch] = on;
  since[f][ch] = now;
  log[logged++ % 24] = {now, (uint8_t) f, (uint8_t) ch, on};
  uint8_t d[8] = {(uint8_t) f, (uint8_t) (FAULT_TEXT[f].ch ? ch : 255), on};
  if (number) {
    send(ID_ALARM + number, d);
  }
}

// Another box uses this number: stay silent
void Box::send(uint32_t id, const uint8_t *d, int n) {
  if (active[F_CLASH][0] && id < ID_NEW) {
    return;
  }
  Frame f;
  f.id = id;
  f.ext = id >= ID_NEW;
  f.n = (uint8_t) n;
  for (int i = 0; i < n; i++) {
    f.d[i] = d[i];
  }
  tx.push(f);
}

int Box::fault_count() const {
  int n = 0;
  for (auto &r : active) {
    for (bool b : r) {
      n += b;
    }
  }
  return n;
}

int Box::first_fault(int ch) const {
  for (int f = 0; f < FAULTS; f++) {
    if (FAULT_TEXT[f].ch && active[f][ch]) {
      return f;
    }
  }
  return -1;
}

int Box::rest_left(int ch) const {
  const uint32_t a = now - opened_[ch], r = (uint32_t) set[K_REST] * 1000, b = now - last_on_;
  uint32_t left = a >= r ? 0 : r - a;
  if (mode[ch] == M_AUTO && last_on_ && b < APART_MS && APART_MS - b > left) {
    left = APART_MS - b;  // after a cut every rest ends together, but the loads must not start together
  }
  return (int) ((left + 999) / 1000);
}

Why Box::why(int ch) const {
  if (out.cmd[ch]) {
    return mode[ch] == M_ON ? W_FORCED_ON : W_ON;
  }
  if (stage_ != S_RUN || locked || !modules_ok() || !cset[ch][C_CHECKED]) {
    return W_NOT_READY;
  }
  if (mode[ch] == M_OFF) {
    return W_FORCED_OFF;
  }
  if (!accepted()) {
    return W_NO_PERMIT;
  }
  if (retry_[ch]) {
    return W_FAULT;
  }
  if (mode[ch] == M_AUTO && !(permit_bits >> ch & 1)) {
    return W_SHED;
  }
  return W_REST;
}

void Box::set_mode(int ch, Mode m) {
  if (ch < 0 || ch >= circuits() || (m == M_ON && !cset[ch][C_FORCE])) {
    return;
  }
  mode[ch] = m;
  forced_at_[ch] = now;
  int32_t keep = m == M_OFF;
  if (cset[ch][C_MODE] != keep) {
    cset[ch][C_MODE] = keep;
    dirty = true;
  }
  sent_state_ = 0;
}

void Box::tap(int ch) {
  if (check == CK_NONE) {
    set_mode(ch, mode[ch] == M_AUTO ? M_OFF : M_AUTO);
  }
}

void Box::force_on(int ch) {
  if (check == CK_NONE) {
    set_mode(ch, M_ON);
  }
}

bool Box::change(bool circuit, int ch, int key, int32_t v, bool by_person) {
  if (key < 0 || key >= (circuit ? (int) CIRC_KEYS : (int) BOX_KEYS) || (circuit && (ch < 0 || ch >= CH))) {
    return false;
  }
  const Def &d = circuit ? CIRC_DEF[key] : BOX_DEF[key];
  // Out of range is refused, never bent to fit
  if (v < d.lo || v > d.hi || (circuit && (key == C_CHECKED || key == C_HAS_V || key == C_HAS_A) && v)) {
    return false;
  }
  int32_t &s = circuit ? cset[ch][key] : set[key];
  if (circuit && key == C_MODE) {
    set_mode(ch, (Mode) v);
    return true;
  }
  if (s == v) {
    return true;
  }
  // A new count means a new wiring check
  if (!circuit && key == K_CIRCUITS) {
    for (int c = 0; c < CH; c++) {
      cset[c][C_CHECKED] = 0;
    }
  }
  if (circuit && (key == C_VOLTS || key == C_SENSOR)) {
    cset[ch][C_CHECKED] = 0;
  }
  s = v;
  dirty = true;
  (void) by_person;
  return true;
}

void Box::rename(int which, const char *s, bool tell_base) {
  if (which < 0 || which > CH || same(name[which], s)) {
    return;
  }
  copy(name[which], s, NAME);
  dirty = true;
  if (tell_base && number) {
    for (int p = 0; p < 3; p++) {
      uint8_t d[8] = {name_code(which, p)};
      int l = len(s);
      for (int i = 0; i < 7; i++) {
        d[i + 1] = p * 7 + i < l ? (uint8_t) s[p * 7 + i] : 0;
      }
      send(ID_NAME_EDIT + number, d);
    }
  }
}

// Those that stop the heartbeat end only at a restart
void Box::clear_faults() {
  for (int f = 0; f < FAULTS; f++) {
    for (int c = 0; c < CH; c++) {
      if (FAULT_TEXT[f].latch && active[f][c] && f != F_MASTER && f != F_OUTPUT && f != F_CHAIN) {
        fault((Fault) f, c, false);
        wrong_[c] = 0;
      }
    }
  }
}

bool Box::start_test() {
  if (stage_ != S_RUN || locked || testing || check != CK_NONE) {
    return false;
  }
  testing = true;
  test_step_ = 0;
  return true;
}

bool Box::start_check(int ch) {
  if (stage_ != S_RUN || locked || testing || check != CK_NONE || ch < 0 || ch >= circuits() || !modules_ok() ||
      !accepted()) {
    return false;
  }
  check = CK_OFF;
  check_ch = ch;
  check_at_ = now;
  check_msg = "";
  check_ok = false;
  cset[ch][C_CHECKED] = cset[ch][C_HAS_V] = cset[ch][C_HAS_A] = 0;
  dirty = true;
  return true;
}

void Box::answer_check(bool yes) {
  auto end = [&](const char *m, bool ok) {
    check_msg = m;
    check_ok = ok;
    check = CK_DONE;
    fault(F_CHECK, check_ch, !ok);
    if (ok) {
      cset[check_ch][C_CHECKED] = 1;
      mode[check_ch] = M_AUTO;
      cset[check_ch][C_MODE] = 0;
      dirty = true;
    }
  };
  if (check == CK_ASK_ON) {
    if (yes) {
      check = CK_OPENING;
      check_at_ = now;
    } else {
      end("Wrong load came on", false);
    }
  } else if (check == CK_ASK_OFF) {
    end(!yes                       ? "Load did not go off"
        : check_volts && check_amps ? "Passed"
        : check_volts               ? "Passed, no load seen"
        : check_amps                ? "Passed, no volts"
                                    : "Passed, no sensors",
        yes);
  } else if (check == CK_DONE) {
    check = CK_NONE;
    check_ch = -1;
  } else if (check != CK_NONE && !yes) {
    end("Stopped", false);
  }
}

// A counter that stands still is no permit
void Box::hear_permit_(const Frame &f) {
  if (!permit_seen || f.d[0] != permit_count) {
    permit_at = now;
    permit_seen = true;
  }
  permit_count = f.d[0];
  permit_flags = f.d[1];
  permit_wait = f.d[2];
  permit_bits = number ? (uint16_t) (f.d[3] | f.d[4] << 8) : 0;
}

void Box::hear_number_(const Frame &f) {
  // Our number now belongs to another box
  for (int i = 0; i < 6; i++) {
    if (f.d[i] != serial[i]) {
      if (number && f.d[6] == number) {
        number = 0;
        dirty = true;
      }
      return;
    }
  }
  if (f.d[6] <= BOXES && number != f.d[6]) {
    number = f.d[6];
    dirty = true;
  }
}

// A name comes in three parts
void Box::hear_name_(const Frame &f) {
  const int w = name_which(f.d[0]), p = f.d[0] & 7;
  if (p > 2) {
    return;
  }
  for (int i = 0; i < 7; i++) {
    part_[w][p * 7 + i] = (char) f.d[i + 1];
  }
  if (p == 2) {
    part_[w][NAME] = 0;
    rename(w, part_[w], false);
  }
}

void Box::hear_request_(const Frame &f) {
  uint8_t q = f.d[0], a = f.d[1], b = f.d[2], ok = 1;
  int32_t v = get32(f.d + 4);
  switch (q) {
    case RQ_TEST:
      ok = start_test();
      break;
    case RQ_CHECK:
      ok = start_check(a);
      break;
    case RQ_CIRCUITS:
      ok = change(false, 0, K_CIRCUITS, v);
      break;
    case RQ_RESTART:
      restart = true;
      break;
    case RQ_SET:
      ok = change(b < CH, b, a, v, false);
      break;
    case RQ_GET:
      ok = b < CH ? a < CIRC_KEYS : a < BOX_KEYS;
      v = !ok ? 0 : b < CH ? cset[b][a] : set[a];
      break;
    case RQ_CLEAR:
      clear_faults();
      break;
    case RQ_MODE:
      ok = a < circuits() && (v == M_AUTO || v == M_OFF);  // only a person at the box may force a circuit on
      if (ok) {
        set_mode(a, (Mode) v);
      }
      break;
    case RQ_FORGET:
      number = 0;
      dirty = true;
      ok = 0;
      break;
    default:
      ok = 0;
  }
  uint8_t d[8] = {q, a, b, ok};
  put32(d + 4, v);
  if (number) {
    send(ID_ANSWER + number, d);
  }
}

void Box::receive(const Frame &f) {
  rx_count++;
  if (f.ext) {
    return;
  }
  // A box without a number listens to any permit, to know that a base unit is there
  if (f.n >= 5 && (number ? f.id == ID_PERMIT + number : f.id > ID_PERMIT && f.id <= ID_PERMIT + BOXES)) {
    hear_permit_(f);
  } else if (f.id == ID_NUMBER && f.n >= 7) {
    hear_number_(f);
  } else if (number && f.id == ID_STATE + number) {
    fault(F_CLASH, 0, true);
  } else if (number && f.id == ID_NAME + number && f.n == 8) {
    hear_name_(f);
  } else if (number && f.id == ID_REQUEST + number && f.n == 8) {
    hear_request_(f);
  }
}

void Box::begin_() {
  started = true;
  stage_at_ = now;
  tested_ = now;
  for (int c = 0; c < CH; c++) {
    opened_[c] = changed_[c] = now;
    mode[c] = cset[c][C_MODE] ? M_OFF : M_AUTO;
  }
  if (settings_bad) {
    for (int c = 0; c < CH; c++) {
      mode[c] = M_OFF;
    }
  }
}

// A contact counts after 15 ms without a change
void Box::read_contacts_() {
  for (int c = 0; c < CH; c++) {
    if (in.open_contact[c] != closed_[c]) {
      contact_at_[c] = now;
    } else if (now - contact_at_[c] >= 15) {
      closed_[c] = !closed_[c];
      contact_at_[c] = now;
    }
  }
}

// The master switch must be off without a heartbeat, and on with one, before any output may turn on
void Box::prove_master_() {
  const bool rail = rail_on();
  if (in.chain_bad || (stage_ == S_BOOT && now - stage_at_ > 2000)) {
    fault(F_CHAIN, 0, true);
    locked = true;
  }
  if (stage_ == S_BOOT && (in.scanned || locked)) {
    beating_ = false;
    stage_ = S_PROVE_OFF;
    stage_at_ = now;
  }
  if (stage_ == S_PROVE_OFF && now - stage_at_ >= PROVE_MS) {
    if (rail) {
      fault(F_MASTER, 0, true);
      locked = true;
    }
    stage_ = S_PROVE_ON;
    stage_at_ = now;
  }
  if (stage_ == S_PROVE_ON) {
    beating_ = !locked;
    if (now - stage_at_ >= PROVE_MS) {
      stage_ = S_RUN;
      test_at = now;
      tested_ = now;
    }
  }
}

// Buttons and permits say what is wanted. The rules here decide. True: every output is off
bool Box::switch_circuits_(bool run, bool acc) {
  const int n = circuits();
  bool all_off = true;
  for (int c = 0; c < CH; c++) {
    if (mode[c] == M_ON && set[K_FORCE_MAX] && now - forced_at_[c] > (uint32_t) set[K_FORCE_MAX] * 60000) {
      set_mode(c, M_AUTO);
    }
    bool want = run && c < n && acc && cset[c][C_CHECKED] && !testing && check == CK_NONE &&
                (mode[c] == M_ON || (mode[c] == M_AUTO && (permit_bits >> c & 1)));
    // The wiring check, one circuit at a time
    if (check_ch == c && run && acc && (check == CK_ON || check == CK_ASK_ON)) {
      want = true;
    } else if (want && !on_[c] && (rest_left(c) || retry_[c])) {
      want = false;
    }
    if (in.hold && !on_[c]) {
      want = false;  // flash is being erased: nothing may turn on
    }
    if (want != on_[c]) {
      on_[c] = want;
      changed_[c] = now;
      short_[c] = wrong_[c] = 0;
      sent_state_ = 0;
      held_[c] = false;
      if (want) {
        last_on_ = mark(now);
      } else {
        opened_[c] = now;
      }
    }
    out.cmd[c] = on_[c];
    all_off &= !on_[c];
  }
  return all_off;
}

// Off by itself, not because of a command. pause: how long until the next try, 0 = only the rest time
void Box::turn_off_(int c, uint32_t pause) {
  retry_[c] = pause ? mark(now) : 0;
  retry_for_[c] = pause;
  on_[c] = out.cmd[c] = held_[c] = false;
  changed_[c] = opened_[c] = now;
  sent_state_ = 0;
}

// What comes back from the relay and the contactor must match what went out
void Box::compare_(int c) {
  const bool rail = rail_on();
  uint32_t age = now - changed_[c];
  const bool fresh = age > 50, got = in.out_on[c];  // an output follows its command within 15 ms
  if (stage_ == S_RUN && check == CK_NONE) {
    // No 24 V to the relay: that is a short, not a contactor that stays off
    const bool dead = fresh && on_[c] && rail && !got;
    bool wrong = !dead && age > (uint32_t) set[K_CONTACT] && contactor_on(c) != on_[c];
    if (!wrong) {
      wrong_[c] = 0;
    } else if (++wrong_[c] > (on_[c] ? 500u : 50u)) {
      fault(on_[c] ? F_STAYS_OFF : F_STUCK_ON, c, true);
      if (on_[c]) {  // no power for its coil. Left on, it would close whenever the power is back, with all the others
        fault(F_DROPPED, c, false);
        failed_[c] = (uint8_t) (failed_[c] + (failed_[c] < 3));
        turn_off_(c, failed_[c] < 3 ? RETRY_MS : RETRY_SLOW_MS);
      }
    }
    // Its coil feeds from its own circuit, so it lets go when the power dips. It rests like any other that opened
    if (on_[c] && contactor_on(c)) {
      held_[c] = true;
      failed_[c] = 0;
      fault(F_DROPPED, c, false);
    } else if (on_[c] && held_[c] && got) {
      fault(F_DROPPED, c, true);
      turn_off_(c, 0);
    }
  }
  stuck_[c] = (uint8_t) (fresh && !on_[c] && got ? stuck_[c] + (stuck_[c] < 200) : 0);
  if (stuck_[c] > 10) {
    fault(F_OUTPUT, c, true);
    locked = true;
  }
  if (fresh && on_[c] && rail && !got) {
    if (!short_[c]) {
      short_[c] = mark(now);
    }
    if (now - short_[c] > SHORT_MS) {
      fault(F_SHORT, c, true);
      turn_off_(c, RETRY_MS);
    }
  } else if (fresh && on_[c] && got) {
    short_[c] = 0;
    fault(F_SHORT, c, false);
  }
  if (retry_[c] && now - retry_[c] > retry_for_[c]) {
    retry_[c] = 0;
  }
}

// Each direction by itself. A missing reading adds nothing
void Box::add_energy_(int c) {
  if (in.rd[c].valid && in.rd[c].at != last_rd_[c]) {
    uint32_t gap = in.rd[c].at - last_rd_[c];
    if (last_rd_[c] && gap < 5000) {
      int64_t e = (int64_t) in.rd[c].dw * gap;
      if (e > 0) {
        used[c] += (uint64_t) e;
      } else {
        sent[c] += (uint64_t) -e;
      }
    }
    last_rd_[c] = in.rd[c].at;
  }
}

void Box::notice_sensors_(int c) {
  if (!present(c)) {
    return;
  }
  if (!cset[c][C_HAS_V] && in.rd[c].dv >= SEEN_DV) {
    cset[c][C_HAS_V] = dirty = true;
  }
  if (!cset[c][C_HAS_A] && contactor_on(c) && in.rd[c].ma > SEEN_MA) {
    cset[c][C_HAS_A] = dirty = true;
  }
}

void Box::check_reading_(int c) {
  // A module without metering parts is no fault. One that was there and falls silent is
  const bool meter = in.rd[c].answers || cset[c][C_HAS_V] || cset[c][C_HAS_A];
  fault(F_METER, c, meter && !locked && stage_ == S_RUN && now - stage_at_ > 5000 && !present(c));
  bool over = present(c) && in.rd[c].ma > cset[c][C_BREAKER] * 800;
  if (!over) {
    over_[c] = 0;
  } else if (!over_[c]) {
    over_[c] = mark(now);
  }
  fault(F_OVERLOAD, c, over_[c] && now - over_[c] > OVERLOAD_MS);
  fault(F_REVERSED, c, cset[c][C_CHECKED] && !cset[c][C_REVERSE] && present(c) && in.rd[c].dw < -500);
}

// Every output off, heartbeat stopped high or low in turn, and the 24 V must be gone within 100 ms
void Box::test_master_() {
  const bool rail = rail_on();
  if (!test_step_) {
    test_step_ = mark(now);
  }
  uint32_t t = now - test_step_;
  if (t >= 500 && t < 700) {
    if (beating_) {
      beating_ = false;
      test_level_ = !test_level_;
    }
    if (t >= 600 && rail) {
      fault(F_MASTER, 0, true);
      locked = true;
    }
  }
  if (t >= 700) {
    testing = false;
    test_ok = !locked;
    beating_ = !locked;
    if (!locked) {
      test_at = tested_ = now;
      overdue_ = false;
    }
  }
}

// All off anyway: a test by itself, once a day at most
void Box::test_when_idle_(bool idle) {
  if (!idle) {
    idle_ = now;
  } else if (now - idle_ > 60000 && now - tested_ > 86400000u) {
    tested_ = now;
    start_test();
  }
  if (now - test_at > (uint32_t) set[K_TEST_DAYS] * 86400000u) {
    overdue_ = true;
  }
  fault(F_OVERDUE, 0, stage_ == S_RUN && overdue_);
}

void Box::fail_check_(const char *why) {
  check_msg = why;
  check_ok = false;
  check = CK_DONE;
  fault(F_CHECK, check_ch, true);
}

// The wiring check, one step further when its time has come
void Box::check_wiring_(bool run, bool acc) {
  int c = check_ch;
  uint32_t t = now - check_at_;
  if (!run || !acc) {
    fail_check_("No permit");
  } else if (check == CK_OFF && t > CHECK_OFF_MS && !rest_left(c)) {
    if (contactor_on(c)) {
      fail_check_("On before command");
    } else if (in.rd[c].answers && !present(c)) {
      fail_check_("Meter silent");
    } else if (in.out_on[c]) {
      fail_check_("Output is on");
    } else {
      for (int i = 0; i < CH; i++) {
        base_ma_[i] = in.rd[i].ma;
      }
      check = CK_ON;
      check_at_ = now;
      flicker_ = 0;
    }
  } else if (check == CK_ON && t > (uint32_t) set[K_CONTACT] && t <= CHECK_ON_MS) {
    flicker_ += !contactor_on(c);
  } else if (check == CK_ON && t > CHECK_ON_MS) {
    judge_(c);
  } else if (check == CK_ASK_ON && t > ANSWER_MS) {
    fail_check_("No answer");
  } else if (check == CK_OPENING && t > CHECK_OPEN_MS) {
    if (contactor_on(c)) {
      fail_check_("Did not turn off");
    } else {
      check = CK_ASK_OFF;
      check_at_ = now;
    }
  } else if (check == CK_ASK_OFF && t > ANSWER_MS) {
    fail_check_("No answer");
  }
}

// The circuit has been on for 5 s: is everything where it should be?
void Box::judge_(int c) {
  const int n = circuits();
  int32_t want = cset[c][C_VOLTS] * 10, dv = in.rd[c].dv;
  check_volts = dv >= SEEN_DV;
  check_amps = in.rd[c].ma - base_ma_[c] > SEEN_MA;
  if (!contactor_on(c)) {
    fail_check_("Contactor stayed off");
  } else if (!in.out_on[c]) {
    fail_check_("Output has no 24 V");
  } else if (flicker_) {
    fail_check_("Feedback flickers");
  } else if (check_volts && (dv < want * 85 / 100 || dv > want * 115 / 100)) {
    fail_check_("Voltage is wrong");
  } else {
    bool other = false;
    for (int i = 0; i < n; i++) {
      other |= i != c && in.rd[i].ma - base_ma_[i] > SEEN_MA;
    }
    if (other && !check_amps) {
      fail_check_("Amps on wrong meter");
    } else if (check_amps && in.rd[c].dw < 0) {
      fail_check_("Sensor is reversed");
    } else {
      check = CK_ASK_ON;
      check_at_ = now;
    }
  }
}

void Box::check_box_() {
  const int n = circuits();
  fault(F_MODULES, 0, stage_ == S_RUN && in.scanned && n && !modules_ok());
  fault(F_PERMIT, 0, stage_ == S_RUN && now - stage_at_ > 3000 && !permit_ok());
  fault(F_CAN, 0, in.bus_off);
  fault(F_DISPLAY, 0, in.no_display);
  fault(F_FULL, 0, in.store_full);
  if (beating_ && !locked && in.rail_mv < set[K_LOW24] * 100) {
    if (!low_) {
      low_ = mark(now);
    }
  } else {
    low_ = 0;
  }
  fault(F_LOW24, 0, low_ && now - low_ > 2000);
  int temp = in.temp + set[K_TEMP_ADJ];
  fault(F_TEMP, 0, temp < set[K_COLD] || temp > set[K_HOT]);
}

void Box::tick(uint32_t ms) {
  now = ms;
  if (!started) {
    started = true;
    begin_();
  }
  if (now >= 2500) {
    loading = false;
  }
  if (restart && !restart_at_) {
    restart_at_ = mark(now);
  }
  if (settings_bad) {
    fault(F_SETTINGS, 0, true);
    settings_bad = false;
  }
  read_contacts_();
  prove_master_();
  // A lost permit stays lost, also when the clock wraps after 49 days
  if (permit_seen && !permit_ok()) {
    permit_seen = false;
    permit_bits = 0;
  }
  const bool run = stage_ == S_RUN && !locked && !restart && modules_ok(), acc = accepted();
  const bool all_off = switch_circuits_(run, acc);
  for (int c = 0; c < circuits(); c++) {
    compare_(c);
    add_energy_(c);
    notice_sensors_(c);
    check_reading_(c);
  }
  if (locked) {
    for (int c = 0; c < CH; c++) {
      on_[c] = out.cmd[c] = false;
    }
  }
  if (testing) {
    test_master_();
  }
  test_when_idle_(all_off && run);
  if (check != CK_NONE && check != CK_DONE) {
    check_wiring_(run, acc);
  }
  check_box_();
  // Proof of life. Only this line moves the pin, only from this loop
  if (beating_ && !locked) {
    tick_ = !tick_;
  } else if (testing) {
    tick_ = test_level_;
  }
  out.beat = tick_;
  out.allow = stage_ == S_RUN && beating_ && !locked && !testing;
  light();
  report();
}

// One breath of the RGB LED: half a bell curve, from its top out to 3.1 sigma
static const uint16_t BELL[33] = {4095, 4076, 4019, 3926, 3799, 3642, 3459, 3254, 3033, 2800, 2561,
                                  2321, 2084, 1853, 1632, 1425, 1232, 1055, 895,  753,  627,  517,
                                  423,  342,  274,  218,  172,  134,  103,  79,   60,   45,   34};

void Box::light() {
  bool bad = false;
  for (int f = 0; f < FAULTS; f++) {
    if (f != F_PERMIT) {
      for (bool b : active[f]) {
        bad |= b;
      }
    }
  }
  bool forced = false;
  for (int c = 0; c < circuits(); c++) {
    forced |= mode[c] != M_AUTO;
  }
  // It breathes once in 5 s: 2 s in, 3 s out, resting where the curve is flat. After Avital Pekker's measurements of a
  // MacBook's light. Worked out here and not by a timer or the dimmer's own fade, so the breathing stops when this loop
  // does
  const uint32_t p = now % 5000, x = p < 2000 ? (2000 - p) * 1024 / 2000 : (p - 2000) * 1024 / 3000, i = x / 32,
                 part = x % 32, bell = i > 31 ? BELL[32] : (BELL[i] * (32 - part) + BELL[i + 1] * part) / 32;
  // Never under 2 %
  const uint32_t top = (uint32_t) set[K_RGB] * 4095 / 100;
  const uint16_t v = (uint16_t) top, soft = (uint16_t) (top * (82 + bell * 4013 / 4095) / 4095);
  out.r = out.g = out.b = 0;
  // All well is white, so that the three colours wear evenly
  if (loading || restart) {
    out.r = out.b = v;
  } else if (bad) {
    out.r = now % 500 < 250 ? v : 0;
  } else if (!accepted()) {
    out.b = soft;
  } else {
    out.r = out.g = soft;
    out.b = forced ? 0 : soft;
  }
}

void Box::report() {
  if (!number) {
    if (now - new_at_ > 2000 + (serial[5] * 7u + now / 1000 * 13u) % 2000) {
      new_at_ = now;
      send(ID_NEW | (uint32_t) serial[3] << 16 | (uint32_t) serial[4] << 8 | serial[5], serial, 6);
    }
    return;
  }
  if (!sent_state_ || now - sent_state_ >= 1000) {
    sent_state_ = mark(now);
    uint32_t cmd = 0, closed = 0, modes = 0;
    for (int c = 0; c < circuits(); c++) {
      cmd |= (uint32_t) on_[c] << c;
      closed |= (uint32_t) contactor_on(c) << c;
      modes |= (uint32_t) mode[c] << (2 * c);
    }
    uint8_t s[8];
    put16(s, (int32_t) cmd);
    put16(s + 2, (int32_t) closed);
    put32(s + 4, (int32_t) modes);
    send(ID_SWITCH + number, s);
    uint8_t d[8] = {};
    put16(d, in.rail_mv / 10);
    d[2] = (uint8_t) (in.temp + set[K_TEMP_ADJ]);
    d[3] = ++state_count_;
    d[4] = (uint8_t) ((stage_ == S_RUN) | locked * ST_LOCKED | modules_ok() * ST_MODULES |
                      (check != CK_NONE) * ST_CHECKING | testing * ST_TESTING);
    d[5] = (uint8_t) clampi(fault_count(), 0, 255);
    d[6] = (uint8_t) circuits();
    send(ID_STATE + number, d);
  }
  const int places = circuits() > 4 ? circuits() : 4;
  // A box with more than eight circuits takes twice as long for a round, to keep the bus free
  uint32_t gap = (uint32_t) (set[K_REPORT] * (places > 8 ? 2000 : 1000) / (2 * places));
  if (now - report_at_ >= gap) {  // readings leave one at a time, spread over the second
    report_at_ = now;
    slot_ %= 2 * places;
    const int c = slot_ % places;
    const bool e = slot_ >= places;
    slot_++;
    if (c < circuits()) {
      uint8_t d[8] = {};
      const bool w = watts_ok(c), v = volts_ok(c), a = amps_ok(c);
      if (!e) {
        if (v) {
          put16(d, in.rd[c].dv);
        }
        if (a) {
          put16(d + 2, in.rd[c].ma / 10);
        }
        if (w) {
          put32(d + 4, in.rd[c].dw / 10);
        }
        d[7] = (uint8_t) (w | v << 1 | a << 2);
        send(ID_POWER + 16 * number + c, d);
      } else {
        int32_t s = (int32_t) (sent[c] / 360000000u);
        put32(d, (int32_t) (used[c] / 360000000u));
        put16(d + 4, s);
        d[6] = (uint8_t) (s >> 16);
        d[7] = (uint8_t) (w ? in.rd[c].pf / 10 : 0);
        send(ID_ENERGY + 16 * number + c, d);
      }
    }
  }
  if (now - alarm_at_ >= 60000) {
    alarm_at_ = now;
    for (int f = 0; f < FAULTS; f++) {
      for (int c = 0; c < CH; c++) {
        if (active[f][c]) {
          uint8_t d[8] = {(uint8_t) f, (uint8_t) (FAULT_TEXT[f].ch ? c : 255), 1};
          send(ID_ALARM + number, d);
        }
      }
    }
  }
}
}  // namespace ls

namespace ls {
// Raise it when the list below changes. An older layout reads as lost settings
static constexpr uint8_t LAYOUT = 5;

// Only the circuits this box has, so that a small box writes little
int Box::save(uint8_t *d) const {
  int n = 0;
  auto w16 = [&](int32_t v) {
    put16(d + n, v);
    n += 2;
  };
  auto text = [&](const char *t) {
    for (int i = 0; i < NAME; i++) {
      d[n++] = (uint8_t) t[i];
    }
  };
  auto w64 = [&](uint64_t v) {
    put32(d + n, (int32_t) v);
    put32(d + n + 4, (int32_t) (v >> 32));
    n += 8;
  };
  d[n++] = LAYOUT;
  d[n++] = number;
  for (int32_t v : set) {
    w16(v);
  }
  text(name[CH]);
  for (int c = 0; c < circuits(); c++) {
    for (int32_t v : cset[c]) {
      w16(v);
    }
    text(name[c]);
    w64(used[c]);
    w64(sent[c]);
  }
  return n;
}

bool Box::load(const uint8_t *d, int n) {
  constexpr int HEAD = 2 + 2 * BOX_KEYS + NAME, EACH = 2 * CIRC_KEYS + NAME + 16;
  if (n < HEAD || d[0] != LAYOUT || d[1] > BOXES) {
    return false;
  }
  const int count = get16(d + 2 + 2 * K_CIRCUITS);
  if (count < 0 || count > CH || n != HEAD + count * EACH) {
    return false;
  }
  int i = 2;
  auto r16 = [&]() {
    int32_t v = get16(d + i);
    i += 2;
    return v;
  };
  auto text = [&](char *t) {
    for (int k = 0; k < NAME; k++) {
      t[k] = (char) d[i++];
    }
    t[NAME] = 0;
  };
  auto r64 = [&]() {
    const uint64_t v = (uint64_t) (uint32_t) get32(d + i + 4) << 32 | (uint32_t) get32(d + i);
    i += 8;
    return v;
  };
  number = d[1];
  for (int k = 0; k < BOX_KEYS; k++) {
    set[k] = clampi(r16(), BOX_DEF[k].lo, BOX_DEF[k].hi);
  }
  text(name[CH]);
  for (int c = 0; c < count; c++) {
    for (int k = 0; k < CIRC_KEYS; k++) {
      cset[c][k] = clampi(r16(), CIRC_DEF[k].lo, CIRC_DEF[k].hi);
    }
    text(name[c]);
    used[c] = r64();
    sent[c] = r64();
  }
  return true;
}
}  // namespace ls
