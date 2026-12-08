# 🐝 OpenHarpe — Installer une harpe en toute sécurité

Ce guide complète la [fiche de montage](MONTAGE.md). Il répond à trois questions :
**quelle alimentation choisir**, **comment poser la harpe sans danger**, et **ce qu'il faut vérifier côté assurance**.

> ⚠️ Une harpe électrique, c'est un générateur de haute tension posé en extérieur, près d'un rucher, souvent en été sur de l'herbe sèche. Chaque point de cette liste existe pour une raison. Ne pas en sauter.

---

## 1. ⚡ Dimensionner l'alimentation

### 1.1 Mesurer le courant de TON booster (indispensable)
Les boosters HT vendus en ligne se ressemblent, mais leur consommation varie **de 0,5 A à plus de 3 A**. Elle se mesure une fois, sur table :
1. Multimètre en position **10 A DC**, branché **en série dans le fil B+** entre la carte (J2) et le booster.
2. Harpe branchée, carte en état `MARCHE` (en plein jour, plaque pluie sèche, ou `RAIN_ENABLED 0` pour l'atelier).
3. Note le courant **I_booster** après 1 minute. Note-le aussi au feutre sur le boîtier booster.

### 1.2 Vérifier que la chaîne tient la charge

| Élément | Limite | Pourquoi |
|---|---|---|
| **I_booster** | **≤ 1,8 A** conseillé | Le PTC F1 (3 A à 20 °C) perd environ un tiers de son calibre dans un boîtier chauffé au soleil (60-70 °C). Au-delà de 1,8 A, il risque de disjoncter les jours chauds. |
| **LM2596** | ≤ 2 A sans radiateur | Au-delà, il chauffe et se protège (coupures). Pour 2-3 A, prendre un module avec radiateur ou un XL4015 5 A. |
| **Fusible 18 V** | 2 A temporisé | Il protège le **câble** et coupe tout si le LM2596 claque. Il doit être **au plus près de la source**. |

Si ton booster dépasse 1,8 A : ne le monte pas tel quel. Passe en mode salves (`BOOST_MODE_PULSED 1`), qui divise la consommation moyenne, ou choisis un booster moins gourmand.

### 1.3 Calculer la consommation (exemple chiffré)

```
Puissance prise sur le 18 V :  P = 3,9 V × I_booster / 0,8   (rendement LM2596 ≈ 80 %)
Courant sur le 18 V        :  I_18 = P / 18 V
Énergie par jour            :  E = P × heures de MARCHE × 0,83   (repos thermique 50 min / 10 min)
```

*Exemple avec un booster mesuré à 1,2 A (à remplacer par TA mesure) :*
P = 3,9 × 1,2 / 0,8 ≈ **5,9 W** · I_18 ≈ **0,33 A** · 10 h de jour sec ≈ 5,9 × 10 × 0,83 ≈ **49 Wh/jour**.

- **Batterie d'outillage 18 V 5 Ah** (≈ 90 Wh) : un peu moins de 2 jours.
- **Batterie + panneau solaire** : prévoir un panneau qui produit au moins **2 fois E** par jour moyen de saison (soit ≈ 100 Wh/jour, environ 30-40 W crête dans le Nord en été), et une batterie qui tient **3 jours sans soleil**.
- **Alimentation secteur 18 V** : uniquement un bloc **double isolation, prévu pour l'extérieur** (ou placé à l'abri), branché sur une prise protégée par un **différentiel 30 mA**.

La veille de la carte (nuit, pluie) est négligeable : quelques mA, LED verte comprise.

---

## 2. ✅ Check-list d'installation (à imprimer, une par harpe)

