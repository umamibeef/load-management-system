#pragma once
#include "esphome/core/defines.h"
#ifdef USE_LMS_REMOTE
#include "esphome/components/i2c/i2c.h"
#include "esphome/components/lcd_pcf8574/pcf8574_display.h"
#include <atomic>
#include <driver/spi_master.h>
#include <driver/temperature_sensor.h>
#include <esp_adc/adc_cali.h>
#include <esp_adc/adc_cali_scheme.h>
#include <esp_adc/adc_oneshot.h>
#include "lms_chain.h"
#include "lms_meter.h"
#include "lms_port.h"
#include "lms_ui.h"
#include "lms_lcd.h"

namespace esphome::lms {
class RemoteUnit : public Component, public i2c::I2CDevice {
 public:
  void set_french(bool fr) {  // before anybody picks a language in the menu
    ls::first_language = fr;
    box_.defaults();
  }

  void set_display(lcd_pcf8574::PCF8574LCDDisplay *d) { lcd_ = d; }

  void setup() override;
  void loop() override;
  void dump_config() override;

  float get_setup_priority() const override { return setup_priority::DATA; }

  void draw(lcd_pcf8574::PCF8574LCDDisplay &it);  // called by the display's lambda
  void control();                                 // the 1 ms loop
 protected:
  bool ask_(uint8_t address, const uint8_t *f, int n) {
    this->set_i2c_address(address);
    return this->write(f, n) == i2c::ERROR_OK;
  }

  bool answer_(uint8_t *d, int n) { return this->read(d, n) == i2c::ERROR_OK; }

  void setup_pins_();
  void setup_light_();
  bool setup_analog_();
  bool setup_chain_();
  void load_settings_();
  // The steps of control(), in order
  void read_inputs_();
  void write_outputs_();
  void move_chain_();
  void hand_over_();
  // The metering chips, from the main loop. The chain connects one of them at a time: the chosen one
  void choose_(int ch);
  bool reg_read_(uint8_t reg, uint8_t *d, int n);
  bool reg_write_(uint8_t reg, const uint8_t *d, int n);
  bool prepare_(int ch);
  void calibrate_();
  void meters_();
  void display_();
  void save_();
  // control task only
  uint16_t lit_[3] = {};  // what the RGB LED was last told
  ls::Box box_;
  ls::Ui ui_{box_};
  CanPort can_;
  ls::Chain chain_;
  spi_device_handle_t spi_ = nullptr;
  uint32_t drawn_ = 0, hour_ = 0, heard_at_ = 0;
  int rail_ = 0;
  // shared, under the lock
  portMUX_TYPE lock_ = portMUX_INITIALIZER_UNLOCKED;
  ls::Reading rd_[ls::CH];
  ls::Screen scr_;
  bool light_ = true;
  uint8_t blob_[ls::Box::SAVE_MAX];
  int blob_n_ = 0;
  uint8_t cal_ch_ = 255;
  int32_t cal_dv_ = 0, cal_ma_ = 0, sensor_[ls::CH] = {};
  std::atomic<bool> idle_{false}, no_display_{false}, full_{false}, spare_{true}, bus_off_{false}, restart_{false},
      erase_{false}, granted_{false};
  std::atomic<int> temp_{20}, meter_{-1}, modules_{0};
  // loop only
  Partition flash_;
  using Saved = ls::Store<1024>;
  static_assert(ls::Box::SAVE_MAX <= Saved::BODY);
  Saved store_;
  lcd_pcf8574::PCF8574LCDDisplay *lcd_ = nullptr;
  ls::LcdLoop<lcd_pcf8574::PCF8574LCDDisplay> door_;
  bool ready_[ls::CH] = {}, asked_ = false, chosen_ = false;
  int ch_ = 0, tries_[ls::CH] = {};
  uint32_t meter_at_ = 0, temp_at_ = 0, room_at_ = 0, blob_at_ = 0;
  adc_oneshot_unit_handle_t adc_ = nullptr;
  adc_cali_handle_t cali_ = nullptr;
  temperature_sensor_handle_t tsens_ = nullptr;
};
}  // namespace esphome::lms
#endif
