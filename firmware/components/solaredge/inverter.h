#pragma once
// Reads a SolarEdge inverter over Modbus TCP. It only ever reads (function 3), and it never writes a register.
// This part makes the requests and understands the answers. link.h moves the bytes.
#include <stdint.h>

namespace solaredge {
class Inverter {
 public:
  int32_t watts = 0;  // what it supplies now. In an outage this is the load of the whole house
  int charge = -1;    // of the battery in %, -1 = not known
  int grid = -1;      // 1 = on, 0 = out, -1 = not known. SolarEdge does not document this register
  uint32_t readings = 0;  // counts up with each new value of watts
  bool want_charge = false;  // battery registers are asked for only when they are needed: some inverters refuse them

  static constexpr uint32_t EVERY = 2000, PATIENCE = 5000;

  // A new connection. An inverter that refused a part gets asked for it again
  void connected(uint32_t now) {
    n_ = 0;
    waiting_ = false;
    part_ = PARTS;
    refused_ = 0;
    at_ = now - EVERY;
    charge = grid = -1;
  }

  // No answer: close the connection and start again
  bool stuck(uint32_t now) const { return waiting_ && now - at_ >= PATIENCE; }

  // The bytes to send now, or 0
  int ask(uint32_t now, uint8_t *out) {
    if (waiting_) {
      return 0;
    }
    if (part_ >= PARTS) {
      if (now - at_ < EVERY) {
        return 0;
      }
      part_ = 0;
    }
    while (part_ < PARTS && (refused_ >> part_ & 1 || (part_ == BATTERY && !want_charge))) {
      part_++;
    }
    if (part_ >= PARTS) {
      return 0;
    }
    waiting_ = true;
    at_ = now;
    id_++;
    n_ = 0;
    const uint8_t d[12] = {(uint8_t) (id_ >> 8), (uint8_t) id_, 0, 0, 0, 6, 1, 3, (uint8_t) (FROM[part_] >> 8), (uint8_t) FROM[part_],
                           0, COUNT[part_]};
    for (int i = 0; i < 12; i++) {
      out[i] = d[i];
    }
    return 12;
  }

  // False: this is not an answer to what was asked. Close the connection
  bool hear(const uint8_t *d, int n) {
    while (n-- > 0) {
      if (!waiting_ || n_ >= (int) sizeof(in_)) {
        return false;
      }
      in_[n_++] = *d++;
      if (n_ < 9) {
        continue;
      }
      const int size = 6 + (in_[4] << 8 | in_[5]);
      const bool no = in_[7] == 0x83;
      if ((in_[0] << 8 | in_[1]) != id_ || in_[2] || in_[3] || in_[6] != 1 || (!no && in_[7] != 3) ||
          size != (no ? 9 : 9 + 2 * COUNT[part_]) || (!no && in_[8] != 2 * COUNT[part_])) {
        return false;
      }
      if (n_ == size) {
        waiting_ = false;
        if (no) {
          refuse_(in_[8]);
        } else {
          take_();
        }
        part_++;
      }
    }
    return true;
  }

 protected:
  enum Part { POWER, GRID, BATTERY, PARTS };

  // SunSpec inverter block, grid status, and the battery's charge. Addresses count from 0
  static constexpr uint16_t FROM[PARTS] = {40069, 40113, 57732};
  static constexpr uint8_t COUNT[PARTS] = {40, 2, 2};

  int reg_(int i) const { return in_[9 + 2 * i] << 8 | in_[10 + 2 * i]; }

  // 2 = no such register. Anything else, such as busy, may pass
  void refuse_(int why) {
    if (why == 2 && part_ != POWER) {
      refused_ |= 1 << part_;
    }
    if (part_ == GRID) {
      grid = -1;
    } else if (part_ == BATTERY) {
      charge = -1;
    }
  }

  void take_() {
    if (part_ == POWER) {
      const int kind = reg_(0), raw = reg_(14), scale = (int16_t) reg_(15);
      if (kind < 101 || kind > 103 || raw == 0x8000 || scale < -4 || scale > 3) {
        return;  // not an inverter, or it does not know
      }
      int32_t w = (int16_t) raw;
      for (int i = 0; i < scale; i++) {
        w *= 10;
      }
      for (int i = 0; i > scale; i--) {
        w /= 10;
      }
      watts = w;
      readings++;
    } else if (part_ == GRID) {
      const int a = reg_(0), b = reg_(1);
      grid = a + b == 0 ? 1 : a + b == 1 ? 0 : -1;
    } else {
      // A float with its low half first
      union {
        uint32_t u;
        float f;
      } v = {(uint32_t) reg_(1) << 16 | (uint32_t) reg_(0)};
      charge = v.f >= 0 && v.f <= 100.5f ? (int) (v.f + 0.5f) : -1;
      if (charge > 100) {
        charge = 100;
      }
    }
  }

  uint8_t in_[96] = {0};
  int n_ = 0, part_ = PARTS, refused_ = 0;
  uint16_t id_ = 0;
  bool waiting_ = false;
  uint32_t at_ = 0;
};

// "192.168.1.20" as a number, 0 = not an address
inline uint32_t address(const char *s) {
  uint32_t a = 0;
  for (int part = 0; part < 4; part++) {
    int v = 0, digits = 0;
    while (*s >= '0' && *s <= '9' && digits < 3) {
      v = v * 10 + *s++ - '0';
      digits++;
    }
    if (!digits || v > 255 || *s != (part < 3 ? '.' : 0)) {
      return 0;
    }
    s += part < 3;
    a = a << 8 | (uint32_t) v;
  }
  return a;
}
}  // namespace solaredge
