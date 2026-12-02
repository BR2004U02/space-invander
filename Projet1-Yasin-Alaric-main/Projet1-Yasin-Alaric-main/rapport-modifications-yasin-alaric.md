# Rapport de modification — projet Yasin-Alaric

**Dossier concerné :** `Space-Invaders-Pygame-master\Projet1-Yasin-Alaric-main\Projet1-Yasin-Alaric-main`
**Origine du code :** dépôt GitHub `YasinGitO/Projet1-Yasin-Alaric` (15 commits, dernier le 25 novembre 2026)
**Date du rapport :** 2 décembre 2026

Ce rapport liste **toutes** les modifications apportées à ce dossier, y compris celles des sessions précédentes, pour que la part du code écrite par l'équipe Yasin-Alaric reste clairement identifiable.

---

## 1. Modification du jour : les PV lors du passage d'un ennemi

### Le problème

Dans `game.py`, méthode `handle_player_collisions`, un ennemi qui atteignait la hauteur du joueur terminait la partie immédiatement, sans toucher aux points de vie :

```python
            elif ennemi.get_y() + ennemi.image.get_height() >= player.get_y():
                self.game_over = True
```

Les 3 PV du joueur ne servaient donc que pour le contact direct avec un ennemi.

### Ce qui a été écrit

Dans `game.py`, quatre changements.

**a) Une constante d'équilibrage**, à côté des autres :

```python
INVULNERABILITY_DELAY = 1000 # durée d'invulnérabilité après un coup reçu (ms)
```

**b) Un attribut d'état** dans `Game.__init__`, à côté de `last_spawn` :

```python
        self.last_hit = -INVULNERABILITY_DELAY   # le tout premier coup compte
```

La valeur négative est importante : avec `0`, le joueur aurait été invulnérable pendant la première seconde de la partie, puisque `pygame.time.get_ticks()` vaut quelques dizaines de millisecondes au lancement.

**c) Une méthode `hit_player()`**, qui regroupe ce qui se passe quand le joueur encaisse :

```python
    def hit_player(self, player, ennemi):
        """
        Retire les dégâts de l'ennemi au joueur, puis fait disparaitre l'ennemi.
        Un seul coup est compté par tranche de INVULNERABILITY_DELAY millisecondes :
        sans cela, une rangée d'ennemis qui franchit la ligne au même instant
        retirerait toute la vie du joueur d'un seul coup.
        """
        self.ennemies.remove(ennemi)
        now = pygame.time.get_ticks()
        if now - self.last_hit >= INVULNERABILITY_DELAY:
            player.take_damage(ennemi.get_damage())
            self.last_hit = now
```

Le `self.ennemies.remove(ennemi)` est indispensable. Sans lui, l'ennemi reste sous la ligne et déclenche `take_damage` à chaque image, soit 60 dégâts par seconde : le joueur mourrait instantanément, exactement comme avant.

**d) `handle_player_collisions()` réécrite.** Les deux situations — contact direct et passage de la ligne — mènent maintenant au même traitement, ce qui supprime la duplication qui existait entre les deux branches :

```python
    def handle_player_collisions(self, player):
        """
        Vérifie les collisions entre le joueur et les ennemis.
        Un ennemi qui touche le joueur, ou qui atteint sa hauteur, lui retire ses
        dégâts et disparait. La partie s'arrête quand le joueur n'a plus de PV.
        """
        for ennemi in self.ennemies[:]:
            touche_le_joueur = ennemi.get_rect().colliderect(player.get_rect())
            atteint_le_bas = ennemi.get_y() + ennemi.image.get_height() >= player.get_y()
            if touche_le_joueur or atteint_le_bas:
                self.hit_player(player, ennemi)
        if not player.is_alive():
            self.game_over = True
```

Le `if not player.is_alive(): self.game_over = True` existait déjà : c'est lui qui termine la partie quand les PV tombent à zéro.

### Résultat mesuré

Le jeu a été lancé sans affichage, avec la même graine aléatoire, avant et après :

| | Avant | Après |
| --- | --- | --- |
| PV au fil de la partie | 3 (jamais entamés) | 3 → 2 → 1 → 0 |
| Fin de partie | au premier ennemi arrivé en bas, après 21 s | après 29 s, PV épuisés |

Le HUD affichait déjà les PV (`draw_hud`), il n'y a rien eu à changer de ce côté.

---

## 2. Tests unitaires adaptés

