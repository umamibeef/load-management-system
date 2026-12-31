#pragma once
// Small helpers. No heap, no C library: the same files run on the ESP32, in the tests and in the web page.
#include <stdint.h>

namespace ls {
// CH: circuits in the largest box. BTNS: buttons beside the display
constexpr int CH = 16, BTNS = 4, BOXES = 4, COLS = 20, ROWS = 4, NAME = 20;

inline int len(const char *s) {
  int n = 0;
  while (s[n]) {
    n++;
  }
  return n;
}

inline void copy(char *d, const char *s, int max) {
  int i = 0;
  for (; i < max && s[i]; i++) {
    d[i] = s[i];
  }
  d[i] = 0;
}

// A name as this display can draw it: accents go, and so do the two characters its controller draws differently
inline void clean_name(char *d, const char *s, int max) {
  static const char L[] = "AAAAAAACEEEEIIIIDNOOOOOxOUUUUYTsaaaaaaaceeeeiiiidnooooo/ouuuuyty";
  int i = 0;
  while (*s && i < max) {
    const uint8_t a = (uint8_t) *s++;
    if (a < 0x80) {
      d[i++] = a < 0x20 || a == 0x7f ? ' ' : a == '\\' ? '/' : a == '~' ? '-' : (char) a;
      continue;
    }
    const uint8_t b = (uint8_t) *s;
    int more = a >= 0xf0 ? 3 : a >= 0xe0 ? 2 : a >= 0xc0 ? 1 : 0;
    uint8_t last = b;
    while (more-- && ((uint8_t) *s & 0xc0) == 0x80) {
      last = (uint8_t) *s++;
    }
    if (a == 0xc3) {
      d[i++] = L[b & 63];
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

inline bool same(const char *a, const char *b) {
  while (*a && *a == *b) {
    a++;
    b++;
  }
  return *a == *b;
}

// Rounded to the nearest, not toward zero
inline int32_t div_round(int32_t v, int32_t by) {
  return (v + (v < 0 ? -by / 2 : by / 2)) / by;
}

inline int32_t clampi(int32_t v, int32_t lo, int32_t hi) {
  return v < lo ? lo : v > hi ? hi : v;
}

// Builds a short text: Txt().s("Rest ").d(30).s(" s")
struct Txt {
  char b[44];
  int n = 0;

  Txt() { b[0] = 0; }

  Txt &c(char x) {
    if (n < 43) {
      b[n++] = x;
      b[n] = 0;
    }
    return *this;
  }

  Txt &s(const char *t, int max = 43) {
    for (int i = 0; t[i] && i < max; i++) {
      c(t[i]);
    }
    return *this;
  }

  Txt &d(int32_t v, int dec = 0) {  // dec = digits after the point
    char t[14];
    int k = 0;
    bool neg = v < 0;
    uint32_t u = neg ? 0u - (uint32_t) v : (uint32_t) v;
    do {
      t[k++] = (char) ('0' + u % 10);
      u /= 10;
      if (k == dec) {
        t[k++] = '.';
      }
    } while (u || k < dec + (dec ? 2 : 1));
    if (neg) {
      c('-');
    }
    while (k) {
      c(t[--k]);
    }
    return *this;
  }

  Txt &hex(uint32_t v, int digits) {
    while (digits--) {
      c("0123456789ABCDEF"[v >> (4 * digits) & 15]);
    }
    return *this;
  }

  Txt &pad(int w) {
    while (n < w) {
      c(' ');
    }
    return *this;
  }

  Txt &right(const Txt &t, int w) {
    for (int i = t.n; i < w; i++) {
      c(' ');
    }
    return s(t.b);
  }
};

struct Screen {
  char c[ROWS][COLS + 1];
#ifdef LMS_TEST
  static inline int lost = 0;  // letters cut off or written over: the tests want none
#else
  static constexpr int lost = 0;
#endif
  static void lose([[maybe_unused]] bool bad) {
#ifdef LMS_TEST
    lost += bad;
#endif
  }

  void clear() {
    for (auto &r : c) {
      for (int i = 0; i < COLS; i++) {
        r[i] = ' ';
      }
      r[COLS] = 0;
    }
  }

  void put(int r, int x, const char *t) {
    for (int i = 0; t[i]; i++) {
      if (x + i >= 0 && x + i < COLS) {
        lose(c[r][x + i] != ' ' && t[i] != ' ');
        c[r][x + i] = t[i];
      } else {
        lose(true);
      }
    }
  }

  void blank(int r) {
    for (int i = 0; i < COLS; i++) {
      c[r][i] = ' ';
    }
  }

  void put(int r, int x, const Txt &t) { put(r, x, t.b); }

  void right(int r, const char *t) { put(r, COLS - len(t), t); }

  void right(int r, const Txt &t) { right(r, t.b); }
};

struct Frame {
  uint32_t id = 0;
  bool ext = false;
  uint8_t n = 0, d[8] = {0};
};

template <class T, int N>
struct Queue {
  T q[N];
  int a = 0, k = 0;

  bool push(const T &x) {
    if (k == N) {
      return false;
    }
    q[(a + k++) % N] = x;
    return true;
  }

  bool pop(T &x) {
    if (!k) {
      return false;
    }
    x = q[a];
    a = (a + 1) % N;
    k--;
    return true;
  }
};

inline void put16(uint8_t *p, int32_t v) {
  p[0] = (uint8_t) v;
  p[1] = (uint8_t) (v >> 8);
}

inline void put32(uint8_t *p, int32_t v) {
  put16(p, v);
  put16(p + 2, v >> 16);
}

inline int32_t get16(const uint8_t *p) {
  return (int16_t) (p[0] | p[1] << 8);
}

inline int32_t get32(const uint8_t *p) {
  return (int32_t) ((uint32_t) p[0] | (uint32_t) p[1] << 8 | (uint32_t) p[2] << 16 | (uint32_t) p[3] << 24);
}
}  // namespace ls
