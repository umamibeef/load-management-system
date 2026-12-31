#pragma once
// Our own characters. The display's controller holds 8 at a time, so LcdLoop loads the ones a screen uses. In a Screen
// they are codes from 0x80.
#include "lms_util.h"

namespace ls {
enum Glyph : uint8_t {
  BAR1,
  BAR2,
  BAR3,
  BAR4,
  BAR5,
  UP1,
  UP2,
  UP3,
  UP4,
  UP5,
  UP6,
  UP7,
  BIG_T,
  BIG_B,
  BIG_TB,
  I_BOLT,
  I_SHED,
  I_LOCK,
  I_SAND1,
  I_SAND2,
  I_WARN,
  I_MAST,
  I_GEAR,
  I_CHECK,
  I_CROSS,
  I_SMILE,
  I_TEMP,
  I_PLUG,
  I_HEART,
  I_HEART2,
  I_HOUSE,
  I_CHART,
  I_IN,
  I_OUT,
  I_BUTTON,
  I_SCREEN,
  GLYPHS
};

constexpr uint8_t GLYPH[GLYPHS][8] = {
    // 8 rows of 5 dots, top first
    // a bar that fills to the right, on a base line
    {0, 16, 16, 16, 16, 16, 31, 0},
    {0, 24, 24, 24, 24, 24, 31, 0},
    {0, 28, 28, 28, 28, 28, 31, 0},
    {0, 30, 30, 30, 30, 30, 31, 0},
    {0, 31, 31, 31, 31, 31, 31, 0},
    // a column that fills upwards. All eight rows full is the display's own 0xFF
    {0, 0, 0, 0, 0, 0, 0, 31},
    {0, 0, 0, 0, 0, 0, 31, 31},
    {0, 0, 0, 0, 0, 31, 31, 31},
    {0, 0, 0, 0, 31, 31, 31, 31},
    {0, 0, 0, 31, 31, 31, 31, 31},
    {0, 0, 31, 31, 31, 31, 31, 31},
    {0, 31, 31, 31, 31, 31, 31, 31},
    // pieces of the two-line digits: top, bottom, both. The rest is 0xFF and spaces
    {31, 31, 0, 0, 0, 0, 0, 0},
    {0, 0, 0, 0, 0, 0, 31, 31},
    {31, 31, 0, 0, 0, 0, 31, 31},
    {3, 6, 12, 31, 6, 12, 8, 0},
    {4, 4, 21, 14, 4, 0, 31, 0},
    {14, 17, 17, 31, 27, 27, 31, 0},
    {31, 17, 14, 4, 10, 17, 31, 0},
    {31, 17, 10, 4, 14, 31, 31, 0},
    {31, 27, 27, 27, 31, 27, 31, 0},
    {21, 21, 14, 4, 4, 4, 4, 0},
    {0, 21, 14, 27, 14, 21, 0, 0},
    {0, 1, 3, 22, 28, 8, 0, 0},
    {0, 17, 27, 14, 27, 17, 0, 0},
    {0, 10, 10, 0, 17, 14, 0, 0},
    {4, 10, 10, 14, 14, 31, 31, 14},
    {10, 10, 31, 31, 31, 14, 4, 4},
    {0, 10, 31, 31, 14, 4, 0, 0},
    {0, 10, 21, 17, 10, 4, 0, 0},
    {4, 14, 31, 31, 27, 27, 27, 0},
    {1, 1, 5, 5, 21, 21, 21, 0},
    {4, 4, 21, 14, 4, 0, 31, 0},
    {4, 14, 21, 4, 4, 0, 31, 0},
    {0, 14, 17, 21, 17, 14, 0, 0},
    {31, 17, 17, 17, 31, 4, 14, 0},
};

constexpr char icon(int g) {
  return (char) (0x80 + g);
}

constexpr char ARROW = 0x7e, DEGREE = (char) 0xdf, SOLID = (char) 0xff;  // the display's own

inline bool is_glyph(char c) {
  return (uint8_t) c >= 0x80 && (uint8_t) c < 0x80 + GLYPHS;
}
}  // namespace ls
