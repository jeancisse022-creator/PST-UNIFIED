# Notes de version — PST Universal Bridge 3.2.0

## Améliorations
- Interface plus lisible : hiérarchie typographique, contraste, navigation, sections repliables et responsive mobile.
- Ajout d'un environnement « Village cartoon » directement rendu dans le Canvas.
- Personnages non joueurs animés par une routine locale de déplacement autonome simple.
- Interaction contextuelle avec bulles de dialogue et commande E / bouton tactile.
- Création rapide de personnages depuis l'éditeur.
- Importation et exportation de scènes au format JSON.
- Extension des contrôles et tests intégrés pour couvrir les nouvelles fonctions.
- Installation par surcouche et sauvegarde ciblée des fichiers Bridge concernés.

## Compatibilité préservée
- Le parser, le registre, les adaptateurs, la boucle `--watch` et le serveur local du moteur 3.1.0 sont conservés.
- L'installateur n'écrase pas les autres moteurs PST et ne réécrit pas `pst.py`.

## Correctifs après tests d'intégration
- Les contrôles visibles sont initialisés depuis la scène de démonstration en mode autonome (`file://`) : l'environnement et le titre ne restent plus sur les valeurs par défaut.
- L'API `/api/scene` reçoit la scène dérivée du fichier `.pst` avant de répondre au navigateur.
- Le watcher actualise les données PST tout en conservant les champs que l'utilisateur a modifiés localement.
- Le lanceur convertit les chemins de scène relatifs en chemins absolus avant de changer de dossier.
