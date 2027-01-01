#pragma once
// The base unit's logic: shed signal in, permits out, and a number and names for every remote unit.
#include "lms_can.h"
#include "lms_settings.h"
#include "lms_store.h"

namespace ls {
// A 120 V circuit loads one leg of the house, a 240 V circuit half on each. Unknown counts in full on both
enum Leg : uint8_t { LEG_UNKNOWN, LEG_1, LEG_2, LEG_BOTH };

struct Unit {
  // Saved
  uint8_t serial[6] = {0};
  bool known = false, accepted = false;
  char name[CH + 1][NAME + 1];
  uint16_t follow = 0xFFFF;    // the circuits that follow the shed signal, a bit each
  uint8_t priority[CH] = {0};  // 0 comes first
  uint8_t size[CH] = {0};      // in 100 W, entered by a person. 0 = not entered
  uint16_t start[CH] = {0};    // in 100 W, what its motor draws while it starts. 0 = no motor
  uint8_t leg[CH] = {0};       // which half of the 240 V it loads: LEG_UNKNOWN to LEG_BOTH
  bool online = false;
  uint32_t at = 0, back = 0;  // last heard, and when it was first heard after a silence
  uint16_t cmd = 0, on = 0;
  uint32_t modes = 0;
  uint8_t status = 0, circuits = 0, faults = 0;
  int say = 0;  // the next name to tell this box after it came back, CH + 1 = told them all
  int32_t volts10 = 0;
  int temp = 0;
  uint32_t test_day = 0;

  // Used and sent in 10 Wh
  struct Meter {
    int32_t dv = 0, ca = 0, w = 0, pf = 0;
    uint32_t used = 0, sent = 0, at = 0;
    bool ok = false, has_v = false, has_a = false;
  } m[CH];
  uint32_t stray_at[CH] = {};  // since when a circuit is on without a command, 0 = it is not

  // On although nobody commands it: a welded contactor or relay, or the override switch. A contactor may take 2 s to open
  bool stray(int c, uint32_t now) const { return stray_at[c] && now - stray_at[c] >= 3000; }
};

// Box 0 = the base unit itself. Codes under 32 are the box's faults
struct Event {
  uint8_t box, code, ch, on;
};

enum BaseEvent : uint8_t {
  EV_SHED = 32,
  EV_CLEAR,
  EV_RESTORED,
  EV_ONLINE,
  EV_OFFLINE,
  EV_NEW_BOX,
  EV_ACCEPTED,
  EV_START,
  EV_SWITCH,
  EV_MODE,
  EV_TEST,
  EV_ROOM,
  EV_HOUSE,
  EV_LOW
};

// The event in words, without the names of box and circuit
int event_text(const Event &e, char *out, int n);
bool event_has_circuit(const Event &e);
// Days since 1970 as 2026-12-31, or "day 3" when no clock was set
int day_text(uint32_t day, char *out, int n);

class Base {
 public:
  // saved
  Unit box[BOXES];
  int32_t wait_s = 60, stagger_s = 5, test_hour = 10;
  int32_t limit = 0;  // in 100 W: what our circuits may use together in an outage. 0 = they all stay off
  int32_t leg_limit = 0;    // the same for each leg. 0 = half of the limit
  int32_t start_limit = 0;  // for the moment a motor starts. 0 = the limit itself
  // For a component that reads the inverter. They can only turn circuits off. 0 = not used
  int32_t house_limit = 0;  // in 100 W: what the inverter may supply to the whole house in an outage
  int32_t reserve = 0;      // in %: below this charge our circuits go off in an outage
  bool dirty = false;
  // live
  // Contact: closed = circuits may be on. Hour and day come from a clock, or from the time since the start
  bool contact = false;
  int hour = -1;
  uint32_t day = 0;
  uint64_t permits = 0;  // 16 bits for each box
  bool shed = true;
  Queue<Frame, 64> tx;
  Queue<Event, 64> events;
  uint8_t waiting[6] = {0};
  bool has_waiting = false;
  uint32_t now = 0;
  Base() { defaults(); }

  void defaults();  // boxes without a number, with plain names
  // A reading from the inverter. charge: -1 = not known
  void hear_house(int32_t watts, int charge);
  bool house_known() const { return house_ok_ && now - house_at_ < 10000; }
  void tick(uint32_t ms);
  void receive(const Frame &f);
  bool accept(int n);   // a person says yes to box n
  bool replace(int n);  // the box that waits takes over number n and its names
  bool add();           // the box that waits is an extra one, not a replacement
  void forget(int n);
  void rename(int n, int which, const char *s);
  void request(int n, Req q, uint8_t a = 0, uint8_t b = 0, int32_t v = 0);

  int wait_left() const {
    uint32_t a = now - closed_at_;
    return !closed_                        ? (int) wait_s
           : a >= (uint32_t) wait_s * 1000 ? 0
                                           : (int) (((uint32_t) wait_s * 1000 - a + 999) / 1000);
  }

  // The sizes of the circuits that are on, in 100 W
  int32_t counted() const;
  int32_t counted_leg(int leg) const;  // 1 or 2
  static constexpr int SAVE_MAX = 16 + BOXES * (13 + 5 * CH + (CH + 1) * NAME);
  int save(uint8_t *d) const;
  bool load(const uint8_t *d, int n);

  // The last answer to a request
  struct {
    uint8_t box, key, ch, ok;
    int32_t value;
    bool fresh;
  } answer = {};

