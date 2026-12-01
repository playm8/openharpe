#!/bin/bash
# SPDX-License-Identifier: CERN-OHL-S-2.0
# render.sh <pcb> <png> [layers]
L=${3:-F.Cu,B.Cu,F.SilkS,Edge.Cuts}
kicad-cli pcb export svg --layers "$L" --page-size-mode 2 --exclude-drawing-sheet -o /tmp/r.svg "$1" >/dev/null 2>&1
python3 -c "import cairosvg; cairosvg.svg2png(url='/tmp/r.svg', write_to='$2', output_width=1500, background_color='white')"
