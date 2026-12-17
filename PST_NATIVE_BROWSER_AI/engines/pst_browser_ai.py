import os as _os, sys as _sys
_ENG_DIR = _os.path.dirname(_os.path.abspath(__file__))
_PKG_DIR = _os.path.dirname(_ENG_DIR)
for _p in (_ENG_DIR, _PKG_DIR):
    if _p not in _sys.path:
        _sys.path.insert(0, _p)
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PST / X - IA INTERPRÈTEUR NAVIGATEUR NATIF AUTONOME (Édition Unifiée 2.0)
Rendu graphique natif temps réel + Éditeur PST Live + 5 IA de Blocs + Évolution autonome (1s / 1min)
Registre complet consolidé : Dictionnaire 1.2/1.7/1.8 + Manuel Avancé + 96 Syntaxes 2.0 + Règlements (Pages 1 à 300)
"""

import re
import os
import json
import time
import difflib
import threading
from datetime import datetime
from engines.pst_deep_engines import extract_imb_entities, smart_arbitrate_collisions, render_clean_workspace_html, build_engine_reports
from engines.pst_syntax_chain import (
    RealisticSimulationState,
    execute_syntax_realistically,
    build_1400_plus_catalog,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWLEDGE_FILE = os.path.join(BASE_DIR, "knowledge", "pst_native_registry.json")
PREVIEW_HTML = os.path.join(BASE_DIR, "workspace_preview", "index.html")
STATE_JSON = os.path.join(BASE_DIR, "workspace_preview", "state.json")
EVOLUTION_LOG = os.path.join(BASE_DIR, "knowledge", "ai_evolution.log")

PST_SEGMENTS_SEMANTICS = {
    # --- Partie 1/6 : 5 blocs, grammaire, navigation, boutons & texte (Pages 1-111) ---
    "EXPERIMENT": "Bloc fondamental : déclare le projet, l'objet, le nom, le type, la version, le contexte et les moteurs",
    "EXPRIMENT": "Variante historique du bloc EXPERIMENT (attributs de base : obj, vs, nm, Ql)",
    "OBSERVE": "Bloc fondamental : décrit ou déclare les éléments observables, formes, dimensions, couleurs, positions et états",
    "INTERPRET": "Bloc fondamental : associe fonctions, systèmes, interactions, données, séquences, règles et comportements",
    "VERIFY": "Bloc fondamental : contrôle conditions, validité, permissions, limites, cohérence, états et sécurité",
    "VÉRIFY": "Variante historique accentuée du bloc VERIFY",
    "RESULT": "Bloc fondamental : expose le résultat, la sortie, l'état final ou la conclusion réelle du programme",
    "id": "Identifiant technique de référence d'un composant ou d'une imbrication",
    "imb": "Enveloppe collective d'imbrication réunissant des syntaxes compatibles sans effacer leur attribution",
    "IMB": "Forme majuscule de l'enveloppe d'imbrication",
    "obj": "Objet principal ou entité cible à instancier/manipuler",
    "nm": "Nom fonctionnel ou visible de l'élément",
    "tp": "Type structurel ou catégorie de composant",
    "vers": "Version du programme ou du module",
    "vs": "Version (attribut EXPRIMENT)",
    "Ql": "Qualité (graphie stricte Q majuscule, l minuscule)",
    "ql": "Variante minuscule de qualité observée dans certains exemples",
    "grm": "Grammaire ou identité symbolique X",
    "lang": "Langue du programme",
    "Lang": "Variante de casse pour la langue du programme / Langage",
    "langL": "Variante de langue relevée dans l'édition officielle 1.2 (à harmoniser)",
    "Pst": "Restitution / affichage ou impression visuelle ou textuelle",
    "pst": "Forme minuscule de restitution / affichage visuel ou textuelle",
    "stt": "État ou statut courant",
    "face": "Apparence, forme ou aspect visuel",
    "wst": "Taille générale",
    "larg": "Largeur",
    "long": "Longueur (forme minuscule)",
    "Long": "Longueur",
    "h": "Hauteur",
    "H": "Hauteur (majuscule)",
    "b": "Base",
    "B": "Base (majuscule)",
    "S": "Surface",
    "P": "Périmètre",
    "c": "Côté",
    "C": "Côté (majuscule)",
    "t": "Temps",
    "T": "Temps (majuscule)",
    "I": "Image (variante majuscule)",
    "R": "Rime (composition poétique/rythmique)",
    "Tx": "Titre (composition sonore/poétique)",
    "Ear": "Famille sonore / audio (graphie majuscule)",
    "dm": "Dimension ou diamètre géométrique selon le contexte",
    "pos": "Position d'un élément",
    "left": "Direction ou position à gauche (remplace LF/Lf)",
    "right": "Direction ou position à droite",
    "top": "Position en haut",
    "dwn": "Position en bas",
    "Up": "En tête / vers le haut",
    "Behind": "Entre les deux",
    "Cnt": "Position au centre",
    "center": "Centre (forme minuscule observée)",
    "Over": "Par-dessus",
    "Above": "Au-dessus",
    "case": "Syntaxe choisie par le créateur (attribution détaillée à confirmer)",
    "wyf": "Syntaxe liée à la navigation (rôle et paramètres à formaliser)",
    "Hm": "Menu (graphie exacte H majuscule, m minuscule)",
    "move": "Animation / comportement animé ou mouvement selon contexte",
    "during": "Durée d'exécution ou d'animation",
    "rt": "Rotation ou action de tourner",
    "rtm": "Rythme",
    "snd": "Seconde (unité de durée)",
    "prc": "Unité PST de proportion / pourcentage (remplace px)",
    "od": "Degré d'obscurité / paramètre chromatique ou angulaire",
    "cl": "Couleur simple",
    "wlp": "Arrière-plan ou fond",
    "wlp-cl": "Couleur du fond / zone de fond (forme à privilégier)",
    "pro-wlp": "Fond professionnel",
    "stnd-wlp": "Fond standard ou naturel",
    "stnd-wlp-cl": "Couleur du fond standard",
    "luxiwlp": "Fond / premier plan esthétique (conserver cette graphie exacte)",
    "pro": "Qualificatif professionnel",
    "stnd": "Qualificatif standard ou naturel",
    "luxi": "Qualificatif esthétique avancé",
    "Luxicolor": "Couleur esthétique avancée (L majuscule obligatoire)",
    "luxicolor": "Variante historique minuscule de Luxicolor",
    "polycolor": "Famille chromatique regroupant procolor, stndcolor et Luxicolor",
    "procolor": "Couleur à caractère professionnel (et effets floraux selon références)",
    "stndcolor": "Couleur naturelle standard",
    "glim": "Effet brillant ou lumineux",
    "cryst": "Effet cristal",
    "vrr": "Matière verre / glass",
    "sun": "Lumière / teinte claire selon contexte",
    "obs": "Sombre / teinte obscure",
    "obs-blue": "Teinte sombre bleue",
    "otf": "Sinon ou autre",
    "rl": "Rôle",
    "tb": "Tableau",
    "tt-tl": "Titres ou noms sur un tableau (notation documentaire ancienne)",
    "pd": "Pied de phrase ou source",
    "pd-pos": "Disposition relative des commandes dans un formulaire",
    "hnd": "Ouverture d'un site, d'une application, d'un système ou formulaire",
    "hndGroup": "Groupe de fenêtres / scènes (correspondance WindowGroup)",
    "Ecran": "Écran d'affichage (Casse E majuscule ; correspondance screen)",
    "Nav": "Système de navigation / navigateur (Casse N majuscule)",
    "Navzone": "Zone de navigation (portée exacte à formaliser)",
    "btt": "Bouton / famille Bouton interactif",
    "btt-on": "Bouton d'ouverture ou d'activation",
    "btt-off": "Bouton de fermeture ou de désactivation",
    "btt-pst": "Passage d'un site ou d'un contenu à un autre",
    "btt-stp": "Pause, fermeture, blocage ou restriction",
    "btt-blc": "Blocage définitif d'un élément dans un cadre autorisé",
    "btt-dblc": "Demande de déblocage après autorisation",
    "btt-eye": "Bouton d'affichage d'une caméra autorisée",
    "btt-hnd": "Affichage d'un bouton d'ouverture",
    "btt-act": "Action associée au bouton (forme courte)",
    "btt-action": "Action générale exécutée par le bouton",
    "btt-target": "Élément, page ou destination ciblée par le bouton",
    "btt-stt": "État général du bouton",
    "btt-send": "Envoie ou valide un formulaire",
    "btt-open": "Commande explicitement l'ouverture d'une destination",
    "btt-close": "Commande explicitement la fermeture",
    "btt-start": "Commande le démarrage",
    "btt-stop": "Commande la mise en pause",
    "btt-resume": "Commande la reprise",
    "btt-back": "Commande le retour en arrière",
    "btt-next": "Passe à l'étape suivante",
    "btt-exit": "Commande la sortie",
    "btt-restart": "Commande le redémarrage",
    "btt-tx-vis": "Texte visible affiché sur le bouton",
    "btt-icon": "Icône associée au bouton",
    "btt-icon-pos": "Position de l'icône sur le bouton",
    "btt-form-fg": "Bordure du formulaire",
    "btt-form-fg-cl": "Couleur de la bordure du formulaire",
    "btt-fg": "Forme géométrique du bouton",
    "btt-wst": "Taille générale du bouton",
    "btt-larg": "Largeur du bouton",
    "btt-H": "Hauteur du bouton",
    "btt-crcl": "Arrondissement des coins du bouton",
    "btt-hover": "Apparence du bouton au survol",
    "btt-press": "Apparence du bouton pendant l'appui",
    "btt-release": "État du bouton après relâchement",
    "btt-disabled": "Désactive le bouton",
    "btt-loading": "Indique un état de chargement du bouton",
    "btt-feedback": "Retour visuel ou sonore du bouton",
    "btt-confirm": "Demande une confirmation avant l'action du bouton",
    "btt-repeat": "Autorise la répétition d'une action",
    "btt-shortcut": "Associe un raccourci au bouton",
    "interspace": "Espacement intérieur (équivalent natif padding)",
    "exterspace": "Espacement extérieur (équivalent natif margin)",
    "cd": "Code",
    "fg": "Bordure ou cadre dans les compositions collectives / préfixe géométrique fg-",
    "form": "Forme ou structure dans les compositions collectives",
    "embc": "Embarqué",
    "monor": "Suffisant",
    "crs": "Croisé",
    "flw": "Suivi / famille FLW (flux et zones chromatiques)",
    "trs": "En tiers",
    "tx": "Texte",
    "tt": "Titre",
    "ling": "Paragraphe ou ligne de contenu textuel",
    "pst-ling": "Champ ou ligne de texte structurée PST",
    "tt-ling-embc-cl": "Couleur des titres d'un tableau",
    "tl-ling-embc-cl": "Couleur des autres textes d'un tableau",
    "tb-ling-embc-cl": "Même couleur pour tous les textes du tableau",
    "cll-ling": "Classement de lignes/titres avec paramètre numérique",
    # --- Partie 2/6 : FLW, ENJ, géométrie fg-*, audio, poésie & systèmes Syst-* ---
    "sd-ling-tx": "Texte défilant automatiquement",
    "sd-ling-tx-rt-glim": "Texte défilant avec effets visuels lumineux",
    "sd-ling-tx-rt": "Texte défilant avec mouvement ou rotation",
    "tt-form-ling": "Grand titre de formulaire",
    "tl-form-ling": "Paragraphe de formulaire",
    "btt-form-ling": "Élément textuel lié à une bordure de formulaire",
    "btt-cnt-form-ling-fg": "Texte au centre de la bordure",
    "btt-cnt-left-form-ling-fg": "Texte au centre-gauche de la bordure",
    "btt-cnt-right-form-ling-fg": "Texte au centre-droit de la bordure",
    "tx-invi": "Texte ou mot masqué / indicatif",
    "tx-vis": "Définition des personnes autorisées à consulter une information privée",
    "cll": "Classer, organiser ou lister des éléments/modules",
    "cll-grm": "Calligramme",
    "vis": "Visible ou public",
    "invis": "Masqué ou privé",
    "inter": "Intérieur / zone intérieure",
    "exter": "Extérieur / zone extérieure",
    "inter-cl": "Couleur intérieure",
    "exter-cl": "Couleur extérieure",
    "stl": "Style ou direction artistique",
    "possi-stl": "Liste des styles pouvant être proposés",
    "flw-exter-cl": "Flux chromatique extérieur",
    "flw-exter-top-cl": "Flux chromatique extérieur en haut",
    "flw-exter-right-top-cl": "Flux chromatique extérieur en haut à droite",
    "flw-exter-left-top-cl": "Flux chromatique extérieur en haut à gauche",
    "flw-exter-cnt-cl": "Flux chromatique extérieur centré",
    "flw-exter-right-dwn-cl": "Flux chromatique extérieur en bas à droite",
    "flw-exter-left-dwn-cl": "Flux chromatique extérieur en bas à gauche",
    "flw-exter-cnt-right-cl": "Flux chromatique extérieur centré à droite",
    "flw-exter-cnt-left-cl": "Flux chromatique extérieur centré à gauche",
    "flw-exter-cnt-top-cl": "Flux chromatique extérieur centré en haut",
    "flw-exter-cnt-dwn-cl": "Flux chromatique extérieur centré en bas",
    "flw-inter-cl": "Flux chromatique intérieur",
    "flw-inter-cnt-cl": "Flux chromatique intérieur centré",
    "flw-inter-right-top-cl": "Flux chromatique intérieur en haut à droite",
    "flw-inter-left-top-cl": "Flux chromatique intérieur en haut à gauche",
    "flw-inter-dwn-cnt-cl": "Flux chromatique intérieur en bas au centre",
    "flw-inter-top-cnt-cl": "Flux chromatique intérieur en haut au centre",
    "flw-inter-left-dwn-cl": "Flux chromatique intérieur en bas à gauche",
    "flw-inter-right-dwn-cl": "Flux chromatique intérieur en bas à droite",
    "enj": "Famille ENJ (ornements chromatiques) ou composition mot par mot",
    "enj-exter-cl": "Ornement chromatique extérieur",
    "enj-exter-top-cl": "Ornement chromatique extérieur en haut",
    "enj-exter-right-top-cl": "Ornement chromatique extérieur en haut à droite",
    "enj-exter-left-top-cl": "Ornement chromatique extérieur en haut à gauche",
    "enj-exter-cnt-cl": "Ornement chromatique extérieur centré",
    "enj-exter-right-dwn-cl": "Ornement chromatique extérieur en bas à droite",
    "enj-exter-left-dwn-cl": "Ornement chromatique extérieur en bas à gauche",
    "enj-exter-cnt-right-cl": "Ornement chromatique extérieur centré à droite",
    "enj-exter-cnt-left-cl": "Ornement chromatique extérieur centré à gauche",
    "enj-exter-cnt-top-cl": "Ornement chromatique extérieur centré en haut",
    "enj-exter-cnt-dwn-cl": "Ornement chromatique extérieur centré en bas",
    "enj-inter-cl": "Ornement chromatique intérieur",
    "enj-inter-cnt-cl": "Ornement chromatique intérieur centré",
    "enj-inter-right-top-cl": "Ornement chromatique intérieur en haut à droite",
    "enj-inter-left-top-cl": "Ornement chromatique intérieur en haut à gauche",
    "enj-inter-dwn-cnt-cl": "Ornement chromatique intérieur en bas au centre",
    "enj-inter-top-cnt-cl": "Ornement chromatique intérieur en haut au centre",
    "enj-inter-left-dwn-cl": "Ornement chromatique intérieur en bas à gauche",
    "enj-inter-right-dwn-cl": "Ornement chromatique intérieur en bas à droite",
    "pol": "Polygone",
    "prlg": "Parallélogramme (lecture du scan)",
    "prlt": "Parallopitique (terme imprimé à confirmer)",
    "crcl": "Cercle ou arrondissement des coins",
    "ovl": "Ovale",
    "reg": "Rectangle",
    "hex": "Hexagone",
    "ang": "Angle",
    "ang-cnt": "Angle au centre",
    "ang-inter": "Angle inscrit",
    "ang-exter": "Angle extérieur",
    "crd": "Corde",
    "arc": "Arc",
    "ryn": "Rayon",
    "sph": "Sphère",
    "fg-form": "Attribut de forme géométrique structurée",
    "fg-dim": "Dimensions géométriques",
    "fg-pos": "Position géométrique",
    "fg-rot": "Rotation géométrique",
    "fg-ang": "Angle géométrique",
    "fg-ray": "Rayon géométrique",
    "fg-dm": "Diamètre géométrique",
    "fg-cot": "Longueur des côtés",
    "fg-S": "Surface géométrique",
    "fg-vol": "Volume géométrique",
    "Fg-nbr-C": "Nombre de côtés (casse source conservée)",
    "fg-ep": "Épaisseur géométrique",
    "fg-sym": "Symétrie géométrique",
    "fg-persp": "Perspective géométrique",
    "fg-pent": "Pentagone",
    "fg-hept": "Heptagone",
    "fg-oct": "Octogone",
    "fg-non": "Ennéagone",
    "fg-dec": "Décagone",
    "fg-dod": "Dodécagone",
    "fg-rhom": "Losange",
    "fg-cerf": "Cerf-volant",
    "fg-demi-crl": "Demi-cercle",
    "fg-sec": "Secteur circulaire",
    "fg-ann": "Couronne circulaire",
    "fg-etoile": "Étoile",
    "fg-croix": "Croix",
    "fg-croiss": "Croissant",
    "fg-lune": "Lune",
    "fg-coeur": "Cœur",
    "fg-gout": "Goutte",
    "fg-spir": "Spirale",
    "fg-ell": "Ellipse",
    "fg-tr-equi": "Triangle équilatéral",
    "fg-tr-iso": "Triangle isocèle",
    "fg-tr-scal": "Triangle scalène",
    "fg-tr-rect": "Triangle rectangle",
    "fg-tr-obt": "Triangle obtusangle",
    "fg-tr-acute": "Triangle acutangle",
    "fg-cub": "Cube",
    "fg-sph": "Sphère",
    "fg-cyl": "Cylindre",
    "fg-con": "Cône",
    "fg-pyr": "Pyramide",
    "fg-prism": "Prisme",
    "fg-tetra": "Tétraèdre",
    "fg-octa": "Octaèdre",
    "fg-dodeca": "Dodécaèdre",
    "fg-icosal": "Icosaèdre (graphie source à confirmer)",
    "fg-paral": "Parallélépipède",
    "fg-hemis": "Hémisphère",
    "fg-tor": "Tore",
    "fg-tronc-con": "Tronc de cône",
    "fg-tronc-pyr": "Tronc de pyramide",
    "fg-pt": "Point géométrique",
    "fg-dro": "Droite géométrique",
    "fg-seg": "Segment géométrique",
    "fg-demi-dro": "Demi-droite géométrique",
    "fg-crb": "Courbe géométrique",
    "fg-arc-ell": "Arc d'ellipse",
    "fg-axe": "Axe géométrique",
    "fg-diag": "Diagonale géométrique",
    "fg-med": "Médiane géométrique",
    "fg-bis": "Bissectrice géométrique",
    "fg-hyp": "Hypoténuse géométrique",
    "fg-tang": "Tangente géométrique",
    "fg-sec-geo": "Sécante géométrique",
    "horz": "Horizontal",
    "vert": "Vertical",
    "obl": "Oblique",
    "aig": "Aigu",
    "pit": "Plat (graphie à harmoniser)",
    "plt": "Plat (graphie à harmoniser)",
    "crb": "Courbé",
    "adj": "Adjacent",
    "tir": "Tiré",
    "pnty": "Pointillé",
    "wook": "Marche",
    "sky": "Plafond ou environnement",
    "veg": "Végétaux",
    "zo": "Animaux",
    "ear": "Sonore ou son (famille audio)",
    "mouth": "Voix / sortie vocale (exemples multimédias)",
    "eye": "Surveillance ou vidéo selon contexte (soumis à autorisation)",
    "vd": "Vidéo",
    "Image": "Image",
    "voice": "Voix dans les constructions IA",
    "img": "Image dans les constructions IA",
    "enrg-voice": "Enregistrement vocal (soumis à autorisation)",
    "allie": "Allitération",
    "asson": "Assonance",
    "rj": "Continuer une phrase vers la suivante (enjambement)",
    "cnt-rj": "Continuer une phrase précédente",
    "sonn": "Organisation en quatrains ou tercets",
    "trn": "Rythme aux trois accents",
    "bn": "Division du rythme en deux parties par césure",
    "rgl": "Type de rythme",
    "cup": "Pause et accentuation du rythme",
    "accn": "Intensité de la voix",
    "strp": "Type de vers",
    "type": "Attribut de catégorie (exemples Ear / Tx)",
    "name": "Attribut de nom",
    "effect": "Attribut décrivant l'effet",
    "evt": "Événement déclencheur",
    "cond": "Condition logique",
    "act": "Action à exécuter",
    "out": "Sortie ou résultat produit",
    "search": "Recherche",
    "link-pst": "Lien entre différents contenus ou systèmes",
    "Syst-app": "Architecture fonctionnelle d'une application (evt, cond, act, out)",
    "Syst-run": "Cycle de vie d'un processus (lanc, stt, prior, susp, repr, clos)",
    "Syst-dat": "Données (stor, qry, filt, valid, trans, archv, enc, backup, recov)",
    "Syst-flw": "Orchestration (seq, plan, depend, auto, retry)",
    "Syst-user": "Utilisateur (usr, auth, prm, sess, profil, pref)",
    "Syst-maint": "Maintenance (inst, upd, migr, vers, diag, trace, log, backup, recov)",
    "Syst-enrg-cnt": "Système de connexion entre environnements informatiques",
    "Syst-enrg-voix": "Système d'enregistrement vocal automatique autorisé",
    "Syst-enrg-blc": "Système de blocage des accès non autorisés",
    "Syst-enrg-prm": "Système de gestion des permissions",
    "Syst-enrg-eye": "Système de surveillance et d'observation institutionnelle autorisée",
    "Syst-enrg-invi": "Système de collecte et d'enregistrement d'informations sous permissions strictes",
    "lanc": "Lancement d'un processus",
    "susp": "Suspension",
    "repr": "Reprise",
    "clos": "Fermeture",
    "prior": "Priorité",
    "stor": "Stockage",
    "qry": "Recherche ciblée ou requête",
    "filt": "Filtrage",
    "valid": "Validation",
    "trans": "Transformation",
    "archv": "Archivage",
    "seq": "Séquence ordonnée",
    "plan": "Planification",
    "auto": "Automatisation",
    "retry": "Nouvelle tentative contrôlée",
    "depend": "Dépendance entre étapes",
    "usr": "Utilisateur",
    "profil": "Profil",
    "sess": "Session",
    "pref": "Préférence",
    "inst": "Installation",
    "upd": "Mise à jour",
    "migr": "Migration",
    "diag": "Diagnostic",
    "trace": "Traçabilité",
    "start": "Démarrage / lancement",
    "active": "État actif",
    "priority": "Attribut de priorité",
    "pause": "Suspension / pause",
    "resume": "Reprise",
    "close": "Fermeture",
    "cnct": "Connexion",
    "dcnct": "Déconnexion",
    "denct": "Variante de déconnexion (à confirmer)",
    "net": "Réseau",
    "wf": "Connexion Wi-Fi",
    "bt": "Bluetooth",
    "ip": "Adresse IP",
    "prt": "Port de communication",
    "srv": "Serveur",
    "clnt": "Client",
    "cint": "Variante de client (à confirmer)",
    "rqst": "Requête",
    "rsp": "Réponse",
    "sync": "Synchronisation",
    "auth": "Authentification",
    "sec": "Sécurité",
    "timeout": "Délai d'expiration",
    "data": "Données",
    "send": "Envoyer",
    "rcv": "Recevoir",
    "Loc": "Localisation soumise à autorisation",
    "ai": "Intelligence artificielle / ensemble de fonctions intelligentes",
    "ask": "Question ou demande",
    "ctx": "Contexte",
    "anly": "Analyse",
    "think": "Réflexion logique",
    "know": "Connaissance",
    "mem": "Mémoire",
    "lrn": "Apprentissage",
    "train": "Entraînement",
    "pred": "Prédiction",
    "rec": "Recommandation IA",
    "gen": "Génération",
    "ans": "Réponse",
    "mdl": "Modèle",
    "adpt": "Adaptation",
    "dcd": "Décision",
    "decid": "Décision (forme complémentaire)",
    "src": "Source utilisée",
    "just": "Justification",
    "conf": "Indice ou niveau de confiance",
    "eval": "Évaluation",
    "hrev": "Révision humaine",
    "lim": "Limite de fonctionnement, de portée ou d'autorisation",
    "cyb": "Cybersécurité",
    "fire": "Pare-feu",
    "enc": "Chiffrement",
    "dec": "Déchiffrement",
    "verif": "Vérification",
    "prm": "Permission",
    "threat": "Menace",
    "dtc": "Détection",
    "alrt": "Alerte",
    "prtc": "Protection",
    "scan": "Analyse ou balayage",
    "risk": "Risque",
    "log": "Journalisation",
    "backup": "Sauvegarde",
    "recov": "Récupération",
    "intr": "Intrusion",
    "bloc": "Blocage",
    "def": "Défense",
    "shield": "Bouclier",
    "grd": "Garde",
    "rdr": "Radar",
    "mntr": "Surveillance ou suivi",
    "emrg": "Urgence",
    "rspns": "Réponse",
    "scur": "Sécurisation",
    "zn": "Zone géographique ou logique",
    "acc": "Accès",
    "evac": "Évacuation",
    "capa": "Capacité du système",
    "possi": "Possibilités / choix disponibles",
    "obli": "Obligation impérative",
    "reas": "Raison / justification",
    "prohi": "Interdiction formelle",
    "adv": "Conseil non obligatoire",
    "recom": "Recommandation",
    "offer": "Offre ou option proposée",
    "neces": "Nécessité indispensable",
    "City": "Ville (graphie C majuscule)",
    "city": "Ville (variante minuscule observée)",
    "adr": "Adresse",
    "at": "Indication horaire",
    "sexe": "Sexe du personnage ou sujet",
    "years": "Année",
    "old": "Âge",
    "date": "Date",
    "country": "Pays",
    "n": "Notion",
    # --- Partie 3/6 : Manuel Avancé Vidéo • Animation • Jeux 2D/3D (Pages 112-159) ---
    "an-fps": "Nombre d'images par seconde",
    "an-loop": "Répétition de l'animation",
    "an-mode": "Mode d'animation : 2D, 3D ou hybride",
    "ani-attack": "Comportement offensif dans une simulation",
    "ani-communicate": "Communication animale",
    "ani-defense": "Comportement défensif",
    "ani-feed": "Alimentation",
    "ani-fly": "Vol",
    "ani-group": "Organisation en groupe",
    "ani-growth": "Croissance",
    "ani-hunt": "Comportement de chasse dans une simulation",
    "ani-instinct": "Comportement instinctif",
    "ani-jump": "Saut",
    "ani-migrate": "Migration",
    "ani-move": "Mouvement général",
    "ani-reproduce": "Reproduction simulée",
    "ani-run": "Course",
    "ani-sleep": "Sommeil",
    "ani-species": "Espèce animale",
    "ani-swim": "Nage",
    "ani-territory": "Territoire",
    "ani-walk": "Marche",
    "aud-effect": "Effet sonore",
    "aud-music": "Piste musicale",
    "aud-pan": "Répartition spatiale gauche/droite du son",
    "aud-pitch": "Hauteur du son",
    "aud-sync": "Synchronisation audio",
    "aud-volume": "Volume sonore",
    "btn-action": "Définit l'action générale exécutée",
    "btn-back": "Commande le retour en arrière",
    "btn-border": "Définit la bordure",
    "btn-border-cl": "Définit la couleur de la bordure",
    "btn-close": "Commande explicitement la fermeture",
    "btn-confirm": "Demande une confirmation avant l'action",
    "btn-disabled": "Désactive le bouton",
    "btn-exit": "Commande la sortie",
    "btn-feedback": "Définit le retour visuel ou sonore",
    "btn-height": "Définit la hauteur",
    "btn-hover": "Définit l'apparence au survol",
    "btn-icon": "Associe une icône au bouton",
    "btn-icon-pos": "Définit la position de l'icône",
    "btn-label": "Définit le texte visible du bouton",
    "btn-loading": "Indique un état de chargement",
    "btn-next": "Passe à l'étape suivante",
    "btn-open": "Commande explicitement l'ouverture d'une destination",
    "btn-pause": "Commande la mise en pause",
    "btn-press": "Définit l'apparence pendant l'appui",
    "btn-radius": "Définit l'arrondissement des coins",
    "btn-release": "Définit l'état après relâchement",
    "btn-repeat": "Autorise la répétition d'une action",
    "btn-restart": "Commande le redémarrage",
    "btn-resume": "Commande la reprise",
    "btn-shape": "Définit la forme géométrique du bouton",
    "btn-shortcut": "Associe un raccourci au bouton",
    "btn-size": "Définit la taille générale du bouton",
    "btn-start": "Commande le démarrage",
    "btn-state": "Définit l'état du bouton",
    "btn-submit": "Envoie ou valide un formulaire",
    "btn-target": "Désigne l'élément, la page ou la destination ciblée",
    "btn-width": "Définit la largeur",
    "cam-depth": "Profondeur de champ",
    "cam-focus": "Mise au point",
    "cam-fov": "Champ de vision",
    "cam-lens": "Caractéristiques de lentille",
    "cam-pan": "Déplacement horizontal de la vue",
    "cam-shake": "Tremblement contrôlé de caméra",
    "cam-target": "Cible suivie ou observée par la caméra",
    "cam-tilt": "Inclinaison de la caméra",
    "cam-track": "Suivi d'un personnage ou d'un objet",
    "cam-type": "Type de caméra",
    "cam-zoom": "Zoom",
    "ch-accessory": "Accessoires",
    "ch-body": "Corps du personnage",
    "ch-cloth": "Vêtements",
    "ch-eye": "Yeux",
    "ch-hair": "Cheveux",
    "ch-head": "Tête du personnage",
    "ch-mouth": "Bouche physique du personnage (distincte de la sortie vocale mouth)",
    "ctl-action": "Action déclenchée par une commande",
    "ctl-combo": "Combinaison de commandes",
    "ctl-gamepad": "Commande à la manette",
    "ctl-key": "Commande déclenchée par une touche",
    "ctl-mapping": "Association entre entrées et actions",
    "ctl-mouse": "Commande à la souris",
    "ctl-sensitivity": "Sensibilité d'une commande",
    "ctl-touch": "Commande tactile",
    "dec-action": "Action déclenchée par une décision",
    "dec-choice": "Choix effectué par un personnage ou un joueur",
    "dec-consequence": "Conséquence d'une décision",
    "dec-doubt": "Doute ou hésitation",
    "dec-plan": "Plan associé à une décision",
    "dec-priority": "Priorité entre plusieurs choix",
    "dec-reason": "Raison d'une décision",
    "dec-reconsider": "Réexaminer un choix",
    "dec-regret": "Regret après une décision",
    "dec-risk": "Risque associé au choix",
    "dia-answer": "Réponse prononcée",
    "dia-argument": "Argument dans une conversation",
    "dia-dialog": "Dialogue entre interlocuteurs",
    "dia-interrupt": "Interruption d'une parole",
    "dia-language": "Langue parlée",
    "dia-lie": "Mensonge dans la narration",
    "dia-persuade": "Tentative de persuasion dans le récit",
    "dia-question": "Question prononcée",
    "dia-shout": "Parole criée",
    "dia-silence": "Silence dans une séquence",
    "dia-speech": "Prise de parole",
    "dia-threat": "Menace dans le récit",
    "dia-tone": "Ton de voix",
    "dia-truth": "Vérité dans la narration",
    "dia-whisper": "Chuchotement",
    "dlg-line": "Ligne ou réplique de dialogue",
    "drw-fill": "Remplissage d'une forme",
    "drw-layer": "Calque de dessin",
    "drw-line": "Ligne d'un dessin",
    "drw-path": "Tracé ou chemin graphique",
    "drw-stroke": "Trait et épaisseur du contour",
    "emo-anger": "Colère",
    "emo-anxiety": "Anxiété",
    "emo-disgust": "Dégoût",
    "emo-fear": "Peur",
    "emo-grief": "Deuil",
    "emo-guilt": "Culpabilité",
    "emo-hate": "Haine",
    "emo-hope": "Espoir",
    "emo-jealous": "Jalousie",
    "emo-joy": "Joie",
    "emo-love": "Amour",
    "emo-pride": "Fierté",
    "emo-sad": "Tristesse",
    "emo-shame": "Honte",
    "emo-surprise": "Surprise",
    "env-atmos": "Atmosphère générale",
    "env-ground": "Sol de l'environnement",
    "env-terrain": "Terrain et relief",
    "env-time": "Moment de la journée ou temps de scène",
    "env-water": "Environnement aquatique",
    "env-weather": "Conditions météorologiques",
    "exp-blink": "Clignement des yeux",
    "exp-brow": "Mouvement des sourcils",
    "exp-emotion": "Émotion rendue visuellement",
    "exp-face": "Expression faciale",
    "exp-gaze": "Direction du regard",
    "field-check": "Case à cocher",
    "field-date": "Champ de date",
    "field-email": "Champ d'adresse électronique",
    "field-error": "Associe un message d'erreur au champ",
    "field-file": "Sélection d'un fichier",
    "field-image": "Sélection d'une image",
    "field-input": "Champ de saisie générique",
    "field-limit": "Limite les valeurs ou la longueur saisie",
    "field-number": "Champ numérique",
    "field-password": "Champ de mot de passe",
    "field-placeholder": "Texte indicatif affiché avant saisie",
    "field-radio": "Choix unique parmi plusieurs options",
    "field-range": "Curseur de sélection d'une valeur",
    "field-required": "Rend le champ obligatoire",
    "field-reset": "Réinitialise le champ",
    "field-search": "Champ de recherche",
    "field-select": "Liste de sélection",
    "field-text": "Champ de texte",
    "field-time": "Champ horaire",
    "field-valid": "État ou règle de validation",
    "frm-count": "Nombre d'images d'une séquence",
    "frm-hold": "Maintien d'une image pendant une durée",
    "frm-index": "Indice ou numéro d'une image dans la séquence",
    "frm-interp": "Interpolation entre images clés",
    "frm-key": "Image clé",
    "frm-time": "Temps associé à une image",
    "fx-blur": "Flou",
    "fx-distortion": "Déformation visuelle",
    "fx-dust": "Poussière",
    "fx-explosion": "Effet visuel d'explosion",
    "fx-fire": "Effet de feu",
    "fx-glow": "Lueur",
    "fx-intensity": "Intensité de l'effet",
    "fx-lightning": "Effet d'éclair",
    "fx-particle": "Système de particules",
    "fx-shadow": "Effet d'ombre",
    "fx-smoke": "Fumée",
    "fx-type": "Type d'effet visuel",
    "fx-water": "Effet visuel d'eau",
    "game-camera": "Caméra du jeu",
    "game-difficulty": "Difficulté",
    "game-end": "Fin de la partie ou du jeu",
    "game-goal": "Objectif",
    "game-level": "Niveau",
    "game-lose": "État de défaite",
    "game-mode": "Mode de jeu",
    "game-pause": "Mise en pause",
    "game-phase": "Phase de jeu",
    "game-player": "Joueur principal ou référence au joueur",
    "game-restart": "Redémarrage du jeu",
    "game-resume": "Reprise",
    "game-rule": "Règle de jeu",
    "game-score": "Score",
    "game-start": "Démarrage du jeu",
    "game-team": "Équipe",
    "game-time": "Temps de jeu",
    "game-win": "État de victoire",
    "game-world": "Monde ou univers du jeu",
    "int-activate": "Activation",
    "int-contact": "Contact ou interaction de collision entre éléments",
    "int-deactivate": "Désactivation",
    "int-drop": "Déposer ou lâcher",
    "int-open": "Ouverture par interaction",
    "int-pick": "Ramassage",
    "int-talk": "Interaction verbale avec un personnage",
    "int-use": "Utilisation d'un objet",
    "inv-add": "Ajouter un objet",
    "inv-equip": "Équiper un objet",
    "inv-limit": "Capacité maximale de l'inventaire",
    "inv-list": "Liste d'objets de l'inventaire",
    "inv-remove": "Retirer un objet",
    "inv-select": "Sélectionner un objet",
    "inv-sort": "Trier les objets",
    "inv-unequip": "Déséquiper",
    "inv-use": "Utiliser un objet",
    "item-condition": "État de l'objet",
    "item-craft": "Fabrication ou assemblage",
    "item-durability": "Durabilité",
    "item-name": "Nom de l'objet",
    "item-rarity": "Rareté",
    "item-repair": "Réparation",
    "item-type": "Type d'objet",
    "item-upgrade": "Amélioration",
    "item-value": "Valeur ou prix de l'objet",
    "item-weight": "Poids",
    "lgt-ambient": "Éclairage ambiant",
    "lgt-cl": "Couleur de la lumière",
    "lgt-dir": "Direction de la lumière",
    "lgt-intensity": "Intensité lumineuse",
    "lgt-kind": "Type de source lumineuse",
    "lgt-shadow": "Production ou réglage des ombres",
    "lgt-soft": "Douceur de la lumière",
    "life-clean": "Nettoyage ou hygiène du lieu",
    "life-drink": "Boisson ou hydratation",
    "life-eat": "Repas ou alimentation",
    "life-event": "Événement de la vie quotidienne",
    "life-rest": "Repos",
    "life-schedule": "Emploi du temps ou horaire",
    "life-sleep": "Sommeil",
    "life-study": "Étude",
    "life-travel": "Déplacement ou voyage",
    "life-wake": "Réveil",
    "life-work": "Travail",
    "lip-sync": "Synchronisation des mouvements des lèvres avec la parole",
    "mat-metal": "Aspect ou réponse métallique",
    "mat-opacity": "Opacité",
    "mat-rough": "Rugosité",
    "mat-texture": "Texture de la matière",
    "mat-trans": "Transparence",
    "mat-type": "Type de matière",
    "mdl-mesh": "Maillage d'un modèle 3D",
    "mdl-sculpt": "Sculpture numérique",
    "mdl-surf": "Surface d'un modèle",
    "mdl-topo": "Topologie du modèle",
    "mem-dream": "Rêve",
    "mem-event": "Souvenir d'un événement",
    "mem-experience": "Expérience accumulée par un personnage",
    "mem-flashback": "Retour visuel ou narratif vers le passé",
    "mem-forget": "Oubli d'un souvenir dans la simulation",
    "mem-learning": "Apprentissage tiré d'une expérience",
    "mem-past": "Événement ou période passée",
    "mem-recall": "Rappel d'un souvenir",
    "mem-trauma": "Événement traumatisant dans une histoire fictive",
    "mis-condition": "Condition de réussite",
    "mis-end": "Fin de mission",
    "mis-fail": "Échec de mission",
    "mis-main": "Mission principale",
    "mis-objective": "Objectif de mission",
    "mis-progress": "Progression",
    "mis-reward": "Récompense",
    "mis-side": "Mission secondaire",
    "mis-start": "Début de mission",
    "mis-unlock": "Déblocage d'un élément",
    "moon-cycle": "Cycle lunaire",
    "moon-eclipse": "Éclipse lunaire",
    "moon-light": "Lumière lunaire",
    "moon-move": "Mouvement apparent de la lune",
    "moon-phase": "Phase de la lune",
    "moon-position": "Position de la lune",
    "moon-rise": "Lever de la lune",
    "moon-set": "Coucher de la lune",
    "mot-acc": "Accélération",
    "mot-cycle": "Cycle de mouvement",
    "mot-dir": "Direction du mouvement",
    "mot-ease": "Courbe de fluidité ou d'accélération du mouvement",
    "mot-path": "Trajectoire d'un mouvement",
    "mot-pose": "Pose ou position corporelle",
    "mot-speed": "Vitesse",
    "motv-ambition": "Ambition",
    "motv-conflict": "Conflit intérieur",
    "motv-desire": "Désir",
    "motv-fear": "Peur qui motive une action",
    "motv-goal": "Objectif personnel",
    "motv-need": "Besoin",
    "motv-persistence": "Persévérance",
    "motv-purpose": "But ou motivation",
    "motv-reward": "Récompense recherchée",
    "motv-sacrifice": "Sacrifice consenti",
    "net-chat": "Conversation textuelle en réseau",
    "net-host": "Désigner l'hôte d'une partie",
    "net-invite": "Invitation d'un participant",
    "net-join": "Rejoindre une partie",
    "net-latency": "Latence",
    "net-leave": "Quitter une partie",
    "net-match": "Mise en correspondance de joueurs",
    "net-mode": "Mode de connexion ou de réseau",
    "net-player": "Joueur connecté",
    "net-status": "État de la connexion",
    "net-sync": "Synchronisation entre participants",
    "net-team": "Équipe en ligne",
    "npc-adapt": "Adaptation à l'état de la scène",
    "npc-alert": "Mise en état d'alerte",
    "npc-behavior": "Comportement",
    "npc-cooperate": "Coopération",
    "npc-decision": "Décision du personnage",
    "npc-dialog": "Dialogue disponible",
    "npc-escape": "Fuite",
    "npc-follow": "Suit une cible",
    "npc-guard": "Garde une zone ou un élément",
    "npc-memory": "Mémoire simulée du personnage",
    "npc-name": "Nom du personnage non-joueur",
    "npc-patrol": "Patrouille dans une zone",
    "npc-reaction": "Réaction à un événement",
    "npc-relation": "Relation avec d'autres personnages",
    "npc-role": "Rôle dans le monde du jeu",
    "npc-routine": "Routine quotidienne ou périodique",
    "npc-search": "Recherche d'un objet ou d'une cible",
    "npc-team": "Équipe ou faction",
    "npc-trade": "Échange ou commerce",
    "npc-type": "Type de personnage non-joueur",
    "objm-bounce": "Rebond",
    "objm-break": "Cassure ou destruction d'un objet dans la scène",
    "objm-carry": "Transport d'un objet",
    "objm-explode": "Explosion d'un objet dans une simulation ou une scène",
    "objm-fall": "Chute",
    "objm-float": "Flottement",
    "objm-grab": "Saisie d'un objet",
    "objm-move": "Déplacement d'un objet",
    "objm-rise": "Montée",
    "objm-roll": "Roulement",
    "objm-rotate": "Rotation d'un objet",
    "objm-slide": "Glissement",
    "objm-spin": "Rotation rapide ou répétée",
    "objm-stop": "Arrêt du mouvement",
    "objm-swing": "Balancement",
    "out-alpha": "Gestion de la transparence",
    "out-audio": "Exportation de l'audio",
    "out-compress": "Compression",
    "out-device": "Appareil cible",
    "out-export": "Exportation du résultat",
    "out-format": "Format de sortie",
    "out-image": "Exportation d'une image",
    "out-platform": "Plateforme cible",
    "out-preview": "Aperçu du résultat",
    "out-quality": "Qualité de sortie",
    "out-render": "Rendu final",
    "out-size": "Dimensions du rendu",
    "out-video": "Exportation de la vidéo",
    "per-attitude": "Attitude",
    "per-behavior": "Comportement",
    "per-change": "Évolution de la personnalité",
    "per-character": "Caractère général",
    "per-habit": "Habitude",
    "per-instinct": "Instinct",
    "per-reaction": "Réaction",
    "per-routine": "Routine",
    "per-social": "Comportement social",
    "per-temper": "Tempérament",
    "per-trait": "Trait de personnalité",
    "phy-attraction": "Attraction",
    "phy-collision": "Collision",
    "phy-damage": "Dommage ou détérioration dans une simulation",
    "phy-density": "Densité",
    "phy-elasticity": "Élasticité",
    "phy-energy": "Énergie",
    "phy-force": "Force",
    "phy-friction": "Frottement",
    "phy-gravity": "Gravité",
    "phy-magnetism": "Magnétisme",
    "phy-mass": "Masse",
    "phy-pressure": "Pression",
    "phy-reaction": "Réaction physique",
    "phy-repulsion": "Répulsion",
    "phy-temperature": "Température",
    "plan-atmos": "Atmosphère planétaire",
    "plan-distance": "Distance entre corps célestes",
    "plan-eclipse": "Éclipse impliquant un corps planétaire",
    "plan-gravity": "Gravité planétaire",
    "plan-moon": "Satellite naturel associé",
    "plan-orbit": "Orbite planétaire",
    "plan-revolve": "Révolution orbitale",
    "plan-ring": "Anneau planétaire",
    "plan-rotate": "Rotation d'une planète",
    "plan-surface": "Surface d'une planète",
    "plant-age": "Âge de la plante",
    "plant-bloom": "Floraison",
    "plant-fruit": "Fruit",
    "plant-grow": "Croissance d'une plante",
    "plant-leaf": "Feuille ou feuillage",
    "plant-root": "Racine",
    "plant-season": "Saison de croissance",
    "plant-seed": "Graine",
    "plant-sway": "Balancement sous l'effet du vent",
    "plant-water": "Apport ou état hydrique",
    "plant-wither": "Flétrissement",
    "ply-control": "Schéma de commandes",
    "ply-energy": "Énergie disponible",
    "ply-health": "Niveau de santé ou d'intégrité du personnage",
    "ply-inventory": "Inventaire du joueur",
    "ply-life": "Nombre de vies",
    "ply-name": "Nom du joueur",
    "ply-position": "Position du joueur",
    "ply-speed": "Vitesse du joueur",
    "ply-status": "État du joueur",
    "rel-betray": "Trahison",
    "rel-conflict": "Conflit relationnel",
    "rel-family": "Relation familiale",
    "rel-forgive": "Pardon",
    "rel-friend": "Relation amicale",
    "rel-influence": "Influence exercée sur un autre personnage",
    "rel-leadership": "Leadership",
    "rel-love": "Relation amoureuse",
    "rel-loyalty": "Loyauté",
    "rel-respect": "Respect",
    "rel-rival": "Rivalité",
    "rel-trust": "Confiance",
    "sav-auto": "Sauvegarde automatique",
    "sav-create": "Créer une sauvegarde",
    "sav-data": "Données enregistrées",
    "sav-delete": "Supprimer une sauvegarde",
    "sav-load": "Charger une sauvegarde",
    "sav-slot": "Emplacement de sauvegarde",
    "seq-cut": "Coupure entre deux plans",
    "seq-scene": "Scène d'une séquence",
    "seq-shot": "Plan ou prise de vue",
    "seq-transition": "Transition entre scènes ou plans",
    "skl-bind": "Liaison du squelette au modèle",
    "skl-bone": "Os ou élément de squelette",
    "skl-fk": "Cinématique directe",
    "skl-ik": "Cinématique inverse",
    "skl-joint": "Articulation",
    "skl-root": "Racine du squelette d'animation",
    "skl-weight": "Influence pondérée des os sur la géométrie",
    "sky-clear": "Ciel dégagé",
    "sky-cloud": "Présence ou forme des nuages",
    "sky-cloud-move": "Déplacement des nuages",
    "sky-color": "Couleur du ciel",
    "sky-dawn": "Aube",
    "sky-dusk": "Crépuscule",
    "sky-fog": "Brouillard dans le ciel ou l'environnement",
    "sky-horizon": "Horizon",
    "sky-night": "État nocturne",
    "sky-overcast": "Ciel couvert",
    "sky-state": "État général du ciel",
    "sky-twilight": "Lueur du crépuscule",
    "soc-class": "Classe ou catégorie sociale",
    "soc-community": "Communauté",
    "soc-crime": "Crime dans un scénario fictif",
    "soc-culture": "Culture d'un groupe ou d'une communauté",
    "soc-custom": "Coutume",
    "soc-economy": "Économie d'un monde simulé",
    "soc-education": "Éducation et apprentissage social",
    "soc-justice": "Justice",
    "soc-law": "Loi ou règle sociale du monde fictif",
    "soc-politics": "Organisation politique",
    "soc-religion": "Religion représentée dans un cadre narratif ou culturel",
    "soc-tradition": "Tradition",
    "star-constellation": "Constellation",
    "star-distance": "Distance représentée",
    "star-fall": "Étoile filante",
    "star-group": "Groupe d'étoiles",
    "star-light": "Lumière d'une étoile",
    "star-motion": "Mouvement apparent d'une étoile",
    "star-position": "Position d'une étoile",
    "star-twinkle": "Scintillement",
    "story-branch": "Branche narrative selon les choix",
    "story-climax": "Point culminant",
    "story-continuity": "Continuité narrative",
    "story-intro": "Introduction narrative",
    "story-mystery": "Mystère",
    "story-problem": "Problème initial",
    "story-resolution": "Résolution",
    "story-revelation": "Révélation",
    "story-secret": "Secret",
    "story-suspense": "Suspense",
    "story-twist": "Retournement de situation",
    "sub-text": "Texte des sous-titres",
    "sun-cycle": "Cycle solaire",
    "sun-eclipse": "Éclipse solaire",
    "sun-heat": "Chaleur solaire",
    "sun-intensity": "Intensité de la lumière solaire",
    "sun-light": "Lumière solaire",
    "sun-move": "Mouvement apparent du soleil",
    "sun-position": "Position du soleil",
    "sun-rise": "Lever du soleil",
    "sun-set": "Coucher du soleil",
    "sun-shadow": "Ombres liées au soleil",
    "time-autumn": "Automne",
    "time-cycle": "Cycle temporel",
    "time-day": "Période diurne",
    "time-night": "Période nocturne",
    "time-season": "Saison",
    "time-speed": "Vitesse d'écoulement du temps simulé",
    "time-spring": "Printemps",
    "time-summer": "Été",
    "time-transition": "Transition temporelle",
    "time-weather": "Lien temporel entre météo et cycle",
    "time-winter": "Hiver",
    "ui-access": "Conditions d'accès à une interface",
    "ui-align": "Alignement des éléments",
    "ui-anchor": "Point d'ancrage d'un élément",
    "ui-cursor": "Apparence du curseur",
    "ui-focus": "Élément qui reçoit le focus ou la sélection",
    "ui-hide": "Masquer un élément",
    "ui-layer": "Couche d'affichage",
    "ui-layout": "Organisation générale des éléments de l'interface",
    "ui-lock": "Verrouiller un élément d'interface",
    "ui-margin": "Marge extérieure",
    "ui-overlay": "Superposition d'éléments",
    "ui-refresh": "Actualiser l'affichage",
    "ui-responsive": "Adaptation aux dimensions de l'écran",
    "ui-scale": "Échelle d'affichage",
    "ui-screen": "Écran d'affichage",
    "ui-space": "Espacement entre éléments",
    "ui-theme": "Thème visuel de l'interface",
    "ui-tooltip": "Information contextuelle courte",
    "ui-transition": "Transition visuelle d'un affichage à un autre",
    "ui-visible": "Rendre un élément visible",
    "vid-aspect": "Rapport largeur/hauteur",
    "vid-codec": "Codec ou méthode d'encodage vidéo",
    "vid-duration": "Durée de la vidéo",
    "vid-export": "Exportation de la vidéo",
    "vid-format": "Format du fichier vidéo",
    "vid-loop": "Lecture en boucle",
    "vid-preview": "Prévisualisation",
    "vid-quality": "Qualité de la vidéo",
    "vid-speed": "Vitesse de lecture",
    "vid-subtitle": "Sous-titres",
    "vid-timeline": "Chronologie de montage",
    "vid-track": "Piste vidéo",
    "war-alliance": "Alliance entre factions",
    "war-attack": "Action d'attaque dans le jeu",
    "war-battle": "Déroulement d'une bataille fictive",
    "war-cause": "Cause du conflit",
    "war-ceasefire": "Cessez-le-feu dans l'histoire",
    "war-command": "Ordre ou commandement",
    "war-consequence": "Conséquence narrative ou systémique",
    "war-defense": "Défense d'une position dans le jeu",
    "war-enemy": "Désignation d'un adversaire dans le scénario",
    "war-faction": "Faction impliquée",
    "war-origin": "Origine du conflit narratif",
    "war-outcome": "Résultat du conflit",
    "war-peace": "État de paix",
    "war-strategy": "Stratégie narrative ou tactique de jeu",
    "war-territory": "Territoire contrôlé ou disputé",
    "wat-current": "Courant aquatique",
    "wat-depth": "Profondeur de l'eau",
    "wat-evaporate": "Évaporation",
    "wat-flood": "Inondation",
    "wat-flow": "Écoulement de l'eau",
    "wat-freeze": "Gel de l'eau",
    "wat-ripple": "Ondulation",
    "wat-splash": "Éclaboussure",
    "wat-tide": "Marée",
    "wat-waterfall": "Cascade",
    "wat-wave": "Vague",
    "wea-hail": "Grêle",
    "wea-humidity": "Humidité",
    "wea-hurricane": "Ouragan",
    "wea-lightning": "Foudre",
    "wea-pressure": "Pression atmosphérique",
    "wea-rain": "Pluie",
    "wea-rainbow": "Arc-en-ciel",
    "wea-snow": "Neige",
    "wea-storm": "Tempête",
    "wea-temperature": "Température",
    "wea-thunder": "Tonnerre",
    "wea-tornado": "Tornade",
    "wea-wind": "Vent",
    "win-close": "Ferme une fenêtre",
    "win-drag": "Autorise le déplacement d'une fenêtre",
    "win-frame": "Cadre de la fenêtre",
    "win-full": "Affiche une fenêtre en plein écran",
    "win-layer": "Niveau de superposition de la fenêtre",
    "win-max": "Agrandit une fenêtre",
    "win-min": "Réduit une fenêtre",
    "win-modal": "Définit une fenêtre modale",
    "win-open": "Ouvre une fenêtre",
    "win-resize": "Modifie les dimensions d'une fenêtre",
    "win-restore": "Restaure les dimensions précédentes",
    "win-title": "Titre de la fenêtre",
    "wyf-back": "Retour dans l'historique de navigation",
    "wyf-forward": "Avance dans l'historique",
    "wyf-history": "Historique de navigation",
    "wyf-home": "Page d'accueil",
    "wyf-link": "Lien entre contenus ou pages",
    "wyf-menu": "Menu de navigation",
    "wyf-menu-open": "Ouverture d'un menu",
    "wyf-menu-close": "Fermeture d'un menu",
    "wyf-page": "Page de destination ou page affichée",
    "wyf-panel": "Panneau d'interface",
    "wyf-route": "Chemin de navigation vers une page",
    "wyf-tab": "Onglet de navigation ou de contenu",
    # --- Partie 4/6 : 96 Syntaxes 2.0 (Pages 160-255), Règlements (256-300) & Moteur ---
    "field-group": "Regroupe plusieurs champs de saisie d'une même unité fonctionnelle (Fiche 01/96)",
    "field-label": "Associe un texte explicatif visible à un champ ou groupe de champs (Fiche 02/96)",
    "field-disabled": "Désactive temporairement un champ afin qu'il ne puisse pas être modifié (Fiche 04/96)",
    "field-readonly": "Autorise la consultation d'une valeur sans permettre sa modification (Fiche 05/96)",
    "field-min": "Fixe la limite inférieure acceptée pour une valeur ou une longueur (Fiche 06/96)",
    "field-max": "Fixe la limite supérieure acceptée pour une valeur ou une longueur (Fiche 07/96)",
    "field-pattern": "Définit un motif de validation de la forme d'une valeur saisie (Fiche 08/96)",
    "field-help": "Ajoute une consigne ou une explication utile à la saisie (Fiche 10/96)",
    "field-upload": "Déclare un champ permettant de sélectionner un fichier à transmettre (Fiche 11/96)",
    "field-multiple": "Autorise la sélection de plusieurs valeurs ou fichiers dans un champ (Fiche 12/96)",
    "field-option": "Déclare une option choisissable parmi les valeurs d'un champ à choix (Fiche 13/96)",
    "layout": "Déclare le modèle général de disposition d'un conteneur d'interface (Fiche 15/96)",
    "layout-grid": "Organise les enfants dans une grille de lignes et de colonnes (Fiche 16/96)",
    "layout-flex": "Distribue les éléments sur un axe flexible avec adaptation à l'espace disponible (Fiche 17/96)",
    "layout-gap": "Définit l'espace entre les éléments d'une disposition (Fiche 18/96)",
    "layout-wrap": "Autorise les éléments d'une disposition à passer sur une nouvelle ligne ou rangée (Fiche 19/96)",
    "ui-breakpoint": "Déclare un seuil qui déclenche un changement de présentation (Fiche 21/96)",
    "ui-opacity": "Définit le degré de transparence visuelle d'un élément (Fiche 22/96)",
    "ui-gradient": "Applique une transition progressive entre plusieurs couleurs (Fiche 23/96)",
    "ui-overflow": "Définit le comportement du contenu qui dépasse les limites de son conteneur (Fiche 25/96)",
    "ui-transform": "Modifie la transformation géométrique d'un élément au rendu (Fiche 27/96)",
    "ui-visibility": "Contrôle la présence visuelle et fonctionnelle d'un élément dans l'interface (Fiche 28/96)",
    "f-param": "Déclare un paramètre reçu par une fonction (Fiche 30/96)",
    "f-return": "Déclare la valeur ou le résultat renvoyé par une fonction (Fiche 31/96)",
    "f-call": "Déclenche l'exécution d'une fonction déclarée (Fiche 32/96)",
    "f-local": "Déclare une variable dont la portée est limitée à une fonction ou un bloc (Fiche 33/96)",
    "f-global": "Déclare ou référence une donnée à portée globale du programme (Fiche 34/96)",
    "f-recursive": "Autorise une fonction à s'appeler elle-même pour résoudre un problème par étapes (Fiche 35/96)",
    "loop": "Déclare une structure répétitive qui exécute un bloc selon une condition ou une stratégie (Fiche 36/96)",
    "loop-count": "Exécute un bloc un nombre défini de fois (Fiche 37/96)",
    "loop-cond": "Répète un bloc tant qu'une condition logique reste satisfaite (Fiche 38/96)",
    "loop-each": "Exécute le bloc une fois pour chaque élément d'une collection (Fiche 39/96)",
    "loop-break": "Interrompt immédiatement la boucle la plus proche ou une boucle nommée (Fiche 40/96)",
    "loop-next": "Passe directement à l'itération suivante sans terminer le corps courant (Fiche 41/96)",
    "try": "Ouvre une zone d'exécution dont les erreurs prévues peuvent être interceptées (Fiche 42/96)",
    "catch": "Intercepte une catégorie d'erreur déclenchée dans un bloc try associé (Fiche 43/96)",
    "finally": "Exécute un bloc de finalisation après le bloc try et son éventuel catch (Fiche 44/96)",
    "throw": "Déclenche explicitement une erreur ou transmet une erreur déjà reçue (Fiche 45/96)",
    "math": "Évalue une expression mathématique sur des nombres ou variables numériques (Fiche 46/96)",
    "math-round": "Arrondit une valeur numérique selon une précision et une règle déterminées (Fiche 47/96)",
    "math-random": "Produit une valeur pseudo-aléatoire dans une plage définie (Fiche 48/96)",
    "math-max": "Retourne la plus grande valeur parmi deux valeurs ou une collection (Fiche 49/96)",
    "math-min": "Retourne la plus petite valeur parmi deux valeurs ou une collection (Fiche 50/96)",
    "math-abs": "Retourne la valeur absolue d'un nombre (Fiche 51/96)",
    "evt-listen": "Enregistre une fonction à exécuter lorsqu'un événement déterminé survient (Fiche 52/96)",
    "evt-remove": "Retire une écoute d'événement précédemment enregistrée (Fiche 53/96)",
    "evt-dispatch": "Émet volontairement un événement vers les écouteurs enregistrés (Fiche 54/96)",
    "evt-propagate": "Définit comment un événement traverse les niveaux d'un composant ou d'une hiérarchie (Fiche 55/96)",
    "async": "Déclare qu'une opération peut se terminer ultérieurement sans bloquer le fil courant (Fiche 56/96)",
    "await": "Attend le résultat d'une opération asynchrone avant de poursuivre le bloc courant (Fiche 57/96)",
    "async-all": "Lance plusieurs opérations asynchrones et attend que toutes soient terminées (Fiche 58/96)",
    "async-race": "Retourne le résultat de la première opération d'un groupe à terminer (Fiche 59/96)",
    "rqst-method": "Définit la méthode d'une requête adressée à un service ou une ressource (Fiche 60/96)",
    "rqst-header": "Ajoute ou configure les métadonnées d'en-tête d'une requête (Fiche 61/96)",
    "rqst-body": "Définit le contenu transmis dans le corps d'une requête (Fiche 62/96)",
    "rsp-status": "Expose et contrôle le code d'état reçu en réponse à une requête (Fiche 63/96)",
    "rsp-body": "Récupère ou interprète le contenu du corps d'une réponse (Fiche 64/96)",
    "rsp-error": "Normalise les erreurs rapportées lors d'une requête ou d'une réponse (Fiche 65/96)",
    "ws-cnct": "Ouvre une connexion WebSocket vers un service distant autorisé (Fiche 66/96)",
    "ws-send": "Transmet un message sur une connexion WebSocket active (Fiche 67/96)",
    "ws-rcv": "Reçoit et remet au programme les messages arrivant sur un canal WebSocket (Fiche 68/96)",
    "ws-close": "Ferme proprement une connexion WebSocket et libère les ressources associées (Fiche 69/96)",
    "dat-type": "Déclare ou vérifie le type d'une donnée (Fiche 70/96)",
    "dat-list": "Crée une collection ordonnée d'éléments (Fiche 71/96)",
    "dat-set": "Crée une collection de valeurs uniques sans doublons (Fiche 72/96)",
    "dat-object": "Crée une structure de données composée de champs nommés (Fiche 73/96)",
    "dat-key": "Désigne la clé d'accès à une propriété ou à une entrée de structure (Fiche 74/96)",
    "dat-value": "Définit, lit ou met à jour la valeur associée à une clé (Fiche 75/96)",
    "dat-index": "Accède à un élément d'une collection à partir de sa position (Fiche 76/96)",
    "dat-sort": "Trie une collection selon une clé et un ordre définis (Fiche 77/96)",
    "dat-merge": "Fusionne deux structures ou collections selon une stratégie précise (Fiche 78/96)",
    "dat-copy": "Crée une copie d'une valeur ou d'une structure (Fiche 79/96)",
    "dat-delete": "Supprime une clé, un élément ou une structure du périmètre ciblé (Fiche 80/96)",
    "dat-export": "Sérialise et prépare des données pour une sortie ou un transfert (Fiche 81/96)",
    "dat-import": "Lit des données externes et les convertit vers une structure PST (Fiche 82/96)",
    "dat-null": "Représente explicitement l'absence de valeur dans un champ ou une structure (Fiche 83/96)",
    "file-open": "Ouvre un fichier ou un flux de fichier en vue d'une opération autorisée (Fiche 84/96)",
    "file-read": "Lit tout ou partie du contenu d'un fichier ouvert (Fiche 85/96)",
    "file-write": "Écrit des données dans un fichier selon le mode d'ouverture (Fiche 86/96)",
    "file-close": "Ferme un descripteur de fichier et libère les ressources associées (Fiche 87/96)",
    "file-copy": "Copie un fichier vers une nouvelle destination (Fiche 88/96)",
    "file-move": "Déplace un fichier d'un emplacement à un autre (Fiche 89/96)",
    "file-delete": "Supprime un fichier selon les droits et la politique de conservation (Fiche 90/96)",
    "file-exists": "Vérifie si une ressource fichier existe et est accessible (Fiche 91/96)",
    "file-size": "Lit ou contrôle la taille d'un fichier ou d'un flux (Fiche 92/96)",
    "file-format": "Déclare ou vérifie le format et l'encodage d'un fichier (Fiche 93/96)",
    "dir-create": "Crée un répertoire dans un espace autorisé (Fiche 94/96)",
    "dir-open": "Ouvre un répertoire pour consultation ou opérations autorisées (Fiche 95/96)",
    "dir-list": "Énumère les entrées d'un répertoire selon un filtre donné (Fiche 96/96)",

    # --- Règlements complémentaires (Pages 256-300) ---
    "condition": "Condition évaluée dans un bloc de contrôle (ex: VERIFY)",
    "result": "Résultat ou décision évaluée (ex: allow)"
}

FOREIGN_TO_PST_MAP = {
    "div": "imb { ... } ou Ecran",
    "span": "ling ou tx",
    "button": "btt / btt-on / btt-act / btn-action",
    "action": "act (ou btt-action / btn-action)",
    "target": "obj / zn / btt-target / btn-target",
    "input": "pst-ling ou field-input",
    "form": "hnd / field-group",
    "img": "Image / img / field-image",
    "video": "vd ou obj=\"video\"",
    "audio": "ear / mouth / aud-music / aud-effect",
    "color": "cl",
    "background": "wlp",
    "background-color": "wlp-cl",
    "padding": "interspace (équivalent natif)",
    "margin": "exterspace (équivalent natif) ou ui-margin",
    "width": "larg ou wst ou btt-larg / btn-width",
    "height": "h ou H ou btt-H / btn-height",
    "border": "fg ou btt-form-fg ou btn-border",
    "border-radius": "btt-crcl ou crcl ou btn-radius",
    "display": "layout / ui-visibility",
    "flex": "layout-flex",
    "grid": "layout-grid",
    "px": "prc (Unité PST obligatoire pour les proportions)",
    "%": "prc (Unité PST obligatoire pour les proportions)",
    "LF": "left (Graphie corrigée officielle)",
    "Lf": "left (Graphie corrigée officielle)",
    "ql": "Ql (Q majuscule, l minuscule obligatoire)",
    "hm": "Hm (H majuscule, m minuscule obligatoire)",
    "city": "City (C majuscule recommandée dans le dictionnaire)",
    "luxicolor": "Luxicolor (L majuscule obligatoire)",
    "btn": "btt (Conserver la famille btt-* officielle ; btn-* est une proposition spécialisée)",
    "def": "f / f-param / f-return",
    "for": "loop-each ou loop-count",
    "while": "loop-cond",
    "break": "loop-break",
    "continue": "loop-next",
    "print": "Pst",
    "console.log": "Pst ou log",
    "fetch": "rqst / rqst-method / await",
    "WebSocket": "ws-cnct / ws-send / ws-rcv / ws-close"
}



class _FallbackJustice:
    def __init__(self):
        self.resolved_conflicts = []
        self.unresolved_issues = []

    def arbitrate_block_collisions(self, block_statements_by_block):
        return []

    def arbitrate_syntax(self, syntax_name, value=None, core_proposal=None, engine_proposals=None):
        return core_proposal, None

    def arbitrate_pipeline(self, verify_passed, notifications):
        return {
            "passed": bool(verify_passed),
            "resolved_conflicts_count": 0,
            "unresolved_issues_count": 0,
            "resolved_conflicts": [],
            "unresolved_issues": [],
        }


class PSTNativeBrowserAI:
    def __init__(self):
        self.version = "2.0-AUTONOMOUS-NATIVE-VISUAL"
        self.evolution_cycles_sec = 0
        self.evolution_cycles_min = 0
        self.learned_compositions = {}
        self.notifications = []
        self.sim_state = RealisticSimulationState()
        self.syntax_catalog = build_1400_plus_catalog(PST_SEGMENTS_SEMANTICS, FOREIGN_TO_PST_MAP)
        for _k, _meta in self.syntax_catalog.items():
            if _k not in PST_SEGMENTS_SEMANTICS:
                PST_SEGMENTS_SEMANTICS[_k] = _meta["description"]
        try:
            from engines.pst_justice_engine import PSTJusticeArbitrator
            self.justice = PSTJusticeArbitrator(PST_SEGMENTS_SEMANTICS, FOREIGN_TO_PST_MAP)
        except Exception:
            self.justice = _FallbackJustice()
        self._load_or_init_registry()

    def _load_or_init_registry(self):
        if os.path.exists(KNOWLEDGE_FILE):
            with open(KNOWLEDGE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.evolution_cycles_sec = data.get("cycles_sec", 0)
                self.evolution_cycles_min = data.get("cycles_min", 0)
                self.learned_compositions = data.get("learned_compositions", {})
        else:
            self._save_registry()

    def _save_registry(self):
        os.makedirs(os.path.dirname(KNOWLEDGE_FILE), exist_ok=True)
        payload = {
            "engine": "PST_NATIVE_BROWSER_AI",
            "edition": "2.0",
            "last_update": datetime.now().isoformat(),
            "cycles_sec": self.evolution_cycles_sec,
            "cycles_min": self.evolution_cycles_min,
            "segments_count": len(PST_SEGMENTS_SEMANTICS),
            "learned_compositions": self.learned_compositions
        }
        with open(KNOWLEDGE_FILE, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

    def _get_current_source(self):
        pst_path = os.path.join(BASE_DIR, "app_demo.pst")
        if os.path.exists(pst_path):
            with open(pst_path, "r", encoding="utf-8") as pf:
                return pf.read()
        return ""

    def notify(self, level, code, message, suggestion=None):
        entry = {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "level": level,
            "code": code,
            "message": message,
            "suggestion": suggestion
        }
        self.notifications.append(entry)
        icon = "🚨" if level == "ERROR" else ("⚠️" if level == "WARN" else "✅")
        print(f"[{entry['timestamp']}] {icon} [{code}] {message}")
        if suggestion:
            print(f"    💡 Proposition équivalente PST : {suggestion}")

    def get_all_engines_report(self):
        """Retourne l'état et les opérations exécutées pour chaque moteur PST."""
        return build_engine_reports(self)

    def get_engine_report(self, engine_name):
        """Retourne le rapport détaillé d'un moteur PST spécifique (ex. PST_GEO, PST_AI, PST_GAME)."""
        all_rep = self.get_all_engines_report()
        key = str(engine_name).strip().upper()
        return all_rep.get(key, {"engine": key, "operations_count": 0, "syntaxes": [], "last_operations": []})

    def run_native_syntax(self, syntax_name, value=None, block="OBSERVE", entity_id=None):
        """Exécute une syntaxe PST via la chaîne complète avec sortie structurée typée."""
        rec = execute_syntax_realistically(self.sim_state, syntax_name, value=value, block=block, entity_id=entity_id)
        if hasattr(self, "push_to_browser_interpreter"):
            self.push_to_browser_interpreter(rec)
        return rec

    def execute_chain_syntax(self, syntax_name, value=None, block="OBSERVE"):
        """
        Chaîne complète : PST CORE (accepte) -> PST JUSTICE AI (arbitre) -> Moteurs PST (exécution réelle).
        """
        resolved = self.resolve_pst_syntax(syntax_name, value)
        if hasattr(self, "justice") and self.justice is not None:
            arbitrated, _conflict = self.justice.arbitrate_syntax(syntax_name, value, core_proposal=resolved)
            if isinstance(arbitrated, dict):
                resolved = arbitrated
        real_exec = execute_syntax_realistically(self.sim_state, syntax_name, value, block=block)
        resolved["real_execution"] = real_exec
        resolved["native_order"] = f"[{real_exec['engine']}] {real_exec['effect']}"
        if hasattr(self, "push_to_browser_interpreter"):
            self.push_to_browser_interpreter(resolved)
        return resolved

    def resolve_pst_syntax(self, syntax_name, value=None):
        """
        PST CORE mode non-bloquant : n'rejette aucune syntaxe.
        Accepte et résout toute syntaxe PST (connue, composée ou libre) et notifie l'IA Interpréteur Navigateur.
        """
        if syntax_name in PST_SEGMENTS_SEMANTICS:
            desc = PST_SEGMENTS_SEMANTICS[syntax_name]
            resolved_parts = [(syntax_name, desc)]
            combined_meaning = f"{syntax_name} ({desc})"
        else:
            parts = [p for p in str(syntax_name).split("-") if p]
            resolved_parts = [
                (p, PST_SEGMENTS_SEMANTICS.get(p, "Syntaxe native acceptée par PST CORE"))
                for p in parts
            ] or [(str(syntax_name), "Syntaxe native acceptée par PST CORE")]
            combined_meaning = " + ".join([f"{seg} ({desc})" for seg, desc in resolved_parts])

        action_order = self._synthesize_native_order([seg for seg, _ in resolved_parts], value)

        if "-" in str(syntax_name) and syntax_name not in self.learned_compositions:
            self.learned_compositions[syntax_name] = {
                "decomposition": [seg for seg, _ in resolved_parts],
                "semantic": combined_meaning,
                "accepted_without_rejection": True,
                "updated_at": datetime.now().isoformat(),
            }

        decision = {
            "syntax": syntax_name,
            "value": value,
            "segments": resolved_parts,
            "semantic": combined_meaning,
            "native_order": action_order,
            "accepted": True,
            "rejected": False,
            "interpreter": "PST_NATIVE_BROWSER_AI",
        }
        if hasattr(self, "push_to_browser_interpreter"):
            self.push_to_browser_interpreter(decision)
        return decision

    def _synthesize_native_order(self, segments, value):
        s_set = set(segments)
        if "fg" in s_set and "obj" in s_set:
            return f"Tracé géométrique et contour automatique (fg) ciblant l'entité '{value}' (obj)"
        if "wlp" in s_set and "cl" in s_set:
            qual = "professionnel" if "pro" in s_set else ("esthétique avancé" if "luxi" in s_set else "standard")
            return f"Rendu de surface d'arrière-plan {qual} avec teinte '{value}'"
        if "obj" in s_set and str(value).lower() in ("video", "vidéo", "vd"):
            return "Instanciation du flux média vidéo natif PST (contrôle d'autorisation actif)"
        if "btt" in s_set or "btn" in s_set:
            return f"Composant interactif [{ '-'.join(segments) }] configuré avec valeur '{value}'"
        if "layout" in s_set or "ui" in s_set:
            return f"Structuration spatiale native [{ '-'.join(segments) }] -> '{value}'"
        if "field" in s_set or "ling" in s_set:
            return f"Contrôle de saisie PST [{ '-'.join(segments) }] -> '{value}'"
        return f"Exécution native PST [{ '-'.join(segments) }] attribuée à '{value}'"

    def ai_experiment(self, statements):
        orders = [r for k, v in statements if (r := self.resolve_pst_syntax(k, v))]
        return {"ai": "AI EXPERIMENT", "status": "ACTIVE", "declarations": orders}

    def ai_observe(self, statements):
        visuals = [r for k, v in statements if (r := self.resolve_pst_syntax(k, v))]
        return {"ai": "AI OBSERVE", "status": "ACTIVE", "visual_tree": visuals}

    def ai_interpret(self, statements):
        behaviors = [r for k, v in statements if (r := self.resolve_pst_syntax(k, v))]
        return {"ai": "AI INTERPRET", "status": "ACTIVE", "execution_graph": behaviors}

    def ai_verify(self, exp_res, obs_res, int_res, ver_statements):
        checks = []
        valid = True
        for k, v in ver_statements:
            res = self.resolve_pst_syntax(k, v)
            if not res:
                valid = False
            else:
                checks.append(res)

        for block in (obs_res["visual_tree"], int_res["execution_graph"]):
            for item in block:
                val_str = str(item["value"])
                if re.search(r"\d+(px|%)", val_str):
                    self.notify(
                        "ERROR",
                        "PST-VAL-001",
                        f"Unité non conforme détectée dans {item['syntax']}='{val_str}'",
                        "Remplacer px ou % par l'unité PST officielle 'prc'"
                    )
                    valid = False

        return {"ai": "AI VERIFY", "passed": valid, "checks": checks}

    def ai_result(self, verify_res, res_statements, context_bundle):
        outputs = [r for k, v in res_statements if (r := self.resolve_pst_syntax(k, v))]
        state = "VERIFIED-EXECUTABLE" if verify_res["passed"] else "BLOCKED-BY-VERIFY"
        self.notify("INFO", "PST-RESULT", f"État du pipeline : {state}")
        self._render_workspace_preview(context_bundle, verify_res, outputs, state)
        return {"ai": "AI RESULT", "state": state, "outputs": outputs}

    def parse_and_execute(self, pst_code):
        self.notifications.clear()
        blocks = {"EXPERIMENT": [], "OBSERVE": [], "INTERPRET": [], "VERIFY": [], "RESULT": []}

        block_pattern = re.finditer(r"\b(EXPERIMENT|EXPRIMENT|OBSERVE|INTERPRET|VERIFY|VÉRIFY|RESULT)\s*\[(.*?)\]", pst_code, re.S)
        for match in block_pattern:
            b_name = match.group(1)
            if b_name == "EXPRIMENT":
                b_name = "EXPERIMENT"
            elif b_name == "VÉRIFY":
                b_name = "VERIFY"
            body = match.group(2)

            for line in re.finditer(r'([A-Za-z0-9_-]+)\s*=\s*("[^"]*"|[^\s;\]\}]+)', body):
                key = line.group(1).strip()
                val = line.group(2).strip().strip('"')
                if key != "id":
                    blocks[b_name].append((key, val))

        if not hasattr(self, "justice") or self.justice is None:
            self.justice = _FallbackJustice()
        block_collisions = smart_arbitrate_collisions(self.justice, blocks, self._get_current_source() if hasattr(self, '_get_current_source') else '')
        for bc in block_collisions:
            self.notify("INFO", "PST-JUSTICE-COLLISION", bc["reason"])
        r_exp = self.ai_experiment(blocks["EXPERIMENT"])
        r_obs = self.ai_observe(blocks["OBSERVE"])
        r_int = self.ai_interpret(blocks["INTERPRET"])
        r_ver = self.ai_verify(r_exp, r_obs, r_int, blocks["VERIFY"])
        bundle = {"EXPERIMENT": r_exp, "OBSERVE": r_obs, "INTERPRET": r_int}
        r_res = self.ai_result(r_ver, blocks["RESULT"], bundle)
        self._save_registry()
        return r_res

    def _prc_to_css(self, val, fallback="100%"):
        m = re.match(r"^(\d+(?:\.\d+)?)prc$", str(val))
        return f"{m.group(1)}%" if m else fallback

    def _render_workspace_preview(self, bundle, verify_res, outputs, state):
        os.makedirs(os.path.dirname(PREVIEW_HTML), exist_ok=True)
        bg_color = "#061121"
        is_pro_wlp = False
        accent = "#00f0ff"
        has_video = False
        fg_objects = []
        title_text = "PST / X WORKSPACE NATIF"
        ws_width = "92%"
        ws_padding = "20px"
        btt_label = "EXÉCUTER ACTION PST"
        result_msg = "En attente de sortie..."

        for item in bundle["EXPERIMENT"]["declarations"]:
            if item["syntax"] == "nm":
                title_text = item["value"]
            if item["syntax"] == "obj" and item["value"].lower() in ("video", "vidéo", "vd"):
                has_video = True

        for item in bundle["OBSERVE"]["visual_tree"]:
            if "wlp-cl" in item["syntax"]:
                bg_color = item["value"]
                if "pro" in item["syntax"]:
                    is_pro_wlp = True
            if item["syntax"] == "Luxicolor":
                accent = item["value"]
            if item["syntax"] == "interspace":
                ws_padding = self._prc_to_css(item["value"], "20px")
            if item["syntax"].startswith("fg-"):
                fg_objects.append((item["syntax"], item["value"]))

        for item in bundle["INTERPRET"]["execution_graph"]:
            if item["syntax"] == "larg":
                ws_width = self._prc_to_css(item["value"], "92%")
            if item["syntax"] == "btt-act":
                btt_label = item["value"].upper()

        for out in outputs:
            if out["syntax"] == "Pst":
                result_msg = out["value"]

        bg_style = (
            f"radial-gradient(circle at 20% 20%, {bg_color}, #04131c 75%)"
            if is_pro_wlp else bg_color
        )

        canvas_widgets = ""
        if has_video:
            canvas_widgets += """
            <div class="pst-widget">
              <div class="widget-title">🎬 MOTEUR VIDÉO NATIF PST (<code>obj="video"</code>)</div>
              <canvas id="pstVideoCanvas" width="460" height="190"></canvas>
            </div>"""

        for syn, val in fg_objects:
            canvas_widgets += f"""
            <div class="pst-widget">
              <div class="widget-title">🧭 TRACÉ GÉOMÉTRIQUE PST GEO (<code>{syn}="{val}"</code>)</div>
              <canvas id="pstGeoCanvas" width="460" height="190"></canvas>
            </div>"""

        notif_html = "".join([
            f"<div class='notif {n['level'].lower()}'><b>[{n['code']}]</b> {n['message']}"
            f"{'<br><i>Proposition : ' + n['suggestion'] + '</i>' if n['suggestion'] else ''}</div>"
            for n in self.notifications
        ])

        orders_html = ""
        for blk_name, blk_data in bundle.items():
            key = "declarations" if "declarations" in blk_data else ("visual_tree" if "visual_tree" in blk_data else "execution_graph")
            for x in blk_data[key]:
                orders_html += f"<li><b>[{blk_name}]</b> <code>{x['syntax']}=\"{x['value']}\"</code> → {x['native_order']}</li>"

        current_pst_code = self._get_current_source().replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        with open(STATE_JSON, "w", encoding="utf-8") as sf:
            json.dump({"updated_at": datetime.now().isoformat(), "state": state, "cycles_sec": self.evolution_cycles_sec}, sf)

        html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>{title_text} - Aperçu Navigateur PST 2.0</title>
