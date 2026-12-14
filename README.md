# PST-UNIFIED (Édition Unifiée 2.0)

**PST-UNIFIED** est le moteur officiel et l'environnement d'exécution complet du langage **PST**, intégrant le **Dictionnaire Unifié 2.0**, l'interface graphique en terminal **PST / X CRYSTAL TERMINAL** et 19 sous-systèmes spécialisés.

## Systèmes intégrés

- **Noyau & Langage** : `PST_CORE`, `DICTIONNAIRE_UNIFIE`, `pst_unifie`, `PST_UCCE`
- **Intelligence Artificielle & Justice** : `PST_AI`, `PST_JUSTICE_AI`
- **Interface & Multimédia** : `PST_GLOBAL_TERMINAL` (Crystal Terminal), `PST_CINEMATIC`, `PST_DESIGN`, `PST_ANIMATION`, `PST_COLOR_BORDER`, `PST_LITERATURE_MULTIMEDIA`
- **Web, Jeux & Géolocalisation** : `PST_WEB_APPLICATION`, `PST_GAME`, `PST_GEO`, `PST_PLATFORM_CONNECT`

## Installation

```bash
pip install pst-unifie
```

## Utilisation rapide

Lancez le moteur unifié et le terminal interactif depuis n'importe quel répertoire :

```bash
pst
```

Ou en Python :

```python
from pst_core import PSTUnifiedEngine

engine = PSTUnifiedEngine()
engine.run()
```

## Développement et Tests

```bash
git clone https://github.com
cd PST-UNIFIED
pip install -e .
python3 -m unittest discover -s tests
```
