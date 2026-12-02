# =============================================================================
#  ENNEMIS - une seule classe, les types sont decrits dans un dictionnaire
#  Le dictionnaire ne contient que des VALEURS (vitesse, tire ou non) :
#  le comportement (deplacement, tir) reste ecrit dans la classe Ennemi.
# =============================================================================

from classes.entite import Entite
from classes.arme import tirer, update_projectiles, afficher_projectiles
from config.config import REFERENCE_FRAME

# =============================================================================
#  LES DIFFERENTS TYPES D'ENNEMIS
# =============================================================================

# Ajouter un ennemi = ajouter une ligne (et son image dans backend/init.py).
#   vitesse : vitesse horizontale
#   tire    : True -> tire vers le joueur (arme "ennemi" de classes/arme.py)
TYPES_ENNEMIS = {
    "classique": {"vitesse": 5, "tire": False},
    "rapide":    {"vitesse": 9, "tire": False},
    "tireur":    {"vitesse": 2, "tire": True},
    # "boss":    {"vitesse": 3, "tire": False},   # A IMPLEMENTER
}


# =============================================================================
#  CLASSE ENNEMI
# =============================================================================

class Ennemi(Entite):
    def __init__(self, type_ennemi, x, y, limite_gauche, limite_droite, limite_bas,
                 enemyImg, dh, dv, bullet_image=None):
        Entite.__init__(self, x, y, enemyImg)

        # --- Caracteristiques du type, lues dans le dictionnaire ---
        stats = TYPES_ENNEMIS[type_ennemi]
        self.type = type_ennemi
        self.speed = stats["vitesse"]
        self.tire = stats["tire"]

        # --- Deplacement ---
        self.speed_down = 1
        self.limite_gauche = limite_gauche
        self.limite_droite = limite_droite
        self.limite_bas = limite_bas
        self.dh = dh
        self.dv = dv

        # --- Tir : memes attributs que le joueur (voir classes/arme.py) ---
        # Liste vide pour les ennemis qui ne tirent pas.
        self.type_arme = "ennemi"
        self.bullet_image = bullet_image
        self.bullets = []
        self.last_shot = 0

    # --- Appele a chaque image : deplacement, tir, projectiles ---
    def update(self, dt, joueur):
        self.move(dt)
        if self.tire:
            self.capacite_tir(joueur)
        update_projectiles(self.bullets, dt)

    # --- Va-et-vient horizontal + descente progressive ---
    def move(self, dt):
        # G / D
        self.x += self.speed * self.dh * (dt / REFERENCE_FRAME)

        if self.x >= self.limite_droite:
            self.dh = -1
        if self.x <= self.limite_gauche:
            self.dh = 1

        # B / H
        self.y += self.speed_down * self.dv * (dt / REFERENCE_FRAME)

        if self.y >= self.limite_bas:
            self.dv = 0

        # Hitbox
        self.hitbox.x = self.x
        self.hitbox.y = self.y

    # --- Dessine l'ennemi et ses projectiles ---
    def afficher(self, screen):
        super().afficher(screen)
        afficher_projectiles(self.bullets, screen)

    # =========================================================================
    #  CAPACITES SPECIALES
    # =========================================================================

    # --- Tire depuis le bas de l'ennemi, vers le joueur ---
    def capacite_tir(self, joueur):
        tirer(
            self, self.bullet_image,
            self.x + self.hitbox.width // 2,
            self.y + self.hitbox.height,
            joueur
        )


