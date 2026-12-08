#!/bin/bash
# SPDX-License-Identifier: CERN-OHL-S-2.0
# OpenHarpe — régénère le PCB : placement -> DSN -> Freerouting -> import SES -> plans de masse -> DRC
# Prérequis (Linux) : KiCad 7+ (module Python pcbnew), Java 17+, xvfb, freerouting.jar
# Usage : FREEROUTING=/chemin/freerouting.jar ./route.sh
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
K="$HERE/../kicad/openharpe"
JAR="${FREEROUTING:-$HERE/freerouting.jar}"
TMP="$(mktemp -d)"
cd "$HERE"
python3 gen_pcb.py "$K"
python3 -c "import pcbnew; b=pcbnew.LoadBoard('$K.kicad_pcb'); pcbnew.ExportSpecctraDSN(b,'$TMP/openharpe.dsn')"
(cd "$TMP" && timeout 600 xvfb-run -a java -jar "$JAR" -de openharpe.dsn -do openharpe.ses -mp ${PASSES:-60} -oit 0.05 > freerouting.log 2>&1 || true)
python3 finish_pcb.py "$K.kicad_pcb" "$TMP/openharpe.ses" "$HERE/drc_report.txt"
python3 gen_sch.py "$K.kicad_sch"
kicad-cli sch export netlist -o "$TMP/sch.net" "$K.kicad_sch" > /dev/null
python3 check_nets.py "$TMP/sch.net" "$K.kicad_pcb"
grep -E "Found" "$HERE/drc_report.txt"