Deux tests de l'équipe décrivaient l'ancienne règle et échouaient après la modification. `tests/test_collision.py` a été mis à jour.

| Test | Avant | Après |
| --- | --- | --- |
| `test_ennemy_reaching_bottom_is_game_over` | attendait `game_over = True` | renommé `test_ennemy_reaching_bottom_hurts_player` : attend 2 PV, l'ennemi retiré, et la partie qui continue |
| `test_ennemy_touching_player_hurts_and_game_over` | deux coups d'affilée | une ligne ajoutée (`self.game.last_hit -= INVULNERABILITY_DELAY`) pour simuler la fin de l'invulnérabilité entre les deux coups |

Deux tests ont été ajoutés :

- `test_ennemy_touching_player_hurts_only_once_per_invulnerability` : deux ennemis au même instant ne coûtent qu'un seul PV.
- `test_player_dies_after_three_ennemies_reach_bottom` : trois passages espacés dans le temps terminent la partie.

La suite passe de 18 à 20 tests. **Résultat : 19 réussis, 1 échec** — `test_player_str`, qui échouait déjà dans le dépôt d'origine (voir la liste d'optimisations).

---

## 3. Correction liée à la manette

Le fichier `erreur_pygame.log`, écrit par le garde-fou posé le 30 novembre, a enregistré trois plantages le 30/11 entre 14h00 et 14h02. La vraie cause y est nommée :

```
cause   : KeyError : 0
  File "...\main.py", line 42, in lire_evenements
    evenements = pygame.event.get()
SystemError: <built-in function get> returned a result with an exception set
```

Un `KeyError: 0` à l'intérieur de `pygame.event.get()` correspond à un événement de périphérique de jeu dont l'identifiant (0, le premier périphérique) n'est pas dans la table interne de pygame, parce que le sous-système manette n'a jamais été initialisé. **Ton intuition était donc la bonne : c'est bien la manette.** Mon hypothèse du 30 novembre (une interruption par Ctrl+C) était fausse ; le journal l'a tranchée.

Une ligne ajoutée dans `Game._init_pygame` traite la cause :

```python
        pygame.init()
        # Manettes : sans cette ligne, un evenement de manette peut faire
        # echouer pygame.event.get() (KeyError sur l'identifiant du peripherique).
        pygame.joystick.init()
```

Je n'ai pas pu reproduire le plantage ici, faute de manette : à confirmer en jouant avec la manette branchée. Le garde-fou `lire_evenements()` de `main.py` reste en place par précaution ; si plus aucun plantage n'apparaît, il peut être retiré pour rendre `main.py` à son état d'origine.

---

## 4. Modifications antérieures

### Session du 27 novembre — faire tourner leur jeu depuis n'importe quel dossier

Leur code chargeait ses ressources par des chemins relatifs (`image/bullet.png`), ce qui oblige à lancer le jeu depuis son propre dossier. Lancé depuis la racine de ton dépôt, il plantait au chargement.

| Fichier | Modification |
| --- | --- |
| `ressources.py` | **fichier ajouté** : `BASE` (dossier du projet) et `chemin(*parties)` |
| `game.py` | `DEFAULT_BACKGROUND` et `LEVEL_MUSIC` passent par `chemin()` ; import ajouté |
| `bullet.py` | `image/bullet.png` → `chemin('image', 'bullet.png')` ; import ajouté |
| `ennemy.py` | `enemy.png` et `ufo.png` → `chemin(...)` ; import ajouté |
| `player.py` | l'image du vaisseau → `chemin(...)` ; import ajouté |
| `arme.py` | `sounds/laser.wav` → `chemin(...)` ; import ajouté |

Au total : 1 fichier ajouté, 6 chargements de ressources redirigés, 5 imports. Aucune logique de jeu touchée. `coordinate.py`, `entity.py`, `powerup.py` et le README n'ont jamais été modifiés.

### Session du 30 novembre — le `SystemError` au lancement

| Fichier | Modification |
| --- | --- |
| `main.py` | ajout de `JOURNAL`, `noter_erreur()` et `lire_evenements()` (environ 45 lignes) ; la boucle lit `lire_evenements(game)` au lieu de `pygame.event.get()` ; `main()` encadré par `try / except KeyboardInterrupt / finally: pygame.quit()` |
| `diagnostic.py` | fichier de sonde ajouté, **supprimé depuis** (son `.pyc` traîne encore) |
| `game.py` | deux tentatives de blocage d'événements, **annulées** : le fichier était revenu à son état d'origine |

### Aujourd'hui, 2 décembre

