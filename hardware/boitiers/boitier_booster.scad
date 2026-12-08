// SPDX-License-Identifier: CERN-OHL-S-2.0
// Copyright (C) 2026 Loïc & Beepollen (beepollen.fr) — contributeurs OpenHarpe
// =====================================================================
//  OpenHarpe — BOÎTIER BOOSTER HAUTE TENSION — module cylindrique (défaut Ø25 x 50 mm)
//  part = "base" | "couvercle" | "joint" | "assemblage"
//  - Entrée basse tension (B+ / B-) par presse-étoupe PG7 côté gauche.
//  - 2 sorties HT séparées de 18 mm, buses longues à remplir de silicone,
//    ailette isolante extérieure + cloison intérieure entre les 2 fils HT.
//  - Module maintenu par 2 berceaux + colliers (fentes prévues).
//  Trou de drainage Ø3 dans le fond, côté basse tension (vent = "trou") : évite
//  que la condensation stagne sous le module HT. Couvrir d'un bout de toile inox.
//  Imprimer en ASA de préférence (PETG accepté), 100 % de remplissage autour des buses HT
//  (modificateur dans le slicer) — jamais de PLA conducteur/chargé carbone !
// =====================================================================
include <commun.scad>
part = "assemblage";
vent = "trou";         // "trou" | "aucun"

mod_d = 25; mod_l = 50;            // mesure ton booster (rectangulaire : utiliser mod_d = sa plus grande section)
t = 2.4; f = 2.0; lid_t = 3.4; r = 4;   // 1,4 mm au-dessus de la rainure de joint
gap_in = 10; gap_out = 16;
IX = gap_in + mod_l + gap_out; IY = max(mod_d + 8, 24); H_in = mod_d + 8;
OX = IX + 2*t; OY = IY + 2*t; OZ = f + H_in;
gland_d = 12.6;
ht_hole = 4.5; ht_sp = 18; noz_od = 9; noz_l = 10; fin_l = 14;
axis_z = f + 3 + mod_d/2; zc = f + H_in/2;

module base() {
  difference() {
    union() {
      sealed_base(OX, OY, OZ, t, f, r);
      floor_ears(OX, OY, [OX/2]);
      for (s = [-1, 1]) translate([OX - 0.01, OY/2 + s*ht_sp/2, zc]) rotate([0, 90, 0]) cylinder(d = noz_od, h = noz_l);
      translate([OX - 0.01, OY/2 - 1.25, f]) cube([fin_l, 2.5, H_in - 4]);            // ailette isolante
      translate([OX - t - 10, OY/2 - 1, f - 0.01]) cube([10.01, 2, H_in - 8]);         // cloison intérieure
    }
    translate([t/2, OY/2, zc]) teardrop_x(gland_d, t + 2);
    for (s = [-1, 1]) translate([OX - t - 1, OY/2 + s*ht_sp/2, zc]) rotate([0, 90, 0]) {
      cylinder(d = ht_hole, h = t + noz_l + 2);
      translate([0, 0, t + 1]) cylinder(d1 = ht_hole, d2 = ht_hole + 2.5, h = noz_l + 0.02);  // cône à silicone
    }
    translate([OX/2, OY/2, -0.01]) mirror([1,0,0]) scale([1,1,0.6]) engrave("OpenHarpe HT", 5);
    if (vent == "trou") translate([t + 4, OY/2 + 7, -1]) cylinder(d = 3, h = f + 2);   // drainage côté BT
  }
  // berceaux + fentes pour colliers
  for (x = [t + gap_in + 6, t + gap_in + mod_l - 14])
    translate([x, t, f - 0.01]) difference() {
      cube([8, IY, axis_z - f]);
      translate([-1, IY/2, axis_z - f]) rotate([0, 90, 0]) cylinder(d = mod_d + 0.6, h = 10);
      translate([2.5, -1, 1.2]) cube([3, IY + 2, 1.8]);
    }
}

module lid() {
  difference() {
    sealed_lid(OX, OY, lid_t, t, r);
    translate([OX/2, OY/2 + 5, lid_t - 0.6]) engrave("DANGER", 6);
    translate([OX/2, OY/2 - 5, lid_t - 0.6]) engrave("HAUTE TENSION", 4.5);
  }
}

if (part == "base") base();
if (part == "couvercle") lid();
if (part == "joint") sealed_gasket(OX, OY, t, r);
if (part == "assemblage") {
  color("DarkOliveGreen") base();
  color("Firebrick") translate([t + gap_in, OY/2, axis_z]) rotate([0, 90, 0]) cylinder(d = mod_d, h = mod_l);
  color("Gold", 0.6) translate([0, 0, OZ + 10]) lid();
}
