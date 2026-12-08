# SPDX-License-Identifier: CERN-OHL-S-2.0
# Copyright (C) 2026 Loïc & Beepollen (beepollen.fr) — contributeurs OpenHarpe
# Source unique du circuit OpenHarpe v1.1
VERSION = "1.1"
# (ref, valeur, lib_symbol, footprint, {pin: net}, (x,y,rot) PCB mm, (x,y) schéma mm, extra BOM)
R07 = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
C5  = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"
TB2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
TB3 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal"

PARTS = [
 # --- Entrée alimentation / protection ---
 ("J1","PWR_IN 3V9","Connector:Screw_Terminal_01x02",TB2,{"1":"VIN","2":"GND"},
   (5.5,10,-90),(45.72,71.12),"Bornier Phoenix MKDS 1,5/2-5,08 (ou équivalent 5,08 mm)"),
 ("F1","PTC 3A 30V","Device:Polyfuse","Fuse:Fuse_Bourns_MF-RHT300",{"1":"VIN","2":"+3V9"},
   (14.5,5,0),(76.2,71.12),"Bourns MF-R300 (PTC 3 A maintien, 30 V, pas 5,1 mm) - alt. Littelfuse 30R300 / Bel 0ZRB0300"),
 ("D1","P6KE6.8A","Device:D_Zener","Diode_THT:D_DO-15_P12.70mm_Horizontal",{"1":"+3V9","2":"GND"},
   (13,21,0),(101.6,76.2),"TVS unidirectionnelle 600 W, cathode côté +3V9"),
 ("C1","470uF 16V","Device:C_Polarized","Capacitor_THT:CP_Radial_D8.0mm_P3.50mm",{"1":"+3V9","2":"GND"},
   (31,14,0),(127,76.2),"Électrolytique 470 µF 16 V Ø8 mm pas 3,5 mm (105 °C, low ESR)"),
 ("LED1","VERT PWR","Device:LED","LED_THT:LED_D3.0mm",{"1":"GND","2":"LED_PWR"},
   (37.5,4,180),(177.8,76.2),"LED 3 mm verte"),
 ("R8","1k","Device:R",R07,{"1":"+3V9","2":"LED_PWR"},
   (24,4,0),(152.4,71.12),"Résistance 1 kΩ 1/4 W"),
 # --- Étage puissance booster ---
 ("J2","BOOSTER","Connector:Screw_Terminal_01x02",TB2,{"1":"BOOST_P","2":"BOOST_N"},
   (5.5,40,-90),(45.72,160.02),"Bornier 5,08 mm : 1 = IN+ booster, 2 = IN- booster"),
 ("D3","1N5822","Device:D_Schottky","Diode_THT:D_DO-201AD_P15.24mm_Horizontal",{"1":"BOOST_P","2":"BOOST_N"},
   (12,33,0),(81.28,154.94),"Schottky 3 A 40 V (roue libre booster)"),
 ("Q1","IRLB8721PBF","Transistor_FET:IRLB8721PBF","Package_TO_SOT_THT:TO-220-3_Vertical",{"1":"GATE","2":"BOOST_N","3":"GND"},
   (14,52,0),(81.28,195.58),"MOSFET N logic-level 30 V 62 A TO-220 (alt. IRLZ44N)"),
 ("R2","100","Device:R",R07,{"1":"BOOST_EN","2":"GATE"},
   (31.12,51.5,180),(116.84,190.5),"Résistance 100 Ω 1/4 W"),
 ("R3","100k","Device:R",R07,{"1":"GATE","2":"GND"},
   (23.5,56,0),(96.52,215.9),"Résistance 100 kΩ 1/4 W (booster coupé par défaut)"),
 ("J7","ARM","Connector:Screw_Terminal_01x02",TB2,{"1":"+3V9","2":"BOOST_P"},
   (42,54.6,0),(152.4,193.04),"Bornier 5,08 mm dans le + du booster : fil de pont ou interrupteur (>= 5 A). Ouvert = booster physiquement non alimenté"),
 ("LED2","ROUGE BOOST","Device:LED","LED_THT:LED_D3.0mm",{"1":"LED_BST","2":"+3V9"},
   (36,44,0),(147.32,165.1),"LED 3 mm rouge : commande booster active (reste allumée si Q1 en court-circuit, même ARM ouvert)"),
 ("R7","1k","Device:R",R07,{"1":"LED_BST","2":"BOOST_N"},
   (33,44,180),(119.38,154.94),"Résistance 1 kΩ 1/4 W"),
 # --- Logique ---
 ("D2","1N5817","Device:D_Schottky","Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal",{"1":"VCC","2":"+3V9"},
   (52,8,180),(246.38,71.12),"Schottky 1 A : isole l'ATtiny des creux du booster"),
 ("C2","100uF 16V","Device:C_Polarized","Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",{"1":"VCC","2":"GND"},
   (60,6,0),(276.86,76.2),"Électrolytique 100 µF 16 V Ø5 mm pas 2 mm"),
 ("C3","100nF","Device:C",C5,{"1":"VCC","2":"GND"},
   (57,12.5,0),(299.72,76.2),"Céramique 100 nF X7R pas 5 mm (découplage ATtiny)"),
 ("U1","ATtiny85-20PU","MCU_Microchip_ATtiny:ATtiny85-20P","Package_DIP:DIP-8_W7.62mm_Socket",
   {"1":"RESET","2":"RAIN_MCU","3":"BOOST_EN","4":"GND","5":"LDR_MCU","6":"TX_MCU","7":"SENS_PWR","8":"VCC"},
   (47,16,0),(259.08,129.54),"ATtiny85-20PU DIP-8 + support tulipe 8 broches"),
 ("R1","10k","Device:R",R07,{"1":"VCC","2":"RESET"},
   (43,22,90),(322.58,76.2),"Résistance 10 kΩ 1/4 W (pull-up RESET)"),
 ("J5","ISP","Connector:AVR-ISP-6","Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical",
   {"1":"TX_MCU","2":"VCC","3":"SENS_PWR","4":"LDR_MCU","5":"RESET","6":"GND"},
   (58,36,0),(330.2,129.54),"Barrette 2x3 broches 2,54 mm (programmateur USBasp / Arduino ISP)"),
 ("R6","1k","Device:R",R07,{"1":"TX_MCU","2":"DEBUG_TX"},
   (48,46,0),(353.06,76.2),"Résistance 1 kΩ 1/4 W"),
 ("J6","DEBUG","Connector_Generic:Conn_01x02","Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",{"1":"GND","2":"DEBUG_TX"},
   (60,50,90),(378.46,78.74),"Barrette 2 broches : 1 = GND, 2 = TX (vers RX adaptateur USB-TTL)"),
 # --- Capteurs ---
 ("J3","LDR","Connector:Screw_Terminal_01x03",TB3,{"1":"SENS_PWR","2":"GND","3":"LDR_DO"},
   (74.5,20.5,90),(386.08,185.42),"Bornier 3 pts 5,08 mm : VCC, GND, DO module LDR"),
 ("R4","1k","Device:R",R07,{"1":"LDR_DO","2":"LDR_MCU"},
   (68,25.3,180),(345.44,190.5),"Résistance 1 kΩ 1/4 W (protection entrée)"),
 ("J4","PLUIE","Connector:Screw_Terminal_01x03",TB3,{"1":"SENS_PWR","2":"GND","3":"RAIN_AO"},
   (74.5,44,90),(386.08,220.98),"Bornier 3 pts 5,08 mm : VCC, GND, AO module pluie"),
 ("R5","1k","Device:R",R07,{"1":"RAIN_AO","2":"RAIN_MCU"},
   (68,29,180),(345.44,226.06),"Résistance 1 kΩ 1/4 W (filtre RC)"),
 ("C4","100nF","Device:C",C5,{"1":"RAIN_MCU","2":"GND"},
   (39,24,90),(312.42,226.06),"Céramique 100 nF (filtre RC entrée ADC)"),
 ("C5","100nF","Device:C",C5,{"1":"SENS_PWR","2":"GND"},
   (64.3,46,90),(345.44,170.18),"Céramique 100 nF (découplage alimentation capteurs)"),
]
# Lignes de nomenclature sans empreinte : (qté, repères, valeur, description)
BOM_EXTRA = [
 ("1", "U1 (support)", "DIP-8", "Support tulipe 8 broches"),
 ("4", "H1-H4", "M3", "Entretoises M3 + vis (fixation boîtier)"),
 ("1", "J7 (pont)", "Fil 1,5 mm²", "Pont dans J7 ARM, OU interrupteur/inverseur à clé >= 5 A monté sur le boîtier"),
 ("1", "HORS CARTE", "Fusible 2 A temporisé + porte-fusible", "Sur le + 18 V, au plus près de l'alimentation, AVANT le LM2596 (coupure principale)"),
 ("1", "HORS CARTE", "1N5822", "Anti-inversion en série sur le + 18 V (anneau côté LM2596)"),
 ("1", "HORS CARTE", "Module LM2596", "Convertisseur abaisseur réglé à 3,9 V AVANT branchement sur J1"),
 ("1", "HORS CARTE", "Résistance HT 5 MOhm >= 5 W >= 10 kV", "Décharge de la harpe, entre les 2 sorties HT, côté harpe (ex. HVR80 5M 15 kV)"),
]
HOLES = [(3.5,3.5),(76.5,3.5),(3.5,56.5),(76.5,56.5)]
BOARD_W, BOARD_H = 80.0, 60.0
POWER_NETS = ["VIN","+3V9","BOOST_P","BOOST_N","GND"]

