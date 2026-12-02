PARTIE 2 DU PROJET -- LUCAS PARMENTIER | ROMEO CATALANO

-> Romeo
Modification 1 : Projectiles du "canon" rendus transpercants 

- Modification constructeur Bullet : ajout attributs "piercing" (bool) et "hit_enemies" (set)
- Dans arme.py, ajout du paramètre piercing avec 'self.type = "Canon"' pour que seul le canon ait cette fonction
- Dans handle_collisions, ajout des vérifications afin d'éliminer instantanément les enemis dans le chemin de la balle transpercante