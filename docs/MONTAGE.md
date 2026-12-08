# 🐝 OpenHarpe — Fiche de montage (station unique « éco ») — rév. C (v1.1)

**1 harpe = 8 pièces imprimées · ~130 g de PETG (~2,80 €) · ~8 h d'impression · 1 h de montage**

> 📦 Tout est dans ce dépôt : STL dans `hardware/boitiers/stl/`, carte dans `hardware/pcb/`, firmware dans `firmware/openharpe/`, détails techniques dans [`docs/CARTE.md`](CARTE.md).
> 🛡️ **Avant la pose sur le terrain**, suis la check-list de [`docs/INSTALLATION.md`](INSTALLATION.md) (alimentation, sol dégagé, assurance).

## 1. Pièces à imprimer (`hardware/boitiers/stl/`)
| Fichier | Matière | Réglages |
|---|---|---|
| `eco_base.stl` | PETG ou ASA | à plat, sans support, 3 parois, 15 % (trou d'évent M12 en bas de la face avant) |
| `eco_couvercle.stl` | PETG ou ASA | à plat, sans support |
| `eco_capot.stl` | PETG ou ASA | à plat (toit sur le plateau) |
| `eco_dome.stl` + `eco_guide_lumiere.stl` (**× 2**) | **PETG transparent** (ou naturel) | 100 % : dôme LDR + 2 guides de lumière |
| `eco_booster_base.stl` / `eco_booster_couvercle.stl` | **ASA conseillé** (PETG accepté) | à plat ; remplissage **100 % autour des buses HT**. L'ASA résiste mieux aux UV et à la chaleur, au plus près de la HT |
| *`eco_joint_TPU_option.stl`* | *TPU 85A-95A* | *optionnel, voir §3 étape 8* |

## 2. À acheter par harpe
- 1 carte **OpenHarpe** (Gerbers + BOM dans `hardware/pcb/fabrication/`) et 1 **LM2596** réglé à **3,9 V**
- 1 **porte-fusible en ligne** (lame mini ou 5×20) + **fusible 2 A temporisé** sur l'arrivée 18 V
- 1 diode **1N5822** anti-inversion en série sur le + 18 V
- 1 **évent respirant M12×1,5 IP68** (≈ 1 €) : il laisse sortir l'humidité sans laisser entrer l'eau
- Pour ARM : un bout de **fil 1,5 mm²** (pont), ou un **interrupteur à clé / inverseur étanche ≥ 5 A** à monter sur le boîtier
- 1 module **LDR LM393** + 1 kit **pluie YL-83**, plus **1 plaque YL-83 de rechange** (~1 €)
- 1 **booster HT** (mesure sa consommation : [`INSTALLATION.md` §1](INSTALLATION.md#1--dimensionner-lalimentation)) + 1 résistance de décharge **5 MΩ haute tension** (≥ 5 W, ≥ 10 kV, ex. HVR80)
- 3 presse-étoupes **PG7**, vis M3 (4 × M3×8, 8 × M3×16, 2 × M3×20)
- **Mastic MS polymère** (type colle-mastic extérieur), plus durable que le silicone sur PETG/ASA
- Adhésif **VHB** extérieur, 2 colliers, fil 0,5 mm², **vernis** ou goutte de colle (blocage du potentiomètre)

## 3. Montage
1. **Réglage du LM2596 *avant* de le monter** : règle sa sortie sur **3,9 V** au multimètre, puis bloque le potentiomètre avec une **goutte de vernis**.
2. **Base** : glisse le LM2596 et le module pluie dans leurs berceaux. Visse la carte sur ses 4 plots.
3. **Presse-étoupes et évent** : 2 presse-étoupes sur la paroi gauche (18 V et booster), l'**évent M12** dans le trou en bas de la face avant. Monte le **fusible 2 A en ligne sur le + 18 V, *côté batterie / panneau***, le plus près possible de la source, puis la **1N5822** en série (anneau côté LM2596).
4. **Câblage interne** : LM2596 OUT → **J1** · LDR (VCC, GND, DO) → **J3** · pluie (VCC, GND, **AO**) → **J4** · booster → **J2** (B+ / B−). **J7 ARM reste ouvert** pour l'instant.
5. **LDR** : plie ses pattes à 90° vers le haut, colle le module sous le couvercle (VHB), puis colle le dôme au mastic.
6. **LED** : enfonce les 2 guides de lumière par le dessus, avec un point de mastic.
7. **Plaque pluie** : colle-la au VHB, connecteur en haut. Passe les fils dans la baie, visse le capot, puis bouche le trou des fils au mastic.
8. **Étanchéité, au choix** (une seule solution par association) :
   - **A. Mastic MS** (recommandé, éco) : un cordon fin dans la rainure, puis fermeture **sans forcer**. Il faut couper le cordon pour rouvrir.
   - **B. Joint TPU** imprimé (`eco_joint_TPU_option.stl`) : il se pose dans la rainure et se démonte proprement, pratique pour les harpes qu'on rouvre souvent.
9. **Booster** : 2 colliers, fils HT dans les buses, **buses remplies de mastic**, résistance de 5 MΩ côté harpe.

## 4. ✅ Test AVANT fermeture (3 min, ARM ouvert, booster débranché)
1. Alimente en 18 V, puis mesure **3,9 V ± 0,1 V sur J1** et environ 3,6 V sur la broche 8 de l'ATtiny. La **LED verte** s'allume.
2. **Test du MOSFET** : pendant les **20 premières secondes**, la LED rouge doit rester **éteinte**. Si elle s'allume tout de suite, Q1 est en court-circuit : **ne pas installer**.
   En plein jour, la **LED rouge HT ON** s'allume ensuite au bout d'environ 30 s (elle indique l'ordre de marche, même ARM ouvert).
3. **Couvre le dôme LDR** avec la main ou un chiffon : après environ 2 min, la LED rouge s'éteint (nuit détectée).
4. **Mouille la plaque pluie** : la LED rouge s'éteint dans les 5 s. Après séchage, elle se rallume au bout de **10 min**.
5. Si tout est conforme, coupe le 18 V, branche le booster, **ferme ARM (pont sur J7) en dernier**, remets le 18 V, puis ferme le boîtier.

## 5. 🔧 Entretien annuel (fin d'hiver, avant la saison des frelons)
- **Plaque pluie** : si elle est oxydée (pistes ternies ou vertes), **remplace-la** (~1 €). Le firmware ne l'alimente que 80 ms toutes les 5 s, ce qui ralentit beaucoup la corrosion sans la supprimer.
- **Buses HT** : vérifie qu'il n'y a **ni trace noire ni chemin carbonisé** (« tracking ») sur le plastique. Au moindre doute, réimprime le boîtier booster (~0,75 €).
- **Mastic, presse-étoupes, évent, vis** : contrôle l'état, puis refais le test du §4.
- **Port série** (facultatif) : un message `DEFAUT LDR` ou `(COURT-CIRCUIT?)` désigne le capteur à changer.

## ⚠️ Sécurité
- **Avant d'ouvrir un boîtier** : coupe le 18 V (retire le fusible), **ouvre ARM (J7)**, attends 1 minute. Sur une carte v1.0 (barrette ARM), seul le fusible coupe vraiment.
- Presse-étoupes **vers le bas ou sur le côté**. Signale la harpe par un panneau « haute tension », hors de portée des enfants et des animaux.

## Protections déjà présentes sur la carte (pour info)
Fusible réarmable **PTC 3 A 30 V** + diode **TVS 6,8 V** sur l'entrée 3,9 V (inversion, surtension), booster **coupé par défaut** (pull-down 100 k) et **bornier ARM dans son alimentation**, ATtiny à **8 MHz** interne avec **BOD 2,7 V** (dans la zone de fonctionnement sûre à 3,6 V), watchdog, coupure par **température** (5-65 °C) et **diagnostic des capteurs**.

## 🔌 Raccordement à vos harpes existantes
OpenHarpe ne fabrique pas la harpe : il **pilote celle que vous avez déjà**.
1. Les **2 fils HT** qui sortent des buses du boîtier booster vont sur les **2 nappes de fils** de la harpe (fils alternés : un sur deux à chaque pôle).
2. Soudez ou sertissez la **résistance de décharge de 5 MΩ HT** entre les 2 nappes, côté harpe : elle vide la tension résiduelle dès la coupure.
3. Placez le boîtier booster **au plus près de la harpe**, pour que les fils HT soient courts et loin du boîtier principal. Seul le câble basse tension (B+/B−) fait le trajet jusqu'à la station.
4. Fixez la station unique **en plein ciel** (dôme LDR et plaque pluie dégagés), à proximité du rucher.
5. Faites le test du §4, puis vérifiez à la mise en service que la harpe claque bien quand la LED « HT ON » est allumée.

## 🏭 Faire imprimer chez un service en ligne (JLC3DP, etc.)
- **Base, couvercle, capot, boîtier booster** : nylon **PA12 (MJF ou SLS)**, gris ou noir. Il résiste aux UV, aux chocs et au gel. Évitez les résines standard (blanc type 9600) en extérieur : elles jaunissent et deviennent cassantes au soleil.
- **Dôme et guides de lumière** : résine **translucide**.
- **Joint** : jamais en résine ni en nylon (rigide = inutile). Utilisez le mastic MS ou un joint imprimé en TPU.
- Chaque fichier contient **une seule pièce**. Le guide de lumière se commande en **quantité 2**.
