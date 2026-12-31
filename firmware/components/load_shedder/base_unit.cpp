#include "base_unit.h"
#ifdef USE_LOAD_SHEDDER_BASE
#include <cmath>
#include <cstring>
#include "esphome/core/application.h"
#include "ls_box.h"
namespace esphome::load_shedder {
static const char *const TAG = "load_shedder";
static const char *const EVENTS[] = {"Shed signal: circuits off", "Shed signal clear", "Circuit may turn on", "Box answers", "Box does not answer", "New box", "Box accepted", "Base unit started", "Contactor", "Mode", "Master switch test"};
void BaseUnit::setup() {
  mutex_ = xSemaphoreCreateMutex(); gpio_config_t i = {}; i.pin_bit_mask = 1ull << shed_; i.mode = GPIO_MODE_INPUT; i.pull_up_en = GPIO_PULLUP_ENABLE; gpio_config(&i);
  static uint8_t d[500]; if (flash_.find("settings") && store_.begin(&flash_, flash_.size())) { int n = store_.load(d); if (n < 0 || !base_.load(d, n)) ESP_LOGE(TAG, "Settings were lost: accept and name the boxes again"); }
  if (log_flash_.find("history")) log_.begin(&log_flash_, log_flash_.size());
  can_.begin(tx_, rx_); start_task(this);
}
void BaseUnit::control() {      // the loop that reads the shed signal is the one that builds the permits
  if (xSemaphoreTake(mutex_, pdMS_TO_TICKS(20)) != pdTRUE) return;
  const uint32_t now = now_ms(); base_.contact = !gpio_get_level((gpio_num_t) shed_); if (!clock_) base_.day = now / 86400000u;      // low = contact closed
  can_.service(); ls::Frame f; for (int i = 0; i < 8 && can_.receive(f); i++) base_.receive(f);
  base_.tick(now); for (int i = 0; i < 2 && base_.tx.pop(f); i++) can_.send(f);
  xSemaphoreGive(mutex_);
}
void BaseUnit::record_(uint8_t kind, const uint8_t *d, int n) { uint8_t b[52] = {kind}; ls::put32(b + 1, (int32_t) (base_.day * 24 + (base_.hour < 0 ? now_ms() / 3600000 % 24 : base_.hour))); memcpy(b + 5, d, n); if (log_flash_.size() && !log_.add(b, n + 5)) { log_.make_room(); log_.add(b, n + 5); } }
void BaseUnit::loop() {
  static uint8_t d[500]; int n = 0; ls::Event e; bool any; decltype(base_.answer) a; { Lock l(mutex_); a = base_.answer; base_.answer.fresh = false; any = base_.events.pop(e); if (base_.dirty) n = base_.save(d), base_.dirty = false; }
  if (a.fresh) { last_ = "Box " + std::to_string(a.box) + ", setting " + std::to_string(a.key) + (a.ok ? " is " + std::to_string(a.value) : ": refused"); ESP_LOGI(TAG, "%s", last_.c_str()); }
  if (any) {
    uint8_t b[4] = {e.box, e.code, e.ch, e.on}; record_(1, b, 4); std::string t;
    if (e.code < ls::FAULTS) t = std::string(ls::FAULT_TEXT[e.code].full) + (e.on ? "" : ": over"); else if (e.code >= 32 && e.code < 43) { t = EVENTS[e.code - 32]; if (e.code == ls::EV_SWITCH) t += e.on ? " on" : " off"; if (e.code == ls::EV_MODE) t += e.on ? ": forced" : ": automatic"; if (e.code == ls::EV_TEST) t += e.on ? ": passed" : ": FAILED"; }
    if (e.box) { t = name(e.box, 4) + (e.ch < ls::CH && (e.code < ls::FAULTS || e.code == ls::EV_SWITCH || e.code == ls::EV_MODE || e.code == ls::EV_RESTORED) ? ", " + name(e.box, e.ch) : "") + ": " + t; }
    ESP_LOGI(TAG, "%s", t.c_str()); last_ = t;
  }
  if (n && flash_.size() && !store_.add(d, n)) { while (store_.free() < 32 && store_.make_room()) App.feed_wdt(); if (!store_.add(d, n)) ESP_LOGE(TAG, "Cannot save the settings"); }
  const uint32_t now = now_ms();
  if (now - hour_ >= 3600000) { hour_ = now; uint8_t b[36]; for (int half = 0; half < 2; half++) { b[0] = (uint8_t) half; { Lock l(mutex_); for (int i = 0; i < 8; i++) { const auto &m = base_.box[half * 2 + i / 4].m[i & 3]; ls::put32(b + 1 + 4 * i, (int32_t) (m.used - m.sent)); } } record_(2, b, 33); } }      // energy, once an hour, 10 Wh steps
}
void BaseUnit::print_history(int days) {
  static uint8_t raw[64]; const uint32_t hour = base_.day * 24; int shown = 0; const int32_t places = (int32_t) (log_flash_.size() / 64);
  for (int32_t k = 1; k <= places && shown < 2000; k++) { int32_t at = (log_.last + k) % places; if (log_.last < 0 || log_.read(at, raw) < 5) continue; const uint8_t *b = raw + 8; uint32_t h = (uint32_t) ls::get32(b + 1); if (h + (uint32_t) days * 24 < hour) continue; if (b[0] == 1) ESP_LOGI(TAG, "day %u %02u:00, box %d, code %d, circuit %d, %d", (unsigned) (h / 24), (unsigned) (h % 24), b[5], b[6], b[7], b[8]); else ESP_LOGI(TAG, "day %u %02u:00, box %d and %d, 10 Wh: %d %d %d %d %d %d %d %d", (unsigned) (h / 24), (unsigned) (h % 24), b[5] * 2 + 1, b[5] * 2 + 2, (int) ls::get32(b + 6), (int) ls::get32(b + 10), (int) ls::get32(b + 14), (int) ls::get32(b + 18), (int) ls::get32(b + 22), (int) ls::get32(b + 26), (int) ls::get32(b + 30), (int) ls::get32(b + 34)); if (++shown % 20 == 0) App.feed_wdt(); }
}
#define BOX base_.box[(b - 1) & 3]
#define GUARD Lock l(mutex_)
float BaseUnit::watts(int b, int c) { GUARD; return m_(b, c).ok && BOX.online ? m_(b, c).w : NAN; }
float BaseUnit::volts(int b, int c) { GUARD; return m_(b, c).ok && BOX.online ? m_(b, c).dv / 10.0f : NAN; }
float BaseUnit::amps(int b, int c) { GUARD; return m_(b, c).ok && BOX.online ? m_(b, c).ca / 100.0f : NAN; }
float BaseUnit::used(int b, int c) { GUARD; return BOX.online && m_(b, c).at ? m_(b, c).used / 100.0f : NAN; }
float BaseUnit::sent(int b, int c) { GUARD; return BOX.online && m_(b, c).at ? m_(b, c).sent / 100.0f : NAN; }
bool BaseUnit::is_on(int b, int c) { GUARD; return BOX.online && BOX.on >> c & 1; }
bool BaseUnit::online(int b) { GUARD; return BOX.online; }
bool BaseUnit::shedding() { GUARD; return base_.shed; }
int BaseUnit::wait_left() { GUARD; return base_.wait_left(); }
float BaseUnit::supply(int b) { GUARD; return BOX.online ? BOX.volts10 / 100.0f : NAN; }
float BaseUnit::temperature(int b) { GUARD; return BOX.online ? BOX.temp : NAN; }
int BaseUnit::faults(int b) { GUARD; return BOX.faults; }
std::string BaseUnit::name(int b, int c) { GUARD; return BOX.name[c < 0 || c > 4 ? 4 : c]; }
std::string BaseUnit::mode(int b, int c) { GUARD; const int m = BOX.modes >> (2 * c) & 3; return m == ls::M_AUTO ? "automatic" : m == ls::M_OFF ? "forced off" : "forced on"; }
std::string BaseUnit::state(int b) { GUARD; const auto &u = BOX; return !u.known ? (base_.has_waiting ? "a new box waits: add or replace" : "no box") : !u.accepted ? "new, not accepted" : !u.online ? "does not answer" : u.status & ls::ST_LOCKED ? "stopped: output or master switch" : u.status & ls::ST_CHECKING ? "wiring check" : u.status & ls::ST_TESTING ? "master switch test" : !(u.status & ls::ST_MODULES) ? "wrong number of modules" : u.faults ? "fault" : "ok"; }
std::string BaseUnit::last_event() { return last_; }
void BaseUnit::set_name(int b, int c, const std::string &s) { GUARD; base_.rename(b, c, s.c_str()); }
void BaseUnit::set_mode(int b, int c, const std::string &m) { GUARD; base_.request(b, ls::RQ_MODE, (uint8_t) c, 0, m == "automatic" ? ls::M_AUTO : m == "forced off" ? ls::M_OFF : ls::M_ON); }
void BaseUnit::set_follow(int b, int c, bool f) { GUARD; BOX.follow[c & 3] = f; base_.dirty = true; }
bool BaseUnit::follows(int b, int c) { GUARD; return BOX.follow[c & 3]; }
void BaseUnit::set_order(int b, int c, int o) { GUARD; BOX.order[c & 3] = (uint8_t) o; base_.dirty = true; }
int BaseUnit::order(int b, int c) { GUARD; return BOX.order[c & 3]; }
void BaseUnit::accept(int b) { GUARD; base_.accept(b); }
void BaseUnit::add() { GUARD; base_.add(); }
void BaseUnit::replace(int b) { GUARD; base_.replace(b); }
void BaseUnit::forget(int b) { GUARD; base_.forget(b); }
void BaseUnit::test(int b) { GUARD; base_.request(b, ls::RQ_TEST); }
void BaseUnit::check(int b, int c) { GUARD; base_.request(b, ls::RQ_CHECK, (uint8_t) c); }
void BaseUnit::restart(int b) { GUARD; base_.request(b, ls::RQ_RESTART); }
void BaseUnit::clear(int b) { GUARD; base_.request(b, ls::RQ_CLEAR); }
void BaseUnit::set_wait(int s) { GUARD; base_.wait_s = ls::clampi(s, 60, 600); base_.dirty = true; }
void BaseUnit::set_stagger(int s) { GUARD; base_.stagger_s = ls::clampi(s, 5, 60); base_.dirty = true; }
void BaseUnit::set_test_hour(int h) { GUARD; base_.test_hour = ls::clampi(h, 0, 23); base_.dirty = true; }
int BaseUnit::get_wait() { GUARD; return base_.wait_s; }
int BaseUnit::get_stagger() { GUARD; return base_.stagger_s; }
int BaseUnit::get_test_hour() { GUARD; return base_.test_hour; }
void BaseUnit::set_setting(int b, int c, int key, int v) { GUARD; base_.request(b, ls::RQ_SET, (uint8_t) key, (uint8_t) (c < 4 ? c : 255), v); }
void BaseUnit::get_setting(int b, int c, int key) { GUARD; base_.request(b, ls::RQ_GET, (uint8_t) key, (uint8_t) (c < 4 ? c : 255)); }
void BaseUnit::clock(int hour, uint32_t day) { GUARD; if (!clock_) for (auto &u : base_.box) if (u.test_day < 10000) u.test_day = day; clock_ = true; base_.hour = hour; base_.day = day; }
void BaseUnit::dump_config() { ESP_LOGCONFIG(TAG, "Load Shedder base unit\n  Wait: %d s\n  Apart: %d s", (int) base_.wait_s, (int) base_.stagger_s); }
}  // namespace esphome::load_shedder
#endif
