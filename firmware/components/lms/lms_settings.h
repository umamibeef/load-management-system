#pragma once
// Every setting of a remote unit: one table feeds the menus, CAN, the limits and the saved copy.
#include "lms_words.h"

namespace ls {
enum Fmt : uint8_t { F_NUM, F_TENTH, F_YESNO, F_SHOW, F_MODE, F_NEVER0, F_ALWAYS0, F_VOLT, F_CYCLE, F_LANG };

struct Def {
  const char *name;
  const char *unit;
  int32_t lo, hi, step, def;
  Fmt fmt;
};

enum BoxKey : uint8_t {
  K_CIRCUITS,
  K_PERMIT,
  K_REST,
  K_HOLD,
  K_FORCE_MAX,
  K_CONTACT,
  K_LOW24,
  K_COLD,
  K_HOT,
  K_TEMP_ADJ,
  K_TEST_DAYS,
  K_SHOW,
  K_LIGHT,
  K_HOME,
  K_SCROLL,
  K_RGB,
  K_CODE,
  K_REPORT,
  K_CYCLE,
  K_CYCLE_S,
  K_LANG,
  BOX_KEYS
};

constexpr Def BOX_DEF[BOX_KEYS] = {
    {"Circuits", "", 0, CH, 1, 0, F_NUM},         // confirmed by a person
    {"Permit limit", "s", 1, 3, 1, 3, F_NUM},    // may only be made stricter than 3 s
    {"Rest time", "s", 30, 600, 10, 30, F_NUM},  // never below 30 s
    {"Hold to force", "s", 3, 10, 1, 3, F_NUM},
    {"Forced for", "min", 0, 1440, 30, 0, F_NEVER0},  // 0 = until someone ends it, or a restart
    {"Contactor", "ms", 200, 2000, 100, 500, F_NUM},
    {"Low 24 V", "V", 185, 230, 5, 190, F_TENTH},
    {"Too cold", "C", -25, 10, 1, -25, F_NUM},
    {"Too hot", "C", 30, 55, 1, 55, F_NUM},
    {"Temp. adjust", "C", -30, 10, 1, 0, F_NUM},  // set on the bench
    {"Test every", "d", 7, 35, 1, 35, F_NUM},
    {"Home shows", "", 0, 3, 1, 0, F_SHOW},
    {"Light off", "min", 0, 60, 1, 5, F_ALWAYS0},
    {"Home after", "s", 15, 300, 15, 60, F_NUM},
    {"Scroll names", "", 0, 1, 1, 1, F_YESNO},
    {"Status light", "%", 10, 100, 10, 100, F_NUM},
    {"Menu code", "", 0, 9999, 1, 0, F_NEVER0},  // 0 = no code
    {"Report every", "s", 1, 5, 1, 1, F_NUM},
    {"Also show", "", 0, 3, 1, 0, F_CYCLE},  // what the home screen takes turns with
    {"Turns of", "s", 5, 60, 5, 10, F_NUM},
    {"Language", "", 0, 1, 1, 0, F_LANG},
};

enum CircKey : uint8_t { C_MODE, C_CHECKED, C_VOLTS, C_SENSOR, C_BREAKER, C_FORCE, C_REVERSE, C_HAS_V, C_HAS_A, CIRC_KEYS };

constexpr Def CIRC_DEF[CIRC_KEYS] = {
    {"Mode", "", 0, 1, 1, 0, F_MODE},             // forced on is never saved
    {"Wiring checked", "", 0, 1, 1, 0, F_YESNO},  // only the wiring check can set it
    {"Voltage", "V", 120, 240, 120, 240, F_VOLT},
    {"Sensor rating", "A", 5, 200, 5, 50, F_NUM},
    {"Breaker", "A", 15, 60, 5, 40, F_NUM},  // warns above 80 % of it
    {"May force on", "", 0, 1, 1, 1, F_YESNO},
    {"May send back", "", 0, 1, 1, 0, F_YESNO},  // reverse power is expected, for example solar or a battery
    // Never set by hand: a sensor counts as plugged in once it has read something. The wiring check starts this over
    {"Volts sensor", "", 0, 1, 1, 0, F_YESNO},
    {"Amps sensor", "", 0, 1, 1, 0, F_YESNO},
};

inline Txt show_value(const Def &d, int32_t v) {
  static const char *const SHOW[] = {"watts", "amps", "volts", "W then A"};
  Txt t;
  switch (d.fmt) {
    case F_YESNO:
      return t.s(tr(v ? "yes" : "no"));
    case F_SHOW:
      return t.s(tr(SHOW[v & 3]));
    case F_CYCLE: {
      static const char *const C[] = {"nothing", "total", "graph", "both"};
      return t.s(tr(C[v & 3]));
    }
    case F_LANG:
      return v ? t.s("fran").c(icon(FIRST_ACCENT + 5)).s("ais") : t.s("English");
    case F_MODE:
      return t.s(tr(v == 0 ? "auto" : v == 1 ? "off" : "on"));
    case F_NEVER0:
      if (!v) {
        return t.s(tr("none"));
      }
      break;
    case F_ALWAYS0:
      if (!v) {
        return t.s(tr("never"));
      }
      break;
    default:
      break;
  }
  t.d(v, d.fmt == F_TENTH);
  if (d.unit[0]) {
    t.c(' ').s(d.unit[0] == 'd' ? tr(d.unit) : d.unit);
  }
  return t;
}
}  // namespace ls
