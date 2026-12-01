# Contribuer à OpenHarpe 🐝

Merci ! OpenHarpe est un projet associatif : **les retours de terrain valent autant que le code**.

## Les contributions les plus utiles
- **Retour d'installation** : photo, région, nombre de harpes, ce qui a bien marché ou pas. Ouvre une *issue* « Retour terrain ».
- **Problème** : décris ce que tu as observé (LED, valeurs du port série à 9600 bauds) et la version de la carte et du firmware.
- **Amélioration** : propose-la d'abord dans une *issue*, puis envoie une *pull request*.

## Règles d'or
1. **Sécurité d'abord.** Une modification ne doit jamais rendre la haute tension active par défaut. Au démarrage comme en cas de panne, le booster reste **coupé**.
2. **Carte** : modifie `hardware/pcb/generateurs/design.py` (source unique), régénère avec `route.sh`, et joins le résultat du DRC (0 violation) et de `check_nets.py` (schéma = PCB).
3. **Firmware** : il doit compiler sans avertissement. L'intégration continue GitHub le vérifie automatiquement.
4. **Boîtiers** : modifie les `.scad` et réexporte les STL concernés. Vérifie qu'ils s'impriment **à plat, sans support**.
5. **Docs en français**, simples, pensées pour des bénévoles.

## Licences
En contribuant, tu acceptes que ta contribution soit publiée sous la licence de la partie concernée : CERN-OHL-S-2.0 pour le matériel, GPL-3.0-or-later pour le firmware, CC BY-SA 4.0 pour la documentation.
