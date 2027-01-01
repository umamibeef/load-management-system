#!/bin/sh
# Tests the base unit's connection to an inverter: good answers, answers in pieces, refusals, silence, a hang-up and rubbish. 10 seconds
cd "$(dirname "$0")" && T=$(mktemp -d) && c++ -std=c++17 -O1 -Wall -Wextra -fsanitize=address,undefined -o "$T/run" inverter.cpp || exit 1
python3 inverter.py > "$T/port" 2> "$T/log" & P=$!
while [ ! -s "$T/port" ]; do kill -0 $P || exit 1; sleep .1; done
"$T/run" "$(cat "$T/port")"; r=$?
kill $P 2>/dev/null; cat "$T/log"; grep -q Traceback "$T/log" && r=1; rm -r "$T"; exit $r