 protected:
  void permit_();
  void number_(int n);
  void name_(int n, int which);
  // The steps of tick(), in order
  void read_signal_();
  void drop_silent_();
  // What a set of circuits uses: together, and on each leg in 50 W. more: what the largest motor start adds
  struct Load {
    int32_t sum[3] = {}, more[3] = {};
    void add(const Unit &u, int c);
  };

  bool fits_(const Load &l) const;
  uint64_t choose_() const;
  void take_box_(int n) { permits &= ~(0xFFFFull << (CH * n)); }
  void make_room_();
  void watch_house_();
  bool house_allows_(int n, int c) const;
  void return_one_();
  void repeat_name_();
  void test_monthly_();
  // What comes in over CAN
  void hear_new_(const Frame &f);
  void hear_meter_(const Frame &f);
  void hear_state_(int n, const Frame &f);
  void hear_switch_(int n, const Frame &f);
  void hear_name_(int n, const Frame &f);

  void event_(int b, uint8_t c, int ch, bool on) { events.push({(uint8_t) b, c, (uint8_t) ch, on}); }

  bool started_ = false, closed_ = false, raw_ = false, ready_ = false,
       change_ = false;  // change_: the permits must go out now
  uint64_t room_ = 0;  // in an outage: the circuits that fit under the limit
  // What the inverter says. held_: it has turned a circuit off, so none come back for HOLD after the last overload
  static constexpr uint32_t HOLD = 15 * 60000;
  bool house_ok_ = false, low_ = false, held_ = false;
  int32_t house_w_ = 0;
  int charge_ = -1, over_ = 0;
  uint32_t house_at_ = 0, cut_at_ = 0, over_at_ = 0;
  uint8_t count_ = 0;
  uint32_t closed_at_ = 0, raw_at_ = 0, sent_at_ = 0, step_at_ = 0, name_at_ = 0, say_at_ = 0, waiting_at_ = 0, test_at_ = 0;
  int name_i_ = 0;
  char part_[BOXES][CH + 1][22] = {};
};

// The settings part of the base unit's page: pick a box, a circuit and a setting, read it, change it
struct Editor {
  int box = 1, circuit = 0, key = 0;
  bool of_box = true, known = false, refused = false, sending = false;
  int32_t value = 0;

  const Def &def() const { return of_box ? BOX_DEF[key] : CIRC_DEF[key]; }

  // A setting by its name in the tables
  static bool find(const char *name, bool &of_box, int &key);
  // "30", "30 s", "19.5 V", "yes" or "none"
  static bool parse(const Def &d, const char *s, int32_t &v);
  // Also asks the box for the value
  void choose(int b, int c, const char *name, Base &base);
  // False: not a value this setting takes
  bool set(const char *s, Base &base);
  void heard(uint8_t b, uint8_t k, uint8_t ch, bool ok, int32_t v);
  // The value and what is allowed
  int text(char *out, int n) const;
};

// The history part: ten lines at a time from the ring in flash, newest first. step() looks at a few places, so nothing
// waits for it
template <class Log>
struct Pages {
  static constexpr int LINES = 10;

  struct Line {
    int32_t place = -1;
    uint8_t raw[64];
  } line[LINES];

  int n = 0;
  bool busy = false, energy = false, first = true, last = false;

  void open(const Log &log, int32_t places, uint32_t newest_hour) {
    places_ = places;
    newest_ = log.last;
    limit_ = newest_hour;
    at_ = 0;
    first = true;
    start_(1);
    if (log.last < 0) {
      busy = false;
      last = true;
    }
  }

  void older() {
    if (busy || last || !n) {
      return;
    }
    at_ = back_(line[n - 1].place) + 1;
    first = false;
    start_(1);
  }

  void newer() {
    if (busy) {
      return;
    }
    if (!n) {
      at_ = 0;
      first = true;
      start_(1);
      return;
    }
    if (first) {
      return;
    }
    at_ = back_(line[0].place) - 1;
    start_(-1);
  }

  void step(Log &log, int looks) {
    for (; busy && looks > 0; looks--) {
      if (at_ < 0 || at_ >= places_) {
        finish_();
        if (dir_ > 0) {
          last = true;
        } else {
          first = true;
          if (n < LINES) {
            at_ = 0;
            start_(1);
          }
        }
        return;
      }
      const int32_t p = (newest_ - at_ + places_) % places_;
      at_ += dir_;
      Line &l = line[n];
      if (log.read(p, l.raw) < 9 || (l.raw[8] == 2) != energy || (uint32_t) get32(l.raw + 9) > limit_) {
        continue;
      }
      l.place = p;
      if (++n == LINES) {
        finish_();
      }
    }
  }

 private:
  int32_t places_ = 0, newest_ = 0, at_ = 0;
  int dir_ = 1;
  uint32_t limit_ = 0;

  // How many places before the newest
  int32_t back_(int32_t p) const { return (newest_ - p + places_) % places_; }

  void start_(int d) {
    dir_ = d;
    n = 0;
    busy = true;
    last = false;
  }

  void finish_() {
    busy = false;
    if (dir_ < 0) {
      for (int i = 0; i < n / 2; i++) {
        Line t = line[i];
        line[i] = line[n - 1 - i];
        line[n - 1 - i] = t;
      }
    }
  }
};
}  // namespace ls
