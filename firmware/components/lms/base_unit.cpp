#include "base_unit.h"
#ifdef USE_LMS_BASE
#include <cmath>
#include <cstring>
#include "esphome/core/application.h"
#include "lms_box.h"

namespace esphome::lms {
static const char *const TAG = "lms";

void BaseUnit::setup() {
  mutex_ = xSemaphoreCreateMutex();
  gpio_config_t i = {};
  i.pin_bit_mask = 1ull << shed_;
  i.mode = GPIO_MODE_INPUT;
  i.pull_up_en = GPIO_PULLUP_ENABLE;
  gpio_config(&i);
  static uint8_t d[Saved::BODY];
  if (flash_.find("settings") && store_.begin(&flash_, flash_.size())) {
    int n = store_.load(d);
    if (n < 0 || !base_.load(d, n)) {
      ESP_LOGE(TAG, "Settings were lost: accept and name the boxes again");
    }
  }
  if (log_flash_.find("history")) {
    log_.begin(&log_flash_, log_flash_.size());
  }
  can_.begin(tx_, rx_);
  start_task(this);
}

void BaseUnit::control() {  // the loop that reads the shed signal is the one that builds the permits
  if (xSemaphoreTake(mutex_, pdMS_TO_TICKS(20)) != pdTRUE) {
    return;
  }
  // Low = contact closed
  const uint32_t now = now_ms();
  base_.contact = !gpio_get_level((gpio_num_t) shed_);
  if (!clock_) {
    base_.day = now / 86400000u;
  }
  can_.service();
  ls::Frame f;
  for (int i = 0; i < 8 && can_.receive(f); i++) {
    base_.receive(f);
  }
  base_.tick(now);
  for (int i = 0; i < 2 && base_.tx.pop(f); i++) {
    can_.send(f);
  }
  xSemaphoreGive(mutex_);
}

void BaseUnit::record_(uint8_t kind, const uint8_t *d, int n) {
  uint8_t b[52] = {kind};
  ls::put32(b + 1, (int32_t) (base_.day * 24 + (base_.hour < 0 ? now_ms() / 3600000 % 24 : base_.hour)));
  memcpy(b + 5, d, n);
  if (log_flash_.size() && !log_.add(b, n + 5)) {
    log_.make_room();
    log_.add(b, n + 5);
  }
}

// From the main loop, never from the one that reads the shed signal: a network that hangs cannot delay a shed
void BaseUnit::read_inverter_() {
  uint32_t ip;
  int port;
  {
    Lock l(mutex_);
    ip = base_.inverter_ip;
    port = base_.inverter_port;
    link_.inverter.want_charge = base_.reserve > 0;
  }
  const uint32_t now = now_ms();
  link_.step(now, ip, port);
  if (link_.inverter.readings != readings_) {
    readings_ = link_.inverter.readings;
    read_at_ = now;
    Lock l(mutex_);
    base_.hear_house(link_.inverter.watts, link_.inverter.charge);
  }
}

void BaseUnit::loop() {
  read_inverter_();
  static uint8_t d[ls::Base::SAVE_MAX];
  int n = 0;
  ls::Event e;
  bool any;
  decltype(base_.answer) a;
  {
    Lock l(mutex_);
    a = base_.answer;
    base_.answer.fresh = false;
    any = base_.events.pop(e);
    if (base_.dirty) {
      n = base_.save(d);
      base_.dirty = false;
    }
  }
  if (a.fresh) {
    edit_.heard(a.box, a.key, a.ch, a.ok, a.value);
  }
  if (a.fresh) {
    last_ = "Box " + std::to_string(a.box) + ", setting " + std::to_string(a.key) +
            (a.ok ? " is " + std::to_string(a.value) : ": refused");
    ESP_LOGI(TAG, "%s", last_.c_str());
  }
  if (any) {
    uint8_t b[4] = {e.box, e.code, e.ch, e.on};
    record_(1, b, 4);
    last_ = describe_(e);
    ESP_LOGI(TAG, "%s", last_.c_str());
  }
  if (n && flash_.size() && !store_.add(d, n)) {
    while (store_.free() < 32 && store_.make_room()) {
      App.feed_wdt();
    }
    if (!store_.add(d, n)) {
      ESP_LOGE(TAG, "Cannot save the settings");
    }
  }
  if (hist_k_) {
    history_step_();
  }
  if (!asked_ && now_ms() > 5000) {
    asked_ = true;
    edit_ask_();
    history_open(0);
  }
  pages_.step(log_, 100);
  const uint32_t now = now_ms();
  // Energy, once an hour, 10 Wh steps, eight circuits to a record. Those without a circuit in use are left out
  if (now - hour_ >= 3600000) {
    hour_ = now;
    uint8_t b[36];
    for (int part = 0; part < ls::BOXES * ls::CH / 8; part++) {
      b[0] = (uint8_t) part;
      int32_t any_used = 0;
      {
        Lock l(mutex_);
        for (int i = 0; i < 8; i++) {
          const int at = part * 8 + i;
          const auto &m = base_.box[at / ls::CH].m[at % ls::CH];
          const int32_t v = (int32_t) (m.used - m.sent);
          any_used |= v;
          ls::put32(b + 1 + 4 * i, v);
        }
      }
      if (any_used || !part) {
        record_(2, b, 33);
      }
    }
  }
}

std::string BaseUnit::describe_(const ls::Event &e) {
  char t[48];
  ls::event_text(e, t, sizeof(t));
  return !e.box ? t : name(e.box, ls::CH) + (ls::event_has_circuit(e) ? ", " + name(e.box, e.ch) : "") + ": " + t;
}

void BaseUnit::print_history(int days) {
  hist_from_ = base_.day > (uint32_t) days ? (base_.day - (uint32_t) days) * 24 : 0;
  hist_start_ = log_.last;
  hist_k_ = log_.last < 0 ? 0 : 1;
  ESP_LOGI(TAG, log_.last < 0 ? "No history yet" : "History, oldest first");
}

void BaseUnit::history_step_() {  // a few places at a time and one line at most, so nothing waits for it
  static uint8_t raw[64];
  const int32_t places = (int32_t) (log_flash_.size() / 64);
  for (int i = 0; i < 100 && hist_k_; i++) {
    if (hist_k_ > places) {
      hist_k_ = 0;
      ESP_LOGI(TAG, "End of the history");
      return;
    }
    if (log_.read((hist_start_ + hist_k_++) % places, raw) < 9) {
      continue;
    }
    const uint8_t *b = raw + 8;
    if ((uint32_t) ls::get32(b + 1) < hist_from_) {
      continue;
    }
    const std::string t = record_text_(b);
    if (!t.empty()) {
      ESP_LOGI(TAG, "%s", t.c_str());
      return;
    }
  }
}

std::string BaseUnit::record_text_(const uint8_t *b) {
  const uint32_t h = (uint32_t) ls::get32(b + 1);
  char day[16], t[40];
  ls::day_text(h / 24, day, sizeof(day));
  snprintf(t, sizeof(t), "%s %02u h  ", day, (unsigned) (h % 24));
  if (b[0] == 1) {
    return t + describe_({b[5], b[6], b[7], b[8]});
  }
  std::string e;
  for (int j = 0; j < 8; j++) {
    const int32_t v = ls::get32(b + 6 + 4 * j);
    if (v) {
      char k[24];
      snprintf(k, sizeof(k), " %.2f kWh", v / 100.0f);
      const int at = b[5] * 8 + j, box = at / ls::CH + 1;
      e += (e.empty() ? "" : "; ") + name(box, ls::CH) + ", " + name(box, at % ls::CH) + k;
    }
  }
  return e.empty() ? e : t + ("Energy so far: " + e);
}

// ---- the page's settings and history
void BaseUnit::edit_ask_() {
  Lock l(mutex_);
  edit_.choose(edit_.box, edit_.circuit, edit_.def().name, base_);
}

std::string BaseUnit::edit_box() {
  return "Box " + std::to_string(edit_.box);
}

std::string BaseUnit::edit_circuit() {
  return "Circuit " + std::to_string(edit_.circuit);
}

std::string BaseUnit::edit_setting() {
  return edit_.def().name;
}

std::string BaseUnit::edit_value() {
  char t[120];
  edit_.text(t, sizeof(t));
  return name(edit_.box, ls::CH) + (edit_.of_box ? "" : ", " + name(edit_.box, edit_.circuit)) + ": " + t;
}

void BaseUnit::edit_box(const std::string &s) {
  if (!s.empty()) {
    edit_.box = ls::clampi(s.back() - '0', 1, ls::BOXES);
  }
  edit_ask_();
}

void BaseUnit::edit_circuit(const std::string &s) {
  if (!s.empty()) {
    edit_.circuit = at_(atoi(s.c_str() + (s.find_last_of(' ') + 1)));  // "Circuit 12"
  }
  edit_ask_();
}

void BaseUnit::edit_setting(const std::string &s) {
  ls::Editor::find(s.c_str(), edit_.of_box, edit_.key);
  edit_ask_();
}

void BaseUnit::edit_set(const std::string &s) {
  if (s.empty()) {
    return;
  }
  Lock l(mutex_);
  edit_.set(s.c_str(), base_);
}

void BaseUnit::history_open(int days_ago) {
  days_ago_ = days_ago;
  const uint32_t d = base_.day;
  pages_.open(log_, (int32_t) (log_flash_.size() / 64),
              days_ago > 0 && d >= (uint32_t) days_ago ? (d - (uint32_t) days_ago) * 24 + 23 : UINT32_MAX);
}

std::string BaseUnit::history_line(int i) {
  if (pages_.busy) {
    return i ? "" : "Reading...";
  }
  if (i >= pages_.n) {
    return !i ? "Nothing here" : i == pages_.n && pages_.last ? "End of the history" : "";
  }
  const std::string t = record_text_(pages_.line[i].raw + 8);
  return t.empty() ? "No energy counted yet" : t;
}

#define BOX base_.box[(b - 1) & 3]
#define GUARD Lock l(mutex_)

float BaseUnit::watts(int b, int c) {
  GUARD;
  return m_(b, c).ok && BOX.online ? m_(b, c).w : NAN;
}

float BaseUnit::volts(int b, int c) {
  GUARD;
  return m_(b, c).has_v && BOX.online ? m_(b, c).dv / 10.0f : NAN;
}

float BaseUnit::amps(int b, int c) {
  GUARD;
  return m_(b, c).has_a && BOX.online ? m_(b, c).ca / 100.0f : NAN;
}

float BaseUnit::used(int b, int c) {
  GUARD;
  return BOX.online && m_(b, c).at ? m_(b, c).used / 100.0f : NAN;
}

float BaseUnit::sent(int b, int c) {
  GUARD;
  return BOX.online && m_(b, c).at ? m_(b, c).sent / 100.0f : NAN;
}

bool BaseUnit::is_on(int b, int c) {
  GUARD;
  return BOX.online && BOX.on >> at_(c) & 1;
}

bool BaseUnit::online(int b) {
  GUARD;
  return BOX.online;
}

bool BaseUnit::shedding() {
  GUARD;
  return base_.shed;
}

int BaseUnit::wait_left() {
  GUARD;
  return base_.wait_left();
}

float BaseUnit::supply(int b) {
  GUARD;
  return BOX.online ? BOX.volts10 / 100.0f : NAN;
}

float BaseUnit::temperature(int b) {
  GUARD;
  return BOX.online ? BOX.temp : NAN;
}

int BaseUnit::faults(int b) {
  GUARD;
  return BOX.faults;
}

std::string BaseUnit::name(int b, int c) {
  GUARD;
  return BOX.name[c < 0 || c > ls::CH ? ls::CH : c];
}

std::string BaseUnit::mode(int b, int c) {
  GUARD;
  const int m = BOX.modes >> (2 * at_(c)) & 3;
  return m == ls::M_AUTO ? "automatic" : m == ls::M_OFF ? "forced off" : "forced on";
}

std::string BaseUnit::state(int b) {
  GUARD;
  const auto &u = BOX;
  return !u.known                       ? (base_.has_waiting ? "a new box waits: add or replace" : "no box")
         : !u.accepted                  ? "new, not accepted"
         : !u.online                    ? "does not answer"
         : u.status & ls::ST_LOCKED     ? "stopped: output, modules or master switch"
         : u.status & ls::ST_CHECKING   ? "wiring check"
         : u.status & ls::ST_TESTING    ? "master switch test"
         : !(u.status & ls::ST_MODULES) ? "wrong number of modules"
         : u.faults                     ? "fault"
                                        : "ok";
}

std::string BaseUnit::last_event() {
  return last_;
}

void BaseUnit::set_name(int b, int c, const std::string &s) {
  GUARD;
  base_.rename(b, c, s.c_str());
}

bool BaseUnit::kept_off(int b, int c) {
  GUARD;
  return (BOX.modes >> (2 * at_(c)) & 3) == ls::M_OFF;
}

void BaseUnit::keep_off(int b, int c, bool off) {
  GUARD;
  base_.request(b, ls::RQ_MODE, (uint8_t) c, 0, off ? ls::M_OFF : ls::M_AUTO);
}

void BaseUnit::set_follow(int b, int c, bool f) {
  GUARD;
  const uint16_t bit = (uint16_t) (1 << at_(c));
  BOX.follow = (uint16_t) (f ? BOX.follow | bit : BOX.follow & ~bit);
  base_.dirty = true;
}

bool BaseUnit::follows(int b, int c) {
  GUARD;
  return BOX.follow >> at_(c) & 1;
}

void BaseUnit::set_priority(int b, int c, int p) {
  GUARD;
  BOX.priority[at_(c)] = (uint8_t) (ls::clampi(p, 1, ls::BOXES * ls::CH) - 1);
  base_.dirty = true;
}

int BaseUnit::priority(int b, int c) {
  GUARD;
  return BOX.priority[at_(c)] + 1;
}

void BaseUnit::set_size(int b, int c, int watts) {
  GUARD;
  BOX.size[at_(c)] = (uint8_t) ((ls::clampi(watts, 0, 25000) + 99) / 100);
  base_.dirty = true;
}

int BaseUnit::size(int b, int c) {
  GUARD;
  return BOX.size[at_(c)] * 100;
}

void BaseUnit::set_start(int b, int c, int watts) {
  GUARD;
  BOX.start[at_(c)] = (uint16_t) ((ls::clampi(watts, 0, 60000) + 99) / 100);
  base_.dirty = true;
}

int BaseUnit::start(int b, int c) {
  GUARD;
  return BOX.start[at_(c)] * 100;
}

static const char *const LEGS[] = {"not set", "L1", "L2", "L1 and L2"};

void BaseUnit::set_leg(int b, int c, const std::string &which) {
  GUARD;
  for (uint8_t i = 0; i < 4; i++) {
    if (which == LEGS[i]) {
      BOX.leg[at_(c)] = i;
      base_.dirty = true;
    }
  }
}

std::string BaseUnit::leg(int b, int c) {
  GUARD;
  return LEGS[BOX.leg[at_(c)] & 3];
}

void BaseUnit::set_leg_limit(int watts) {
  GUARD;
  base_.leg_limit = ls::clampi(watts, 0, 50000) / 100;
  base_.dirty = true;
}

int BaseUnit::get_leg_limit() {
  GUARD;
  return base_.leg_limit * 100;
}

void BaseUnit::set_start_limit(int watts) {
  GUARD;
  base_.start_limit = ls::clampi(watts, 0, 100000) / 100;
  base_.dirty = true;
}

int BaseUnit::get_start_limit() {
  GUARD;
  return base_.start_limit * 100;
}

int BaseUnit::counted_leg(int leg) {
  GUARD;
  return base_.counted_leg(leg) * 100;
}

void BaseUnit::set_limit(int watts) {
  GUARD;
  base_.limit = ls::clampi(watts, 0, 50000) / 100;
  base_.dirty = true;
}

int BaseUnit::get_limit() {
  GUARD;
  return base_.limit * 100;
}

void BaseUnit::set_inverter(const std::string &s) {
  const uint32_t a = ls::address(s.c_str());
  if (!a && !s.empty()) {
    ESP_LOGW(TAG, "Not an address: %s. Type it like 192.168.1.20", s.c_str());
    return;
  }
  GUARD;
  base_.inverter_ip = a;
  base_.dirty = true;
}

std::string BaseUnit::get_inverter() {
  GUARD;
  const uint32_t a = base_.inverter_ip;
  char t[20];
  snprintf(t, sizeof(t), "%u.%u.%u.%u", (unsigned) (a >> 24), (unsigned) (a >> 16 & 255), (unsigned) (a >> 8 & 255), (unsigned) (a & 255));
  return a ? t : "";
}

void BaseUnit::set_inverter_port(int p) {
  GUARD;
  base_.inverter_port = ls::clampi(p, 1, 65535);
  base_.dirty = true;
}

int BaseUnit::get_inverter_port() {
  GUARD;
  return base_.inverter_port;
}

void BaseUnit::set_house_limit(int watts) {
  GUARD;
  base_.house_limit = ls::clampi(watts, 0, 50000) / 100;
  base_.dirty = true;
}

int BaseUnit::get_house_limit() {
  GUARD;
  return base_.house_limit * 100;
}

void BaseUnit::set_reserve(int percent) {
  GUARD;
  base_.reserve = ls::clampi(percent, 0, 90);
  base_.dirty = true;
}

int BaseUnit::get_reserve() {
  GUARD;
  return base_.reserve;
}

float BaseUnit::house_watts() {
  return readings_ && now_ms() - read_at_ < 10000 ? (float) link_.inverter.watts : NAN;
}

float BaseUnit::house_charge() {
  return std::isnan(house_watts()) || link_.inverter.charge < 0 ? NAN : (float) link_.inverter.charge;
}

std::string BaseUnit::house_state() {
  if (get_inverter().empty()) {
    return "No inverter set";
  }
  if (std::isnan(house_watts())) {
    return link_.connected() ? "Connected, no readings" : "No connection";
  }
  const int g = link_.inverter.grid;
  return g > 0 ? "Grid on" : !g ? "Grid out" : "Connected, grid not known";
}

int BaseUnit::counted() {
  GUARD;
  return base_.counted() * 100;
}

void BaseUnit::accept(int b) {
  GUARD;
  base_.accept(b);
}

void BaseUnit::add() {
  GUARD;
  base_.add();
}

void BaseUnit::replace(int b) {
  GUARD;
  base_.replace(b);
}

void BaseUnit::forget(int b) {
  GUARD;
  base_.forget(b);
}

void BaseUnit::test(int b) {
  GUARD;
  base_.request(b, ls::RQ_TEST);
}

void BaseUnit::check(int b, int c) {
  GUARD;
  base_.request(b, ls::RQ_CHECK, (uint8_t) c);
}

void BaseUnit::restart(int b) {
  GUARD;
  base_.request(b, ls::RQ_RESTART);
}

void BaseUnit::clear(int b) {
  GUARD;
  base_.request(b, ls::RQ_CLEAR);
}

void BaseUnit::set_wait(int s) {
  GUARD;
  base_.wait_s = ls::clampi(s, 60, 600);
  base_.dirty = true;
}

void BaseUnit::set_stagger(int s) {
  GUARD;
  base_.stagger_s = ls::clampi(s, 5, 60);
  base_.dirty = true;
}

void BaseUnit::set_test_hour(int h) {
  GUARD;
  base_.test_hour = ls::clampi(h, 0, 23);
  base_.dirty = true;
}

int BaseUnit::get_wait() {
  GUARD;
  return base_.wait_s;
}

int BaseUnit::get_stagger() {
  GUARD;
  return base_.stagger_s;
}

int BaseUnit::get_test_hour() {
  GUARD;
  return base_.test_hour;
}

void BaseUnit::set_setting(int b, int c, int key, int v) {
  GUARD;
  base_.request(b, ls::RQ_SET, (uint8_t) key, (uint8_t) (c < ls::CH ? c : 255), v);
}

void BaseUnit::get_setting(int b, int c, int key) {
  GUARD;
  base_.request(b, ls::RQ_GET, (uint8_t) key, (uint8_t) (c < ls::CH ? c : 255));
}

void BaseUnit::clock(int hour, uint32_t day) {
  GUARD;
  if (!clock_) {
    for (auto &u : base_.box) {
      if (u.test_day < 10000) {
        u.test_day = day;
      }
    }
  }
  clock_ = true;
  base_.hour = hour;
  base_.day = day;
}

void BaseUnit::dump_config() {
  ESP_LOGCONFIG(TAG, "LMS base unit\n  Wait: %d s\n  Apart: %d s", (int) base_.wait_s, (int) base_.stagger_s);
}
}  // namespace esphome::lms
#endif
