// Runs the base unit's network connection against inverter.py. Time runs 20 times as fast
#include <stdio.h>
#include <stdlib.h>
#include <chrono>
#include <thread>
#include "../../components/solaredge/link.h"

int main(int, char **v) {
  solaredge::Link l;
  l.inverter.want_charge = true;
  const int port = atoi(v[1]);
  const auto t0 = std::chrono::steady_clock::now();
  bool was = false;
  int ups = 0, whole = 0, slow = 0;
  uint32_t before = 0, now = 0;
  while (now < 200000) {
    const auto a = std::chrono::steady_clock::now();
    now = (uint32_t) std::chrono::duration_cast<std::chrono::milliseconds>(a - t0).count() * 20;
    l.step(now, 0x7F000001, port);
    slow += std::chrono::steady_clock::now() - a > std::chrono::milliseconds(20);
    ups += l.connected() && !was;
    was = l.connected();
    if (l.inverter.readings != before) {
      before = l.inverter.readings;
      whole += l.inverter.watts == 4321;
    }
    std::this_thread::sleep_for(std::chrono::microseconds(500));
  }
  const bool ok = ups == 7 && l.connected() && whole == (int) before && before > 30 && l.inverter.charge == 64 && l.inverter.grid == 1 && slow < 3;
  printf("%d connections, %u readings, %d right, charge %d, grid %d, %d slow steps: %s\n", ups, (unsigned) before, whole, l.inverter.charge,
         l.inverter.grid, slow, ok ? "pass" : "FAIL");
  l.step(now, 0, port);
  return !ok || l.connected();
}
