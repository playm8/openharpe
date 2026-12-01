#!/usr/bin/python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Loïc & Beepollen (beepollen.fr) — contributeurs OpenHarpe
"""Étape 2 : import du routage Freerouting (SES), plans de masse, sérigraphie, DRC."""
import sys, os, sexpdata, pcbnew
from sexpdata import Symbol as S
sys.path.insert(0, os.path.dirname(__file__))
from design import BOARD_W, BOARD_H

PCB, SES, REPORT = sys.argv[1], sys.argv[2], sys.argv[3]
mm = pcbnew.FromMM
OX, OY = 100.0, 100.0
def P(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))

b = pcbnew.LoadBoard(PCB)
for t in list(b.GetTracks()): b.Remove(t)
for z in [b.GetArea(i) for i in range(b.GetAreaCount())]: b.Remove(z)
for d in list(b.GetDrawings()):
    if d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and isinstance(d, pcbnew.PCB_TEXT): b.Remove(d)

# ------------------------------------------------------------ import SES
ses = sexpdata.loads(open(SES).read())
def find(e, tag): return [x for x in e if isinstance(x, list) and x and x[0] == S(tag)]
res = find(find(ses, "routes")[0], "resolution")[0]
scale = {"um": 1e-3, "mil": 0.0254, "mm": 1.0}[str(res[1])] / float(res[2])   # unité -> mm
nets = b.GetNetsByName()
layers = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
ntr = nvia = 0
for n in find(find(find(ses, "routes")[0], "network_out")[0], "net"):
    name = n[1] if isinstance(n[1], str) else str(n[1])
    ni = nets[name]
    for w in find(n, "wire"):
        path = find(w, "path")[0]
        lay, width, pts = layers[str(path[1])], path[2], path[3:]
        xy = [(pts[i] * scale, -pts[i + 1] * scale) for i in range(0, len(pts), 2)]
        for a, c in zip(xy, xy[1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(mm(a[0]), mm(a[1]))); t.SetEnd(pcbnew.VECTOR2I(mm(c[0]), mm(c[1])))
            t.SetWidth(mm(width * scale)); t.SetLayer(lay); t.SetNet(ni); b.Add(t); ntr += 1
    for v in find(n, "via"):
        stack = str(v[1]); x, y = v[2] * scale, -v[3] * scale
        dia, drill = [int(s) / 1000 for s in stack.split("_")[1].split(":")]
        via = pcbnew.PCB_VIA(b); via.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        via.SetWidth(mm(dia)); via.SetDrill(mm(drill)); via.SetNet(ni); b.Add(via); nvia += 1
print("pistes:", ntr, "vias:", nvia)

# ------------------------------------------------------------ plans de masse GND (2 faces)
for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b)
    z.SetLayer(lay); z.SetNet(nets["GND"])
    z.SetLocalClearance(mm(0.4)); z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.5)); z.SetThermalReliefSpokeWidth(mm(0.8))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    ol = z.Outline(); ol.NewOutline()
    for x, y in [(0.3, 0.3), (BOARD_W - 0.3, 0.3), (BOARD_W - 0.3, BOARD_H - 0.3), (0.3, BOARD_H - 0.3)]:
        ol.Append(mm(OX + x), mm(OY + y))
    b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())

# ------------------------------------------------------------ sérigraphie
def txt(s, x, y, size=1.0, rot=0, layer=pcbnew.F_SilkS, bold=False, just=None):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(size * (0.2 if bold else 0.15)))
    t.SetTextAngleDegrees(rot)
    if just == "L": t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    if just == "R": t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t)

EXTRA = getattr(__import__("design"), "SILK", [])
for item in EXTRA: txt(*item)

# déplacement des références sérigraphie
REFPOS = getattr(__import__("design"), "REFPOS", {})
for f in b.GetFootprints():
    r = f.GetReference()
    if r in REFPOS:
        x, y, rot = REFPOS[r]
        f.Reference().SetPosition(P(x, y)); f.Reference().SetTextAngleDegrees(rot)

HIDE = getattr(__import__('design'), 'HIDE_REFS', [])
for f in b.GetFootprints():
    if f.GetReference() in HIDE: f.Reference().SetVisible(False)
pcbnew.SaveBoard(PCB, b)

# ------------------------------------------------------------ DRC
b = pcbnew.LoadBoard(PCB)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(PCB, b)
pcbnew.WriteDRCReport(b, REPORT, pcbnew.EDA_UNITS_MILLIMETRES, True)
print(open(REPORT).read()[-1500:])
