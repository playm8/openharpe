#!/bin/bash
# SPDX-License-Identifier: CERN-OHL-S-2.0
# OpenHarpe — exporte les fichiers de fabrication depuis le projet KiCad généré par route.sh :
#   gerbers + perçages JLCPCB (zip à plat), schéma PDF, BOM CSV (depuis design.py)
# Usage : ./fabrication.sh            (prérequis : kicad-cli 7+, zip, python3 + pcbnew)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
K="$HERE/../kicad/openharpe"
OUT="$HERE/../fabrication"
VER="$(python3 -c "import sys; sys.path.insert(0,'$HERE'); from design import VERSION; print(VERSION)")"
TMP="$(mktemp -d)"

kicad-cli pcb export gerbers --layers "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts" \
  --subtract-soldermask -o "$TMP/" "$K.kicad_pcb" > /dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th \
  -o "$TMP/" "$K.kicad_pcb" > /dev/null
rm -f "$OUT"/OpenHarpe_v*_JLCPCB_gerbers.zip
(cd "$TMP" && zip -q -j "$OUT/OpenHarpe_v${VER}_JLCPCB_gerbers.zip" *.g* *.drl)
kicad-cli sch export pdf -o "$OUT/OpenHarpe_schema.pdf" "$K.kicad_sch" > /dev/null
python3 "$HERE/bom.py" "$OUT/OpenHarpe_BOM.csv"
unzip -l "$OUT/OpenHarpe_v${VER}_JLCPCB_gerbers.zip" | tail -1
echo "Fabrication v$VER -> $OUT"
