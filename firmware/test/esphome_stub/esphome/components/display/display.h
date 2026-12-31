#pragma once
#include "esphome/core/component.h"
namespace esphome::display { template<class T> using DisplayWriter = std::function<void(T &)>; }
