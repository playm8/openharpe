# 🐝 OpenHarpe — la carte électronique (ATtiny85, v1.0)

Contrôleur de harpe électrique : il met le booster haute tension en marche **seulement le jour et par temps sec**.
La carte est tout traversant, en **PCB nu JLCPCB** de 80 × 60 mm sur 2 couches, alimentée par le LM2596 externe réglé à 3,9 V.

> ⚠️ **La haute tension ne passe jamais sur cette carte.** La sortie HT du booster va directement à la harpe, avec une résistance de décharge de 5 MΩ côté harpe. Coupe toujours l'alimentation **et retire le cavalier ARM** avant d'intervenir.

---

## 📁 Où sont les fichiers ?

| Chemin | Contenu |
|---|---|
| `hardware/pcb/fabrication/` | Gerbers JLCPCB, schéma PDF, BOM |
| `hardware/pcb/kicad/` | Projet KiCad (schéma + PCB), ouvrable dans KiCad 7, 8 ou 9 |
| `hardware/pcb/generateurs/` | Scripts Python qui génèrent schéma et PCB depuis `design.py` (source unique) |
| `firmware/openharpe/` | Firmware `.ino` (Arduino IDE + ATTinyCore) + `.hex` précompilé 8 MHz |
| `docs/MONTAGE.md` | Montage de la station, test avant fermeture, entretien |

---

## 🔌 Brochage ATtiny85 (v1.0 — CHANGÉ par rapport au proto !)

| Broche | Port | Rôle | Proto 2025 |
|---|---|---|---|
| 1 | PB5 | RESET (ISP) | — |
| 2 | PB3 / ADC3 | Capteur pluie AO (filtre 1 k + 100 nF) | TX debug |
| 3 | PB4 | **Commande booster** (HAUT = marche) | Pluie |
| 5 | PB0 | LDR DO (1 k série) | LDR |
| 6 | PB1 | TX debug 9600 bauds | DHT22 |
| 7 | PB2 | **Alimentation des 2 capteurs** (pendant la mesure seulement) | Booster |

**Pourquoi ces changements :**
1. **Booster sur PB4** : PB2 est l'horloge SCK de la programmation ISP. Sur le proto, le booster crépitait pendant chaque flash.
2. **Logique active HAUT + pull-down 100 k** : sur le proto (PC817 + pull-up), un ATtiny planté, en reset ou retiré **mettait la HT en marche**. Désormais, sans ordre explicite, le booster est coupé.
3. **Capteurs alimentés à la demande** : un capteur pluie sous tension en permanence s'électrolyse et se corrode en quelques semaines.
4. **D2 + C2 (100 µF)** : l'appel de courant du booster ne fait plus chuter l'alimentation de l'ATtiny, donc plus de redémarrages intempestifs.

## 🛡️ Protections matérielles
- **F1 (PTC 3 A) + D1 (TVS 6,8 V)** : en cas d'inversion de polarité ou de LM2596 déréglé, la TVS conduit et le PTC disjoncte. Il se réarme tout seul.
- **D3 (1N5822)** : diode de roue libre qui absorbe les pointes inductives du booster.
- **Cavalier ARM (JP1)** : retiré, la HT est physiquement impossible.
- LED verte = alimentation présente ; LED rouge = booster alimenté.

---

## 🏭 Commander chez JLCPCB (≈ 5 min)
1. Sur jlcpcb.com, clique sur **Order now**, puis téléverse `OpenHarpe_v1.0_JLCPCB_gerbers.zip` (dans `hardware/pcb/fabrication/`).
2. Paramètres : **2 couches, 80 × 60 mm** (détectés automatiquement), épaisseur **1,6 mm**, finition **HASL sans plomb** (ou HASL), cuivre **1 oz**, couleur au choix, **5 pièces**.
3. **PCB Assembly : NON** (carte à souder soi-même).
4. Vérifie l'aperçu en ligne : il doit ressembler à `assets/carte_face_avant.png`.