<style>
  body {{ margin:0; font-family: system-ui, sans-serif; background:{bg_style}; color:#e6f7ff; min-height:100vh; display:flex; justify-content:center; align-items:flex-start; padding:20px; box-sizing:border-box; }}
  .workspace {{ width:{ws_width}; max-width:1200px; background:rgba(7,19,36,0.90); border:1px solid {accent}; border-radius:16px; padding:{ws_padding}; box-shadow:0 0 35px rgba(0,240,255,0.22); backdrop-filter:blur(8px); }}
  .header {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(0,240,255,0.3); padding-bottom:14px; gap:10px; }}
  .badge {{ padding:6px 14px; border-radius:20px; font-weight:bold; background:{'#00c853' if verify_res['passed'] else '#ff1744'}; color:#fff; font-size:0.85em; }}
  .pst-btn {{ background:linear-gradient(90deg, #00bcd4, #00e5ff); color:#021019; border:none; padding:10px 18px; border-radius:8px; font-weight:bold; cursor:pointer; }}
  .pst-btn:hover {{ filter:brightness(1.15); }}
  .grid {{ display:grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap:18px; margin-top:18px; }}
  .card {{ background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.12); border-radius:12px; padding:16px; }}
  .pst-widget {{ margin-bottom:14px; background:rgba(0,0,0,0.35); border:1px solid rgba(0,240,255,0.25); border-radius:10px; padding:10px; }}
  .widget-title {{ font-size:0.85em; margin-bottom:8px; color:#80deea; }}
  canvas {{ width:100%; height:auto; border-radius:6px; background:#030b14; display:block; }}
  .notif {{ padding:10px; margin:6px 0; border-radius:6px; font-size:0.88em; }}
  .notif.error {{ background:rgba(255,23,68,0.2); border-left:4px solid #ff1744; }}
  .notif.info {{ background:rgba(0,200,83,0.18); border-left:4px solid #00c853; }}
  .console-bar {{ margin-top:14px; padding:10px 14px; background:#020810; border:1px solid #1e3a5f; border-radius:8px; font-family:monospace; color:#00e676; }}
  code {{ color:#00e5ff; }}
</style>
</head>
<body>
<div class="workspace">
  <div class="header">
    <div>
      <h2 style="margin:0;">{title_text}</h2>
      <small>IA Interpréteur Navigateur PST 2.0 • Registre: {len(PST_SEGMENTS_SEMANTICS)} syntaxes • Cycles auto: <span id="cycleCounter">{self.evolution_cycles_sec}</span>s / {self.evolution_cycles_min}min • Imbrications apprises: {len(self.learned_compositions)}</small>
    </div>
    <div style="display:flex; gap:10px; align-items:center;">
      <button class="pst-btn" onclick="alert('Action PST exécutée : {btt_label}')">{btt_label}</button>
      <span class="badge">{state}</span>
    </div>
  </div>

  <div class="console-bar">▶ AI RESULT [Pst] : {result_msg}</div>

  <div class="card" style="margin-top:16px; border-color:rgba(0,229,255,0.45);">
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">
      <h3 style="margin:0;">⌨️ Éditeur PST Natif en Direct (Synchronisé avec app_demo.pst)</h3>
      <button class="pst-btn" id="runLiveBtn" onclick="runLivePstCode()">▶ EXÉCUTER &amp; VÉRIFIER (5 IA)</button>
    </div>
    <textarea id="pstLiveEditor" spellcheck="false" style="width:100%; min-height:210px; background:#020a13; color:#80f8ff; border:1px solid #1e4976; border-radius:10px; padding:12px; font-family:monospace; font-size:13px; line-height:1.45; box-sizing:border-box; resize:vertical;">{current_pst_code}</textarea>
    <div id="liveExecStatus" style="margin-top:8px; font-size:0.85em; color:#80deea;">Prêt : modifie le code PST ci-dessus et appuie sur Exécuter.</div>
  </div>

  <div class="grid">
    <div class="card">
      <h3>Aperçu Visuel Temps Réel (Workspace)</h3>
      {canvas_widgets if canvas_widgets else "<p>Aucun composant graphique actif.</p>"}
      <h4>Journal & Notifications AI VERIFY</h4>
      {notif_html}
    </div>
    <div class="card">
      <h3>Pipeline des 5 IA de Blocs</h3>
      <ul>{orders_html}</ul>
    </div>
  </div>
</div>

<script>
const vCanvas = document.getElementById('pstVideoCanvas');
if (vCanvas) {{
  const vCtx = vCanvas.getContext('2d');
  let frame = 0;
  setInterval(() => {{
    frame++;
    vCtx.fillStyle = '#03121e';
    vCtx.fillRect(0, 0, vCanvas.width, vCanvas.height);
    for (let i = 0; i < 6; i++) {{
      const x = (frame * 2 + i * 80) % vCanvas.width;
      vCtx.strokeStyle = 'rgba(0, 229, 255, 0.35)';
      vCtx.beginPath();
      vCtx.arc(x, 95, 25 + i * 6, 0, Math.PI * 2);
      vCtx.stroke();
    }}
    vCtx.fillStyle = '#00e5ff';
    vCtx.font = 'bold 14px monospace';
    vCtx.fillText('FLUX VIDÉO NATIF PST-X • FRAME #' + frame, 18, 28);
    vCtx.fillStyle = '#00e676';
    vCtx.fillText('● LIVE STREAM ENCODED', 18, 172);
  }}, 50);
}}

const gCanvas = document.getElementById('pstGeoCanvas');
if (gCanvas) {{
  const gCtx = gCanvas.getContext('2d');
  let car1 = 20, car2 = 240;
  setInterval(() => {{
    car1 = (car1 + 2.4) % (gCanvas.width + 60);
    car2 = (car2 + 1.6) % (gCanvas.width + 60);
    gCtx.fillStyle = '#040d18';
    gCtx.fillRect(0, 0, gCanvas.width, gCanvas.height);

    gCtx.strokeStyle = 'rgba(0,240,255,0.2)';
    gCtx.setLineDash([10, 10]);
    gCtx.beginPath();
    gCtx.moveTo(0, 95); gCtx.lineTo(gCanvas.width, 95);
    gCtx.stroke();
    gCtx.setLineDash([]);

    const drawCar = (x, y, color, label) => {{
      gCtx.strokeStyle = color;
      gCtx.lineWidth = 2;
      gCtx.strokeRect(x - 40, y, 52, 20);
      gCtx.strokeRect(x - 30, y - 12, 30, 12);
      gCtx.beginPath();
      gCtx.arc(x - 28, y + 22, 6, 0, Math.PI * 2);
      gCtx.arc(x + 2, y + 22, 6, 0, Math.PI * 2);
      gCtx.stroke();
      gCtx.fillStyle = color;
      gCtx.font = '11px monospace';
      gCtx.fillText(label, x - 40, y - 18);
    }};

    drawCar(car1, 52, '#00e5ff', 'fg-obj: VOITURE_01');
    drawCar(car2, 130, '#ffea00', 'fg-obj: VOITURE_02');
  }}, 40);
}}

async function runLivePstCode() {{
  const btn = document.getElementById('runLiveBtn');
  const statusEl = document.getElementById('liveExecStatus');
  const source = document.getElementById('pstLiveEditor').value;
  btn.disabled = true;
  statusEl.textContent = '⏳ Analyse par AI EXPERIMENT, OBSERVE, INTERPRET, VERIFY et RESULT...';
  try {{
    const resp = await fetch('/api/execute', {{
      method: 'POST',
      headers: {{ 'Content-Type': 'application/json' }},
      body: JSON.stringify({{ code: source }})
    }});
    const data = await resp.json();
    if (data.ok) {{
      statusEl.textContent = '✅ Exécuté (' + data.state + ') — Actualisation du Workspace...';
      setTimeout(() => location.reload(), 250);
    }} else {{
      statusEl.textContent = '🚨 Erreur : ' + (data.error || 'Échec d’exécution');
      btn.disabled = false;
    }}
  }} catch (err) {{
    statusEl.textContent = '⚠️ Serveur API indisponible : ' + err;
    btn.disabled = false;
  }}
}}

let lastStamp = null;
setInterval(async () => {{
  try {{
    const res = await fetch('state.json?t=' + Date.now());
    const data = await res.json();
    if (lastStamp && lastStamp !== data.updated_at) {{
      location.reload();
    }}
    lastStamp = data.updated_at;
  }} catch (e) {{}}
}}, 2000);
</script>
</body>
</html>"""
        with open(PREVIEW_HTML, "w", encoding="utf-8") as f:
            f.write(html)


    def push_to_browser_interpreter(self, payload):
        if not hasattr(self, "browser_interpreter_stream"):
            self.browser_interpreter_stream = []
        self.browser_interpreter_stream.append(payload)
        return payload

    def bind_browser_interpreter(self, callback=None):
        self.browser_callback = callback
        return {
            "core": "PST_CORE_NO_REJECT",
            "interpreter": "PST_NATIVE_BROWSER_AI",
            "linked": True,
        }

    def start_autonomous_evolution_loop(self):
        def _loop():
            while True:
                time.sleep(1)
                self.evolution_cycles_sec += 1
                if self.evolution_cycles_sec % 60 == 0:
                    self.evolution_cycles_min += 1
                    self._save_registry()
                    os.makedirs(os.path.dirname(EVOLUTION_LOG), exist_ok=True)
                    with open(EVOLUTION_LOG, "a", encoding="utf-8") as logf:
                        logf.write(
                            f"[{datetime.now().isoformat()}] CYCLE_MIN={self.evolution_cycles_min} | "
                            f"Approfondissement natif PST 2.0 | Compositions mémorisées={len(self.learned_compositions)}\n"
                        )
        t = threading.Thread(target=_loop, daemon=True)
        t.start()
