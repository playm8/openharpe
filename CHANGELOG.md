# Journal des versions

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
