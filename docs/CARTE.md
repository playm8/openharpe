# 🐝 OpenHarpe — la carte électronique (ATtiny85, v1.1)

Contrôleur de harpe électrique : il met le booster haute tension en marche **seulement le jour, par temps sec et à température raisonnable**.
La carte est tout traversant, en **PCB nu JLCPCB** de 80 × 60 mm sur 2 couches, alimentée par le LM2596 externe réglé à 3,9 V.

> ⚠️ **La haute tension ne passe jamais sur cette carte.** La sortie HT du booster va directement à la harpe, avec une résistance de décharge de 5 MΩ côté harpe. Avant d'intervenir : **retire le fusible 18 V, ouvre ARM (J7)**, attends 1 minute. Détails dans [`INSTALLATION.md`](INSTALLATION.md#3--intervenir-sur-une-harpe-en-service).

---

## 📁 Où sont les fichiers ?

| Chemin | Contenu |
|---|---|
| `hardware/pcb/fabrication/` | Gerbers JLCPCB, schéma PDF, BOM |
| `hardware/pcb/kicad/` | Projet KiCad (schéma + PCB), ouvrable dans KiCad 7, 8 ou 9 |
| `hardware/pcb/generateurs/` | Scripts Python qui génèrent schéma, PCB, BOM et gerbers depuis `design.py` (source unique) |
| `firmware/openharpe/` | Firmware `.ino` (Arduino IDE + ATTinyCore) + `.hex` précompilé 8 MHz |
| `docs/MONTAGE.md` | Montage de la station, test avant fermeture, entretien |
| `docs/INSTALLATION.md` | Alimentation, check-list terrain, intervention, assurance |

---

## 🔌 Brochage ATtiny85 (CHANGÉ par rapport au proto 2025 !)

| Broche | Port | Rôle | Proto 2025 |
|---|---|---|---|
| 1 | PB5 | RESET (ISP) | — |
| 2 | PB3 / ADC3 | Capteur pluie AO (filtre 1 k + 100 nF) | TX debug |
| 3 | PB4 | **Commande booster** (HAUT = marche) | Pluie |
| 5 | PB0 | LDR DO (1 k série) | LDR |
| 6 | PB1 | TX debug 9600 bauds | DHT22 |
| 7 | PB2 | **Alimentation des 2 capteurs** (pendant la mesure seulement) | Booster |
| — | ADC4 | **Capteur de température interne** de l'ATtiny (aucune broche) | — |

**Pourquoi ces changements :**
1. **Booster sur PB4** : PB2 est l'horloge SCK de la programmation ISP. Sur le proto, le booster crépitait pendant chaque flash.
2. **Logique active HAUT + pull-down 100 k** : sur le proto (PC817 + pull-up), un ATtiny planté, en reset ou retiré **mettait la HT en marche**. Désormais, sans ordre explicite, le booster est coupé.
3. **Capteurs alimentés à la demande** : un capteur pluie sous tension en permanence s'électrolyse et se corrode en quelques semaines.
4. **D2 + C2 (100 µF)** : l'appel de courant du booster ne fait plus chuter l'alimentation de l'ATtiny, donc plus de redémarrages intempestifs.

