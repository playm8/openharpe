// SPDX-License-Identifier: CERN-OHL-S-2.0
// Copyright (C) 2026 Loïc & Beepollen (beepollen.fr) — contributeurs OpenHarpe
// =====================================================================
//  Bibliothèque commune — boîtiers du projet HARPE-ATTINY85
// =====================================================================
$fn = 64;

// --- Étanchéité (valeurs communes à tous les boîtiers) ----------------
// Joint TPU 1,4 x 1,4 au fond d'une rainure de 2,0 mm ; la languette de 1,0 mm
// le comprime de 0,4 mm (~30 %), valeur recommandée pour un joint élastomère.
groove_w = 1.7;  groove_d = 2.0;
tongue_w = 0.9;  tongue_h = 1.0;
gasket_w = 1.4;  gasket_h = 1.4;

// Contour arrondi 2D
module rr2d(x, y, r) { translate([r, r]) offset(r = r) square([x - 2*r, y - 2*r]); }

// Anneau de largeur w, centré à d mm à l'intérieur du contour extérieur
module ring2d(x, y, r, d, w) {
  difference() { offset(r = -(d - w/2)) rr2d(x, y, r); offset(r = -(d + w/2)) rr2d(x, y, r); }
}

// Trous horizontaux en goutte d'eau (imprimables sans support)
module teardrop_x(dd, len) {
  rotate([0, 90, 0]) linear_extrude(len, center = true)
    rotate(90) union() { circle(d = dd); rotate(45) square(dd/2); }
}
module teardrop_y(dd, len) { rotate([0, 0, 90]) teardrop_x(dd, len); }

// Positions des oreilles de vissage du couvercle (hors trajet du joint)
function lug_pos(OX, OY, lo) = [[-lo,-lo],[OX+lo,-lo],[-lo,OY+lo],[OX+lo,OY+lo]];

// ----------------------------------------------------------------------
// BASE étanche : coque arrondie + languette sur le haut des parois
// ----------------------------------------------------------------------
module sealed_base(OX, OY, OZ, t, f, r, lug_r = 4.2, lo = 1.2, pilot = 2.6) {
  difference() {
    union() {
      linear_extrude(OZ) rr2d(OX, OY, r);
      for (l = lug_pos(OX, OY, lo)) translate([l[0], l[1], 0]) cylinder(r = lug_r, h = OZ);
      translate([0, 0, OZ - 0.01]) linear_extrude(tongue_h) ring2d(OX, OY, r, t/2, tongue_w);
    }
    translate([0, 0, f]) linear_extrude(OZ) offset(r = -t) rr2d(OX, OY, r);
    for (l = lug_pos(OX, OY, lo)) translate([l[0], l[1], OZ - 14]) cylinder(d = pilot, h = 15);
  }
}

// ----------------------------------------------------------------------
// COUVERCLE étanche : rainure dessous (ouverte côté plateau = imprimable)
// ----------------------------------------------------------------------
module sealed_lid(OX, OY, lid_t, t, r, lug_r = 4.2, lo = 1.2, hole = 3.4, cb_d = 6.4, cb_h = 1.4) {
  difference() {
    union() {
      linear_extrude(lid_t) rr2d(OX, OY, r);
      for (l = lug_pos(OX, OY, lo)) translate([l[0], l[1], 0]) cylinder(r = lug_r, h = lid_t);
    }
    translate([0, 0, -0.01]) linear_extrude(groove_d) ring2d(OX, OY, r, t/2, groove_w);
    for (l = lug_pos(OX, OY, lo)) translate([l[0], l[1], -1]) {
      cylinder(d = hole, h = lid_t + 2);
      translate([0, 0, lid_t + 1 - cb_h]) cylinder(d = cb_d, h = cb_h + 1);
    }
  }
}

module sealed_gasket(OX, OY, t, r) { linear_extrude(gasket_h) ring2d(OX, OY, r, t/2, gasket_w); }

// Oreilles de fixation au sol (sur les deux grands côtés), trou Ø4,5 à 6 mm de la paroi
ear_c = 6;
module floor_ears(OX, OY, xs, w = 14, l = 11, th = 4, hole = 4.5) {
  for (x = xs, s = [0, 1])
    translate([x - w/2, s ? OY - 1 : -l + 1, 0])
      difference() {
        hull() { cube([w, l, th]); translate([0, s ? 0 : l - 1, 0]) cube([w, 1, th + 4]); }
        translate([w/2, s ? ear_c + 1 : l - 1 - ear_c, -1]) cylinder(d = hole, h = th + 10);
      }
}

// Berceau à glissières pour module LM393 (carte posée sur 2 rebords + guides latéraux)
module module_cradle(len, w, h = 5, guide = 3) {
  for (s = [0, 1]) translate([0, s ? w - 1.5 : -2.5, 0]) cube([len, 4, h]);                 // rebords
  for (s = [0, 1]) translate([0, s ? w + 0.3 : -2.3 - 2, 0]) cube([len, 2, h + guide]);     // guides
  translate([-2, -2.5, 0]) cube([2, w + 5, h + guide]);                                       // butée
}

// Gravure de texte
module engrave(txt, size, style = "Bold") {
  linear_extrude(1) text(txt, size = size, halign = "center", valign = "center",
                         font = str("Liberation Sans:style=", style));
}
