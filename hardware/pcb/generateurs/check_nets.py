#!/usr/bin/python3
# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Loïc & Beepollen (beepollen.fr) — contributeurs OpenHarpe
"""Compare la netlist du schéma (kicad-cli) et les nets des pastilles du PCB."""
import sys, sexpdata, pcbnew
from sexpdata import Symbol as S
NET, PCB = sys.argv[1], sys.argv[2]
net = sexpdata.loads(open(NET).read())
nets = [x for x in net if isinstance(x, list) and x[0] == S("nets")][0]
def sub(e, tag): return [y for y in e if isinstance(y, list) and y[0] == S(tag)]
sch = {}
for n in nets[1:]:
    name = sub(n, "name")[0][1].lstrip("/")
    nodes = {(sub(x, "ref")[0][1], str(sub(x, "pin")[0][1])) for x in sub(n, "node")}
    nodes = {t for t in nodes if not t[0].startswith("#")}
    if nodes: sch[name] = frozenset(nodes)
b = pcbnew.LoadBoard(PCB); pcb = {}
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetname(): pcb.setdefault(p.GetNetname(), set()).add((f.GetReference(), p.GetNumber()))
pcb = {k: frozenset(v) for k, v in pcb.items()}
ok = sch == pcb
print("nets schéma: %d  nets PCB: %d  -> %s" % (len(sch), len(pcb), "IDENTIQUES" if ok else "DIFFERENCES"))
for k in sorted(set(sch) | set(pcb)):
    if sch.get(k) != pcb.get(k): print("  ", k, sorted(sch.get(k, [])), "| PCB:", sorted(pcb.get(k, [])))
sys.exit(0 if ok else 1)
