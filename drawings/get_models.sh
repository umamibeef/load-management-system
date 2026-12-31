#!/bin/sh
# Downloads the makers' own 3D files that make_models.py uses. They are not kept in git because no licence is stated for them.
cd "$(dirname "$0")" && mkdir -p models && cd models || exit 1
for p in KN-T4GRY KN-G4 KN-EB3 EHCC1DU EHCC2DU; do curl -fsSLO "https://ftp.automationdirect.com/support/drawings/3d/step/$p.STEP" || exit 1; done
curl -fsSLO https://www.hammfg.com/files/parts/stp/1427DINCLIP.zip && unzip -o -q 1427DINCLIP.zip 1427DINCLIP.stp && rm 1427DINCLIP.zip
