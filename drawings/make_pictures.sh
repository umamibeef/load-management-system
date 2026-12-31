#!/bin/sh
# Makes the pictures of the controller and modules on their rail. Run after make_box_3d.py. Needs Google Chrome and Blender 5.
# box-3d.html gives the shapes, render_rail.py renders them. About a minute.
cd "$(dirname "$0")" || exit 1; O="$PWD/../docs/images"; D=$(mktemp -d)
C=${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
for v in neutral four; do
  "$C" --headless --use-angle=metal --allow-file-access-from-files --user-data-dir="$D/c$v" --virtual-time-budget=8000 --dump-dom "file://$PWD/box-3d.html#v=$v&only=rail&dump=1" 2>/dev/null > "$D/$v.html" &
done; wait
python3 - "$D" <<'P' || exit 1
import html, json, re, sys
for v in ("neutral", "four"):
    d = json.loads(html.unescape(re.search(r"<body[^>]*>(.*)</body>", open(f"{sys.argv[1]}/{v}.html").read(), re.S)[1])); json.dump(d, open(f"{sys.argv[1]}/{v}.json", "w"))
P
"$B" -b --factory-startup -P render_rail.py -- "$D" "$D" "${SAMPLES:-160}" > "$D/log.txt" 2>&1; grep -q Traceback "$D/log.txt" && { cat "$D/log.txt"; exit 1; }
P="<p style=left:25%><span>1 circuit</span></p><p style=left:50.4%><span>4 circuits</span></p><p style=left:75%><span>16 circuits</span></p>"
echo "<body style='margin:0;position:relative'><img src=rail-modules.png style='display:block'>$P<style>p{position:absolute;bottom:36px;transform:translateX(-50%);margin:0;white-space:nowrap;font:600 32px Helvetica,Arial;color:#1b2124}span{background:#fff;padding:8px 18px}</style>" > "$D/t.html"
"$C" --headless --hide-scrollbars --allow-file-access-from-files --user-data-dir="$D/ct" --window-size=1920,1200 --screenshot="$D/labelled.png" "file://$D/t.html" >/dev/null 2>&1; mv "$D/labelled.png" "$D/rail-modules.png"
for n in rail-loaded rail-add controller-case switching-case rail-modules; do sips -s format jpeg -s formatOptions 88 "$D/$n.png" --out "$O/$n.jpg" >/dev/null; done; rm -r "$D"
