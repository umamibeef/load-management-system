#!/bin/sh
# Renders the five pictures of the house: docs/images/house-*.jpg, and all five on one sheet, docs/images/why.jpg.
# Needs Blender and Chrome. SAMPLES=16 PERCENT=40 gives a quick look.
cd "$(dirname "$0")" || exit 1; O="$PWD/../docs/images"; D=$(mktemp -d)
C=${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
shot() { "$C" --headless --hide-scrollbars --allow-file-access-from-files --user-data-dir="$D/c" --window-size="$2" --screenshot="$D/$1.shot.png" "file://$D/$1.html" >/dev/null 2>&1; }
for n in grid-on without-lms with-lms cooking grid-back; do
  "$B" -b --factory-startup -P render_house.py -- "$D/$n.png" "${SAMPLES:-160}" "${PERCENT:-100}" $n > "$D/log.txt" 2>&1; grep -q Traceback "$D/log.txt" && { cat "$D/log.txt"; exit 1; }
done
python3 label_house.py "$D" || exit 1
for n in grid-on without-lms with-lms cooking grid-back; do shot $n 2400,1860; sips -Z 1800 -s format jpeg -s formatOptions 84 "$D/$n.shot.png" --out "$O/house-$n.jpg" >/dev/null; done
shot why 2000,3560; sips -s format jpeg -s formatOptions 84 "$D/why.shot.png" --out "$O/why.jpg" >/dev/null; rm -r "$D"
