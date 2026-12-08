#!/usr/bin/python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Loïc & Beepollen (beepollen.fr) — contributeurs OpenHarpe
"""Génère le schéma KiCad 7 (.kicad_sch) depuis design.py : symboles + étiquettes de nets."""
import sys, os, uuid
sys.path.insert(0, os.path.dirname(__file__))
import sexpdata
from sexpdata import Symbol as S
from design import PARTS
from symlib import flat_symbol, pins

OUT = sys.argv[1]
ROOT = str(uuid.uuid4())
U = lambda: [S("uuid"), str(uuid.uuid4())]
FONT = [S("effects"), [S("font"), [S("size"), 1.27, 1.27]]]
def eff(just=None, hide=False):
    e = [S("effects"), [S("font"), [S("size"), 1.27, 1.27]]]
    if just: e.append([S("justify")] + [S(j) for j in just.split()])
    if hide: e.append(S("hide"))
    return e
def g(v): return round(round(v / 1.27) * 1.27, 2)   # grille 50 mil

items, libs = [], {}
def prop(name, val, x, y, hide=False, just=None):
    return [S("property"), name, val, [S("at"), x, y, 0], eff(just, hide)]

def place(lib_id, ref, val, fp, x, y, pinnets, extra_props=()):
    libs[lib_id] = flat_symbol(lib_id)
    pp = pins(lib_id)
    ys = [p[1] for p in pp.values()] or [0]
    sym = [S("symbol"), [S("lib_id"), lib_id], [S("at"), x, y, 0], [S("unit"), 1],
           [S("in_bom"), S("yes")], [S("on_board"), S("yes")], [S("dnp"), S("no")], U(),
           prop("Reference", ref, x + 2.54, y - max(ys) - 2.0, just="left"),
           prop("Value", val, x + 2.54, y - min(ys) + 2.5, just="left"),
           prop("Footprint", fp, x, y, hide=True),
           prop("Datasheet", "", x, y, hide=True)]
    for k, v in extra_props: sym.append(prop(k, v, x, y, hide=True))
    for num in pp: sym.append([S("pin"), num, U()])
    sym.append([S("instances"), [S("project"), "openharpe",
               [S("path"), "/" + ROOT, [S("reference"), ref], [S("unit"), 1]]]])
    items.append(sym)
    # étiquette de net au bout d'un petit fil, dans l'axe de la broche
    for num, (px, py, rot, _nm) in pp.items():
        net = pinnets.get(num)
        if not net: continue
        sx, sy = x + px, y - py
        dx, dy, ang, just = {0: (-2.54, 0, 180, "right"), 180: (2.54, 0, 0, "left"),
                             90: (0, 2.54, 270, "right"), 270: (0, -2.54, 90, "left")}[rot]
        ex, ey = round(sx + dx, 2), round(sy + dy, 2)
        items.append([S("wire"), [S("pts"), [S("xy"), sx, sy], [S("xy"), ex, ey]],
                      [S("stroke"), [S("width"), 0], [S("type"), S("default")]], U()])
        items.append([S("label"), net, [S("at"), ex, ey, ang], [S("fields_autoplaced")],
                      eff(just + " bottom" if ang in (0, 180) else just + " bottom"), U()])

for ref, val, sym, fp, pinmap, _pcb, (x, y), bom in PARTS:
    place(sym, ref, val, fp, g(x), g(y), pinmap, (("Description", bom),))

# Drapeaux d'alimentation (ERC) pour les nets alimentés par des borniers
for i, net in enumerate(["+3V9", "GND", "VCC", "VIN"]):
    place("power:PWR_FLAG", "#FLG0%d" % (i + 1), "PWR_FLAG", "", g(40.64 + 22.86 * i), g(119.38), {"1": net})

# Cartouches de texte
NOTES = [
 (25.4, 50.8, "1 - ALIMENTATION 3,9 V (LM2596 externe) : PTC 3 A 30 V + TVS 6,8 V = protection inversion/surtension. Fusible 2 A sur le 18 V hors carte"),
 (25.4, 139.7, "2 - COMMANDE BOOSTER : MOSFET bas de pont, coupe par defaut (R3 100k), bornier ARM J7 dans le + du booster (ouvert = booster non alimente), roue libre D3"),
 (228.6, 50.8, "3 - MICROCONTROLEUR : ATtiny85 isole par D2 + C2 (anti-reset au demarrage du booster), BOD 2,7 V"),
 (228.6, 165.1, "4 - CAPTEURS : modules LM393 alimentes par PB2 uniquement pendant la mesure (anti-corrosion)"),
 (25.4, 238.76, "PB0=LDR  PB1=TX debug  PB2=alim capteurs  PB3=pluie (ADC3)  PB4=booster (hors ISP)  PB5=RESET"),
 (25.4, 243.84, "La haute tension ne transite JAMAIS sur cette carte : sortie HT du booster -> harpe directement (+ resistance de decharge 5 Mohm cote harpe)."),
]
for x, y, t in NOTES:
    items.append([S("text"), t, [S("at"), x, y, 0], eff("left bottom"), U()])

sch = [S("kicad_sch"), [S("version"), 20230121], [S("generator"), S("eeschema")], [S("uuid"), ROOT],
       [S("paper"), "A3"],
       [S("title_block"), [S("title"), "OpenHarpe - controleur de harpe anti-frelons (ATtiny85)"],
        [S("date"), "2026-12-08"], [S("rev"), "1.1"], [S("company"), "Bee Pollen - beepollen.fr - CERN-OHL-S-2.0"],
        [S("comment"), 1, "Carte tout traversant, PCB nu JLCPCB 80 x 60 mm, 2 couches"],
        [S("comment"), 2, "Firmware : firmware/openharpe"]],
       [S("lib_symbols")] + list(libs.values())] + items + \
      [[S("sheet_instances"), [S("path"), "/", [S("page"), "1"]]]]
open(OUT, "w").write(sexpdata.dumps(sch, pretty_print=True) if False else sexpdata.dumps(sch))
print("schéma :", len(PARTS), "symboles,", len(libs), "symboles de bibliothèque")