## 🛒 Composants (voir `OpenHarpe_BOM.csv`)
ATtiny85-20PU + support · IRLB8721PBF (ou IRLZ44N) · PTC Bourns MF-RHT300 · P6KE6.8A · 1N5822 · 1N5817 · 470 µF 16 V · 100 µF 10 V · 2× 100 nF · **5× 1 kΩ** · 10 kΩ · 100 kΩ · 100 Ω · LED verte et rouge 3 mm · 2 borniers 2 pts + 2 borniers 3 pts au pas de 5,08 mm · barrettes 2×3, 1×2, 1×2 + cavalier.

## 🔧 Ordre de soudure conseillé
Du plus plat au plus haut : résistances, diodes (**attention au sens** : l'anneau correspond au « K » sérigraphié), support DIP-8 (encoche en haut), condensateurs céramiques, LED (patte longue = anode = pastille ronde), barrettes, PTC, électrolytiques (**+ sur la pastille carrée**), Q1, borniers (ouverture des fils vers l'extérieur de la carte).

## ✅ Mise en service progressive
1. **Sans ATtiny, sans booster, sans cavalier ARM** : applique 3,9 V. La LED verte s'allume, VCC (broche 8 du support) mesure environ 3,6 V.
2. Insère l'ATtiny, branche un programmateur ISP (USBasp) sur J5, puis **grave les fusibles** (une seule fois) :
   `avrdude -c usbasp -p t85 -U lfuse:w:0xE2:m -U hfuse:w:0xDD:m -U efuse:w:0xFF:m`
   ou dans l'IDE Arduino : ATTinyCore → ATtiny85 (no bootloader), Clock **8 MHz internal**, B.O.D. **2.7V**, puis *Graver la séquence d'initialisation*.
3. Téléverse `openharpe.ino` (ou le `.hex`).
4. Branche un adaptateur USB-TTL sur J6 (G = GND, TX → RX de l'adaptateur) à 9600 bauds. Tu dois voir `Lum=jour Pluie=812(sec) => MARCHE`, etc.
5. Toujours **sans booster**, mets le cavalier ARM. La LED rouge doit s'allumer quand l'état passe à `MARCHE` (jour confirmé après 30 s, sec).
6. Seulement ensuite : branche le booster sur J2 (B+ / B−), puis la harpe.

## ⚙️ Réglages du firmware (en tête du `.ino`)
`RAIN_WET_BELOW` (500) / `RAIN_DRY_HYST` (120) : seuils pluie, à ajuster d'après le moniteur série · `DAY_CONFIRM_S` / `NIGHT_CONFIRM_S` : anti-rebond à l'aube et au crépuscule · `DRYING_DELAY_S` (10 min) : délai de séchage de la harpe après la pluie · `BOOST_MODE_PULSED` : 0 = continu (comme ton proto du 26/06), 1 = salves · `RUN_MAX_MIN` : repos thermique optionnel du booster.

**À noter :** les états possibles sont NUIT, PLUIE, SÉCHAGE, REPOS et MARCHE. Au démarrage, la carte est toujours en NUIT : elle ne lance la HT qu'après confirmation du jour. Le watchdog redémarre l'ATtiny en cas de blocage, et la cause du reset est affichée sur le port série.

---
## 🔭 Pistes pour une v1.1
- Ajouter un condensateur de 100 nF entre SENS_PWR (PB2) et GND, près des borniers J3/J4. C'est utile avec des modules capteurs gourmands (LED de puissance) ; avec des LM393 standard (< 10 mA), ce n'est pas indispensable.
- Ajouter un fusible directement sur la carte, côté 18 V, si le LM2596 est un jour intégré au PCB.

*Généré le 01/12/2026. Vérifications passées : DRC 0 violation, 0 pastille non connectée, netlist schéma = PCB (18 nets), firmware compilé avec avr-gcc (1276 octets sur 8192, soit 15,6 %).*
