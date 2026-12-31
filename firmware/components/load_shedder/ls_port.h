#pragma once
// The ESP32's side: CAN, saved settings in flash, and the control task that both kinds of unit run in.
#include "esphome/core/component.h"
#include "esphome/core/log.h"
#include <driver/gpio.h>
#include <driver/twai.h>
#include <esp_partition.h>
#include <esp_task_wdt.h>
#include <esp_timer.h>
#include <freertos/FreeRTOS.h>
#include <freertos/semphr.h>
#include <freertos/task.h>
#include "ls_store.h"

namespace esphome::load_shedder {
class CanPort {
 public:
  bool bus_off = false;

  void begin(int tx, int rx) {
    twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT((gpio_num_t) tx, (gpio_num_t) rx, TWAI_MODE_NORMAL);
    g.tx_queue_len = 32;
    g.rx_queue_len = 32;
    g.alerts_enabled = TWAI_ALERT_BUS_OFF | TWAI_ALERT_BUS_RECOVERED;
    twai_timing_config_t t = TWAI_TIMING_CONFIG_50KBITS();
    twai_filter_config_t f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
    ok_ = twai_driver_install(&g, &t, &f) == ESP_OK && twai_start() == ESP_OK;
    bus_off = !ok_;
  }

  void service() {  // never waits
    uint32_t a = 0;
    if (!ok_ || twai_read_alerts(&a, 0) != ESP_OK) {
      return;
    }
    if (a & TWAI_ALERT_BUS_OFF) {
      bus_off = true;
      twai_initiate_recovery();
    }
    if (a & TWAI_ALERT_BUS_RECOVERED) {
      bus_off = twai_start() != ESP_OK;
    }
  }

  bool receive(ls::Frame &f) {
    twai_message_t m = {};
    if (!ok_ || twai_receive(&m, 0) != ESP_OK) {
      return false;
    }
    f = ls::Frame();
    f.id = m.identifier;
    f.ext = m.extd;
    f.n = m.rtr ? 0 : m.data_length_code > 8 ? 8 : m.data_length_code;
    for (int i = 0; i < f.n; i++) {
      f.d[i] = m.data[i];
    }
    return true;
  }

  // Full: nobody is listening, so old messages go
  void send(const ls::Frame &f) {
    twai_message_t m = {};
    m.identifier = f.id;
    m.extd = f.ext;
    m.data_length_code = f.n;
    for (int i = 0; i < f.n; i++) {
      m.data[i] = f.d[i];
    }
    if (ok_ && !bus_off && twai_transmit(&m, 0) == ESP_ERR_TIMEOUT) {
      twai_clear_transmit_queue();
    }
  }

 protected:
  bool ok_ = false;
};

class Partition : public ls::Flash {
 public:
  bool find(const char *name) {
    p_ = esp_partition_find_first(ESP_PARTITION_TYPE_DATA, ESP_PARTITION_SUBTYPE_ANY, name);
    return p_ != nullptr;
  }

  uint32_t size() const { return p_ ? p_->size : 0; }

  bool read(uint32_t a, uint8_t *d, uint32_t n) override { return esp_partition_read(p_, a, d, n) == ESP_OK; }

  // Lets the control task catch up between pieces
  bool write(uint32_t a, const uint8_t *d, uint32_t n) override {
    bool ok = esp_partition_write(p_, a, d, n) == ESP_OK;
    vTaskDelay(pdMS_TO_TICKS(3));
    return ok;
  }

  bool erase(uint32_t a) override { return esp_partition_erase_range(p_, a, ls::SECTOR) == ESP_OK; }

 protected:
  const esp_partition_t *p_ = nullptr;
};

inline uint32_t now_ms() {
  return (uint32_t) (esp_timer_get_time() / 1000);
}

// One pass a millisecond, above everything else ESPHome does. If a pass hangs, the chip's own watchdog restarts it
template <class T>
void start_task(T *t) {
  xTaskCreatePinnedToCore(
      [](void *p) {
        esp_task_wdt_add(nullptr);
        TickType_t at = xTaskGetTickCount();
        while (true) {
          static_cast<T *>(p)->control();
          esp_task_wdt_reset();
          vTaskDelayUntil(&at, pdMS_TO_TICKS(1));
          if (xTaskGetTickCount() - at > pdMS_TO_TICKS(50)) {
            at = xTaskGetTickCount();
          }
        }
      },
      "load_shedder", 6144, t, 20, nullptr, 1);
}
}  // namespace esphome::load_shedder
