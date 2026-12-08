<p align="center">
  <img src="assets/logo.svg" alt="OpenHarpe — un projet libre Bee Pollen" width="560">
</p>

<p align="center">
  <b>Le contrôleur libre et sûr pour les harpes électriques anti-frelons.</b><br>
  La haute tension seulement quand il le faut : le jour, par temps sec.<br>
  🌐 <a href="https://beepollen.fr/openharpe"><b>beepollen.fr/openharpe</b></a>
</p>

<p align="center">
  <a href="LICENCE.md"><img alt="Matériel CERN-OHL-S-2.0" src="https://img.shields.io/badge/mat%C3%A9riel-CERN--OHL--S--2.0-C8941A"></a>
  <a href="LICENCE.md"><img alt="Firmware GPL-3.0" src="https://img.shields.io/badge/firmware-GPL--3.0-5C3D1E"></a>
  <a href="LICENCE.md"><img alt="Docs CC BY-SA 4.0" src="https://img.shields.io/badge/docs-CC%20BY--SA%204.0-C8941A"></a>
  <img alt="ATtiny85" src="https://img.shields.io/badge/MCU-ATtiny85-5C3D1E">
  <img alt="PCB JLCPCB" src="https://img.shields.io/badge/PCB-JLCPCB%202%20couches-C8941A">
</p>

---

**OpenHarpe** pilote une harpe électrique anti-frelons existante. Le booster haute tension s'active **seulement le jour et par temps sec**, puis la harpe a **10 minutes pour sécher** après la pluie. Si le moindre élément tombe en panne, la HT reste **coupée par défaut**.

