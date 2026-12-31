#pragma once
// Every CAN message, in one place. 50 kbit/s, 8 bytes at most, low byte first. N = remote unit 1 to 4, C = channel 0
// to 15.
#include "lms_util.h"

namespace ls {
enum : uint32_t {
  // +N base: counter, flags, seconds until circuits come back, permits of that box (2, channel 0 first)
  ID_PERMIT = 0x010,
  ID_ALARM = 0x100,  // +N box: code, channel, 1 = began 0 = ended, spare, value (4)
  // +N box: 24 V in 10 mV (2), temperature, counter, status, active faults, circuits
  ID_STATE = 0x200,
  ID_SWITCH = 0x280,     // +N box: commands (2), contactors that are on (2), modes (4, 2 bits each)
  ID_POWER = 0x300,      // +16N+C box: 0.1 V (2), 10 mA (2), W signed (3), valid: 1 W, 2 V, 4 A
  ID_ENERGY = 0x400,     // +16N+C box: 10 Wh used (4), 10 Wh sent back (3), power factor in percent
  ID_REQUEST = 0x500,    // +N base: request, a, b, spare, value (4)
  ID_ANSWER = 0x580,     // +N box: request, a, b, 1 = done, value (4)
  ID_NAME = 0x600,       // +N base: circuit << 4 | part, + 8 for the name of the box, 7 letters. Three parts
  ID_NAME_EDIT = 0x680,  // +N box: the same, a name edited at the box
  ID_NUMBER = 0x7E0,     // base: serial number (6), number
  ID_NEW = 0x18000000    // 29 bits, + end of the serial number, new box: serial number (6)
};

// FL_ACCEPT: a person has accepted this box
enum Flag : uint8_t { FL_SIGNAL = 1, FL_WAITING = 2, FL_ACCEPT = 16 };

enum Status : uint8_t { ST_RUN = 1, ST_LOCKED = 2, ST_MODULES = 4, ST_CHECKING = 8, ST_TESTING = 16, ST_BLOCKED = 32 };

enum Req : uint8_t { RQ_TEST = 1, RQ_CHECK, RQ_CIRCUITS, RQ_RESTART, RQ_GET, RQ_SET, RQ_CLEAR, RQ_MODE, RQ_FORGET };

enum Mode : uint8_t { M_AUTO, M_OFF, M_ON };

// The first byte of a name message. which = CH: the box itself
inline uint8_t name_code(int which, int part) {
  return (uint8_t) (which == CH ? 8 | part : which << 4 | part);
}

inline int name_which(uint8_t code) {
  return code & 8 ? CH : code >> 4;
}
}  // namespace ls
