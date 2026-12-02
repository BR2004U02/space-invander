# ROADMAP

## Processus

1. Compréhension du code d'origine
2. Réorganisation en classes et en modules — objectif : morceler le code au maximum
   pour qu'un autre groupe puisse le reprendre rapidement, et que l'ajout d'ennemis
   ou d'armes se fasse par héritage
3. Optimisation selon la matière du cours (décorateurs, etc.)
4. Ajout de fonctionnalités **BONUS**

---

## Fait

### Architecture
- [x] Découpage en modules : `backend/`, `frontend/`, `classes/`, `config/`
- [x] Classe `Entite` comme base commune (position, image, hitbox, affichage)
- [x] Classe `Partie` centralisant l'état du jeu
- [x] Constantes rassemblées dans `config/config.py`
- [x] Chemins des ressources dans `config/asset_paths.py`, assets rangés en sous-dossiers
- [x] Lecture du clavier isolée dans `backend/controle.py`
- [x] `main.py` réduit à la boucle de jeu

### Jeu
- [x] Déplacement du joueur et tir continu
- [x] Trois types d'ennemis : classique, rapide, tireur
- [x] Apparition pondérée selon le score
- [x] Deux types de projectiles : tir droit du joueur, tir dirigé des ennemis
- [x] Collisions balle-ennemi, ennemi-bas, balle ennemie-joueur
- [x] Score (temps + ennemis détruits) avec bonus « +50 »
- [x] Barre de vie, états du vaisseau selon les dégâts, inclinaison au déplacement
- [x] Invulnérabilité d'une seconde avec clignotement
- [x] Fond défilant
- [x] Musique et bruitages
- [x] Écran de game over
- [x] Seconde arme du joueur : shurikens en courbe (`WeaponShuriken`)
- [x] Changement d'arme à la volée (flèche du haut) + indication à l'écran

### Optimisation
- [x] Images chargées une seule fois au démarrage (`charger_images()`)
- [x] `convert()` / `convert_alpha()` sur toutes les images
- [x] Déplacements indépendants du framerate (`dt` / `REFERENCE_FRAME`)
- [x] Suppression des objets sortis de l'écran ou détruits

### Dépôt
- [x] `requirements.txt`
- [x] `README.md` à jour
- [x] `.gitignore` complet
- [x] Nettoyage du dépôt (archives, caches, `.idea` retirés du suivi)
- [x] Commentaires de section dans les 16 fichiers Python
- [x] Rapport de conception (PDF) + diagrammes de classes
- [x] Phases préparatoires par élément dans `doc/PP/`

---

## À faire — répartition

Chacun travaille sur ses propres fichiers pour éviter les conflits de fusion.
**L** = Luka, **R** = Roméo. À confirmer entre vous avant de commencer.

### Priorité haute — exigences de l'énoncé

| Tâche | Qui | Fichiers touchés |
| --- | --- | --- |
| **Polymorphisme** : supprimer les `hasattr()` au profit d'un `update_tirs()` vide par défaut | L | `ennemi.py`, `ennemi_manager.py` |
| **Points de vie des ennemis** : attribut `resistance`, décrémenté à la collision | L | `ennemi.py`, `physique.py` |
| **Implémenter `EnnemiBoss`** (3 PV), aujourd'hui une classe vide | L | `ennemi.py`, `init.py` |
| **Barre de vie des ennemis** au-dessus de chaque ennemi blessé | R | `frontend/`, `ennemi.py` |

### Priorité moyenne — séparation logique / affichage

| Tâche | Qui | Fichiers touchés |
| --- | --- | --- |
| Sortir les `afficher()` des classes métier vers `frontend/` | R | `frontend/affichage.py`, `classes/` |
| `backend/jeu.py` ne doit plus importer `frontend.affichage` | R | `backend/jeu.py` |
| `Bullet.update()` : séparer déplacement et dessin | R | `classes/arme.py` |
| Sortir les sons de `backend/physique.py` | R | `physique.py`, `backend/jeu.py` |

