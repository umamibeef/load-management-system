#pragma once
// Gives the base unit the readings of one SolarEdge inverter. The LMS works the same without this component.
#include "esphome/core/defines.h"
#ifdef USE_LMS_SOLAREDGE
#include <cmath>
#include <string>
#include "esphome/components/lms/base_unit.h"
#include "esphome/core/component.h"
#include "link.h"

namespace esphome::lms_solaredge {
class SolarEdge : public Component {
 public:
  void set_base(lms::BaseUnit *b) { base_ = b; }
  void set_address(const char *a, int port) {
    ip_ = ::solaredge::address(a);
    port_ = port;
  }

  // ESPHome's loop, never the task that reads the shed contact: a network that hangs cannot delay a shed
  void loop() override {
    const uint32_t now = lms::now_ms();
    link_.inverter.want_charge = base_->get_reserve() > 0;
    link_.step(now, ip_, port_);
    if (link_.inverter.readings != seen_) {
      seen_ = link_.inverter.readings;
      at_ = now;
      base_->hear_house(link_.inverter.watts, link_.inverter.charge);
    }
  }

  // NAN = not known
  float watts() const { return seen_ && lms::now_ms() - at_ < 10000 ? (float) link_.inverter.watts : NAN; }
  float charge() const { return std::isnan(watts()) || link_.inverter.charge < 0 ? NAN : (float) link_.inverter.charge; }

  std::string state() const { return lms::say(state_()); }

 protected:
  const char *state_() const {
    if (std::isnan(watts())) {
      return link_.connected() ? "Connected, no readings" : "No connection";
    }
    const int g = link_.inverter.grid;
    return g > 0 ? "Grid on" : !g ? "Grid out" : "Connected, grid not known";
  }

  lms::BaseUnit *base_ = nullptr;
  ::solaredge::Link link_;
  uint32_t ip_ = 0, seen_ = 0, at_ = 0;
  int port_ = 1502;
};
}  // namespace esphome::lms_solaredge
#endif
