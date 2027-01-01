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
  // Letters. Names are sent and saved with these codes: never move them
  FIRST_ACCENT,
  GLYPHS = FIRST_ACCENT + 11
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
    // e acute, e grave, e circumflex, a grave, a circumflex, c cedilla, i, o and u circumflex, E acute, A grave
    {2, 4, 14, 17, 31, 16, 14, 0},
    {8, 4, 14, 17, 31, 16, 14, 0},
    {4, 10, 14, 17, 31, 16, 14, 0},
    {8, 4, 14, 1, 15, 17, 15, 0},
    {4, 10, 14, 1, 15, 17, 15, 0},
    {0, 14, 16, 16, 17, 14, 4, 12},
    {4, 10, 0, 12, 4, 4, 14, 0},
    {4, 10, 0, 14, 17, 17, 14, 0},
    {4, 10, 0, 17, 17, 19, 13, 0},
    {2, 4, 31, 16, 30, 16, 31, 0},
    {8, 4, 14, 17, 31, 17, 17, 0},
};
static_assert(FIRST_ACCENT == 36);

// The letter without its accent, and the second byte of its UTF-8. The first is always 0xC3
struct Accent {
  char plain, utf8;
};

constexpr int ACCENTS = GLYPHS - FIRST_ACCENT;
constexpr Accent ACCENT[ACCENTS] = {{'e', '\xa9'}, {'e', '\xa8'}, {'e', '\xaa'}, {'a', '\xa0'}, {'a', '\xa2'}, {'c', '\xa7'},
                                    {'i', '\xae'}, {'o', '\xb4'}, {'u', '\xbb'}, {'E', '\x89'}, {'A', '\x80'}};

constexpr int accent_at(char c) {  // -1: not one of these
  const int a = (uint8_t) c - 0x80 - FIRST_ACCENT;
  return a >= 0 && a < ACCENTS ? a : -1;
}

constexpr char icon(int g) {
  return (char) (0x80 + g);
}

constexpr char ARROW = 0x7e, DEGREE = (char) 0xdf, SOLID = (char) 0xff;  // the display's own

inline bool is_glyph(char c) {
  return (uint8_t) c >= 0x80 && (uint8_t) c < 0x80 + GLYPHS;
}

// A name as this display can draw it: the French accents above stay, as our codes, and other accents go. So do the two characters its controller draws differently
inline void clean_name(char *d, const char *s, int max) {
  static const char L[] = "AAAAAAACEEEEIIIIDNOOOOOxOUUUUYTsaaaaaaaceeeeiiiidnooooo/ouuuuyty";
  int i = 0;
  while (*s && i < max) {
    const uint8_t a = (uint8_t) *s++;
    if (a < 0x80) {
      d[i++] = a < 0x20 || a == 0x7f ? ' ' : a == '\\' ? '/' : a == '~' ? '-' : (char) a;
      continue;
    }
    if (accent_at((char) a) >= 0) {
      d[i++] = (char) a;  // it has been through here before
      continue;
    }
    const uint8_t b = (uint8_t) *s;
    int more = a >= 0xf0 ? 3 : a >= 0xe0 ? 2 : a >= 0xc0 ? 1 : 0;
    uint8_t last = b;
    while (more-- && ((uint8_t) *s & 0xc0) == 0x80) {
      last = (uint8_t) *s++;
    }
    if (a == 0xc3) {
      char c = L[b & 63];
      for (int k = 0; k < ACCENTS; k++) {
        if ((uint8_t) ACCENT[k].utf8 == b) {
          c = icon(FIRST_ACCENT + k);
        }
      }
      d[i++] = c;
    } else if (a == 0xc5 && (b & 0xfe) == 0x92) {
      d[i++] = b & 1 ? 'o' : 'O';
      if (i < max) {
        d[i++] = b & 1 ? 'e' : 'E';
      }
    } else {
      d[i++] = a == 0xe2 && (last == 0x98 || last == 0x99)   ? '\''
               : a == 0xe2 && (last == 0x93 || last == 0x94) ? '-'
                                                             : '?';
    }
  }
  d[i] = 0;
}
}  // namespace ls
