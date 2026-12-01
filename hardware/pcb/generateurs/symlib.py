# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Loïc & Beepollen (beepollen.fr) — contributeurs OpenHarpe
import sexpdata, copy, functools
from sexpdata import Symbol as S
LIBDIR = "/usr/share/kicad/symbols/"

@functools.lru_cache(None)
def _load(lib):
    return sexpdata.loads(open(LIBDIR + lib + ".kicad_sym").read())

def _find(lib, name):
    for e in _load(lib)[1:]:
        if isinstance(e, list) and e and e[0] == S("symbol") and e[1] == name:
            return e
    raise KeyError(name)

def flat_symbol(lib_id):
    """Symbole aplati (sans 'extends'), renommé 'Lib:Name' pour lib_symbols."""
    lib, name = lib_id.split(":")
    sym = copy.deepcopy(_find(lib, name))
    ext = [e for e in sym if isinstance(e, list) and e and e[0] == S("extends")]
    if ext:
        parent = flat_symbol(lib + ":" + ext[0][1])
        pname = ext[0][1]
        body = [e for e in sym if not (isinstance(e, list) and e and e[0] == S("extends"))]
        props = {e[1] for e in body if isinstance(e, list) and e and e[0] == S("property")}
        newsym = [S("symbol"), name]
        for e in parent[2:]:
            if isinstance(e, list) and e and e[0] == S("property") and e[1] in props:
                continue
            if isinstance(e, list) and e and e[0] == S("symbol"):
                e = copy.deepcopy(e); e[1] = e[1].replace(pname.split(":")[-1], name, 1)
            newsym.append(e)
        for e in body[2:]:
            newsym.insert(2, e) if (isinstance(e, list) and e[0] == S("property")) else None
        sym = newsym
    sym[1] = lib_id
    return sym

def pins(lib_id):
    """{numéro: (x, y, rot, nom)} en coordonnées bibliothèque (y vers le haut)."""
    sym = flat_symbol(lib_id); out = {}
    def walk(e):
        if isinstance(e, list) and e:
            if e[0] == S("pin"):
                at = [x for x in e if isinstance(x, list) and x[0] == S("at")][0]
                num = [x for x in e if isinstance(x, list) and x[0] == S("number")][0][1]
                nm = [x for x in e if isinstance(x, list) and x[0] == S("name")][0][1]
                out[num] = (float(at[1]), float(at[2]), int(at[3]) if len(at) > 3 else 0, nm)
            else:
                for x in e: walk(x)
    walk(sym)
    return out

if __name__ == "__main__":
    for l in ["Device:D_TVS","Device:D_Schottky","Device:LED","Transistor_FET:IRLB8721PBF","Connector:AVR-ISP-6",
              "MCU_Microchip_ATtiny:ATtiny85-20P","Device:C_Polarized","Device:Polyfuse","Connector:Screw_Terminal_01x03"]:
        print(l, pins(l))
