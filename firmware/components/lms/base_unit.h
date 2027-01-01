#pragma once
#include "esphome/core/defines.h"
#ifdef USE_LMS_BASE
#include <string>
#include "lms_base.h"
#include "lms_port.h"
#include "lms_tcp.h"

namespace esphome::lms {
class BaseUnit : public Component {
 public:
  void set_pins(int tx, int rx, int shed) {
    tx_ = tx;
    rx_ = rx;
    shed_ = shed;
  }

  void setup() override;
  void loop() override;
  void dump_config() override;

  float get_setup_priority() const override { return setup_priority::DATA; }

  void control();
  // For the YAML. Boxes are 1 to 4, circuits 0 to 15
  float watts(int b, int c);
  float volts(int b, int c);
  float amps(int b, int c);
  float used(int b, int c);
  float sent(int b, int c);
  bool is_on(int b, int c);
  bool online(int b);
  bool shedding();
  float supply(int b);
  float temperature(int b);
  int faults(int b);
  int wait_left();
  // Circuit 16 is the box itself
  std::string name(int b, int c);
  std::string mode(int b, int c);
  std::string state(int b);
  std::string last_event();
  void set_name(int b, int c, const std::string &s);
  bool kept_off(int b, int c);
  void keep_off(int b, int c, bool off);
  void set_follow(int b, int c, bool f);
  bool follows(int b, int c);
  // 1 comes first. Sizes and the limit in watts, 0 = not entered
  void set_priority(int b, int c, int p);
  int priority(int b, int c);
  void set_size(int b, int c, int watts);
  int size(int b, int c);
  // What a motor draws while it starts, 0 = no motor
  void set_start(int b, int c, int watts);
  int start(int b, int c);
  // "not set", "L1", "L2" or "L1 and L2"
  void set_leg(int b, int c, const std::string &which);
  std::string leg(int b, int c);
  void set_limit(int watts);
  int get_limit();
  void set_leg_limit(int watts);
  int get_leg_limit();
  void set_start_limit(int watts);
  int get_start_limit();
  // The inverter on the network. Address "192.168.1.20", or nothing for none
  void set_inverter(const std::string &s);
  std::string get_inverter();
  void set_inverter_port(int p);
  int get_inverter_port();
  void set_house_limit(int watts);
  int get_house_limit();
  void set_reserve(int percent);
  int get_reserve();
  // NAN = not known
  float house_watts();
  float house_charge();
  std::string house_state();
  int counted_leg(int leg);
  int counted();
  void accept(int b);
  void add();
  void replace(int b);
  void forget(int b);
  void test(int b);
  void check(int b, int c);
  void restart(int b);
  void clear(int b);
  void set_wait(int s);
  void set_stagger(int s);
  void set_test_hour(int h);
  int get_wait();
  int get_stagger();
  int get_test_hour();
  // Circuit 16 = a setting of the box
  void set_setting(int b, int c, int key, int value);
  void get_setting(int b, int c, int key);
  // The page's settings part. The text the page shows and the text it sends
  std::string edit_box();
  std::string edit_circuit();
  std::string edit_setting();
  std::string edit_value();
  void edit_box(const std::string &s);
  void edit_circuit(const std::string &s);
  void edit_setting(const std::string &s);
  void edit_set(const std::string &s);
  // The page's history part
  void history_open(int days_ago);

  void history_older() { pages_.older(); }

  void history_newer() { pages_.newer(); }

  void history_energy(bool e) {
    pages_.energy = e;
    history_open(days_ago_);
  }

  bool history_energy() { return pages_.energy; }

  int history_days() { return days_ago_; }

  std::string history_line(int i);
  void clock(int hour, uint32_t day);
  void print_history(int days);

 protected:
  struct Lock {
    SemaphoreHandle_t s;

    explicit Lock(SemaphoreHandle_t m) : s(m) { xSemaphoreTake(s, portMAX_DELAY); }

    ~Lock() { xSemaphoreGive(s); }
  };

  const ls::Unit::Meter &m_(int b, int c) { return base_.box[(b - 1) & 3].m[at_(c)]; }

  static int at_(int c) { return ls::clampi(c, 0, ls::CH - 1); }

  std::string describe_(const ls::Event &e);
  std::string record_text_(const uint8_t *b);
  void history_step_();
  void edit_ask_();
  void read_inverter_();
  void record_(uint8_t kind, const uint8_t *d, int n);
  SemaphoreHandle_t mutex_ = nullptr;
  ls::Base base_;
  CanPort can_;
  ls::Link link_;
  uint32_t readings_ = 0, read_at_ = 0;
  int tx_ = 12, rx_ = 13, shed_ = 10;
  std::string last_ = "Started";
  bool clock_ = false;
  Partition flash_, log_flash_;
  using Saved = ls::Store<2048>;
  static_assert(ls::Base::SAVE_MAX <= Saved::BODY);
  Saved store_;
  ls::Store<64> log_;
  ls::Editor edit_;
  ls::Pages<ls::Store<64>> pages_;
  int days_ago_ = 0;
  bool asked_ = false;
  uint32_t hour_ = 0, hist_from_ = 0;
  int32_t hist_start_ = 0, hist_k_ = 0;
};
}  // namespace esphome::lms
#endif
