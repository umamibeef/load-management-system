#!/bin/sh
# Builds the firmware's logic for this computer and runs every test, eight parts at a time
cd "$(dirname "$0")" && T=$(mktemp -d) || exit 1
for f in test.cpp ../components/lms/lms_*.cpp; do
  c++ -std=c++17 -DLMS_TEST -O1 -g -Wall -Wextra -fsanitize=address,undefined -c -o "$T/$(basename "$f").o" "$f" &
done
wait
if c++ -fsanitize=address,undefined -o "$T/test" "$T"/*.o; then
  for i in 0 1 2 3 4 5 6 7; do
    { "$T/test" $i 8 2>&1 || echo "part $i failed"; } > "$T/$i.txt" &
  done
  wait
  cat "$T"/[0-7].txt | grep -v "^= "
  cat "$T"/[0-7].txt | awk '/^= /{p++; t+=$2; g+=$3; b+=$4} /^part .* failed$/{f=1}
    END{printf "%d tests, %d checks passed, %d failed\n", t, g, b; exit f || p != 8}'
  r=$?
else
  r=1
fi
rm -r "$T"
exit $r
