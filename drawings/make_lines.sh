#!/bin/sh
# Makes the black line drawings of the guides: docs/images/line-*.png, and lines.json with the points their labels show.
# Run after make_box_3d.py and make_base_3d.py, then run docs/make_guides.py. Needs Google Chrome and Blender 5. Under a minute.
cd "$(dirname "$0")" || exit 1; O="$PWD/../docs/images"; D=$(mktemp -d); mkdir "$D/a" "$D/b" "$D/c" "$D/f"
C=${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
for v in neutral two240; do
  "$C" --headless --use-angle=metal --allow-file-access-from-files --user-data-dir="$D/c$v" --virtual-time-budget=8000 --dump-dom "file://$PWD/box-3d.html#v=$v&dump=1" 2>/dev/null > "$D/$v.html" &
done; python3 make_base_3d.py --json "$D/base.json" >/dev/null; wait
python3 - "$D" <<'P' || exit 1
import html, json, re, sys
for v in ("neutral", "two240"):
    d = json.loads(html.unescape(re.search(r"<body[^>]*>(.*)</body>", open(f"{sys.argv[1]}/{v}.html").read(), re.S)[1])); json.dump(d, open(f"{sys.argv[1]}/{v}.json", "w"))
P
draw() { d=$1; shift; "$B" -b --factory-startup -P draw_lines.py -- "$D" "$D/$d" "${WIDTH:-2600}" "$@" > "$D/$d/log.txt" 2>&1; }
draw a line-remote line-circuit & draw b line-base line-sockets & draw c line-mounted line-below line-display & LANGUAGE_OF_DISPLAY=-fr draw f line-remote line-mounted line-display & wait
for d in a b c f; do if [ ! -f "$D/$d/lines.json" ]; then tail -25 "$D/$d/log.txt"; exit 1; fi; done
cp "$D"/[abc]/line-*.png "$O/"; for n in remote mounted display; do cp "$D/f/line-$n.png" "$O/line-$n-fr.png"; done  # the display in French
python3 - "$D" "$O" <<'P'
import json, sys
json.dump({k: v for d in "abc" for k, v in json.load(open(f"{sys.argv[1]}/{d}/lines.json")).items()}, open(sys.argv[2]+"/lines.json", "w"), indent=1)
P
rm -r "$D"