C'est un projet de l'association **[Bee Pollen](https://beepollen.fr/openharpe)** (apiculture amateur, biodiversité et transmission, Métropole de Lille). Il est conçu pour que **n'importe quelle association** puisse le fabriquer, le monter, le dépanner et l'améliorer.

<p align="center">
  <img src="assets/carte_face_avant.png" alt="Carte OpenHarpe v1.1" width="520">
</p>

## ✨ En bref

| | |
|---|---|
| 🧠 **Électronique** | ATtiny85, carte de 80 × 60 mm **tout traversant** (soudable par un débutant), PCB nu chez JLCPCB |
| 🛡️ **Sûreté** | Booster **coupé par défaut** (pull-down), bornier **ARM** qui coupe physiquement son alimentation, watchdog, PTC 3 A 30 V + TVS, coupure par température, diagnostic des capteurs. La HT ne passe jamais sur la carte |
| 🌦️ **Capteurs** | Lumière (LDR) et pluie (YL-83), alimentés **seulement pendant la mesure** pour limiter la corrosion |
| 📦 **Boîtier** | **Une station étanche unique** imprimée en 3D : carte, alimentation, LDR sous dôme, plaque pluie inclinée à 30° et fenêtres LED. Environ **130 g de PETG (~2,80 €)** |
| 👀 **État visible** | LED verte « PWR », LED rouge « HT ON », lisibles boîtier fermé |

## 🚀 Démarrer

| Je veux… | Aller à |
|---|---|
| **Monter une OpenHarpe** | 👉 [`docs/MONTAGE.md`](docs/MONTAGE.md) : achats, montage, test avant fermeture, entretien |
| **L'installer au rucher** | 🛡️ [`docs/INSTALLATION.md`](docs/INSTALLATION.md) : alimentation, check-list terrain, intervention, assurance |
| Commander les cartes | [`hardware/pcb/fabrication/OpenHarpe_v1.1_JLCPCB_gerbers.zip`](hardware/pcb/fabrication/) à téléverser sur jlcpcb.com |
| Acheter les composants | [`hardware/pcb/fabrication/OpenHarpe_BOM.csv`](hardware/pcb/fabrication/OpenHarpe_BOM.csv) |
| Imprimer les boîtiers | [`hardware/boitiers/stl/`](hardware/boitiers/stl/) : 8 pièces, à plat, sans support |
| Programmer l'ATtiny85 | [`firmware/openharpe/`](firmware/openharpe/) + [`docs/CARTE.md`](docs/CARTE.md#-mise-en-service-progressive) |
| Comprendre ou dépanner la carte | [`docs/CARTE.md`](docs/CARTE.md) + [`OpenHarpe_schema.pdf`](hardware/pcb/fabrication/OpenHarpe_schema.pdf) |
| Modifier la carte ou les boîtiers | [`hardware/pcb/kicad/`](hardware/pcb/kicad/) (KiCad 7 à 9) · [`hardware/boitiers/*.scad`](hardware/boitiers/) (OpenSCAD) |

## ⚙️ Comment ça marche

```
          ┌──────────── jour confirmé (30 s) ───────────┐
  NUIT ───┤                                             ├──► MARCHE  (booster ON)
   ▲      └─ pluie détectée ─► PLUIE ─► SÉCHAGE 10 min ─┘       │
   └──────────────────── nuit confirmée (2 min) ◄───────────────┘
```
Garde-fous supplémentaires : **REPOS** 10 min toutes les 50 min (refroidissement du booster), **FROID** sous 5 °C, **CHAUD** au-dessus de 65 °C, **DEFAUT LDR** si le capteur de lumière reste bloqué sur « jour ».

Au démarrage, la carte est **toujours en NUIT** : la HT ne s'active qu'une fois le jour confirmé. Un ATtiny planté, en reset ou retiré laisse le booster **coupé**.

## 📁 Organisation du dépôt

```
openharpe/
├── docs/
│   ├── MONTAGE.md        ← fiche de montage pour les bénévoles
│   ├── INSTALLATION.md   ← alimentation, check-list terrain, assurance
│   └── CARTE.md          ← la carte : brochage, protections, mise en service
├── firmware/openharpe/   ← openharpe.ino + .hex précompilé (ATtiny85 @ 8 MHz)
├── hardware/
│   ├── pcb/
│   │   ├── fabrication/  ← Gerbers JLCPCB, BOM, schéma PDF
│   │   ├── kicad/        ← sources KiCad (schéma + PCB)
│   │   └── generateurs/  ← scripts Python : schéma et PCB générés depuis design.py
│   └── boitiers/         ← sources OpenSCAD paramétriques + stl/
└── assets/               ← logo, aperçus
```

## ⚠️ Sécurité

OpenHarpe pilote un équipement **haute tension**. Avant toute intervention : retire le **fusible 18 V**, **ouvre ARM**, attends 1 minute. Signale la harpe par un panneau, hors de portée des enfants et des animaux, et **dégage le sol** (risque d'incendie sur herbe sèche). Check-list complète dans [`docs/INSTALLATION.md`](docs/INSTALLATION.md). Le projet est fourni **« en l'état », sans garantie** (voir [`LICENCE.md`](LICENCE.md)).

## 🕰️ Histoire du projet

OpenHarpe n'est pas né d'hier : le contrôleur est **en test sur le terrain depuis 2024**. Plus de 35 prototypes se sont succédé (ESP32, capteur DHT22, salves d'étincelles, optocoupleur, puis la version continue LDR + pluie), au fil des saisons de frelons.
La version 1.0 publique, c'est-à-dire la carte, le firmware, les boîtiers et la documentation, a été finalisée en binôme avec Claude, l'assistant IA d'Anthropic.

## 🤝 Contribuer

Retours terrain, photos d'installation, améliorations : tout est bienvenu ! Lis [`CONTRIBUTING.md`](CONTRIBUTING.md) et ouvre une *issue*. Les associations apicoles qui utilisent OpenHarpe sont invitées à se signaler.

## 📜 Licences

Matériel **CERN-OHL-S-2.0** · Firmware **GPL-3.0-or-later** · Documentation **CC BY-SA 4.0**. Détails dans [`LICENCE.md`](LICENCE.md).

<p align="center"><sub>Fait avec 🐝 par l'association <a href="https://beepollen.fr/openharpe">Bee Pollen</a> · Apiculture amateur · Biodiversité · Transmission</sub></p>