## 🛡️ Protections matérielles
- **Bornier ARM (J7), nouveau en v1.1** : il est **dans le + du booster**. Ouvert, le booster n'est **physiquement pas alimenté**, même si le MOSFET est en court-circuit. On y met un **fil de pont** (1,5 mm²), ou un **interrupteur à clé / inverseur ≥ 5 A** monté sur le boîtier : coupure visible depuis l'extérieur.
- **LED rouge « HT ON » (LED2)** : elle s'allume quand le MOSFET conduit. Elle est câblée **avant** ARM : elle reste donc un **détecteur de MOSFET en court-circuit**, même ARM ouvert (voir la mise en service, étape 2).
- **F1 (PTC 3 A, 30 V) + D1 (TVS 6,8 V)** : en cas d'inversion de polarité ou de LM2596 déréglé, la TVS conduit et le PTC disjoncte, puis se réarme tout seul. En v1.1 le PTC tient **30 V** : il reste dans sa plage même si le LM2596 claque et laisse passer le 18 V.
- **Fusible 2 A sur le 18 V (hors carte)** : c'est la **coupure principale** et la dernière barrière si le LM2596 et la TVS lâchent ensemble. Il est obligatoire.
- **D3 (1N5822)** : diode de roue libre qui absorbe les pointes inductives du booster.
- **C5 (100 nF), nouveau en v1.1** : découplage de l'alimentation des capteurs, au plus près de J3/J4.

**Limite connue** (piste v1.2) : si le LM2596 claque *et* que la TVS reste conductrice sans se mettre en court-circuit, l'ATtiny peut voir plus que ses 6 V maximum avant que le PTC ne coupe. Une protection active (« crowbar » à thyristor) réglerait ce cas rare.

---

## 🏭 Commander chez JLCPCB (≈ 5 min)
1. Sur jlcpcb.com, clique sur **Order now**, puis téléverse `OpenHarpe_v1.1_JLCPCB_gerbers.zip` (dans `hardware/pcb/fabrication/`). Le site doit afficher **2 couches, 80 × 60 mm**.
2. Paramètres : épaisseur **1,6 mm**, finition **HASL sans plomb** (ou HASL), cuivre **1 oz**, couleur au choix, **5 pièces**.
3. **PCB Assembly : NON** (carte à souder soi-même).
4. Vérifie l'aperçu en ligne : il doit ressembler à `assets/carte_face_avant.png` (bornier **J7 ARM** en bas au centre).

## 🛒 Composants (voir `OpenHarpe_BOM.csv`)
ATtiny85-20PU + support · IRLB8721PBF (ou IRLZ44N) · **PTC Bourns MF-R300 (30 V)** · P6KE6.8A · 1N5822 · 1N5817 (ou 1N5819) · 470 µF 16 V · **100 µF 16 V** · **3× 100 nF** · **5× 1 kΩ** · 10 kΩ · 100 kΩ · 100 Ω · LED verte et rouge 3 mm · **3 borniers 2 pts** + 2 borniers 3 pts au pas de 5,08 mm · barrettes 2×3 et 1×2.

**Hors carte, obligatoire :** fusible 2 A temporisé + porte-fusible sur le 18 V · 1N5822 anti-inversion sur le 18 V · résistance de décharge 5 MΩ HT (≥ 5 W, ≥ 10 kV, ex. HVR80) côté harpe.

## 🔧 Ordre de soudure conseillé
Du plus plat au plus haut : résistances, diodes (**attention au sens** : l'anneau correspond au « K » sérigraphié), support DIP-8 (encoche en haut), condensateurs céramiques, LED (patte longue = anode = pastille ronde), barrettes, PTC, électrolytiques (**+ sur la pastille carrée**), Q1, borniers (ouverture des fils vers l'extérieur de la carte).

## ✅ Mise en service progressive
1. **Sans ATtiny, sans booster, ARM ouvert** : applique 3,9 V. La LED verte s'allume, VCC (broche 8 du support) mesure environ 3,6 V. **La LED rouge doit rester éteinte** : sinon, Q1 est en court-circuit (ou mal soudé), remplace-le.
2. Insère l'ATtiny, branche un programmateur ISP (USBasp) sur J5, puis **grave les fusibles** (une seule fois) :
   `avrdude -c usbasp -p t85 -U lfuse:w:0xE2:m -U hfuse:w:0xDD:m -U efuse:w:0xFF:m`
   ou dans l'IDE Arduino : ATTinyCore → ATtiny85 (no bootloader), Clock **8 MHz internal**, B.O.D. **2.7V**, puis *Graver la séquence d'initialisation*.