| Fichier | Modification |
| --- | --- |
| `game.py` | les PV (section 1) et `pygame.joystick.init()` (section 3) |
| `tests/test_collision.py` | 2 tests adaptés, 2 ajoutés (section 2) |

### Ce qui vient de toi, pas de moi

`player.py` contient un bloc de commentaires que tu as écrit (ta comparaison entre les deux projets, lignes 7 à 17). Il n'a pas été touché.

---

## 5. Fichiers à nettoyer

| Fichier | Pourquoi |
| --- | --- |
| `Projet1-Yasin-Alaric-main\ressources.py` (dossier **parent**) | copie créée par erreur au mauvais niveau, inutilisée |
| `erreur_pygame.log` | journal de diagnostic, maintenant lu |
| `tempCodeRunnerFile.py` | fichier temporaire de l'extension Code Runner (8 octets) |
| `__pycache__\diagnostic.cpython-310.pyc` | reste du fichier de sonde supprimé |
| `__pycache__\*.cpython-310.pyc` | compilés par un Python 3.10 lors du diagnostic ; ton projet tourne en 3.13 |

Par ailleurs, ce dossier (28 fichiers) est suivi par git dans ton dépôt `Brukzer/Space-invander` et déjà poussé. Si ton professeur clone ton dépôt, il y trouvera le code d'une autre équipe.

---

## 6. Optimisations détectées en cours de route

Dans leur code, par ordre d'importance. Rien de tout cela n'a été modifié.

### Défauts à corriger

1. **Un test échoue dans leur propre dépôt.** `test_player_str` attend `"Player 1"` alors que `__str__` renvoie une phrase complète (`Player Test at (370, 480) with 3 lives and score 0`). Échec présent avant toute intervention de ma part.
2. **Aucun delta-time.** Les déplacements sont en pixels par image : le jeu va plus vite sur une machine rapide. Une balle parcourt 50 pixels par image.
3. **Ressources relues du disque en cours de jeu.** `bullet.png` est rechargé à chaque tir, `enemy.png` à chaque apparition d'ennemi, `laser.wav` à chaque changement d'arme. Seule l'image du joueur passe par `convert_alpha()`. À charger une fois au démarrage et à passer aux objets.
4. **`Coordinate.__eq__` lève une exception** si on compare une coordonnée à autre chose. La convention Python est de renvoyer `NotImplemented`.
5. **`Game()` ouvre la fenêtre dans son constructeur.** Les tests doivent donc créer un écran pour instancier une partie. Séparer `Game` de `_init_pygame` rendrait les tests indépendants de l'affichage.

### Code mort

6. `LEVEL_MUSIC` et `sounds/background.wav` sont dans le dépôt mais la musique n'est jamais jouée. `sounds/explosion.wav` non plus — 5 Mo d'audio inutilisé.
7. Méthodes et attributs jamais appelés : `touch_ennemy()`, `set_background()`, `set_image()`, `str_score()`, `zone`, `level`.
8. Restes commentés du tutoriel d'origine en fin de `player.py` (`playerImg`, `playerX`, `playerY`).

### Structure

9. **Couplage circulaire.** `Player` et `Ennemy` gardent une référence vers `Game` uniquement pour lire la taille de l'écran. Passer la largeur et la hauteur à la construction suffirait et romprait le cycle.
10. **`Bullet` et `PowerUp` n'héritent pas de `Entity`** alors qu'ils ont une position, une image et un `draw`. Les faire hériter supprimerait du code répété.
11. **Nommage inégal.** `getX()` et `get_x()` coexistent ; français et anglais sont mêlés (`Ennemy`, `EnnemiTank`, `Arme`, `Bullet`).
12. **Nombres en dur.** `cooldown=100000000000` dans `Arme.__init__` (au lieu de `math.inf` ou `None`), le `64` de la largeur d'ennemi dans `spawn_ennemy`, le `75` du palier de descente dans `ennemy.py`, les positions `370` et `480` du joueur.
13. **Aucune relance après le game over.** La fenêtre reste figée : ni menu, ni touche pour rejouer.

### Ce qui est bien fait, et mérite d'être noté

14. Les points de vie portés par la classe mère `Entity` : un ennemi résistant ne coûte qu'une sous-classe de cinq lignes.
15. Les armes décrites par le dictionnaire `ARMES` et construites par `creer_arme()` : ajouter une arme ne coûte qu'une ligne.
16. 18 tests unitaires et une docstring sur chaque méthode.
