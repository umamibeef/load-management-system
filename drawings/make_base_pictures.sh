#!/bin/sh
# Makes the rendered pictures of the base unit. Run after make_base_3d.py. Needs Google Chrome and Blender 5. A few minutes.
# SAMPLES=32 sh make_base_pictures.sh x0.5 base-unit   makes a quick half-size draft of one picture in the folder $DRAFT
cd "$(dirname "$0")" || exit 1; O="$PWD/../docs/images"; D=$(mktemp -d)
export CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"; B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
python3 make_base_3d.py --json "$D/base.json" && python3 - "$D" <<'P' || exit 1
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
d = sys.argv[1]
def label(q):   # 16 dots to the mm
    n, s = q; w, h = round(s["w"]*4), round(s["h"]*4); open(f"{d}/l{n}.html", "w").write(f'<body style="margin:0;background:transparent">{s["svg"].replace("<svg ", f"<svg style=display:block;width:{w}px;height:{h}px ", 1)}')
    subprocess.run([os.environ["CHROME"], "--headless", "--hide-scrollbars", "--default-background-color=00000000", "--force-device-scale-factor=4", "--allow-file-access-from-files", f"--user-data-dir={d}/c{n}", f"--window-size={max(w, 500)},{max(h, 400)}", f"--screenshot={d}/label{n}.png", f"file://{d}/l{n}.html"], check=True, capture_output=True)
with ThreadPoolExecutor(6) as ex: list(ex.map(label, enumerate(json.load(open(d+"/base.json"))["decals"])))
P
"$B" -b --factory-startup -P render_base.py -- "$D" "$D" "${SAMPLES:-200}" "$@" > "$D/log.txt" 2>&1; R=$?
if [ $R != 0 ] || grep -q Traceback "$D/log.txt"; then tail -25 "$D/log.txt"; echo "Blender stopped with code $R"; exit 1; fi
for f in "$D"/base-unit*.png; do n=$(basename "$f" .png); if [ -n "$DRAFT" ]; then cp "$f" "$DRAFT/"; else sips -s format jpeg -s formatOptions 88 "$f" --out "$O/$n.jpg" >/dev/null; fi; done; [ -n "$DRAFT" ] && cp "$D"/label*.png "$DRAFT/"; rm -r "$D"; true
