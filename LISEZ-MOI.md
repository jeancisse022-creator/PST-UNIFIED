# PST Universal Bridge 3.3.0 — Manga Quest Studio

## Démarrage immédiat

Le pack contient maintenant **PST Manga Quest**, un jeu d'aventure 2D original inspiré de l'esthétique manga. Le personnage se déplace dans un monde à défilement horizontal, saute sur des plateformes, rencontre des personnages, collecte des éclats et peut être dirigé au clavier ou par commandes tactiles.

1. Extrais entièrement le ZIP dans un dossier.
2. Pour voir le jeu sans installer le Bridge, ouvre `PST_MANGA_QUEST_PREVIEW.html` dans un navigateur. Cette page est un fichier HTML autonome : le moteur JavaScript du jeu est intégré dedans, tu peux donc l’ouvrir directement sans installer de dépendance.
3. Pour connecter ton projet PST et activer la synchronisation, installe puis démarre le serveur comme indiqué ci-dessous.

## Contenu du pack

- `PST_NATIVE_BROWSER_AI/engines/pst_universal_bridge.py` — moteur Python et serveur local, version 3.3.0.
- `PST_NATIVE_BROWSER_AI/engines/pst_universal_world.js` — environnement Canvas/éditeur du Bridge existant, conservé.
- `PST_NATIVE_BROWSER_AI/game/pst_manga_quest.html` — interface du jeu, adaptative pour ordinateur et téléphone.
- `PST_NATIVE_BROWSER_AI/game/pst_manga_quest.js` — boucle `requestAnimationFrame`, monde, personnage, caméra, collisions, commandes et éditeur.
- `PST_NATIVE_BROWSER_AI/examples/PST_MANGA_QUEST_DEMO.pst` — exemple de scène d'aventure alimentée par PST.
- `PST_NATIVE_BROWSER_AI/examples/PST_DEMO_CARTOON.pst` — exemple cartoon précédent, conservé.
- `PST_MANGA_QUEST_PREVIEW.html` — entrée directe pour l'aperçu autonome.
- `INSTALL_PST_UNIVERSAL_BRIDGE.sh` — installateur en surcouche avec sauvegardes.
- `LANCER_PST_UNIVERSAL_BRIDGE.sh` — lanceur avec `--watch` et ouverture directe du jeu.
- `VERIFIER_INTEGRITE_PST.py` — inventaire SHA-256 en lecture seule.
- `tests/` — rapport du test moteur et compte rendu d'intégration.

## Installation non destructive

Extrais le pack, puis indique explicitement le dossier racine de ton projet PST :

```bash
bash /chemin/du/pack/INSTALL_PST_UNIVERSAL_BRIDGE.sh /chemin/vers/ton-projet-PST
