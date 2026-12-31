#!/bin/sh
# Takes the pictures of the controller and modules on their rail from box-3d.html. Run after make_box_3d.py. Needs Google Chrome.
cd "$(dirname "$0")" || exit 1; O=../docs/images; D=$(mktemp -d); C=${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}
chrome() { "$C" --headless --use-angle=metal --hide-scrollbars --allow-file-access-from-files --user-data-dir="$D/c$1" --window-size="$2" --virtual-time-budget=8000 --screenshot="$3" "$4" >/dev/null 2>&1; }
rail() { chrome "$1" "$2" "$3" "file://$PWD/box-3d.html#v=$4&hide=1&only=rail&$5"; }
rail a 1400,1050 $PWD/$O/rail-loaded.png four "eye=-125,65,290&look=541,92,45" &
rail b 1400,1050 $PWD/$O/rail-add.png four "lift=75&eye=-225,60,315&look=552,112,50" &
rail c 1400,1050 $PWD/$O/controller-case.png four "eye=-75,35,215&look=541,60,50" &
rail d 1400,1050 $PWD/$O/metering-case.png four "lift=95&eye=-120,95,185&look=541,150,130" &
wait
rail 1 640,900 "$D/1.png" neutral "eye=-150,75,330&look=274.9,93.5,40" &
rail 2 640,900 "$D/2.png" two240 "eye=-150,75,330&look=366.8,93.5,40" &
rail 4 640,900 "$D/4.png" four "eye=-150,75,330&look=540.7,93.5,40" &
wait
P=""; for n in 1 2 4; do s=s; [ $n = 1 ] && s=; P="$P<div><img src=$n.png><p><span>$n circuit$s</span></p></div>"; done
echo "<body style='margin:0;display:flex;font:600 34px Helvetica,Arial;color:#1b2124'><style>div{position:relative}img{display:block}p{position:absolute;left:0;right:0;bottom:34px;margin:0;text-align:center}span{background:#fff;padding:10px 20px}</style>$P" > "$D/t.html"
chrome t 1920,900 $PWD/$O/rail-modules.png "file://$D/t.html"; rm -r "$D"
