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

