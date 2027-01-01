#pragma once
// A pretend house: contactors, feedback contacts, meters, relays, buttons and cable. The real firmware runs against it.
#include "../components/lms/lms_base.h"
#include "../components/lms/lms_ui.h"
#include "../simulator/lcd_chip.h"

namespace ls {
struct Circuit {
  int32_t load_w = 3000, volts = 240;
  bool welded = false, coil_open = false, relay_short = false, meter_dead = false, module_out = false, reversed = false,
       output_stuck = false, load_off = false, no_volts = false, no_amps = false,
       no_meter = false;  // no_meter: a module without the metering parts
  bool closed = false;
  uint32_t since = 0;
  int ct_on = -1;
};

struct House {
  Box box;
  Ui ui{box};
  Base base;
  Circuit c[CH];
  int fitted = 4;
  bool cable = true, base_power = true, watchdog_stuck = false, stalled = false, screen_ok = true, trunk = true;
  int32_t trunk_mv = 23500;
  int temp = 20;
  bool button[BTNS] = {};
  int counted = 0;  // the modules the chain was set up with, 0 = still counting
  uint32_t t = 0, beat_at = 0, poll = 0, drawn = 0;
  bool beat = false, rail = false;
  int slot = 0;
  int box_frames = 0, base_frames = 0;

  House() {
    for (int i = 0; i < 6; i++) {
      box.serial[i] = (uint8_t) (0xA0 + i);
    }
    base.contact = true;
  }

  void reboot() {
    uint8_t d[Box::SAVE_MAX];
    int n = box.save(d);
    uint8_t s[6];
    for (int i = 0; i < 6; i++) {
      s[i] = box.serial[i];
    }
    box.~Box();
    new (&box) Box();
    box.load(d, n);
    for (int i = 0; i < 6; i++) {
      box.serial[i] = s[i];
    }
    ui.~Ui();
    new (&ui) Ui(box);
    base_t0 = t;
    counted = 0;
    door.restart(t);
    beat = false;
    beat_at = t - 1000;
    box.reset_reason = "restart";
  }

  uint32_t base_t0 = 0;
  Door door;

  void step() {  // one millisecond
    t++;
    const uint32_t bt = t - base_t0;
    // hardware: the watchdog holds the master switch for up to 92 ms after the last beat
    if (box.out.beat != beat) {
      beat = box.out.beat;
      beat_at = t;
    }
    rail = trunk && (watchdog_stuck || (t - beat_at < 60 && bt > 5));
    box.in.rail_mv = rail ? trunk_mv - 500 : 0;
    box.in.temp = temp;
    // The chain ends at the first module that is not there
    int modules = 0;
    while (modules < fitted && !c[modules].module_out) {
      modules++;
    }
    box.in.modules = modules;
    box.in.scanned = bt > 15;
    if (modules != box.circuits()) {
      box.in.chain_bad |= counted && counted == box.circuits();
    } else if (box.in.scanned) {
      counted = modules;
    }
    for (int i = 0; i < CH; i++) {
      Circuit &k = c[i];
      bool has = i < modules,
           out = has && rail && !k.relay_short && ((box.out.cmd[i] && box.out.allow) || k.output_stuck), coil = out && !k.coil_open;
      bool want = coil || k.welded;
      if (want == k.closed) {
        k.since = t;
      } else if (t - k.since > 25) {
        k.closed = want;
        k.since = t;
      }
      box.in.open_contact[i] = !has || !k.closed;
      box.in.out_on[i] = out;
    }
    for (int i = 0; i < BTNS; i++) {
      box.in.button[i] = button[i];
    }
    if (++poll >= 40) {  // the slow side reads one module every 40 ms
      poll = 0;
      int i = slot;
      slot = slot + 1 < modules ? slot + 1 : 0;
      Circuit &k = c[i];
      Reading &r = box.in.rd[i];
      if (i < modules && !k.meter_dead && !k.no_meter) {
        int src = k.ct_on >= 0 ? k.ct_on : i;
        Circuit &q = c[src];
        bool on = q.closed && !q.load_off;
        r.answers = r.valid = true;
        r.at = bt;
        r.dv = k.closed && !k.no_volts ? k.volts * 10 : 0;
        r.ma = on && !k.no_amps ? q.load_w * 1000 / q.volts : 0;
        r.dw = (k.reversed ? -1 : 1) * (k.closed && on && !k.no_volts && !k.no_amps ? q.load_w * 10 : 0);
        r.mhz = 60000;
        r.pf = on ? 1000 : 0;
      } else {
        r.valid = false;
      }
    }
    if (!stalled) {
      ui.tick(bt, box.in.button);
      box.tick(bt);
      if (t - drawn >= 100) {
        drawn = t;
        [[maybe_unused]] const int was = Screen::lost;
        ui.draw();
#ifdef LMS_TEST
        static int told = 0;
        if (Screen::lost > was && told++ < 5) {
          for (auto &r : ui.scr.c) {
            printf("  does not fit: |%s|\n", r);
          }
        }
#endif
      }
      box.in.no_display = door.tick(t, ui.scr, ui.light);
    }
    base.day = t / 86400000u;
    if (base_power) {
      base.tick(t);
    }
    Frame f;
    while (box.tx.pop(f)) {
      if (cable && base_power) {
        base.receive(f);
        box_frames++;
      }
    }
    while (base.tx.pop(f)) {
      if (cable && base_power) {
        box.receive(f);
        base_frames++;
      }
    }
    if (box.restart_now()) {
      reboot();
    }
    if (ui.forget_all) {
      ui.forget_all = false;
      box.defaults();
      box.restart = true;
    }
  }

  void run(uint32_t ms) {
    while (ms--) {
      step();
    }
  }

  void press(int b, uint32_t ms = 80) {
    button[b] = true;
    run(ms);
    button[b] = false;
    run(120);
  }

  void menu() {
    button[0] = button[3] = true;
    run(2200);
    button[0] = button[3] = false;
    run(200);
  }
};
}  // namespace ls
