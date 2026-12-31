#pragma once
// Just enough of ESPHome to run its LCD driver on a computer and record what it sends
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <functional>
#include <string>
#include <utility>
#include <vector>
#define HOT
#define ESPDEPRECATED(a, b)
#define ESPHOME_LOG_TAG(t, n) [[maybe_unused]] static const char *const t = n
#define ESP_LOGW(...)
#define ESP_LOGCONFIG(...)
#define LOG_I2C_DEVICE(x)
#define LOG_UPDATE_INTERVAL(x)
struct Sent { uint64_t at; uint8_t v; }; extern std::vector<Sent> sent; extern uint64_t clock_us;
namespace esphome {
inline void delay(uint32_t ms) { clock_us += ms * 1000; } inline void delayMicroseconds(uint32_t us) { clock_us += us; } inline uint32_t millis() { return 1000; }
struct Component { virtual ~Component() = default; virtual void setup() {} virtual void dump_config() {} virtual float get_setup_priority() const { return 0; } bool setup_check(bool ok) { return ok; } };
struct PollingComponent : Component { virtual void update() = 0; };
namespace setup_priority { constexpr float PROCESSOR = 400; }
struct ESPTime { size_t strftime(char *, size_t, const char *) { return 0; } };
}
