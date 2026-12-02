# Rapport — Refactorisation des armes et projectiles

Date : 2 décembre 2026
Dossier : `GAME/`
Fichier non modifié : `classes/arme_ancienne.py` (conservé tel quel comme référence)

---

## 1. Pourquoi ce changement

L'ancien `classes/arme.py` contenait **7 classes** pour une seule idée : « un avion tire des projectiles ».

| Ancien | Rôle |
|---|---|
| `Projectile` | balle qui monte tout droit |
| `Shuriken(Projectile)` | même montée + courbe sinus |
| `ProjectileEnnemi(Projectile)` | balle dirigée vers le joueur |
| `Arme` | cadence + liste des projectiles |
| `Weapon(Arme)` | crée 2 balles |
| `WeaponShuriken(Weapon)` | crée 2 shurikens |
| `EnemyWeapon(Arme)` | crée 1 balle ennemie |

Problèmes :

- Les 3 classes de projectiles ne diffèrent que par **des valeurs** (vitesse, trajectoire, hitbox, direction), pas par du comportement nouveau.
- Les 3 classes d'armes ne diffèrent que par **le nombre et la position** des projectiles créés.
- Il n'y a **pas d'objet « arme » dans le jeu** : rien n'est affiché, c'est l'avion qui tire. La classe `Arme` n'était qu'un conteneur pour 2 variables (`last_shot`, `bullets`).
- Ajouter une arme demandait d'écrire une nouvelle classe de projectile **et** une nouvelle classe d'arme.

## 2. Nouvelle organisation

```
ARMES (dict)          -> décrit chaque arme avec des valeurs
Projectile (1 classe) -> un tir à l'écran, piloté par les valeurs de son arme
tirer()               -> fonction : crée les projectiles si le délai est écoulé
update_projectiles()  -> fonction : fait avancer et supprime ceux qui sortent
afficher_projectiles()-> fonction : dessine
```

Le **tireur** (joueur ou ennemi tireur) garde lui-même 3 attributs :

| Attribut | Rôle |
|---|---|
| `type_arme` | clé du dict `ARMES` (`"double"`, `"shuriken"`, `"ennemi"`) |
| `bullets` | liste de ses projectiles en vol |
| `last_shot` | moment du dernier tir (ms) |

### Le dict `ARMES`

| Clé | Signification |
|---|---|
| `vitesse` | pixels par frame de référence |
| `delai` | ms entre deux tirs |
| `trajectoire` | `"droite"` ou `"sinus"` |
| `vise` | `True` : part vers le centre de la cible |
| `hitbox` | agrandit (+) ou rétrécit (−) la hitbox |
| `centrer` | centre l'image sur le point de tir |
| `tirs` | un dict par projectile créé : `dx` (décalage), `sens` (−1 / 1) |

Valeurs reprises **à l'identique** de l'ancien code :

| Arme | Vitesse | Délai | Trajectoire | Tirs |
|---|---|---|---|---|
| `double` | 10 | 600 ms | droite | dx −5 et +55 |
| `shuriken` | 10 | 600 ms | sinus, centré | dx +45, sens −1 et +1 |
| `ennemi` | 4 | 5000 ms | droite, vise le joueur, hitbox −17 | dx 0 |

