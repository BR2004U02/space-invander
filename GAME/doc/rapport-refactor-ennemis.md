# Rapport — Refactorisation des ennemis

Date : 2 décembre 2026
Dossier : `GAME/`
Fichiers modifiés : `classes/ennemi.py`, `backend/init.py`, `classes/ennemi_manager.py`

---

## 1. Pourquoi ce changement

L'ancien `classes/ennemi.py` contenait **6 classes** pour décrire des ennemis qui ne diffèrent presque que par leur vitesse.

| Ancien | Rôle |
|---|---|
| `Ennemi` | déplacement seul ; ne pouvait pas vivre sans `Entite` (il utilisait `self.hitbox`) |
| `Extra(Ennemi, Entite)` | recollait déplacement et affichage par héritage multiple |
| `EnnemiClassique(Extra)` | vide (`pass`) |
| `EnnemiRapide(Extra)` | changeait seulement `speed = 9` |
| `EnnemiTireur(Extra)` | `speed = 2` + tir vers le joueur |
| `EnnemiBoss(Extra)` | vide, à implémenter |

Problèmes :

- `Extra` n'existait que pour réunir deux classes qui n'en formaient qu'une.
- Trois sous-classes sur quatre ne changeaient **qu'une valeur**, voire rien.
- Le tireur demandait un cas particulier à la création (`if type_ennemi == "tireur"` dans `init.py`).
- `ennemi_manager.py` devait tester le type des ennemis avec deux `hasattr()` pour savoir lesquels tiraient.

## 2. Nouvelle organisation

```
TYPES_ENNEMIS (dict) -> décrit chaque type par des VALEURS : vitesse, tire ou non
Ennemi (1 classe)    -> déplacement, affichage, tir : le comportement est écrit une seule fois
capacite_tir()       -> méthode de la classe, appelée seulement si le type tire
```

Le principe est le même que pour les armes : **le dictionnaire ne contient que des valeurs**, jamais de code. Le comportement reste dans la classe.

### Le dict `TYPES_ENNEMIS` — `classes/ennemi.py`, lignes 18 à 23

```python
TYPES_ENNEMIS = {
    "classique": {"vitesse": 5, "tire": False},
    "rapide":    {"vitesse": 9, "tire": False},
    "tireur":    {"vitesse": 2, "tire": True},
    # "boss":    {"vitesse": 3, "tire": False},   # A IMPLEMENTER
}
```

| Clé | Signification |
|---|---|
| `vitesse` | vitesse horizontale, en pixels par frame de référence |
| `tire` | `True` : l'ennemi tire vers le joueur avec l'arme `"ennemi"` de `classes/arme.py` |

Les vitesses sont reprises **à l'identique** de l'ancien code (5, 9, 2).

### La capacité spéciale

`update()` (lignes 57 à 61) déplace l'ennemi, le fait tirer si son type le prévoit, puis fait avancer ses projectiles :

```python
    def update(self, dt, joueur):
        self.move(dt)
        if self.tire:
            self.capacite_tir(joueur)
        update_projectiles(self.bullets, dt)
```

`capacite_tir()` (lignes 93 à 99) reprend l'ancien `EnnemiTireur.update_tirs()` : elle appelle `tirer()` depuis le bas de l'ennemi, vers le joueur. La mise à jour des projectiles en est sortie et se fait dans `update()` pour **tous** les ennemis.

## 3. Fichiers modifiés

### `classes/ennemi.py` — réécrit (124 → 100 lignes)

- Le dict `TYPES_ENNEMIS` est placé en tête de fichier (lignes 18 à 23), avant la classe qui le lit.
- Une seule classe `Ennemi(Entite)` (ligne 30) : plus d'héritage multiple, plus de `Extra`.
- Le constructeur (lignes 31 à 54) reçoit le **nom du type** en premier argument et lit `vitesse` et `tire` dans `TYPES_ENNEMIS` (lignes 36 à 39).
- **Tous** les ennemis ont désormais `type_arme`, `bullet_image`, `bullets` et `last_shot` (lignes 51 à 54). Pour ceux qui ne tirent pas, `bullets` reste une liste vide.
- `move()` (lignes 64 à 81) est inchangée.
- `afficher()` (lignes 84 à 86) dessine l'ennemi et ses projectiles, pour tous les types.

### `backend/init.py`

- Ligne 9 : `from classes.ennemi import Extra, EnnemiClassique, EnnemiRapide, EnnemiTireur` → `from classes.ennemi import Ennemi`.
- Lignes 122 à 129 : le dict `classes_ennemis` et le `if / else` du tireur (anciennement lignes 122 à 145) sont remplacés par **un seul appel** :

```python
    ennemi = Ennemi(
        type_ennemi, x, y,
        limite_gauche, limite_droite, limite_bas,
        enemy_images[type_ennemi],
        direction, vitesse_descente,
        enemy_bullet_image
    )
```

### `classes/ennemi_manager.py`

- Ligne 35 : `ennemi.move(dt)` + `if hasattr(ennemi, "update_tirs")` → `ennemi.update(dt, joueur)` pour tous les ennemis.
- Ligne 45 : le `if hasattr(ennemi, "bullets")` disparaît ; la boucle parcourt directement `ennemi.bullets`.

Les deux `hasattr()` sont supprimés : c'était un test de type déguisé.

## 4. Changements de comportement

Aucun. Mêmes vitesses, même descente, même cadence et même visée du tireur, mêmes probabilités d'apparition selon le score (inchangées dans `init_ennemy`).

## 5. Vérification

Jeu lancé sans affichage, 5000 images, score forcé au-delà de 5000 pour débloquer tous les types :

- les trois types apparaissent (`classique`, `rapide`, `tireur`) ;
- les tireurs tirent vers le joueur ;
- les collisions entre projectiles ennemis et joueur fonctionnent ;
- plus aucune référence à `Extra`, `EnnemiClassique`, `EnnemiRapide`, `EnnemiTireur`, `update_tirs` ou `hasattr` dans le projet.

## 6. Ajouter un ennemi

1. Une ligne dans `TYPES_ENNEMIS`.
2. Son image dans `charger_images()` (`backend/init.py`), sous **la même clé**.
3. Son nom dans les tirages de `init_ennemy()` pour qu'il apparaisse.
4. S'il a un comportement nouveau : une méthode `capacite_xxx()` dans `Ennemi`, une clé booléenne dans le dict (comme `tire`), et son appel dans `update()`.

## 7. Mis à jour en même temps

- `doc/rapport-conception.md` : section 3 (choix des classes) et sections 4.1, 4.2 et 4.4 (extensibilité), diagrammes `heritage.png` et `composition.png`.

## 8. Reste à faire

- `doc/PP/element/ennemi.md` décrit encore l'ancienne hiérarchie.
- Le boss : il faudra ajouter une clé `pv` au dict et la gérer dans `collision_bullets_ennemies()` (`backend/physique.py`), qui détruit aujourd'hui tout ennemi au premier tir.
