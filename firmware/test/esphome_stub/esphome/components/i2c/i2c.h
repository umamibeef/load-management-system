#pragma once
#include "esphome/core/component.h"
namespace esphome::i2c { struct I2CDevice { bool write_bytes(uint8_t a, const uint8_t *, uint8_t) { clock_us += 200; sent.push_back({clock_us, a}); return true; } }; }
