// SPDX-License-Identifier: CERN-OHL-S-2.0
// Copyright (C) 2026 Loïc & Beepollen (beepollen.fr) — contributeurs OpenHarpe
// =====================================================================
//  OpenHarpe — STATION UNIQUE « ÉCO » v1.1 — Bee Pollen (beepollen.fr)
//  Un seul boîtier : carte + LM2596 + module pluie + module LDR.
//  Sur le couvercle : plaque pluie inclinée 30° + dôme LDR + 2 fenêtres LED.
//  part = "base" | "couvercle" | "capot" | "transparent" | "joint" | "assemblage"
//  Impression : tout à plat, SANS support. PETG/ASA, 3 parois, 15 % gyroïde.
//  "transparent" (dôme + 2 guides de lumière) : PETG transparent ou naturel.
//  Étanchéité : cordon de silicone neutre dans la rainure du couvercle.
//  Condensation (v1.1) : évent respirant M12x1,5 en bas de la face avant
//  (vent = "M12"), ou simple trou de drainage Ø3 dans le fond (vent = "trou").
// =====================================================================
include <commun.scad>
part = "assemblage";
vent = "M12";          // "M12" (évent respirant IP68, conseillé) | "trou" | "aucun"

/* ------------ boîtier ------------ */
t = 2.6; f = 2.2; lid_t = 3.4; r = 5; H_in = 32;
pcb_w = 80; pcb_h = 60; pcb_t = 1.6;
pcb_holes = [[3.5,3.5],[76.5,3.5],[3.5,56.5],[76.5,56.5]];
standoff_h = 6;
bay_len = 46; bay_w = 21.8; rail_h = 6;          // LM2596
gap_end = 8;  gap_nut = 9;                         // 8 mm : écrou PG7 sans toucher le LM2596
gland_d = 12.6; gland_z = 18;
IX = gap_end + bay_len + gap_nut + pcb_w + gap_nut;
IY = 3 + pcb_h + 3;
OX = IX + 2*t; OY = IY + 2*t; OZ = f + H_in;
px0 = t + gap_end + bay_len + gap_nut; py0 = t + 3;
function pcb2box(p) = [px0 + p[0], py0 + (pcb_h - p[1])];
pcb_top = f + standoff_h + pcb_t;

/* ------------ LED, LDR ------------ */
led_pos = [[36.23, 4.0], [37.27, 44.0]];
led_top = 7;
pipe_d = 4.0; head_d = 7.5; head_h = 1.2;
pipe_len = lid_t - head_h + (OZ - (pcb_top + led_top) - 2);   // descend à 2 mm de la LED
ldr = pcb2box([46, 34]);            // zone basse du PCB (module LDR collé VHB sous le couvercle)
collar_d = 12; collar_h = 4; chim_d = 7;

/* ------------ plaque pluie ------------ */
plate_l = 54; plate_w = 40; plate_t = 1.6; slope = 30;
pk_l = plate_l + 0.6; pk_w = plate_w + 0.6; bay = 9; endw = 3; side = 6;
L = pk_l + bay + endw; run = L*cos(slope); rise = L*sin(slope); W = pk_w + 2*side;
wx0 = 3; wy0 = (OY - W)/2; h0 = 2.5;   // socle du plan incliné (pas de bord en lame)
hood_h = 12; hood_cov = 6; screw_y = [side/2, W - side/2]; s_screw = pk_l + bay/2;
module on_slope() { translate([wx0, wy0, lid_t + h0]) rotate([0, -slope, 0]) children(); }
function slope_pt(s) = [wx0 + s*cos(slope), lid_t + h0 + s*sin(slope)];

/* ------------ module pluie LM393 (dans la base) ------------ */
rm_l = 30; rm_w = 16;
rm_pos = [t + gap_end + 2, t + IY - rm_w - 5.5];
vent_x = t + gap_end + bay_len - 8;  // devant le LM2596, hors des oreilles de fixation

