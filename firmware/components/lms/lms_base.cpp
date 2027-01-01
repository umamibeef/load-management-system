#include "lms_base.h"
#include "lms_box.h"

namespace ls {
static bool same6(const uint8_t *a, const uint8_t *b) {
  for (int i = 0; i < 6; i++) {
    if (a[i] != b[i]) {
      return false;
    }
  }
  return true;
}

static void fresh(Unit &u, int n) {
  u = Unit();
  for (int c = 0; c < CH; c++) {
    copy(u.name[c], Txt().s(tr("Circuit ")).d(c).b, NAME);
    u.priority[c] = (uint8_t) (n * CH + c);
  }
  copy(u.name[CH], Txt().s(tr("Box ")).d(n + 1).b, NAME);
}

void Base::defaults() {
  for (int i = 0; i < BOXES; i++) {
    fresh(box[i], i);
  }
}

void Base::permit_() {
  ++count_;
  const int left = wait_left();
  for (int n = 0; n < BOXES; n++) {
    const uint32_t p = (uint32_t) (permits >> (CH * n)) & 0xFFFF;
    Frame f;
    f.id = ID_PERMIT + n + 1;
    f.n = 5;
    f.d[0] = count_;
    f.d[1] = (uint8_t) ((shed ? FL_SIGNAL : left ? FL_WAITING : 0) | (box[n].known && box[n].accepted ? FL_ACCEPT : 0));
    f.d[2] = (uint8_t) clampi(left, 0, 255);
    put16(f.d + 3, (int32_t) p);
    tx.push(f);
  }
  sent_at_ = now;
}

void Base::number_(int n) {
  Frame f;
  f.id = ID_NUMBER;
  f.n = 7;
  for (int i = 0; i < 6; i++) {
    f.d[i] = box[n].serial[i];
  }
  f.d[6] = (uint8_t) (n + 1);
  tx.push(f);
}

void Base::name_(int n, int w) {
  const char *s = box[n].name[w];
  int l = len(s);
  for (int p = 0; p < 3; p++) {
    Frame f;
    f.id = ID_NAME + n + 1;
    f.n = 8;
    f.d[0] = name_code(w, p);
    for (int i = 0; i < 7; i++) {
      f.d[i + 1] = p * 7 + i < l ? (uint8_t) s[p * 7 + i] : 0;
    }
    tx.push(f);
  }
}

void Base::request(int n, Req q, uint8_t a, uint8_t b, int32_t v) {
  if (n < 1 || n > BOXES) {
    return;
  }
  Frame f;
  f.id = ID_REQUEST + n;
  f.n = 8;
  f.d[0] = q;
  f.d[1] = a;
  f.d[2] = b;
  put32(f.d + 4, v);
  tx.push(f);
}

bool Base::accept(int n) {
  if (n < 1 || n > BOXES || !box[n - 1].known) {
    return false;
  }
  box[n - 1].accepted = dirty = true;
  event_(n, EV_ACCEPTED, 0, true);
  permit_();
  return true;
}

void Base::forget(int n) {
  if (n < 1 || n > BOXES || !box[n - 1].known) {
    return;
  }
  request(n, RQ_FORGET);
  fresh(box[n - 1], n - 1);
  take_box_(n - 1);
  dirty = true;
  permit_();
}

bool Base::replace(int n) {
  if (n < 1 || n > BOXES || !has_waiting) {
    return false;
  }
  Unit &u = box[n - 1];
  for (int i = 0; i < 6; i++) {
    u.serial[i] = waiting[i];
  }
  u.known = u.accepted = true;
  u.online = false;
  u.test_day = day;
  take_box_(n - 1);
  has_waiting = false;
  dirty = true;
  number_(n - 1);
  event_(n, EV_ACCEPTED, 0, true);
  return true;
}

bool Base::add() {  // the box that waits gets a free number of its own
  if (!has_waiting) {
    return false;
  }
  for (int n = 0; n < BOXES; n++) {
    if (!box[n].known) {
      fresh(box[n], n);
      for (int i = 0; i < 6; i++) {
        box[n].serial[i] = waiting[i];
      }
      box[n].known = true;
      box[n].test_day = day;
      has_waiting = false;
      dirty = true;
      number_(n);
      return true;
    }
  }
  return false;
}

void Base::rename(int n, int w, const char *s) {
  if (n < 1 || n > BOXES || w < 0 || w > CH || !s[0]) {
    return;
  }
  char fit[NAME + 1];
  clean_name(fit, s, NAME);
  s = fit;
  if (!same(box[n - 1].name[w], s)) {
    copy(box[n - 1].name[w], s, NAME);
    dirty = true;
  }
  name_(n - 1, w);
}

// A box without a number says its serial number
void Base::hear_new_(const Frame &f) {
  if (f.id < ID_NEW || f.n != 6) {
    return;
  }
  int free = -1, gone = 0;
  for (int n = 0; n < BOXES; n++) {
    if (box[n].known && same6(box[n].serial, f.d)) {
      number_(n);
      return;
    }
    if (!box[n].known && free < 0) {
      free = n;
    }
    gone += box[n].known && !box[n].online;
  }
  // Could be a replacement: a person decides
  if (free < 0 || gone) {
    for (int i = 0; i < 6; i++) {
      waiting[i] = f.d[i];
    }
    if (!has_waiting) {
      event_(0, EV_NEW_BOX, 0, true);
    }
    has_waiting = true;
    waiting_at_ = now;
    return;
  }
  fresh(box[free], free);
  for (int i = 0; i < 6; i++) {
    box[free].serial[i] = f.d[i];
  }
  box[free].known = true;
  box[free].test_day = day;
  dirty = true;
  number_(free);
  event_(free + 1, EV_NEW_BOX, 0, true);
}

void Base::hear_meter_(const Frame &f) {
  int b = (int) (f.id >> 4 & 15) - 1, c = (int) (f.id & 15);
  if (b < 0 || b >= BOXES || c >= CH || f.n != 8) {
    return;
  }
  auto &m = box[b].m[c];
  if ((f.id & 0x700) == ID_POWER) {
    m.ok = f.d[7] & 1;
    m.has_v = f.d[7] & 2;
    m.has_a = f.d[7] & 4;
    m.dv = (uint16_t) get16(f.d);
    m.ca = (uint16_t) get16(f.d + 2);
    m.w = (int32_t) ((uint32_t) (f.d[4] | f.d[5] << 8 | f.d[6] << 16) << 8) >> 8;
    m.at = now;
  } else {
    m.used = (uint32_t) get32(f.d);
    m.sent = (uint32_t) (f.d[4] | f.d[5] << 8 | f.d[6] << 16);
    m.pf = (int8_t) f.d[7];
  }
}

void Base::hear_state_(int n, const Frame &f) {
  Unit &u = box[n];
  u.at = now;
  if (!u.online) {
    u.online = true;
    u.back = now;
    event_(n + 1, EV_ONLINE, 0, true);
    u.say = 0;
  }
  if (u.status & ST_TESTING && !(f.d[4] & ST_TESTING)) {
    event_(n + 1, EV_TEST, 0, !(f.d[4] & ST_LOCKED));
    if (!(f.d[4] & ST_LOCKED)) {
      u.test_day = day;
    }
  }
  u.volts10 = (uint16_t) get16(f.d);
  u.temp = (int8_t) f.d[2];
  u.status = f.d[4];
  u.faults = f.d[5];
  u.circuits = (uint8_t) clampi(f.d[6], 0, CH);
}

void Base::hear_switch_(int n, const Frame &f) {
  Unit &u = box[n];
  const uint16_t on = (uint16_t) get16(f.d + 2);
  const uint32_t modes = (uint32_t) get32(f.d + 4);
  for (int c = 0; c < CH; c++) {
    if ((u.on ^ on) >> c & 1) {
      event_(n + 1, EV_SWITCH, c, on >> c & 1);
    }
    if ((u.modes ^ modes) >> (2 * c) & 3) {
      event_(n + 1, EV_MODE, c, (modes >> (2 * c) & 3) != M_AUTO);
    }
  }
  const uint16_t cmd = (uint16_t) get16(f.d);
  // Off by itself: a power dip, a lost cable or a test. It lines up again, so that boxes do not return together
  for (int c = 0; c < CH; c++) {
    if (u.cmd >> c & 1 && !(cmd >> c & 1) && (modes >> (2 * c) & 3) == M_AUTO && permits >> (CH * n + c) & 1) {
      permits &= ~(1ull << (CH * n + c));
      u.back = now;
      change_ = true;
    }
  }
  u.cmd = cmd;
  u.on = on;
  for (int c = 0; c < CH; c++) {
    if (!((on & ~cmd) >> c & 1)) {
      u.stray_at[c] = 0;
    } else if (!u.stray_at[c]) {
      u.stray_at[c] = now ? now : 1;
    }
  }
  u.modes = modes;
}

// A name comes in three parts
void Base::hear_name_(int n, const Frame &f) {
  Unit &u = box[n];
  const int w = name_which(f.d[0]), p = f.d[0] & 7;
  if (p > 2) {
    return;
  }
  for (int i = 0; i < 7; i++) {
    part_[n][w][p * 7 + i] = (char) f.d[i + 1];
  }
  if (p == 2) {
    part_[n][w][NAME] = 0;
    copy(u.name[w], part_[n][w], NAME);
    dirty = true;
  }
}

void Base::receive(const Frame &f) {
  if (f.ext) {
    hear_new_(f);
    return;
  }
  int n = (int) (f.id & 15) - 1, g = (int) (f.id & 0x780);
  if ((f.id & 0x700) == ID_POWER || (f.id & 0x700) == ID_ENERGY) {
    hear_meter_(f);
    return;
  }
  if (n < 0 || n >= BOXES || !box[n].known) {
    return;
  }
  if (g == ID_STATE && f.n == 8) {
    hear_state_(n, f);
  } else if (g == ID_SWITCH && f.n == 8) {
    hear_switch_(n, f);
  } else if (g == ID_ALARM && f.n == 8) {
    event_(n + 1, f.d[0], f.d[1], f.d[2]);
  } else if (g == ID_ANSWER && f.n == 8) {
    answer = {(uint8_t) (n + 1), f.d[1], f.d[2], f.d[3], get32(f.d + 4), true};
  } else if (g == ID_NAME_EDIT && f.n == 8) {
    hear_name_(n, f);
  }
}

// Opening counts after 20 ms, closing only after the whole wait without a break
void Base::read_signal_() {
  if (contact != raw_) {
    raw_ = contact;
    raw_at_ = now;
  }
  if (now - raw_at_ >= 20 && raw_ != closed_) {
    closed_ = raw_;
    closed_at_ = now;
    change_ = true;
    event_(0, closed_ ? EV_CLEAR : EV_SHED, 0, closed_);
    // Everything goes off first. What fits under the limit comes back after the wait
    for (int n = 0; n < BOXES && !closed_; n++) {
      permits &= ~((uint64_t) box[n].follow << (CH * n));
    }
  }
  shed = !closed_;
}

int32_t Base::counted() const {
  int32_t sum = 0;
  for (int i = 0; i < BOXES * CH; i++) {
    const Unit &u = box[i / CH];
    sum += u.online && u.on >> (i % CH) & 1 ? u.size[i % CH] : 0;
  }
  return sum;
}

int32_t Base::counted_leg(int leg) const {
  Load l;
  for (int i = 0; i < BOXES * CH; i++) {
    if (box[i / CH].online && box[i / CH].on >> (i % CH) & 1) {
      l.add(box[i / CH], i % CH);
    }
  }
  return (l.sum[leg] + 1) / 2;
}

void Base::Load::add(const Unit &u, int c) {
  const int32_t s = u.size[c], m = u.start[c] > s ? u.start[c] - s : 0;
  const int32_t part[3] = {1, u.leg[c] == LEG_2 ? 0 : u.leg[c] == LEG_BOTH ? 1 : 2, u.leg[c] == LEG_1 ? 0 : u.leg[c] == LEG_BOTH ? 1 : 2};
  for (int k = 0; k < 3; k++) {
    sum[k] += part[k] * s;
    more[k] = part[k] * m > more[k] ? part[k] * m : more[k];
  }
}

// Under the limits all together and on each leg, also while the largest motor starts: a thermostat can start it at any time
bool Base::fits_(const Load &l) const {
  const int32_t peak = start_limit > limit ? start_limit : limit, leg = leg_limit ? 2 * leg_limit : limit,
                leg_peak = (int32_t) ((int64_t) leg * peak / limit);
  return l.sum[0] <= limit && l.sum[0] + l.more[0] <= peak && l.sum[1] <= leg && l.sum[2] <= leg &&
         l.sum[1] + l.more[1] <= leg_peak && l.sum[2] + l.more[2] <= leg_peak;
}

// Which circuits may be on together in an outage: by priority, as long as they fit under the limits. A smaller one
// further down may still fit where a larger one does not
uint64_t Base::choose_() const {
  if (!limit) {
    return 0;
  }
  uint64_t todo = 0, yes = 0;
  Load sum;
  for (int i = 0; i < BOXES * CH; i++) {
    const Unit &u = box[i / CH];
    const int c = i % CH, m = u.modes >> (2 * c) & 3;
    if (u.accepted && u.stray(c, now)) {  // also counts while its box is silent: nothing has opened it
      if (!u.size[c]) {
        return 0;
      }
      sum.add(u, c);
      continue;
    }
    if (!u.accepted || !u.online || c >= u.circuits || m == M_OFF) {
      continue;
    }
    if (m == M_ON && !u.size[c]) {
      return 0;  // forced on by a person, and nobody said how large it is: no room for others
    }
    if (m == M_ON || !(u.follow >> c & 1)) {
      sum.add(u, c);  // on whatever happens
    } else if (u.size[c]) {
      todo |= 1ull << i;
    }
  }
  while (todo) {
    int best = -1;
    for (int i = 0; i < BOXES * CH; i++) {
      if (todo >> i & 1 && (best < 0 || box[i / CH].priority[i % CH] < box[best / CH].priority[best % CH])) {
        best = i;
      }
    }
    todo &= ~(1ull << best);
    Load with = sum;
    with.add(box[best / CH], best % CH);
    if (fits_(with)) {
      sum = with;
      yes |= 1ull << best;
    }
  }
  return yes;
}

// During an outage, and until the wait after it is over: whatever no longer fits loses its permit at once
void Base::make_room_() {
  if (!shed && !wait_left()) {
    return;
  }
  room_ = choose_();
  for (int i = 0; i < BOXES * CH; i++) {
    const int n = i / CH, c = i % CH;
    if (box[n].follow >> c & 1 && permits >> i & 1 && !(room_ >> i & 1)) {
      permits &= ~(1ull << i);
      change_ = true;
      if ((box[n].modes >> (2 * c) & 3) == M_AUTO) {
        event_(n + 1, EV_ROOM, c, false);
      }
    }
  }
}

void Base::hear_house(int32_t watts, int charge) {
  house_ok_ = true;
  house_w_ = watts;
  charge_ = charge;
  house_at_ = now;
  over_ = house_limit && watts > house_limit * 100 ? over_ + 1 : 0;
  if (over_) {
    over_at_ = now;
  }
}

// Whether the inverter's readings let a circuit come back in an outage. Without readings, they have no say
bool Base::house_allows_(int n, int c) const {
  return !low_ && !held_ &&
         !(house_limit && house_known() && house_w_ + box[n].size[c] * 100 > house_limit * 100);
}

// In an outage the inverter carries the whole house, so its power shows what the sizes cannot. This only takes permits
// away. A circuit that a person has forced on stays on
void Base::watch_house_() {
  if (!shed) {
    held_ = low_ = false;
    over_ = 0;
    return;
  }
  if (!reserve) {
    low_ = false;
  } else if (house_known() && charge_ >= 0) {  // without readings, it stays as it was
    const bool was = low_;
    low_ = charge_ < reserve || (low_ && charge_ < clampi(reserve + 10, 0, 100));
    if (low_ != was) {
      event_(0, EV_LOW, 0, low_);
    }
  }
  if (held_ && now - over_at_ >= HOLD) {
    held_ = false;
  }
  // Two readings in a row, then one circuit at a time, with time in between to see what it did
  const bool over = over_ >= 2 && house_known() && now - cut_at_ >= 6000;
  int worst = -1, rank = -1;
  for (int i = 0; i < BOXES * CH; i++) {
    const Unit &u = box[i / CH];
    const int c = i % CH;
    if (!(permits >> i & 1) || !(u.follow >> c & 1) || (u.modes >> (2 * c) & 3) != M_AUTO) {
      continue;
    }
    if (low_) {
      permits &= ~(1ull << i);
      change_ = true;
      continue;
    }
    // One that its meter shows to be idle comes last: turning it off would not help now
    const Unit::Meter &m = u.m[c];
    const int r = u.priority[c] + (m.ok && m.has_v && m.has_a && m.w < 100 ? 0 : 256);
    if (over && r > rank) {
      rank = r;
      worst = i;
    }
  }
  if (worst >= 0 && !low_) {
    permits &= ~(1ull << worst);
    held_ = true;
    cut_at_ = now;
    over_ = 0;
    change_ = true;
    event_(worst / CH + 1, EV_HOUSE, worst % CH, false);
  }
}

// Its circuits lose their permits, so they also come back one at a time
void Base::drop_silent_() {
  for (int n = 0; n < BOXES; n++) {
    if (box[n].online && now - box[n].at > 5000) {
      box[n].online = false;
      take_box_(n);
      event_(n + 1, EV_OFFLINE, 0, false);
      change_ = true;
    }
  }
}

// Circuits return one at a time, by priority. In an outage only those that fit. A box that was away rests its circuits for
// 30 seconds, so permits given sooner would let them return in the wrong order
void Base::return_one_() {
  const bool settled = now - closed_at_ >= (uint32_t) wait_s * 1000, outage = shed || wait_left();
  if (settled && (!shed || limit)) {
    ready_ = true;
  }
  if (now - step_at_ >= (uint32_t) stagger_s * 1000 && ready_) {
    int best = -1, rank = 999;
    for (int n = 0; n < BOXES; n++) {
      for (int c = 0; c < CH; c++) {
        const Unit &u = box[n];
        const int i = CH * n + c;
        if (permits >> i & 1 || !u.accepted || !u.online || now - u.back < 30000 || c >= u.circuits ||
            (u.follow >> c & 1 && outage && !(shed && settled && room_ >> i & 1 && house_allows_(n, c)))) {
          continue;
        }
        if (u.priority[c] < rank) {
          rank = u.priority[c];
          best = i;
        }
      }
    }
    if (best >= 0) {
      permits |= 1ull << best;
      step_at_ = now;
      change_ = true;
      event_(best / CH + 1, EV_RESTORED, best % CH, true);
    }
  }
}

// One name every 2 s in turn, so a box that missed one gets it
void Base::repeat_name_() {
  // A box that has just come back hears all of its names, one every 50 ms
  if (now - say_at_ >= 50) {
    for (int n = 0; n < BOXES; n++) {
      Unit &u = box[n];
      if (u.online && u.say <= CH) {
        if (u.say < CH && u.say >= u.circuits) {
          u.say = CH;
        }
        name_(n, u.say++);
        say_at_ = now;
        break;
      }
    }
  }
  if (now - name_at_ >= 2000) {
    name_at_ = now;
    int n = name_i_ / (CH + 1), w = name_i_ % (CH + 1);
    // Straight past the circuits a box does not have, and past boxes that are not there
    do {
      name_i_ = (name_i_ + 1) % (BOXES * (CH + 1));
    } while (name_i_ % (CH + 1) != CH && name_i_ % (CH + 1) >= box[name_i_ / (CH + 1)].circuits);
    if (box[n].online && (w == CH || w < box[n].circuits)) {
      name_(n, w);
    }
  }
}

// Once a month, one box at a time, at the chosen hour
void Base::test_monthly_() {
  if (now - test_at_ >= 300000 && (hour < 0 || hour == test_hour)) {
    for (int n = 0; n < BOXES; n++) {
      if (box[n].online && box[n].accepted && box[n].circuits && day - box[n].test_day >= 30) {
        test_at_ = now;
        request(n + 1, RQ_TEST);
        break;
      }
    }
  }
}

void Base::tick(uint32_t ms) {
  now = ms;
  if (!started_) {
    started_ = true;
    raw_at_ = closed_at_ = step_at_ = test_at_ = now;
    event_(0, EV_START, 0, true);
  }
  read_signal_();
  drop_silent_();
  make_room_();
  watch_house_();
  return_one_();
  if (change_ || now - sent_at_ >= 1000) {
    permit_();
    change_ = false;
  }
  if (has_waiting && now - waiting_at_ > 15000) {
    has_waiting = false;
  }
  repeat_name_();
  test_monthly_();
}

int Base::save(uint8_t *d) const {
  int n = 0;
  d[n++] = 5;
  d[n++] = (uint8_t) test_hour;
  put16(d + n, wait_s);
  put16(d + n + 2, stagger_s);
  put16(d + n + 4, limit);
  put16(d + n + 6, leg_limit);
  put16(d + n + 8, start_limit);
  put16(d + n + 10, house_limit);
  put16(d + n + 12, reserve);
  n += 14;
  for (auto &u : box) {
    for (uint8_t s : u.serial) {
      d[n++] = s;
    }
    d[n++] = (uint8_t) (u.known | u.accepted << 1);
    put16(d + n, u.follow);
    n += 2;
    for (int c = 0; c < CH; c++) {
      d[n + c] = u.priority[c];
      d[n + CH + c] = u.size[c];
      d[n + 2 * CH + c] = u.leg[c];
      put16(d + n + 3 * CH + 2 * c, u.start[c]);
    }
    n += 5 * CH;
    put32(d + n, (int32_t) u.test_day);
    n += 4;
    for (auto &t : u.name) {
      for (int i = 0; i < NAME; i++) {
        d[n++] = (uint8_t) t[i];
      }
    }
  }
  return n;
}

bool Base::load(const uint8_t *d, int len_) {
  if (len_ != SAVE_MAX || d[0] != 5) {
    return false;
  }
  int n = 16;
  test_hour = clampi(d[1], 0, 23);
  wait_s = clampi(get16(d + 2), 60, 600);
  stagger_s = clampi(get16(d + 4), 5, 60);
  limit = clampi(get16(d + 6), 0, 500);
  leg_limit = clampi(get16(d + 8), 0, 500);
  start_limit = clampi(get16(d + 10), 0, 1000);
  house_limit = clampi(get16(d + 12), 0, 500);
  reserve = clampi(get16(d + 14), 0, 90);
  for (auto &u : box) {
    for (uint8_t &s : u.serial) {
      s = d[n++];
    }
    u.known = d[n] & 1;
    u.accepted = d[n++] >> 1 & 1;
    u.follow = (uint16_t) get16(d + n);
    n += 2;
    for (int c = 0; c < CH; c++) {
      u.priority[c] = d[n + c];
      u.size[c] = d[n + CH + c];
      u.leg[c] = d[n + 2 * CH + c] & 3;
      u.start[c] = (uint16_t) get16(d + n + 3 * CH + 2 * c);
    }
    n += 5 * CH;
    u.test_day = (uint32_t) get32(d + n);
    n += 4;
    for (auto &t : u.name) {
      for (int i = 0; i < NAME; i++) {
        t[i] = (char) d[n++];
      }
      t[NAME] = 0;
    }
  }
  return true;
}

bool event_has_circuit(const Event &e) {
  return e.ch < CH && (e.code < FAULTS || e.code == EV_SWITCH || e.code == EV_MODE || e.code == EV_RESTORED || e.code == EV_ROOM || e.code == EV_HOUSE);
}

int event_text(const Event &e, char *out, int n) {
  static const char *const T[] = {"Shed signal: circuits off",
                                  "Shed signal clear",
                                  "Circuit may turn on",
                                  "Box answers",
                                  "Box does not answer",
                                  "New box",
                                  "Box accepted",
                                  "Base unit started",
                                  "Contactor",
                                  "Mode",
                                  "Master switch test",
                                  "Off to make room",
                                  "Off, the inverter is over its limit",
                                  "House battery"};
  Txt t;
  if (e.code < FAULTS) {
    t.s(tr(FAULT_TEXT[e.code].full)).s(e.on ? "" : tr(": over"));
  } else if (e.code < EV_SHED || e.code > EV_LOW) {
    t.s(tr("Unknown event ")).d(e.code);
  } else {
    t.s(tr(T[e.code - EV_SHED]))
        .s(tr(e.code == EV_SWITCH ? (e.on ? " on" : " off")
           : e.code == EV_MODE ? (e.on ? ": forced" : ": automatic")
           : e.code == EV_LOW  ? (e.on ? " low: circuits off" : " has charge again")
           : e.code == EV_TEST ? (e.on ? ": passed" : ": FAILED")
                               : ""));
  }
  copy(out, t.b, n - 1);
  return len(out);
}

int day_text(uint32_t day, char *out, int n) {
  Txt t;
  auto two = [&](uint32_t v) {
    t.c((char) ('0' + v / 10 % 10)).c((char) ('0' + v % 10));
  };
  if (day < 10000) {
    t.s(tr("day ")).d((int32_t) day);
  } else {
    uint32_t z = day + 719468, era = z / 146097, d = z % 146097, y = (d - d / 1460 + d / 36524 - d / 146096) / 365,
             k = d - (365 * y + y / 4 - y / 100), m = (5 * k + 2) / 153;
    t.d((int32_t) (y + era * 400 + (m >= 10))).c('-');
    two(m < 10 ? m + 3 : m - 9);
    t.c('-');
    two(k - (153 * m + 2) / 5 + 1);
  }
  copy(out, t.b, n - 1);
  return len(out);
}

bool Editor::find(const char *utf, bool &ob, int &k) {
  char name[NAME + 1];
  clean_name(name, utf, NAME);
  for (int i = 0; i < BOX_KEYS; i++) {
    if (same(tr(BOX_DEF[i].name), name)) {
      ob = true;
      k = i;
      return true;
    }
  }
  for (int i = 0; i < CIRC_KEYS; i++) {
    if (same(tr(CIRC_DEF[i].name), name)) {
      ob = false;
      k = i;
      return true;
    }
  }
  return false;
}

bool Editor::parse(const Def &d, const char *utf, int32_t &v) {
  char clean[NAME + 1];
  clean_name(clean, utf, NAME);
  for (char &c : clean) {
    c = c == ',' || c == '.' ? point : c;  // either one will do
  }
  const char *s = clean;
  while (*s == ' ') {
    s++;
  }
  int n = len(s);
  while (n && s[n - 1] == ' ') {
    n--;
  }
  auto is = [&](const char *t, int l) {
    for (int i = 0; i < l; i++) {
      char a = s[i], b = t[i];
      if (a >= 'A' && a <= 'Z') {
        a += 32;
      }
      if (b >= 'A' && b <= 'Z') {
        b += 32;
      }
      if (a != b) {
        return false;
      }
    }
    return l == n;
  };
  for (int32_t x = d.lo; x <= d.hi; x += d.step) {
    const Txt t = show_value(d, x);
    if (is(t.b, t.n)) {
      v = x;
      return true;
    }
    if (d.fmt == F_YESNO || d.fmt == F_SHOW || d.fmt == F_CYCLE || d.fmt == F_LANG || d.fmt == F_MODE) {
      continue;
    }
    const Txt u = Txt().d(x, d.fmt == F_TENTH);
    if (is(u.b, u.n) || (d.fmt == F_TENTH && x % 10 == 0 && is(u.b, u.n - 2))) {
      v = x;
      return true;
    }
  }
  return false;
}

void Editor::choose(int b, int c, const char *name, Base &base) {
  box = clampi(b, 1, BOXES);
  circuit = clampi(c, 0, CH - 1);
  find(name, of_box, key);
  known = refused = sending = false;
  base.request(box, RQ_GET, (uint8_t) key, of_box ? 255 : (uint8_t) circuit);
}

bool Editor::set(const char *s, Base &base) {
  int32_t v;
  if (!parse(def(), s, v)) {
    refused = true;
    return false;
  }
  refused = false;
  sending = true;
  base.request(box, RQ_SET, (uint8_t) key, of_box ? 255 : (uint8_t) circuit, v);
  return true;
}

void Editor::heard(uint8_t b, uint8_t k, uint8_t ch, bool ok, int32_t v) {
  if (b != box || k != key || (of_box ? ch < CH : ch != circuit)) {
    return;
  }
  sending = false;
  refused = !ok;
  if (ok) {
    value = v;
    known = true;
  }
}

int Editor::text(char *out, int n) const {
  const Def &d = def();
  int k = 0;
  auto add = [&](const char *t) {
    while (*t && k < n - 1) {
      out[k++] = *t++;
    }
    out[k] = 0;
  };
  if (refused) {
    add(tr("Not accepted. "));
  } else if (sending) {
    add(tr("Sending. "));
  }
  add(known ? show_value(d, value).b : tr("waiting for the box"));
  add("   (");
  if (d.fmt == F_YESNO) {
    add(tr("yes or no"));
  } else if (d.fmt == F_SHOW) {
    add(tr("watts, amps, volts or W then A"));
  } else if (d.fmt == F_CYCLE) {
    add(tr("nothing, total, graph or both"));
  } else if (d.fmt == F_LANG) {
    add(tr("English or French"));
  } else if (d.fmt == F_MODE) {
    add(tr("auto or off"));
  } else {
    add(show_value(d, d.lo).b);
    add(tr(d.fmt == F_VOLT ? " or " : " to "));
    add(show_value(d, d.hi).b);
    if (d.step > 1 && d.fmt != F_VOLT) {
      add(tr(", in steps of "));
      add(Txt().d(d.step, d.fmt == F_TENTH).b);
    }
  }
  add(")");
  return k;
}
}  // namespace ls
