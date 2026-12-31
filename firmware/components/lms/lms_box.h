#pragma once
// The remote unit's logic. tick() runs once a millisecond in its own task and decides every output. Nothing here waits.
#include "lms_can.h"
#include "lms_settings.h"
#include "lms_store.h"

namespace ls {
// What a module's metering chip says. answers: has answered since the start. A module without metering parts never does
// 0.1 V, mA, 0.1 W signed, mHz, 0.001
struct Reading {
  bool answers = false, valid = false;
  int32_t dv = 0, ma = 0, dw = 0, mhz = 0, pf = 0;
  uint32_t at = 0;
};

struct BoxIn {
  // From the chain: the feedback contact and the output of each module, and how many modules there are
  bool open_contact[CH] = {}, out_on[CH] = {}, button[BTNS] = {};
  int modules = 0;
  int32_t rail_mv = 0;
  int temp = 20;
  Reading rd[CH];
  bool scanned = false, chain_bad = false, bus_off = false, no_display = false, store_full = false, hold = false;
};

// R, g, b: the RGB LED, 0 to 4095
struct BoxOut {
  bool cmd[CH] = {}, beat = false, allow = false;  // allow: false makes ALL OFF turn off every module
  uint16_t r = 0, g = 0, b = 0;
};

enum Fault : uint8_t {
  F_MASTER,
  F_CHAIN,
  F_OUTPUT,
  F_STUCK_ON,
  F_STAYS_OFF,
  F_SHORT,
  F_MODULES,
  F_PERMIT,
  F_CAN,
  F_CLASH,
  F_LOW24,
  F_TEMP,
  F_OVERDUE,
  F_METER,
  F_OVERLOAD,
  F_REVERSED,
  F_CHECK,
  F_SETTINGS,
  F_DISPLAY,
  F_FULL,
  F_DROPPED,
  FAULTS
};

struct FaultText {
  const char *brief, *full, *tip;
  bool latch, ch;
};

extern const FaultText FAULT_TEXT[FAULTS];  // brief: 11 letters, full and tip: 20

enum Why : uint8_t { W_ON, W_FORCED_ON, W_FORCED_OFF, W_SHED, W_REST, W_NO_PERMIT, W_NOT_READY, W_FAULT };

enum Check : uint8_t { CK_NONE, CK_OFF, CK_ON, CK_ASK_ON, CK_OPENING, CK_ASK_OFF, CK_DONE };

// Times in ms that no setting changes
constexpr uint32_t PROVE_MS = 200;       // the start: each half of the master switch check
constexpr uint32_t SHORT_MS = 1000;      // no 24 V at a relay for this long: its wire is shorted
constexpr uint32_t APART_MS = 5000;      // between two circuits that turn on by themselves
constexpr uint32_t RETRY_MS = 60000;     // then off for this long
constexpr uint32_t RETRY_SLOW_MS = 300000;  // and for this long once a contactor has failed to close three times
constexpr uint32_t OVERLOAD_MS = 60000;  // over 80 % of the breaker for this long is a fault
// A sensor is there once it reads this much: 20 V, 0.3 A. An empty terminal reads about nothing
constexpr int32_t SEEN_DV = 200, SEEN_MA = 300;
constexpr uint32_t CHECK_OFF_MS = 3000, CHECK_ON_MS = 5000, CHECK_OPEN_MS = 2000, ANSWER_MS = 120000;  // wiring check

struct LogEntry {
  uint32_t at;
  uint8_t code, ch;
  bool on;
};

class Box {
 public:
  // --- saved
  int32_t set[BOX_KEYS], cset[CH][CIRC_KEYS];
  char name[CH + 1][NAME + 1];  // name[CH] = the box
  uint8_t number = 0, serial[6] = {0};
  bool dirty = false, settings_bad = false;  // dirty: something needs saving
  // --- live
  BoxIn in;
  BoxOut out;
  Mode mode[CH] = {};
  uint32_t now = 0;
  bool started = false, locked = false;
  uint64_t used[CH] = {}, sent[CH] = {};  // 0.1 W x ms. 36 000 000 = 1 Wh
  bool active[FAULTS][CH] = {};
  uint32_t since[FAULTS][CH] = {};
  Queue<Frame, 48> tx;
  LogEntry log[24];
  int logged = 0;
  bool permit_seen = false;
  uint8_t permit_count = 0, permit_flags = 0, permit_wait = 0;
  uint16_t permit_bits = 0;
  uint32_t permit_at = 0, rx_count = 0;
  Check check = CK_NONE;
  int check_ch = -1;
  const char *check_msg = "";
  bool check_volts = false, check_amps = false, check_ok = false;
  bool testing = false, test_ok = true, restart = false, loading = true;
  uint32_t test_at = 0;
  const char *reset_reason = "power on";
  uint8_t cal_ch = 255;
  int32_t cal_dv = 0, cal_ma = 0;

