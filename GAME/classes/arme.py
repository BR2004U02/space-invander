# =============================================================================
#  ARMES ET PROJECTILES
#  Une seule classe : Projectile (ce qui vole a l'ecran).
#  Il n'y a pas d'objet "arme" dans le jeu : c'est l'avion (joueur ou ennemi)
#  qui tire. Ce qui differe d'une arme a l'autre est decrit dans le dict ARMES,
#  et le tireur garde lui-meme : type_arme, bullets (liste), last_shot (ms).
# =============================================================================

import math
import pygame

from classes.entite import Entite
from config.config import (
    REFERENCE_FRAME, BULLET_SPEED, SHOOT_DELAY,
    SHURIKEN_AMPLITUDE, SHURIKEN_LONGUEUR, L_SCREEN, H_SCREEN
)

MARGE_COURBE = 200   # le shuriken peut sortir de l'ecran puis revenir


# =============================================================================
#  CARACTERISTIQUES DES ARMES
# =============================================================================
#   vitesse     : pixels par frame de reference
#   delai       : millisecondes entre deux tirs
#   trajectoire : "droite" (ligne) ou "sinus" (courbe du shuriken)
#   vise        : True -> le tir part vers le centre de la cible
#   hitbox      : agrandit (+) ou retrecit (-) la hitbox, en pixels
#   centrer     : centre l'image sur le point de tir
#   tirs        : un dict par projectile cree a chaque tir
#                 (dx : decalage horizontal, sens : -1 gauche / 1 droite)
ARMES = {
    # --- Joueur, arme 1 : deux balles droites, une sur chaque aile ---
    "double": {
        "vitesse": BULLET_SPEED, "delai": SHOOT_DELAY,
        "trajectoire": "droite", "vise": False, "hitbox": 0, "centrer": False,
        "tirs": [{"dx": -5}, {"dx": 55}],
    },
    # --- Joueur, arme 2 : deux shurikens qui se croisent ---
    "shuriken": {
        "vitesse": BULLET_SPEED, "delai": SHOOT_DELAY,
        "trajectoire": "sinus", "vise": False, "hitbox": 0, "centrer": True,
        "tirs": [{"dx": 45, "sens": -1}, {"dx": 45, "sens": 1}],
    },
    # --- Ennemi tireur : un tir lent vers le joueur, facile a esquiver ---
    "ennemi": {
        "vitesse": 4, "delai": 5000,
        "trajectoire": "droite", "vise": True, "hitbox": -17, "centrer": False,
        "tirs": [{"dx": 0}],
    },
}


# =============================================================================
#  PROJECTILE : une seule classe, pilotee par les stats de son arme
# =============================================================================
class Projectile(Entite):
    def __init__(self, image, x, y, stats, sens=1, cible=None):
        if stats["centrer"]:
            x -= image.get_width() // 2
        super().__init__(x, y, image)

        self.stats = stats
        self.sens = sens
        self.x_ligne = x              # position x sans la courbe
        self.y_depart = y
        self.taille = image.get_size()

        # Direction : vers la cible si l'arme vise, sinon tout droit vers le haut
        if cible:
            dx, dy = cible[0] - x, cible[1] - y
            d = math.hypot(dx, dy) or 1   # evite la division par zero
            self.dir_x, self.dir_y = dx / d, dy / d
        else:
            self.dir_x, self.dir_y = 0, -1

        r = stats["hitbox"]
        self.hitbox = self.hitbox.inflate(r, r)
        self._placer_hitbox()

    def update(self, dt):
        avance = self.stats["vitesse"] * (dt / REFERENCE_FRAME)
        self.x_ligne += self.dir_x * avance
        self.y += self.dir_y * avance
        self.x = self.x_ligne

        if self.stats["trajectoire"] == "sinus":
            distance = self.y_depart - self.y
            self.x += self.sens * SHURIKEN_AMPLITUDE * math.sin(distance / SHURIKEN_LONGUEUR)

        self._placer_hitbox()

    # --- Hitbox centree sur l'image (meme si elle est retrecie) ---
    def _placer_hitbox(self):
        self.hitbox.center = (self.x + self.taille[0] / 2, self.y + self.taille[1] / 2)

    def est_sorti(self):
        return (self.y < 0 or self.y > H_SCREEN
                or self.x < -MARGE_COURBE or self.x > L_SCREEN + MARGE_COURBE)


# =============================================================================
#  TIR : fonctions utilisees par le joueur et les ennemis tireurs
# =============================================================================

# --- Cree les projectiles de l'arme du tireur si le delai est ecoule ---
def tirer(tireur, image, x, y, cible=None):
    stats = ARMES[tireur.type_arme]
    maintenant = pygame.time.get_ticks()
    if maintenant - tireur.last_shot < stats["delai"]:
        return
    tireur.last_shot = maintenant

    point_vise = None
    if stats["vise"] and cible:
        point_vise = cible.hitbox.center

    for tir in stats["tirs"]:
        tireur.bullets.append(Projectile(
            image, x + tir["dx"], y, stats, tir.get("sens", 1), point_vise
        ))


# --- Fait avancer les projectiles et retire ceux qui sont sortis ---
def update_projectiles(bullets, dt):
    for bullet in bullets[:]:
        bullet.update(dt)
        if bullet.est_sorti():
            bullets.remove(bullet)


def afficher_projectiles(bullets, screen):
    for bullet in bullets:
        bullet.afficher(screen)
