#pragma once
// The chain that carries commands to the switching modules and brings their state back. Only the logic: remote_unit.cpp
// moves the bytes. sim/chain.py holds the fault simulation of the same rule.
#include "lms_util.h"

namespace ls {
// Command byte. An output needs ON_A = 1 and ON_B = 0, so a chain that reads all ones or all zeros is off
enum : uint8_t { CB_ON_A = 1, CB_ON_B = 2, CB_METER = 4 };

// State byte: 1, 0, ON_A, ON_B, output on, contactor closed, meter chosen, 1. The far end of the chain reads 0. The
// feedback contact is normally closed, so a broken wire to it reads as a contactor that is closed
enum : uint8_t { SB_FIXED = 0xC1, SB_MARK = 0x81, SB_ON_A = 32, SB_ON_B = 16, SB_OUT = 8, SB_CLOSED = 4, SB_METER = 2 };

class Chain {
 public:
  static constexpr int BYTES = CH + 1;  // one more than the largest box, to find a module too many
  uint8_t tx[BYTES] = {}, rx[BYTES] = {};
  bool out_on[CH] = {}, open_contact[CH] = {};
  bool broken = false;   // for good, until a restart: the master switch must be off
  int found = -1;        // modules counted in the last good frame, -1 before the first one

  bool allow = false;    // whether the ALL OFF wire is held low. The caller sets the pin before it moves the bytes

  // Fills tx. circuits: what the box is set up for. on: what each should be. meter: the module whose measuring chip may
  // use the I2C bus, -1 for none
  void prepare(int circuits, const bool *on, int meter, bool allowed) {
    // Nothing turns on before the count is right. Once it was, a missing module is a fault and not a new count
    const int n = circuits == found ? circuits : circuits == size_ ? size_ : 0;
    if (n != size_) {
      size_ = n;
      history_ = 0;
    }
    if (allowed != allow) {
      changed_ = 0;
      lag_ = 0;
    }
    allow = allowed && !broken;
    before_ = last_;
    last_ = sent_;
    for (int i = 0; i < CH; i++) {
      // At the start every module is told to turn on while ALL OFF forbids it: they must stay off
      const bool a = frames_ < PROVE ? !allow : on[i] && i < size_ && !broken;
      sent_.b[i] = (uint8_t) ((a ? CB_ON_A : CB_ON_B) | (i == meter ? CB_METER : 0));
    }
    // The first byte travels farthest
    tx[0] = CB_ON_B;
    for (int i = 0; i < CH; i++) {
      tx[BYTES - 1 - i] = sent_.b[i];
    }
  }

  // Judges rx. A state answers the frame before the last one, because LATCH loads it before the new bits act
  void judge() {
    frames_ += frames_ < 1000;
    changed_ += changed_ < 1000;
    if (frames_ <= 2) {
      return;
    }
    int n = 0;
    while (n < BYTES && (rx[n] & SB_FIXED) == SB_MARK) {
      n++;
    }
    bool ok = n <= CH && (!size_ || n == size_), loose = n > 0, match = true, on = false;
    for (int i = n; i < BYTES; i++) {
      ok &= rx[i] == 0;
    }
    for (int i = 0; i < n && i < CH; i++) {
      const uint8_t s = rx[i] & (SB_ON_A | SB_ON_B | SB_METER);
      loose &= s == SB_ON_B;  // what a module reads while ALL OFF lets its outputs go
      match &= s == expected_(before_.b[i]);
      on |= s & SB_ON_A;
    }
    if (changed_ <= 2) {
      ok &= loose || match;
    } else if (!allow) {
      ok &= loose || !n;
      if (on && ++stuck_ >= 2) {
        broken = true;  // ALL OFF does not turn them off
      }
    } else if (loose && !match) {
      // Allowed, but still let go: the watchdog may have dropped for a moment. That is off, so it may last a little
      if (++lag_ > 100) {
        broken = true;
      }
    } else {
      ok &= match;
      lag_ = 0;
    }
    history_ = (history_ << 1 | !ok) & 0xFFFFF;  // the last 20 frames
    if (ok) {
      found = n;
      for (int i = 0; i < CH; i++) {
        out_on[i] = i < n && rx[i] & SB_OUT;
        open_contact[i] = i >= n || !(rx[i] & SB_CLOSED);
      }
    }
    int bad = 0;
    for (uint32_t h = history_; h; h &= h - 1) {
      bad++;
    }
    // While the modules are only being counted nothing is on, so a bad frame is no reason to stop for good
    if (size_ && ((history_ & 3) == 3 || bad >= 3)) {
      broken = true;
    }
    if (!size_ && !ok) {
      found = -1;
    }
  }

  bool settled() const { return frames_ >= PROVE + 3 && found >= 0; }

 protected:
  static constexpr int PROVE = 12;  // frames

  struct Words {
    uint8_t b[CH] = {};
  };

  static uint8_t expected_(uint8_t c) {
    return (uint8_t) ((c & CB_ON_A ? SB_ON_A : 0) | (c & CB_ON_B ? SB_ON_B : 0) | (c & CB_METER ? SB_METER : 0));
  }

  Words sent_, last_, before_;  // this frame, the last one and the one before that
  int size_ = 0, frames_ = 0, changed_ = 0, lag_ = 0, stuck_ = 0;
  uint32_t history_ = 0;
};
}  // namespace ls
