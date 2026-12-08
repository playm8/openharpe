# Journal des versions

## v1.1 — décembre 2026 — revue de sûreté
Suite à une revue critique externe du projet (circuit de puissance, protections, firmware, installation).

**Carte**
- **ARM devient un bornier 5,08 mm (J7) dans le + du booster** (à la place de la barrette 2,54 mm sur la grille du MOSFET). Ouvert, le booster n'est plus alimenté du tout, même si le MOSFET est en court-circuit. On peut y câbler un interrupteur à clé.
- LED rouge HT ON câblée avant ARM : elle sert de **test de MOSFET en court-circuit** (allumée dès la mise sous tension = Q1 HS).
- PTC **MF-R300 30 V** (au lieu de MF-RHT300 16 V) : reste dans sa plage si le LM2596 laisse passer le 18 V. Même empreinte.
- C2 en **16 V**, **C5 100 nF** de découplage de l'alimentation des capteurs.
- Script `fabrication.sh` : gerbers, perçages, BOM et schéma PDF régénérés d'une commande ; BOM avec les éléments **hors carte** obligatoires (fusible 18 V, anti-inversion, résistance de décharge HT).

**Firmware**
- **Température** par le capteur interne de l'ATtiny85 (ADC4) : états FROID (< 5 °C) et CHAUD (> 65 °C), étalonnage `TEMP_OFFSET_C`.
- **Diagnostic capteurs** : LDR bloqué sur « jour » plus de 18 h → `DEFAUT LDR`, booster coupé ; plaque pluie en court-circuit signalée.
- **Repos thermique activé par défaut** (50 min de marche / 10 min de repos).
- Correctif : la compilation avec `DEBUG_ENABLED 0` échouait en mode strict. La CI compile désormais 3 variantes.

**Boîtiers**
- Station : trou pour **évent respirant M12** en bas de la face avant (option `vent = "trou"` / `"aucun"`).
- Boîtier booster : **trou de drainage** Ø 3 mm côté basse tension ; **ASA** recommandé.

**Documentation**
- Nouveau guide [`docs/INSTALLATION.md`](docs/INSTALLATION.md) : dimensionnement de l'alimentation, check-list terrain (dont le risque d'incendie sur herbe sèche), procédure d'intervention, questions d'assurance et de réglementation.
- Retrait de l'affirmation erronée « cavalier ARM retiré = HT impossible » pour les cartes v1.0 : seul le fusible 18 V coupe vraiment.

## v1.0 — décembre 2026 — première version publique
Synthèse de plus de 35 prototypes (février → juin 2025 : ESP32, DHT22, salves, optocoupleur, version continue LDR + pluie).

**Carte**
- ATtiny85, carte de 80 × 60 mm tout traversant, 2 couches, PCB nu JLCPCB.
- Booster coupé par défaut : MOSFET IRLB8721, pull-down de 100 kΩ, cavalier **ARM**.
- Commande du booster sur PB4, hors des broches ISP : plus de déclenchement pendant la programmation.
- Capteurs alimentés par PB2 seulement pendant la mesure (anti-corrosion).
- Protections : PTC 3 A + TVS 6,8 V, Schottky de roue libre, logique isolée par diode + 100 µF.

**Firmware**
- Machine d'états NUIT / PLUIE / SÉCHAGE / REPOS / MARCHE, démarrage en NUIT.
- Watchdog interruption + reset, cause du reset affichée sur le port série, sommeil profond.
- Anti-rebond jour/nuit (30 s / 2 min), hystérésis pluie, séchage de 10 min, modes continu ou salves.

**Boîtiers**
- Station étanche unique : carte, LM2596, LDR sous dôme, plaque pluie à 30°, fenêtres LED.
- Boîtier booster HT avec sorties isolées par ailette, à placer près de la harpe.
