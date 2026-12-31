#pragma once
// Talks to the MCP39F521 on a switching module. Frames and registers follow Microchip data sheet DS20005442A.
#include "lms_box.h"

namespace ls {
// Every module's chip has the same address. The chain connects one of them to the bus at a time
constexpr uint8_t METER_ADDRESS = 0x74, DISPLAY_ADDRESS = 0x27;

enum Reg : uint8_t { REG_DATA = 0x02, REG_GAINS = 0x60, REG_PHASE = 0x76, REG_CONFIG = 0x7A, REG_RANGE = 0x82 };

// The chip is set up as if every current sensor were rated 100 A, and the controller scales to the real rating.
// So a change of rating needs no new calibration.
// Our sensors give 108 mV at 240 V and 104 mV at rated current. The chip's own settings expect 240 mV at 240 V, and 16
// mV per amp. The ratio is made up of bit shifts (range) and the gain registers. Calculated, so calibrate each module
// once.
constexpr uint32_t RANGES = 14u << 16 | 8u << 8 | 17u, RANGES_CHIP = 0x130C12;
constexpr int32_t RATIO[3] = {962, 1111, 1068};  // thousandths: current, voltage, power

inline uint8_t frame_sum(const uint8_t *f, int n) {
  uint8_t s = 0;
  for (int i = 0; i < n; i++) {
    s = (uint8_t) (s + f[i]);
  }
  return s;
}

// The answer is n + 3 bytes
inline int frame_read(uint8_t *f, uint8_t reg, uint8_t n) {
  const uint8_t t[] = {0xA5, 8, 0x41, 0, reg, 0x4E, n};
  for (int i = 0; i < 7; i++) {
    f[i] = t[i];
  }
  f[7] = frame_sum(f, 7);
  return 8;
}

inline int frame_write(uint8_t *f, uint8_t reg, const uint8_t *d, uint8_t n) {
  const uint8_t t[] = {0xA5, (uint8_t) (n + 8), 0x41, 0, reg, 0x4D, n};
  for (int i = 0; i < 7; i++) {
    f[i] = t[i];
  }
  for (int i = 0; i < n; i++) {
    f[7 + i] = d[i];
  }
  f[7 + n] = frame_sum(f, 7 + n);
  return n + 8;  // the answer is one byte, 0x06
}

inline int frame_save(uint8_t *f) {
  f[0] = 0xA5;
  f[1] = 4;
  f[2] = 0x53;
  f[3] = frame_sum(f, 3);
  return 4;
}

inline bool frame_good(const uint8_t *a, int n) {
  return a[0] == 0x06 && a[1] == n + 3 && a[n + 2] == frame_sum(a, n + 2);
}

// 28 bytes from 0x02: status, version, volts, hertz, unused input, power factor, amps, watts, var, VA
inline void decode(const uint8_t *d, int32_t rating, Reading &r) {
  r.dv = (uint16_t) get16(d + 4);
  r.mhz = (uint16_t) get16(d + 6);
  r.pf = get16(d + 10) * 1000 / 32768;
  r.ma = (int32_t) ((uint32_t) get32(d + 12) * (uint64_t) rating / 1000);
  // Bit 4: 1 = power used
  int64_t p = (int64_t) (uint32_t) get32(d + 16) * rating / 1000;
  r.dw = (int32_t) (get16(d) & 16 ? p : -p);
}

// 0 = refuse. Limits from the data sheet
inline int32_t new_gain(int32_t old, int64_t expected, int64_t measured) {
  if (measured <= 0) {
    return 0;
  }
  int64_t g = old * expected / measured;
  return g < 25000 || g > 65535 ? 0 : (int32_t) g;
}
}  // namespace ls
