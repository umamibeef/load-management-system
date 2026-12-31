#pragma once
// The base unit's logic: shed signal in, permits out, and a number and names for every remote unit.
#include "ls_can.h"
#include "ls_settings.h"
#include "ls_store.h"
namespace ls {
struct Unit {
  uint8_t serial[6] = {0}; bool known = false, accepted = false; char name[CH + 1][NAME + 1]; bool follow[CH] = {true, true, true, true}; uint8_t order[CH] = {0};      // saved
  bool online = false; uint32_t at = 0; uint8_t cmd = 0, on = 0, modes = 0, status = 0, circuits = 0, faults = 0; int32_t volts10 = 0; int temp = 0; uint32_t test_day = 0;
  struct Meter { int32_t dv = 0, ca = 0, w = 0, pf = 0; uint32_t used = 0, sent = 0, at = 0; bool ok = false; } m[CH];      // used and sent in 10 Wh
};
struct Event { uint8_t box, code, ch, on; };      // box 0 = the base unit itself. Codes under 32 are the box's faults
enum BaseEvent : uint8_t { EV_SHED = 32, EV_CLEAR, EV_RESTORED, EV_ONLINE, EV_OFFLINE, EV_NEW_BOX, EV_ACCEPTED, EV_START, EV_SWITCH, EV_MODE, EV_TEST };
int event_text(const Event &e, char *out, int n);      // the event in words, without the names of box and circuit
bool event_has_circuit(const Event &e);
int day_text(uint32_t day, char *out, int n);           // days since 1970 as 2026-12-31, or "day 3" when no clock was set
class Base {
 public:
  // saved
  Unit box[BOXES]; int32_t wait_s = 60, stagger_s = 5, test_hour = 10; bool dirty = false;
  // live
  bool contact = false; int hour = -1; uint32_t day = 0;      // contact: closed = circuits may be on. Hour and day come from a clock, or from the time since the start
  uint16_t permits = 0; bool shed = true; Queue<Frame, 64> tx; Queue<Event, 64> events; uint8_t waiting[6] = {0}; bool has_waiting = false; uint32_t now = 0;
  Base();
  void tick(uint32_t ms);
  void receive(const Frame &f);
  bool accept(int n);                       // a person says yes to box n
  bool replace(int n);                      // the box that waits takes over number n and its names
  bool add();                               // the box that waits is an extra one, not a replacement
  void forget(int n);
  void rename(int n, int which, const char *s);
  void request(int n, Req q, uint8_t a = 0, uint8_t b = 0, int32_t v = 0);
  int wait_left() const { uint32_t a = now - closed_at_; return !closed_ ? (int) wait_s : a >= (uint32_t) wait_s * 1000 ? 0 : (int) (((uint32_t) wait_s * 1000 - a + 999) / 1000); }
  int save(uint8_t *d) const;
  bool load(const uint8_t *d, int n);
  struct { uint8_t box, key, ch, ok; int32_t value; bool fresh; } answer = {};      // the last answer to a request
 protected:
  void permit_();
  void number_(int n);
  void name_(int n, int which);
  void event_(int b, uint8_t c, int ch, bool on) { events.push({(uint8_t) b, c, (uint8_t) ch, on}); }
  bool started_ = false, closed_ = false, raw_ = false, ready_ = false; uint8_t count_ = 0; uint32_t closed_at_ = 0, raw_at_ = 0, sent_at_ = 0, step_at_ = 0, name_at_ = 0, waiting_at_ = 0, test_at_ = 0; int name_i_ = 0; char part_[BOXES][CH + 1][22] = {};
};
}  // namespace ls