module base() {
  difference() {
    union() { sealed_base(OX, OY, OZ, t, f, r); floor_ears(OX, OY, [OX*0.2, OX*0.8]); }
    for (y = [t + IY*0.25, t + IY*0.75]) translate([t/2, y, f + gland_z]) teardrop_x(gland_d, t + 2);
    translate([OX/2, OY/2, -0.01]) mirror([1,0,0]) scale([1,1,0.6]) engrave("OpenHarpe - beepollen.fr", 6);
    // évent : devant le LM2596 (14 mm libres derrière la paroi pour l'écrou)
    if (vent == "M12")  translate([vent_x, t/2, f + 10.5]) teardrop_y(12.4, t + 2);
    if (vent == "trou") translate([vent_x, t + 4, -1]) cylinder(d = 3, h = f + 2);
  }
  for (h = pcb_holes) translate([pcb2box(h)[0], pcb2box(h)[1], f - 0.01])
    difference() { cylinder(d = 7, h = standoff_h); translate([0,0,1]) cylinder(d = 2.5, h = standoff_h); }
  bx = t + gap_end; by = t + IY/2 - bay_w/2 - 6;          // LM2596 décalé vers l'avant
  for (y = [by - 1.6, by + bay_w]) translate([bx, y, f - 0.01]) cube([bay_len, 1.6, rail_h]);
  translate([bx + bay_len - 1.6, by - 1.6, f - 0.01]) cube([1.6, bay_w + 3.2, rail_h/2]);
  translate([rm_pos[0], rm_pos[1], f - 0.01]) module_cradle(rm_l, rm_w, 4);
}

module wedge() {
  translate([wx0, wy0 + W, lid_t - 0.01]) rotate([90, 0, 0])
    linear_extrude(W) polygon([[0, 0], [run, 0], [run, rise + h0], [0, h0]]);
}

module lid() {
  difference() {
    union() {
      sealed_lid(OX, OY, lid_t, t, r);
      wedge();
      translate([ldr[0], ldr[1], lid_t - 0.01]) cylinder(d = collar_d, h = collar_h);
    }
    on_slope() {
      translate([-5, side, -plate_t]) cube([5 + pk_l, pk_w, 20]);
      translate([pk_l - 0.01, side, -6]) cube([bay, pk_w, 20]);
      for (y = screw_y) translate([s_screw, y, -12]) cylinder(d = 2.6, h = 13);
    }
    sp = slope_pt(s_screw);
    translate([sp[0], wy0 + W/2, -1]) cylinder(d = 7, h = sp[1] + 1);           // fils plaque -> intérieur
    translate([ldr[0], ldr[1], -1]) cylinder(d = chim_d, h = lid_t + collar_h + 2);
    for (p = led_pos) translate([pcb2box(p)[0], pcb2box(p)[1], -1]) {
      cylinder(d = pipe_d + 0.3, h = lid_t + 2);
      translate([0, 0, lid_t + 1 - head_h]) cylinder(d = head_d + 0.4, h = 2);
    }
    translate([pcb2box(led_pos[0])[0] + 9, pcb2box(led_pos[0])[1], lid_t - 0.6]) engrave("PWR", 3.5);
    translate([138, OY/2 + 4, lid_t - 0.6]) rotate(90) engrave("OpenHarpe", 6);
    translate([146, OY/2 + 4, lid_t - 0.6]) rotate(90) engrave("beepollen.fr", 3.5, "Regular");
    translate([pcb2box(led_pos[1])[0] + 12, pcb2box(led_pos[1])[1], lid_t - 0.6]) engrave("HT ON", 3.5);
    translate([ldr[0] + 18, ldr[1], lid_t - 0.6]) engrave("LDR", 3.5);
    translate([(run + wx0 + OX)/2 + 8, 8, lid_t - 0.6]) engrave("! HT : retirer ARM avant ouverture !", 2.8);
  }
}