**Ajouter une arme = ajouter une entrée dans `ARMES`** (et son image dans `Partie.images_tirs` si c'est une arme du joueur). Aucune classe à écrire.

## 3. Fichiers modifiés

### `classes/arme.py` — réécrit

- 7 classes → **1 classe** `Projectile` + 3 fonctions + le dict `ARMES`.
- `Projectile.update()` gère les deux trajectoires :
  - avance selon une direction (`dir_x`, `dir_y`) : `(0, -1)` pour le joueur, vecteur vers la cible pour l'ennemi ;
  - si `trajectoire == "sinus"`, ajoute le décalage du shuriken à la position x.
- `tirer(tireur, image, x, y, cible=None)` remplace `Arme.tirer`, `shoot_continuous` et `shoot`.

### `classes/player.py`

- `Avion.__init__` : ajout de `type_arme = "double"`, `bullets = []`, `last_shot = 0`.

### `classes/ennemi.py`

- Import : `EnemyWeapon` → `tirer, update_projectiles, afficher_projectiles`.
- `EnnemiTireur` : `self.weapon = EnemyWeapon(...)` remplacé par `type_arme = "ennemi"`, `bullet_image`, `bullets`, `last_shot`.
- `update_tirs()` et `afficher()` appellent les fonctions au lieu des méthodes de `weapon`.

### `classes/ennemi_manager.py`

- `verifier_collisions()` : `ennemi.weapon.bullets` → `ennemi.bullets` (test `hasattr(ennemi, "bullets")`).

### `backend/jeu.py` (classe `Partie`)

- Import double `Weapon` / `Weapon, WeaponShuriken` remplacé par un seul import des fonctions.
- `self.armes` (liste d'objets) remplacé par :
  - `self.images_tirs = {"double": ..., "shuriken": ...}` (image de chaque arme du joueur) ;
  - `self.types_armes` (ordre du changement d'arme).
- `changer_arme()` change simplement `joueur.type_arme`.
- **Nouvelle méthode `tirer()`** : fait tirer le joueur avec l'image de son arme actuelle.
- `update()`, `dessiner()`, `gerer_collisions()` : une seule liste `joueur.bullets` au lieu d'une boucle sur toutes les armes.
- Suppression de la ligne `self.game_over_screen = game_over_screen` dans `changer_arme()` : elle n'avait rien à faire là et n'était utilisée nulle part.

### `main.py`

- `partie.weapons.shoot_continuous(partie.joueur.x + 30, partie.joueur.y)` → `partie.tirer()`.
  `main.py` n'a plus besoin de connaître les armes.

## 4. Changements de comportement

| Changement | Effet en jeu |
|---|---|
| **Hitbox centrée sur l'image** | Avant, la hitbox rétrécie de la balle ennemie était placée par son coin haut-gauche : elle était décalée vers le haut-gauche de l'image. Elle est maintenant au centre de l'image : on est touché là où la balle est affichée. |
| **Cadence partagée entre les armes du joueur** | Avant, chaque arme avait son propre `last_shot` : changer d'arme permettait de retirer immédiatement. Maintenant le délai de 600 ms s'applique peu importe l'arme. |
| Projectiles déjà tirés | Inchangé : ils continuent leur course après un changement d'arme (ils restent dans `joueur.bullets`). |
| Point visé par l'ennemi | Inchangé : `cible.hitbox.center` donne le même point que l'ancien calcul (`x + largeur/2`, `y + hauteur/2`). |

## 5. Vérification

Test automatique sans fenêtre (pygame en mode `dummy`), avec les vraies images et les vrais sons :

- tir de l'arme `double` : 2 projectiles, délai de 600 ms respecté ;
- changement d'arme `double` → `shuriken` → `double` ;
- les 2 shurikens partent chacun de leur côté (courbe sinus) ;
- l'ennemi tireur crée 1 projectile dirigé vers le joueur, hitbox réduite (3 × 13 pour une image 20 × 30) ;
- collision balle ennemie → joueur détectée ;
- collision balle du joueur → ennemi : l'ennemi est détruit ;
- 600 images de jeu enchaînées sans erreur.

À tester à la main : le ressenti en jeu (courbe des shurikens, esquive des tirs ennemis).

## 6. À mettre à jour ensuite

- `doc/PP/element/arme.md` décrit encore l'ancienne organisation (`Bullet`, `Weapon`, `WeaponShuriken`, état `ready`/`fire`). La partie « Application » est à réécrire avec le dict `ARMES` et la classe `Projectile` unique.
