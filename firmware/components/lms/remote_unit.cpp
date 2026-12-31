#include "remote_unit.h"
#ifdef USE_LMS_REMOTE
#include "esphome/core/application.h"
#include <cmath>
#include <cstring>
#include <driver/ledc.h>
#include <esp_mac.h>
#include <esp_rom_sys.h>
#include <esp_system.h>

namespace esphome::lms {
static const char *const TAG = "lms";
// The controller's pins, from "GPIO allocation" in the design document
static constexpr gpio_num_t CLK = GPIO_NUM_6, LATCH = GPIO_NUM_7, DOWN = GPIO_NUM_15, UP = GPIO_NUM_16,
                            ALLOW = GPIO_NUM_17, CAN_LIGHT = GPIO_NUM_9,
                            BTN[ls::BTNS] = {GPIO_NUM_38, GPIO_NUM_37, GPIO_NUM_36, GPIO_NUM_35},
                            RGB[3] = {GPIO_NUM_14, GPIO_NUM_21, GPIO_NUM_47}, BEAT = GPIO_NUM_11;
// GPIO10, through 100 k over 10 k
static constexpr int CAN_TX = 12, CAN_RX = 13;
static constexpr adc_channel_t RAIL = ADC_CHANNEL_9;
static constexpr int PLENTY = 900;  // of 1024 places for settings, kept erased

static const char *reason() {
  switch (esp_reset_reason()) {
    case ESP_RST_POWERON:
      return "power on";
    case ESP_RST_SW:
      return "restart";
    case ESP_RST_PANIC:
      return "crash";
    case ESP_RST_INT_WDT:
    case ESP_RST_TASK_WDT:
    case ESP_RST_WDT:
      return "froze";
    case ESP_RST_BROWNOUT:
      return "low power";
    case ESP_RST_USB:
      return "USB";
    default:
      return "reset pin";
  }
}

void RemoteUnit::setup_pins_() {
  uint64_t outs = 1ull << BEAT | 1ull << LATCH | 1ull << ALLOW | 1ull << CAN_LIGHT, ins = 0;
  gpio_set_level(ALLOW, 1);  // high = ALL OFF
  gpio_set_level(LATCH, 1);
  for (auto p : BTN) {
    ins |= 1ull << p;
  }
  gpio_config_t o = {};
  o.pin_bit_mask = outs;
  o.mode = GPIO_MODE_OUTPUT;
  gpio_config(&o);
  gpio_config_t i = {};
  i.pin_bit_mask = ins;
  i.mode = GPIO_MODE_INPUT;
  gpio_config(&i);
}

// The RGB LED runs on the chip's own dimmer
void RemoteUnit::setup_light_() {
  ledc_timer_config_t lt = {};
  lt.speed_mode = LEDC_LOW_SPEED_MODE;
  lt.duty_resolution = LEDC_TIMER_12_BIT;
  lt.timer_num = LEDC_TIMER_0;
  lt.freq_hz = 5000;
  lt.clk_cfg = LEDC_AUTO_CLK;
  esp_err_t le = ledc_timer_config(&lt);
  for (int n = 0; n < 3; n++) {
    ledc_channel_config_t lc = {};
    lc.gpio_num = RGB[n];
    lc.speed_mode = LEDC_LOW_SPEED_MODE;
    lc.channel = (ledc_channel_t) n;
    lc.timer_sel = LEDC_TIMER_0;
    if (le == ESP_OK) {
      le = ledc_channel_config(&lc);
    }
  }
  if (le != ESP_OK) {
    ESP_LOGW(TAG, "No status light: %s", esp_err_to_name(le));
  }
}

// Mode 0: both kinds of shift register take a bit at the rising edge
bool RemoteUnit::setup_chain_() {
  spi_bus_config_t b = {};
  b.mosi_io_num = DOWN;
  b.miso_io_num = UP;
  b.sclk_io_num = CLK;
  b.quadwp_io_num = b.quadhd_io_num = -1;
  b.max_transfer_sz = ls::Chain::BYTES;
  spi_device_interface_config_t d = {};
  d.clock_speed_hz = 1000000;
  d.mode = 0;
  d.spics_io_num = -1;
  d.queue_size = 1;
  return spi_bus_initialize(SPI2_HOST, &b, SPI_DMA_DISABLED) == ESP_OK &&
         spi_bus_add_device(SPI2_HOST, &d, &spi_) == ESP_OK && spi_device_acquire_bus(spi_, portMAX_DELAY) == ESP_OK;
}

// Measures the 24 V behind the master switch
bool RemoteUnit::setup_analog_() {
  adc_oneshot_unit_init_cfg_t u = {};
  u.unit_id = ADC_UNIT_1;
  adc_oneshot_chan_cfg_t c = {};
  c.atten = ADC_ATTEN_DB_12;
  c.bitwidth = ADC_BITWIDTH_DEFAULT;
  adc_cali_curve_fitting_config_t k = {};
  k.unit_id = ADC_UNIT_1;
  k.chan = RAIL;
  k.atten = ADC_ATTEN_DB_12;
  k.bitwidth = ADC_BITWIDTH_DEFAULT;
  if (adc_oneshot_new_unit(&u, &adc_) != ESP_OK || adc_oneshot_config_channel(adc_, RAIL, &c) != ESP_OK ||
      adc_cali_create_scheme_curve_fitting(&k, &cali_) != ESP_OK) {
    return false;
  }
  return true;
}

// Every output is off, so this is the time to erase flash
void RemoteUnit::load_settings_() {
  static uint8_t d[Saved::BODY];
  bool found = flash_.find("settings") && store_.begin(&flash_, flash_.size());
  if (found) {
    int n = store_.load(d);
    if (n < 0 || !box_.load(d, n)) {
      box_.defaults();
      box_.settings_bad = true;
    }
  }
  if (flash_.size()) {
    for (int n = 0; n < 40 && store_.free() < PLENTY && store_.make_room(); n++) {
      App.feed_wdt();
    }
  }
}

void RemoteUnit::setup() {
  setup_pins_();
  setup_light_();
  if (!setup_analog_() || !setup_chain_()) {
    ESP_LOGE(TAG, "No analog input or no module chain: outputs stay off");
    this->mark_failed();
    return;
  }
  temperature_sensor_config_t t = TEMPERATURE_SENSOR_CONFIG_DEFAULT(-30, 50);
  if (temperature_sensor_install(&t, &tsens_) != ESP_OK || temperature_sensor_enable(tsens_) != ESP_OK) {
    tsens_ = nullptr;
  }
  load_settings_();
  esp_read_mac(box_.serial, ESP_MAC_BASE);
  box_.reset_reason = reason();
  ui_.version = ESPHOME_PROJECT_VERSION;
  ESP_LOGI(TAG, "Started after: %s", box_.reset_reason);
  can_.begin(CAN_TX, CAN_RX);
  start_task(this);
}

void RemoteUnit::read_inputs_() {
  int raw = 0, mv = 0;
  if (adc_oneshot_read(adc_, RAIL, &raw) == ESP_OK && adc_cali_raw_to_voltage(cali_, raw, &mv) == ESP_OK) {
    rail_ += (mv * 11 - rail_) / 4;
  }
  ls::BoxIn &in = box_.in;
  in.rail_mv = rail_;
  for (int i = 0; i < ls::CH; i++) {
    in.open_contact[i] = chain_.open_contact[i];
    in.out_on[i] = chain_.out_on[i];
  }
  in.modules = chain_.found;
  in.scanned = chain_.settled();
  in.chain_bad = chain_.broken;
  modules_ = chain_.found;
  for (int i = 0; i < ls::BTNS; i++) {
    in.button[i] = gpio_get_level(BTN[i]);
  }
  in.temp = temp_;
  in.no_display = no_display_;
  in.store_full = full_;
  in.bus_off = can_.bus_off;
  portENTER_CRITICAL(&lock_);
  for (int i = 0; i < ls::CH; i++) {
    in.rd[i] = rd_[i];
    sensor_[i] = box_.cset[i][ls::C_SENSOR];
  }
  portEXIT_CRITICAL(&lock_);
}

// LATCH low takes in every module's state, and its rising edge puts the bits of the last pass on the outputs. Then the
// new commands go down while the states come up
void RemoteUnit::move_chain_() {
  chain_.prepare(box_.circuits(), box_.out.cmd, meter_, box_.out.allow);
  gpio_set_level(ALLOW, !chain_.allow);
  gpio_set_level(LATCH, 0);
  esp_rom_delay_us(1);
  gpio_set_level(LATCH, 1);
  spi_transaction_t t = {};
  t.length = ls::Chain::BYTES * 8;
  t.tx_buffer = chain_.tx;
  t.rx_buffer = chain_.rx;
  if (spi_device_polling_transmit(spi_, &t) != ESP_OK) {
    memset(chain_.rx, 0xFF, sizeof(chain_.rx));  // counts as a bad pass
  }
  chain_.judge();
}

void RemoteUnit::write_outputs_() {
  move_chain_();
  gpio_set_level(BEAT, box_.out.beat);
  const uint16_t c[3] = {box_.out.r, box_.out.g, box_.out.b};
  for (int i = 0; i < 3; i++) {
    if (c[i] != lit_[i]) {
      lit_[i] = c[i];
      ledc_set_duty(LEDC_LOW_SPEED_MODE, (ledc_channel_t) i, c[i]);
      ledc_update_duty(LEDC_LOW_SPEED_MODE, (ledc_channel_t) i);
    }
  }
}

// Settings to save and a calibration go to the main loop, which may take its time
void RemoteUnit::hand_over_() {
  if (box_.dirty) {
    static uint8_t d[ls::Box::SAVE_MAX];
    int n = box_.save(d);
    bool taken = false;
    portENTER_CRITICAL(&lock_);
    if (!blob_n_) {
      memcpy(blob_, d, n);
      blob_n_ = n;
      taken = true;
    }
    portEXIT_CRITICAL(&lock_);
    if (taken) {
      box_.dirty = false;
    }
  }
  if (box_.cal_ch < ls::CH) {
    portENTER_CRITICAL(&lock_);
    cal_ch_ = box_.cal_ch;
    cal_dv_ = box_.cal_dv;
    cal_ma_ = box_.cal_ma;
    portEXIT_CRITICAL(&lock_);
    box_.cal_ch = 255;
  }
}

void RemoteUnit::control() {
  const uint32_t now = now_ms();
  read_inputs_();
  can_.service();
  ls::Frame f;
  for (int i = 0; i < 8 && can_.receive(f); i++) {
    box_.receive(f);
    if (now - heard_at_ > 80) {
      heard_at_ = now;
    }
  }
  gpio_set_level(CAN_LIGHT, heard_at_ && now - heard_at_ < 40);  // one blink for a message
  ui_.tick(now, box_.in.button);
  box_.in.hold = erase_;
  box_.tick(now);
  write_outputs_();
  for (int i = 0; i < 2 && box_.tx.pop(f); i++) {
    can_.send(f);
  }
  bool idle = true;
  for (bool on : box_.out.cmd) {
    idle &= !on;
  }
  idle_ = idle && !box_.testing;
  bus_off_ = can_.bus_off;
  granted_ = box_.in.hold && idle_;
  if (now - hour_ >= 3600000) {
    hour_ = now;
    box_.dirty |= spare_;  // energy, once an hour
  }
  if (ui_.forget_all) {
    ui_.forget_all = false;
    box_.defaults();
    box_.dirty = box_.restart = true;
  }
  hand_over_();
  if (box_.restart_now() && !box_.dirty) {
    restart_ = true;
  }
  if (now - drawn_ >= 100) {
    drawn_ = now;
    ui_.draw();
    portENTER_CRITICAL(&lock_);
    scr_ = ui_.scr;
    light_ = ui_.light;
    portEXIT_CRITICAL(&lock_);
  }
}

void RemoteUnit::loop() {
  meters_();
  display_();
  save_();
  const uint32_t now = now_ms();
  if (tsens_ && now - temp_at_ >= 5000) {
    temp_at_ = now;
    float t;
    if (temperature_sensor_get_celsius(tsens_, &t) == ESP_OK) {
      temp_ = (int) lroundf(t);
    }
  }
}

// ---- the metering chips. One question, then its answer at least 20 ms later, so the loop never waits
bool RemoteUnit::reg_read_(uint8_t reg, uint8_t *d, int n) {
  uint8_t f[40];
  if (!ask_(ls::METER_ADDRESS, f, ls::frame_read(f, reg, n))) {
    return false;
  }
  delay(20);
  if (!answer_(f, n + 3) || !ls::frame_good(f, n)) {
    return false;
  }
  memcpy(d, f + 2, n);
  return true;
}

bool RemoteUnit::reg_write_(uint8_t reg, const uint8_t *d, int n) {
  uint8_t f[40];
  if (!ask_(ls::METER_ADDRESS, f, ls::frame_write(f, reg, d, n))) {
    return false;
  }
  delay(20);
  return answer_(f, 1) && f[0] == 0x06;
}

// Amplifier gain 1 on both inputs, and our ranges. Written once to the chip's own memory
bool RemoteUnit::prepare_(int ch) {
  uint8_t c[4], r[4], g[6];
  if (!reg_read_(ls::REG_CONFIG, c, 4) || !reg_read_(ls::REG_RANGE, r, 4)) {
    return false;
  }
  if (!(c[3] & 0x3f) && (uint32_t) ls::get32(r) == ls::RANGES) {
    return true;
  }
  if ((uint32_t) ls::get32(r) != ls::RANGES_CHIP) {
    ESP_LOGW(TAG, "Module %d has unknown ranges %08x", ch, (unsigned) ls::get32(r));
  }
  if (!reg_read_(ls::REG_GAINS, g, 6)) {
    return false;
  }
  for (int i = 0; i < 3; i++) {
    ls::put16(g + 2 * i, (int32_t) ((uint32_t) (uint16_t) ls::get16(g + 2 * i) * ls::RATIO[i] / 1000));
  }
  c[3] &= 0xC0;
  ls::put32(r, ls::RANGES);
  uint8_t f[4];
  bool ok = reg_write_(ls::REG_GAINS, g, 6) && reg_write_(ls::REG_CONFIG, c, 4) &&
            reg_write_(ls::REG_RANGE, r, 4) && ask_(ls::METER_ADDRESS, f, ls::frame_save(f));
  delay(60);
  ok = ok && answer_(f, 1) && f[0] == 0x06;
  ESP_LOGI(TAG, "Module %d set up for our sensors: %s", ch, ok ? "ok" : "failed");
  return ok;
}

// New gain = old gain x real / shown. Volts, amps, then watts, with a heater as the load
void RemoteUnit::calibrate_() {
  int ch;
  int32_t dv, ma, rating;
  ls::Reading r;
  portENTER_CRITICAL(&lock_);
  ch = cal_ch_;
  dv = cal_dv_;
  ma = cal_ma_;
  cal_ch_ = 255;
  if (ch < ls::CH) {
    r = rd_[ch];
    rating = sensor_[ch];
  }
  portEXIT_CRITICAL(&lock_);
  if (ch >= ls::CH) {
    return;
  }
  uint8_t g[6], f[4];
  bool ok = r.valid && r.ma >= rating * 200 && reg_read_(ls::REG_GAINS, g, 6);
  if (ok) {
    int32_t p = r.dw < 0 ? -r.dw : r.dw,
            n[3] = {ls::new_gain((uint16_t) ls::get16(g), ma, r.ma),
                    ls::new_gain((uint16_t) ls::get16(g + 2), dv, r.dv),
                    ls::new_gain((uint16_t) ls::get16(g + 4), (int64_t) dv * ma / 1000, p)};
    for (int i = 0; i < 3; i++) {
      ok &= n[i] > 0;
      ls::put16(g + 2 * i, n[i]);
    }
  }
  ok = ok && reg_write_(ls::REG_GAINS, g, 6) && ask_(ls::METER_ADDRESS, f, ls::frame_save(f));
  delay(60);
  ok = ok && answer_(f, 1) && f[0] == 0x06;
  ESP_LOGI(TAG, "Module %d calibration: %s", ch, ok ? "ok" : "refused");
}

// The chain needs a few milliseconds to move the bus to another chip. meters_() waits 20 before it asks
void RemoteUnit::choose_(int ch) {
  ch_ = ch;
  meter_ = ch;
  chosen_ = true;
}

void RemoteUnit::meters_() {
  const uint32_t now = now_ms();
  if (now - meter_at_ < 20) {
    return;
  }
  meter_at_ = now;
  const int n = ls::clampi(modules_, 0, ls::CH);
  if (!n) {
    chosen_ = asked_ = false;
    ch_ = 0;
    return;
  }
  if (!chosen_) {
    choose_(ch_ < n ? ch_ : 0);
    return;
  }
  const int c = ch_;
  uint8_t f[40];
  if (!asked_) {
    int cal;
    portENTER_CRITICAL(&lock_);
    cal = cal_ch_;
    portEXIT_CRITICAL(&lock_);
    if (cal < n && cal != c) {
      choose_(cal);
      return;
    }
    calibrate_();
    bool ok = ready_[c] || prepare_(c);
    ready_[c] = ok;
    asked_ = ok && ask_(ls::METER_ADDRESS, f, ls::frame_read(f, ls::REG_DATA, 28));
    if (asked_) {
      return;
    }
  } else {
    asked_ = false;
    int32_t rating;
    portENTER_CRITICAL(&lock_);
    rating = sensor_[c];
    portEXIT_CRITICAL(&lock_);
    ls::Reading r;
    if (answer_(f, 31) && ls::frame_good(f, 28)) {
      ls::decode(f + 2, rating, r);
      r.answers = r.valid = true;
      r.at = now_ms();
      portENTER_CRITICAL(&lock_);
      rd_[c] = r;
      portEXIT_CRITICAL(&lock_);
      tries_[c] = 0;
      choose_((c + 1) % n);
      return;
    }
  }
  // Three tries before a chip counts as silent. A module without metering parts gets one a round
  if (++tries_[c] >= 3 || !rd_[c].answers) {
    portENTER_CRITICAL(&lock_);
    rd_[c].valid = false;
    portEXIT_CRITICAL(&lock_);
    ready_[c] = false;
    tries_[c] = 0;
    choose_((c + 1) % n);
  }
}

// ---- display. ESPHome's driver does the work. This part notices when it is unplugged or comes back
void RemoteUnit::display_() {
  const uint32_t now = now_ms();
  if (!lcd_) {
    return;
  }
  ls::Screen s;
  bool light;
  portENTER_CRITICAL(&lock_);
  s = scr_;
  light = light_;
  portEXIT_CRITICAL(&lock_);
  if (door_.ping_due(now, s, light)) {
    this->set_i2c_address(ls::DISPLAY_ADDRESS);
    uint8_t v = 0;
    bool there = this->read(&v, 1) == i2c::ERROR_OK;
    no_display_ = !there;
    door_.pinged(now, there, v, light, *lcd_);
  }
  door_.step(now, s, light, *lcd_);
}

void RemoteUnit::draw(lcd_pcf8574::PCF8574LCDDisplay &it) {
  for (int r = 0; r < ls::ROWS; r++) {
    it.print(0, r, door_.shown.c[r]);
  }
}

// ---- saving. Writes any time, erases only with every output off
void RemoteUnit::save_() {
  const uint32_t now = now_ms();
  if (!flash_.size()) {
    return;
  }
  static uint8_t d[ls::Box::SAVE_MAX];
  int n;
  portENTER_CRITICAL(&lock_);
  n = blob_n_;
  if (n) {
    memcpy(d, blob_, n);
  }
  portEXIT_CRITICAL(&lock_);
  if (n) {
    if (!blob_at_) {
      blob_at_ = now;
    }
    if (store_.add(d, n)) {
      portENTER_CRITICAL(&lock_);
      blob_n_ = 0;
      portEXIT_CRITICAL(&lock_);
      blob_at_ = 0;
      full_ = false;
    } else if (now - blob_at_ > 10000) {
      full_ = true;
    }
  }
  spare_ = store_.free() > 32;
  // The control task holds the outputs off meanwhile
  if (idle_ && now - room_at_ >= 1000 && store_.free() < PLENTY) {
    room_at_ = now;
    erase_ = true;
    delay(5);
    if (granted_) {
      store_.make_room();
    }
    erase_ = false;
  }
  if (restart_ && !n) {
    ESP_LOGI(TAG, "Restarting");
    delay(50);
    esp_restart();
  }
}

void RemoteUnit::dump_config() {
  ESP_LOGCONFIG(
      TAG,
      "LMS remote unit\n  Number: %d\n  Circuits: %d\n  Started after: %s\n  Free places for settings: %d",
      box_.number, box_.circuits(), box_.reset_reason, (int) store_.free());
}
}  // namespace esphome::lms
#endif
