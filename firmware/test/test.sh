#!/bin/sh
# Builds the firmware's logic for this computer and runs every test
cd "$(dirname "$0")" && T=$(mktemp -d) && c++ -std=c++17 -DLS_TEST -O1 -g -Wall -Wextra -fsanitize=address,undefined -o "$T/test" test.cpp ../components/load_shedder/ls_*.cpp && "$T/test"; r=$?; rm -r "$T"; exit $r
