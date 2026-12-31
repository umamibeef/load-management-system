#!/bin/sh
# Compares the simulator's LCD driver with ESPHome's own. Give it the folder that holds lcd_display.cpp/.h and pcf8574_display.cpp/.h from ESPHome's source
[ -f "$1/lcd_display.cpp" ] || { echo "Usage: $0 FOLDER, with lcd_display.cpp, lcd_display.h, pcf8574_display.cpp and pcf8574_display.h from ESPHome"; exit 2; }
S=$(cd "$1" && pwd); cd "$(dirname "$0")" && T=$(mktemp -d) && mkdir -p "$T/esphome/components/lcd_base" "$T/esphome/components/lcd_pcf8574" && cp "$S"/lcd_display.* "$T/esphome/components/lcd_base/" && cp "$S"/pcf8574_display.* "$T/esphome/components/lcd_pcf8574/" &&
c++ -std=c++20 -O1 -fsanitize=address,undefined -I "$T" -I esphome_stub -o "$T/run" lcd_esphome.cpp "$T"/esphome/components/*/*.cpp && "$T/run"; r=$?; rm -r "$T"; exit $r