### Priorité basse — matière du cours

| Tâche | Qui | Fichiers touchés |
| --- | --- | --- |
| `@property` pour la hitbox, calculée depuis `x` / `y` | L | `classes/entite.py` |
| Décorateur de cache pour le chargement des images | L | `backend/init.py` |
| Décorateur `@chronometre` pour mesurer les fonctions lentes | R | `backend/`, remplace `test_fps.py` |
| `@dataclass` pour la configuration | L | `config/config.py` |

### Menu et états

| Tâche | Qui | Fichiers touchés |
| --- | --- | --- |
| Classe `Game` avec états : menu, partie, game over | R | nouveau `backend/game.py`, `main.py` |
| Bouton « Jouer », rejouer après un game over | R | `frontend/` |
| Taille d'écran dynamique | L | `config/config.py` |

### Bonus — si le temps le permet

| Tâche | Qui |
| --- | --- |
| Bonus ramassables en jeu | L |
| Obstacles | R |
| Niveaux de difficulté | L |
| Sauvegarde des meilleurs scores | R |

### Règles de travail

- Un seul fichier modifié par personne à la fois : les conflits de fusion de la
  semaine dernière venaient de `main.py` et `init.py` édités des deux côtés.
- `git pull` avant de commencer, commit et push en fin de séance.
- Chacun commite **son propre** travail : l'historique git fait partie de la note.

---

## Répartition du travail déjà réalisé

### Luka Parmentier
- Fenêtre et affichage du joueur, déplacements
- Réorganisation en classes, en modules et en packages (`backend`, `frontend`, `classes`, `config`)
- Fichier d'initialisation, chargement unique des images
- Affichage et déplacement des ennemis, apparition en boucle
- Collisions balle / ennemi
- Classes `Partie`, `Sons`, `Fond`, `Score`, `BarreDeVie`, `EnnemiManager`
- Seconde arme : shurikens en courbe et changement d'arme
- Indépendance au framerate (`dt` / `REFERENCE_FRAME`)
- Documentation : rapport de conception, diagrammes, phases préparatoires, README
- Nettoyage du dépôt et commentaires de section

### Roméo (rizuka04)
- Tir et projectiles, centrage des deux balles, hitboxes indépendantes
- Game over et barre de santé
- Score dynamique (temps et ennemis détruits)
- Images du vaisseau selon l'inclinaison et les dégâts
- Bruitages et musique de fond
- `test_fps.py` pour mesurer les performances
- Rangement des assets et `asset_paths.py`
- Allègement de `main.py` et `init.py`, nouveaux types d'ennemis

---

## Utilisation de l'IA

Points sur lesquels l'IA a été sollicitée, à mentionner dans le compte rendu :

- Gestion de la taille d'une image avec Pygame
- Intégration de la vitesse du joueur selon le vaisseau choisi
- **Delta time** (`dt` / `REFERENCE_FRAME`) pour rendre les déplacements indépendants
  du nombre d'images par seconde
- Correction de bugs :
  - `enemyX = random.randrange(...)` sur deux lignes plutôt qu'en affectation multiple
  - récupération de la liste `bullets` de `Weapon` : utiliser l'instance, pas la classe
  - chute du framerate causée par le rechargement des images à chaque tour de boucle
- Résolution de conflits git et nettoyage des `__pycache__` suivis par erreur
- Découpage de `main()` : extraction des classes `Partie` et `Sons`
- Relecture d'architecture et identification des limites

---

## À retrouver pour le compte rendu

- [x] Phase prépa « structure et déroulement du jeu » → `doc/PP/structure_jeu.md`
- [x] Phases prépa collision et score → `doc/PP/`
- [x] Justifier le choix de l'héritage multiple pour `Avion` et `Extra` (rapport, point 3)
- [x] Justifier le découpage backend / frontend / classes / config (rapport, point 3)