### Avant d'aller au rucher
- [ ] Test « avant fermeture » de la [fiche de montage §4](MONTAGE.md#4--test-avant-fermeture) fait et OK
- [ ] **Test du MOSFET** : à la mise sous tension, la LED rouge reste **éteinte au moins 20 s**. Si elle s'allume tout de suite : Q1 est en court-circuit, **ne pas installer**
- [ ] LM2596 réglé à 3,9 V, potentiomètre bloqué au vernis
- [ ] **Fusible 2 A temporisé** sur le + 18 V, côté source
- [ ] **Diode anti-inversion 1N5822** en série sur le + 18 V (anneau côté LM2596)
- [ ] **Résistance de décharge 5 MΩ HT** soudée entre les 2 nappes de la harpe
- [ ] **Évent M12** vissé en bas de la station (ou trou de drainage), presse-étoupes serrés
- [ ] Booster mesuré (§1) : I_booster = ……… A (≤ 1,8 A)

### Sur place
- [ ] **Sol sous la harpe et autour (1 m) dégagé** : ni herbe sèche, ni paille, ni feuilles. Un arc HT peut **mettre le feu**
- [ ] Harpe **hors de portée** des enfants, des animaux et des passants ; rien ne doit pouvoir toucher les fils (branches, herbes hautes)
- [ ] **Panneau « Danger — haute tension »** visible depuis chaque accès
- [ ] Boîtier booster **au plus près de la harpe**, fils HT courts, ne touchant ni le sol ni la station
- [ ] Station **en plein ciel** (dôme LDR et plaque pluie dégagés), presse-étoupes et évent **vers le bas ou sur le côté**
- [ ] Bornier **ARM (J7)** : fil de pont posé (ou interrupteur sur ON) **en dernier**, quand tout est câblé

### Mise en route
- [ ] LED verte allumée ; LED rouge éteinte pendant les 20 premières secondes
- [ ] En plein jour sec : LED rouge allumée après ≈ 30 s, la harpe claque quand on y approche une tige métallique **isolée**
- [ ] Moniteur série (facultatif) : `T=` cohérent avec la température extérieure (sinon régler `TEMP_OFFSET_C`)

### Suivi
- [ ] Visite **après 1 semaine**, puis **après chaque orage**
- [ ] Message `DEFAUT LDR` ou `COURT-CIRCUIT?` sur le port série : remplacer le capteur concerné
- [ ] Entretien annuel : voir la [fiche de montage §5](MONTAGE.md#5--entretien-annuel-fin-dhiver-avant-la-saison-des-frelons)

---

## 3. 🔒 Intervenir sur une harpe en service

1. **Retire le fusible 18 V** : c'est la **seule coupure totale**.
2. **Ouvre ARM** (retire le fil de pont de J7 ou bascule l'interrupteur) : sur une carte v1.1, le booster n'est **plus alimenté du tout**, même si le MOSFET est en panne.
3. Attends **1 minute** (la résistance de 5 MΩ décharge la harpe), puis touche les 2 nappes ensemble avec une tige métallique **à manche isolé** avant de mettre les mains.

> Carte **v1.0** (barrette ARM 2,54 mm) : le cavalier ne coupe que la commande du MOSFET. Si Q1 est en court-circuit, le booster reste alimenté cavalier retiré : **seul le fusible 18 V coupe vraiment**.

---

## 4. 📋 Assurance et réglementation

*Ceci n'est pas un avis juridique : ce sont les questions à poser, pas les réponses.*

- **Assurance** : avant la première pose, signale le dispositif à l'**assurance responsabilité civile** de l'association (et de l'apiculteur si la harpe est chez lui). Demande explicitement si « un dispositif électrique haute tension de piégeage installé en extérieur » est couvert.
- **Référence technique la plus proche** : les électrificateurs de clôture (norme EN 60335-2-76). Ils fixent des limites d'énergie par impulsion et des règles de signalisation qui sont de bonnes pratiques pour une harpe.
- **Diffusion** : partager les plans (ce dépôt) n'est pas la même chose que **vendre ou distribuer des harpes montées ou des kits**. Dans ce second cas, des règles de mise sur le marché (marquage CE, sécurité générale des produits) peuvent s'appliquer : **fais valider par un juriste** avant toute diffusion de matériel.
- Le projet est fourni **« en l'état », sans garantie** (voir [`LICENCE.md`](../LICENCE.md)). Chaque association reste responsable de ses installations.
