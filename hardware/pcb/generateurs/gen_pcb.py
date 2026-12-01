#!/usr/bin/python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Loïc & Beepollen (beepollen.fr) — contributeurs OpenHarpe
"""Étape 1 : placement des empreintes + règles JLCPCB + export DSN pour Freerouting."""
import sys, json, os, pcbnew
sys.path.insert(0, os.path.dirname(__file__))
from design import PARTS, HOLES, BOARD_W, BOARD_H, POWER_NETS

OUT = sys.argv[1]
FPL = "/usr/share/kicad/footprints/"
OX, OY = 100.0, 100.0
mm = pcbnew.FromMM
def P(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))

b = pcbnew.BOARD()
b.SetCopperLayerCount(2)

# --- Règles (compatibles JLCPCB standard 2 couches) ---
ds = b.GetDesignSettings()
ds.m_TrackMinWidth = mm(0.2); ds.m_MinClearance = mm(0.2)
ds.m_ViasMinSize = mm(0.6); ds.m_MinThroughDrill = mm(0.3); ds.m_HoleClearance = mm(0.25)
ds.m_CopperEdgeClearance = mm(0.5)
ds.SetCustomTrackWidth(mm(0.4))

# --- Contour ---
def seg(a, c):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*a)); s.SetEnd(P(*c)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
def arc(c, st, ang):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetCenter(P(*c)); s.SetStart(P(*st)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
r, W, H = 3.0, BOARD_W, BOARD_H
seg((r, 0), (W - r, 0)); seg((W, r), (W, H - r)); seg((W - r, H), (r, H)); seg((0, H - r), (0, r))
arc((W - r, r), (W - r, 0), 90); arc((W - r, H - r), (W, H - r), 90)
arc((r, H - r), (r, H), 90); arc((r, r), (0, r), 90)

# --- Nets ---
nets = {}
def net(n):
    if n not in nets:
        ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
    return nets[n]

for ref, val, sym, fp, pinmap, (x, y, rot), _sch, _bom in PARTS:
    lib, name = fp.split(":")
    f = pcbnew.FootprintLoad(FPL + lib + ".pretty", name)
    f.SetReference(ref); f.SetValue(val)
    f.SetFPID(pcbnew.LIB_ID(lib, name))
    f.SetPosition(P(x, y)); f.SetOrientationDegrees(rot)
    f.Value().SetVisible(False)
    f.Reference().SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))
    f.Reference().SetTextThickness(mm(0.15))
    for pad in f.Pads():
        n = pinmap.get(pad.GetNumber())
        if n: pad.SetNet(net(n))
        elif pad.GetNumber(): print("!! pad sans net", ref, pad.GetNumber())
    b.Add(f)

for i, (x, y) in enumerate(HOLES):
    f = pcbnew.FootprintLoad(FPL + "MountingHole.pretty", "MountingHole_3.2mm_M3")
    f.SetReference("H%d" % (i + 1)); f.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_3.2mm_M3"));f.SetPosition(P(x, y)); f.Reference().SetVisible(False); f.Value().SetVisible(False)
    b.Add(f)

pcbnew.SaveBoard(OUT + ".kicad_pcb", b)

# --- Classes de nets dans le projet ---
pro = {
 "board": {"design_settings": {"rules": {"min_clearance": 0.2, "min_track_width": 0.2, "min_via_diameter": 0.6,
            "min_through_hole_diameter": 0.3, "min_copper_edge_clearance": 0.5, "min_hole_clearance": 0.25}}},
 "meta": {"filename": os.path.basename(OUT) + ".kicad_pro", "version": 1},
 "net_settings": {"classes": [
   {"name": "Default", "clearance": 0.25, "track_width": 0.4, "via_diameter": 0.8, "via_drill": 0.4,
    "diff_pair_gap": 0.25, "diff_pair_width": 0.2, "diff_pair_via_gap": 0.25, "microvia_diameter": 0.3,
    "microvia_drill": 0.1, "bus_width": 12, "wire_width": 6, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
    "schematic_color": "rgba(0, 0, 0, 0.000)"},
   {"name": "Power", "clearance": 0.4, "track_width": 1.5, "via_diameter": 1.2, "via_drill": 0.6,
    "diff_pair_gap": 0.25, "diff_pair_width": 0.2, "diff_pair_via_gap": 0.25, "microvia_diameter": 0.3,
    "microvia_drill": 0.1, "bus_width": 12, "wire_width": 6, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
    "schematic_color": "rgba(0, 0, 0, 0.000)"}],
  "meta": {"version": 3},
  "net_colors": None,
  "netclass_assignments": None,
  "netclass_patterns": [{"netclass": "Power", "pattern": n} for n in POWER_NETS]},
}
json.dump(pro, open(OUT + ".kicad_pro", "w"), indent=2)
print("placé :", len(PARTS), "composants,", len(nets), "nets")