module hood() {
  x0 = pk_l - hood_cov;
  difference() {
    union() {
      difference() {
        translate([x0, 0, 0]) cube([L - x0, W, hood_h]);
        translate([x0 - 1, 2.5, -1]) cube([L - x0 - 1.5, W - 5, hood_h - 2.2]);   // toit 2,2 mm
      }
      for (y = screw_y) translate([s_screw, y, 0]) cylinder(d = 7.5, h = hood_h);
      for (y = [side + 1.5, side + pk_w - 4.5]) translate([x0, y, plate_t]) cube([4, 3, hood_h - plate_t]);
    }
    for (y = screw_y) translate([s_screw, y, -1]) {
      cylinder(d = 3.4, h = hood_h + 2);
      translate([0, 0, hood_h - 0.4]) cylinder(d = 6.4, h = 2);
    }
  }
}

module transparent() {   // dôme LDR + 2 guides de lumière (tête en bas)
  difference() {
    union() { cylinder(d = collar_d + 3, h = collar_h);
              translate([0, 0, collar_h]) scale([1, 1, 0.8]) sphere(d = collar_d + 3); }
    translate([0, 0, -0.01]) cylinder(d = collar_d + 0.4, h = collar_h + 0.01);
    translate([0, 0, collar_h - 0.01]) scale([1, 1, 0.8]) sphere(d = collar_d + 0.6);
    translate([0, 0, -50]) cube(100, center = true);      // posé à plat sur le plateau
  }
  for (i = [0, 1]) translate([16 + i*11, 0, 0]) {
    cylinder(d = head_d, h = head_h);
    cylinder(d = pipe_d - 0.15, h = pipe_len + head_h);
  }
}

if (part == "base") base();
if (part == "couvercle") lid();
if (part == "capot") translate([0, 0, hood_h]) rotate([180, 0, 0]) hood();
if (part == "transparent") transparent();
if (part == "joint") sealed_gasket(OX, OY, t, r);    // option démontable (TPU) à la place du mastic
if (part == "assemblage") {
  color("DarkOliveGreen") base();
  color("ForestGreen") translate([px0, py0, f + standoff_h]) cube([pcb_w, pcb_h, pcb_t]);
  color("Silver") translate([pcb2box([11.5, 53.6])[0], pcb2box([11.5, 53.6])[1], pcb_top]) cube([10, 5, 19]);
  color("SteelBlue") translate([t + gap_end + 1, t + IY/2 - 10.5 - 6, f + 1]) cube([43, 21, 14]);
  color("RoyalBlue") translate([rm_pos[0], rm_pos[1], f + 4]) cube([rm_l, rm_w, 1.6]);
  color("Orange") translate([ldr[0] - 7, ldr[1] + 2.5, OZ - 12]) cube([14, 32, 12]);   // module LDR collé
  for (p = led_pos) color(p[1] < 10 ? "Lime" : "Red") translate([pcb2box(p)[0], pcb2box(p)[1], pcb_top]) cylinder(d = 3, h = led_top);
  translate([0, 0, OZ + 12]) {
    color("DarkKhaki") lid();
    on_slope() { color("SaddleBrown") translate([0, side + 0.3, -plate_t]) cube([plate_l, plate_w, plate_t]);
                 color("DimGray", 0.85) hood(); }
    color("LightCyan", 0.6) translate([ldr[0], ldr[1], lid_t]) difference() {
      union() { cylinder(d = collar_d + 3, h = collar_h); translate([0,0,collar_h]) scale([1,1,0.8]) sphere(d = collar_d + 3); }
      translate([0, 0, -0.01]) cylinder(d = collar_d + 0.4, h = collar_h); }
  }
}

// --- pièces transparentes séparées (pour les services d'impression type JLC3DP) ---
if (part == "dome") difference() {
  union() { cylinder(d = collar_d + 3, h = collar_h); translate([0,0,collar_h]) scale([1,1,0.8]) sphere(d = collar_d + 3); }
  translate([0,0,-0.01]) cylinder(d = collar_d + 0.4, h = collar_h + 0.01);
  translate([0,0,collar_h - 0.01]) scale([1,1,0.8]) sphere(d = collar_d + 0.6);
  translate([0,0,-50]) cube(100, center = true);
}
if (part == "guide_lumiere") { cylinder(d = head_d, h = head_h); cylinder(d = pipe_d - 0.15, h = pipe_len + head_h); }