3. Téléverse `openharpe.ino` (ou le `.hex`).
4. **Test du MOSFET (à refaire à chaque installation)** : ARM ouvert, mets sous tension. La carte démarre toujours en NUIT, donc la LED rouge doit rester **éteinte au moins 20 s**. Si elle s'allume immédiatement : **Q1 est en court-circuit**, ne pas installer.
5. Branche un adaptateur USB-TTL sur J6 (G = GND, TX → RX de l'adaptateur) à 9600 bauds. Tu dois voir par exemple `Lum=jour Pluie=812(sec) T=19C => MARCHE`.
6. Toujours **sans booster**, la LED rouge doit s'allumer quand l'état passe à `MARCHE` (jour confirmé après 30 s, sec).
7. Seulement ensuite : branche le booster sur J2 (B+ / B−), **mesure son courant** ([`INSTALLATION.md` §1](INSTALLATION.md#1--dimensionner-lalimentation)), puis la harpe, et **ferme ARM en dernier**.

## ⚙️ Réglages du firmware (en tête du `.ino`)
| Réglage | Défaut | Rôle |
|---|---|---|
| `RAIN_WET_BELOW` / `RAIN_DRY_HYST` | 500 / 120 | Seuils pluie, à ajuster d'après le moniteur série |
| `DAY_CONFIRM_S` / `NIGHT_CONFIRM_S` | 30 s / 2 min | Anti-rebond à l'aube et au crépuscule |
| `DRYING_DELAY_S` | 10 min | Délai de séchage de la harpe après la pluie |
| `BOOST_MODE_PULSED` | 0 | 0 = continu (proto du 26/06/25), 1 = salves |
| `RUN_MAX_MIN` / `REST_MIN` | **50 / 10 min** | Repos thermique du booster (0 = désactivé) |
| `TEMP_MIN_C` / `TEMP_MAX_C` | **5 / 65 °C** | FROID (givre, frelons inactifs) / CHAUD (boîtier surchauffé) |
| `TEMP_OFFSET_C` | 0 | Étalonnage : vraie température − valeur `T=` affichée |
| `LDR_MAX_DAY_H` | **18 h** | Au-delà, un « jour » continu est impossible : LDR en défaut |

**États possibles :** NUIT, MARCHE, PLUIE, SÉCHAGE, REPOS, **FROID**, **CHAUD**, **DEFAUT LDR**. Au démarrage, la carte est toujours en NUIT : elle ne lance la HT qu'après confirmation du jour. Le watchdog redémarre l'ATtiny en cas de blocage, et la cause du reset est affichée sur le port série.

**Diagnostic des capteurs (v1.1) :**
- **LDR bloqué sur « jour »** (module grillé, LDR masqué ou décollé) : après 18 h de « jour » continu, l'état passe en `DEFAUT LDR` et le booster reste coupé jusqu'à la prochaine vraie nuit.
- **Plaque pluie en court-circuit** (valeur < 15) : `(COURT-CIRCUIT?)` s'affiche. C'est le côté sûr, la carte voit de la pluie et coupe la HT, mais la plaque est à changer.
- **Température** : le capteur interne mesure le boîtier, pas l'air. Précision de ± 10 °C sans étalonnage : compare `T=` à un thermomètre une fois et règle `TEMP_OFFSET_C`.

---
## 🔭 Pistes pour une v1.2
- Protection active contre la surtension (thyristor + zener, « crowbar ») sur le +3V9.
- Intégrer le convertisseur 18 V → 3,9 V et son fusible sur la carte.

*Généré le 08/12/2026. Vérifications passées : DRC 0 erreur (2 avertissements de sérigraphie arrière), 0 pastille non connectée, netlist schéma = PCB (18 nets), firmware compilé avec avr-gcc en 3 variantes sans avertissement (1 854 octets sur 8 192, soit 22,6 %).*
