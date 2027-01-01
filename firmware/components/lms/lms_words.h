#pragma once
// The display and the base unit's page in English or French. The code holds the English; lms_words.cpp holds the French.
#include "lms_glyph.h"

namespace ls {
inline bool french = false;            // what this unit speaks now
inline uint8_t first_language = 0;     // what a unit speaks before anybody changes it: 0 English, 1 French

inline void speak(bool fr) {
  french = fr;
  point = fr ? ',' : '.';
}

// The text in the unit's language. where: when one English word needs two French ones
const char *tr(const char *en, const char *where = nullptr);

// Our accent codes as UTF-8, for the web page and the log. d needs 2 bytes for each letter, and 1
inline void utf8(char *d, const char *s) {
  for (; *s; s++) {
    if (const int a = accent_at(*s); a >= 0) {
      *d++ = (char) 0xc3;
      *d++ = ACCENT[a].utf8;
    } else {
      *d++ = *s;
    }
  }
  *d = 0;
}

#ifdef LMS_TEST
inline char untranslated[60] = "";  // the last text without French: the tests want none
#endif
}  // namespace ls
