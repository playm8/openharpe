#!/usr/bin/python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Loïc & Beepollen (beepollen.fr) — contributeurs OpenHarpe
"""Nomenclature CSV (séparateur ;, UTF-8 avec BOM pour Excel) depuis design.py."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from design import PARTS, BOM_EXTRA

rows, seen = [], {}
for ref, val, _sym, fp, _pins, _pcb, _sch, desc in PARTS:
    key = (val, desc, fp)
    if key in seen: seen[key][1].append(ref)
    else:
        seen[key] = [val, [ref], desc, fp.split(":")[1]]
        rows.append(seen[key])

with open(sys.argv[1], "w", encoding="utf-8-sig", newline="") as f:
    f.write("Qté;Repères;Valeur;Description / référence conseillée;Empreinte\n")
    for val, refs, desc, fp in rows:
        f.write("%d;%s;%s;%s;%s\n" % (len(refs), " ".join(refs), val, desc, fp))
    for qty, refs, val, desc in BOM_EXTRA:
        f.write("%s;%s;%s;%s;—\n" % (qty, refs, val, desc))
print("BOM :", len(rows), "lignes carte +", len(BOM_EXTRA), "lignes hors carte")