# ---------------- Sérigraphie : (texte, x, y, taille, rot, couche, gras, justif)
import pcbnew as _p
F, B = _p.F_SilkS, _p.B_SilkS
SILK = [
 ("OpenHarpe", 43, 31.6, 2.0, 0, F, True, None),
 ("beepollen.fr  -  v1.1", 43, 34.6, 1.0, 0, F, False, None),
 ("+3V9", 11.3, 10.0, 1.0, 0, F, True, "L"),
 ("GND", 11.3, 15.08, 1.0, 0, F, False, "L"),
 ("ALIM 3,9V", 1.2, 19.6, 1.0, 0, F, True, "L"),
 ("(LM2596)", 1.2, 21.3, 0.8, 0, F, False, "L"),
 ("B+", 11.3, 40.0, 1.0, 0, F, True, "L"),
 ("B-", 11.3, 45.08, 1.0, 0, F, True, "L"),
 ("BOOSTER HT", 1.2, 49.5, 1.0, 0, F, True, "L"),
 ("!! HT HORS CARTE !!", 21, 25.0, 1.0, 0, F, True, None),
 ("couper alim avant intervention", 21, 26.8, 0.8, 0, F, False, None),
 ("DO", 68.9, 10.34, 1.0, 0, F, False, "R"),
 ("GND", 68.9, 15.42, 1.0, 0, F, False, "R"),
 ("VCC", 68.9, 20.5, 1.0, 0, F, False, "R"),
 ("J3 LDR", 69.0, 5.6, 1.2, 0, F, True, None),
 ("AO", 68.9, 33.84, 1.0, 0, F, False, "R"),
 ("GND", 68.9, 38.92, 1.0, 0, F, False, "R"),
 ("VCC", 68.9, 44.0, 1.0, 0, F, False, "R"),
 ("J4 PLUIE", 72.5, 49.4, 1.2, 0, F, True, None),
 ("J5 ISP", 59.27, 33.4, 1.0, 0, F, True, None),
 ("ARM : pont = HT possible", 44.5, 48.3, 0.8, 0, F, True, None),
 ("ouvert = coupe", 52.6, 56.6, 0.8, 0, F, False, "L"),
 ("G", 60.0, 47.9, 0.8, 0, F, False, None),
 ("TX", 62.54, 47.9, 0.8, 0, F, False, None),
 ("DEBUG 9600", 61.27, 52.6, 0.8, 0, F, False, None),
 ("PWR", 36.2, 6.9, 0.8, 0, F, False, None),
 ("HT ON", 37.27, 46.9, 0.8, 0, F, False, None),
 ("OpenHarpe v1.1", 57, 54.0, 1.5, 0, B, True, None),
 ("Bee Pollen - beepollen.fr - ATtiny85", 57, 56.2, 0.8, 0, B, False, None),
 ("CERN-OHL-S-2.0 - 12/2026", 57, 58.0, 0.8, 0, B, False, None),
]
REFPOS = {"R2": (27.3, 49.0, 0), "R3": (27.3, 58.3, 0), "R1": (43.0, 12.6, 0), "R4": (64.2, 22.6, 0),
          "R5": (64.2, 31.7, 0), "LED1": (42.0, 2.6, 0), "LED2": (37.27, 41.4, 0), "J1": (8.8, 6.0, 0),
          "J2": (8.8, 36.0, 0), "J7": (52.6, 53.6, 0), "C5": (61.9, 44.2, 90), "J6": (65.2, 50.0, 0)}

HIDE_REFS = ["J3", "J4", "J5"]