  Box() { defaults(); }

  void defaults();
  static constexpr int SAVE_MAX = 2 + 2 * BOX_KEYS + NAME + CH * (2 * CIRC_KEYS + NAME + 16);
  int save(uint8_t *d) const;  // settings, names, number, forced off and energy, as bytes
  bool load(const uint8_t *d, int n);
  void tick(uint32_t ms);
  void receive(const Frame &f);
  void tap(int ch);
  void force_on(int ch);
  void set_mode(int ch, Mode m);
  bool change(bool circuit, int ch, int key, int32_t v, bool by_person = true);
  void rename(int which, const char *s, bool tell_base);
  bool start_check(int ch);
  void answer_check(bool yes);
  bool start_test();
  void clear_faults();

  int circuits() const { return set[K_CIRCUITS]; }

  bool accepted() const { return number && permit_ok() && (permit_flags & FL_ACCEPT); }

  bool permit_ok() const { return permit_seen && now - permit_at <= (uint32_t) set[K_PERMIT] * 1000; }

  bool contactor_on(int ch) const { return closed_[ch]; }  // without its bounce

  Why why(int ch) const;
  int rest_left(int ch) const;

  uint32_t check_age() const { return now - check_at_; }

  int fault_count() const;
  int first_fault(int ch) const;  // the worst active fault of a circuit, -1 if none
  bool modules_ok() const;

  bool rail_on() const { return in.rail_mv > 5000; }  // the 24 V behind the master switch

  // Time to open the contactors and to put "Restarting" on the display, which stays there while the chip starts
  bool restart_now() const { return restart && restart_at_ && now - restart_at_ >= 800; }

  bool present(int ch) const { return ch < in.modules && in.rd[ch].valid && now - in.rd[ch].at < 5000; }

  // The sensors are optional. A contactor that is on proves that the circuit is live, so no volts then is no reading
  bool volts_ok(int ch) const {
    return present(ch) && cset[ch][C_HAS_V] && !(contactor_on(ch) && in.rd[ch].dv < SEEN_DV);
  }

  bool amps_ok(int ch) const { return present(ch) && cset[ch][C_HAS_A]; }

  bool watts_ok(int ch) const { return volts_ok(ch) && amps_ok(ch); }

  bool no_sensors(int ch) const {
    return (present(ch) || !in.rd[ch].answers) && !cset[ch][C_HAS_V] && !cset[ch][C_HAS_A];
  }

 protected:
  void fault(Fault f, int ch, bool on);
  void send(uint32_t id, const uint8_t *d, int n = 8);
  void report();
  void light();
  // The steps of tick(), in order
  void begin_();
  void read_contacts_();
  void prove_master_();
  bool switch_circuits_(bool run, bool acc);
  void compare_(int c);
  void turn_off_(int c, uint32_t pause);
  void add_energy_(int c);
  void notice_sensors_(int c);
  void check_reading_(int c);
  void test_master_();
  void test_when_idle_(bool idle);
  void check_wiring_(bool run, bool acc);
  void judge_(int c);
  void fail_check_(const char *why);
  void check_box_();
  // What comes in over CAN
  void hear_permit_(const Frame &f);
  void hear_number_(const Frame &f);
  void hear_name_(const Frame &f);
  void hear_request_(const Frame &f);

  enum { S_BOOT, S_PROVE_OFF, S_PROVE_ON, S_RUN } stage_ = S_BOOT;

  uint32_t stage_at_ = 0, changed_[CH] = {}, opened_[CH] = {}, wrong_[CH] = {}, short_[CH] = {}, retry_[CH] = {},
           forced_at_[CH] = {}, last_rd_[CH] = {}, low_ = 0, rail_off_ = 0, last_on_ = 0, report_at_ = 0, new_at_ = 0, alarm_at_ = 0,
           check_at_ = 0, test_step_ = 0, restart_at_ = 0, idle_ = 0, retry_for_[CH] = {}, over_[CH] = {}, contact_at_[CH] = {}, tested_ = 0, sent_state_ = 0;
  bool beating_ = false, tick_ = false, test_level_ = false, on_[CH] = {}, closed_[CH] = {};
  bool held_[CH] = {};  // the contactor has closed since its command
  uint8_t stuck_[CH] = {}, failed_[CH] = {};
  int32_t base_ma_[CH] = {};
  uint8_t state_count_ = 0;
  int slot_ = 0, flicker_ = 0;
  bool overdue_ = false;
  char part_[CH + 1][22] = {};
};
}  // namespace ls
