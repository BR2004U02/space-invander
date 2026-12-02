# =============================================================================
#  PARTIE - etat et regles d'une partie en cours
#  Regroupe tous les objets du jeu et expose quatre etapes a la boucle :
#  changer_arme(), tirer(), update(), dessiner() et game_over().
# =============================================================================

import pygame
from classes.arme import tirer, update_projectiles, afficher_projectiles
from classes.fond import Fond
from classes.score import Score
from classes.barre_de_vie import BarreDeVie
from classes.ennemi_manager import EnnemiManager
from backend.init import init_player, init_ennemy, charger_images
from backend.physique import collision_bullets_ennemies, collision_ennemi_bas
from config.config import H_SCREEN, HINT_TEXT, HINT_FONT_SIZE, HINT_X, HINT_Y, WHITE
from frontend.affichage import game_over_screen

class Partie:
    """Regroupe tout l'état d'une partie en cours : fond, joueur, score, armes, ennemis."""


# =============================================================================
#  CREATION DE LA PARTIE
# =============================================================================

    def __init__(self, sons):

        self.enemy_images, self.bullet_images, self.enemy_bullet_images, self.shuriken_image = charger_images() # charger les images une seule fois

        # Fond défilant (deux copies qui se suivent)
        self.fond = Fond()

        # Sons
        self.sons = sons

        # Joueur
        self.joueur = init_player()

        # Invulnérabilité lors de dégâts
        self.temps_invulnerable = 0
        self.delai_invulnerabilite = 1000  # 1 seconde

        # Barre de vie
        self.barre_vie = BarreDeVie()

        # Score
        self.score = Score()

        # Armes du joueur : cle du dict ARMES -> image du projectile
        self.images_tirs = {
            "double": self.bullet_images,
            "shuriken": self.shuriken_image,
        }
        self.types_armes = list(self.images_tirs)   # ordre du changement d'arme
        self.index_arme = 0
        self.joueur.type_arme = self.types_armes[0]

        # Indication du changement d'arme (texte préparé une seule fois)
        self.indication = pygame.font.Font(None, HINT_FONT_SIZE).render(HINT_TEXT, True, WHITE)
        # Ennemis
        self.ennemi_manager = EnnemiManager(
        self.enemy_images,
        self.enemy_bullet_images
)
        self.ennemi_manager.ennemis.extend(
            init_ennemy(self.enemy_images, self.enemy_bullet_images, self.score.value)
        )
        
        

# =============================================================================
#  CHANGEMENT D'ARME (fleche du haut)
# =============================================================================

    # Passe a l'arme suivante de la liste. Les projectiles deja tires
    # continuent leur course : ils restent dans joueur.bullets.
    def changer_arme(self):
        self.index_arme = (self.index_arme + 1) % len(self.types_armes)
        self.joueur.type_arme = self.types_armes[self.index_arme]


# =============================================================================
#  TIR DU JOUEUR (barre espace)
# =============================================================================

    def tirer(self):
        tirer(
            self.joueur,
            self.images_tirs[self.joueur.type_arme],
            self.joueur.x + 30,
            self.joueur.y
        )
        
        

# =============================================================================
#  MISE A JOUR : tout ce qui bouge, a chaque image
# =============================================================================

    def update(self, dt):
        # Mise à jour du décor
        self.fond.update(dt)

        # Mise à jour du score
        self.score.update(dt)

        # Mise à jour des ennemis
        self.ennemi_manager.update(dt, self.joueur, self.score.value)

        # Mise à jour des projectiles du joueur
        update_projectiles(self.joueur.bullets, dt)

        # Invulnérabilité
        self.temps_invulnerable = max(
            0,
            self.temps_invulnerable - dt
        )

        # Gestion des collisions
        self.gerer_collisions()



# =============================================================================
#  AFFICHAGE : dessine dans l'ordre, du fond vers l'avant
# =============================================================================

    def dessiner(self, screen):
        # Décor
        self.fond.afficher(screen)

        # Joueur | invulnéraibilité (clignotement)
        if self.temps_invulnerable > 0:
            temps_ecoule = self.delai_invulnerabilite - self.temps_invulnerable

            if int(temps_ecoule / 100) % 2 == 0:
                image = self.joueur.image.copy()
                image.set_alpha(80)
                screen.blit(image, (self.joueur.x, self.joueur.y))
            else:
                self.joueur.afficher(screen)
        else:
            self.joueur.afficher(screen)

        # Ennemis
        self.ennemi_manager.afficher(screen)

        # Score
        self.score.afficher(screen)

        # Barre de vie
        self.barre_vie.afficher(screen)

        # Indication du changement d'arme
        screen.blit(self.indication, (HINT_X, HINT_Y))

        # Projectiles du joueur
        afficher_projectiles(self.joueur.bullets, screen)


# =============================================================================
#  COLLISIONS
# =============================================================================

    def gerer_collisions(self):
        # Collision entre les projectiles et les ennemis
        ennemis_detruits = collision_bullets_ennemies(
            self.joueur.bullets,
            self.ennemi_manager.ennemis,
            self.sons.explosion
        )

        self.score.ajouter_points(ennemis_detruits)

        # Collision entre les ennemis et le bas de l'écran
        perte_vies = collision_ennemi_bas(
            self.ennemi_manager.ennemis,
            H_SCREEN,
            self.sons.hit
        )

        if perte_vies > 0 and self.temps_invulnerable <= 0:
            self.barre_vie.perdre_vies(perte_vies)
            self.temps_invulnerable = self.delai_invulnerabilite

        # Collision entre les projectiles ennemis et le joueur
        if self.ennemi_manager.verifier_collisions(self.joueur):
            if self.temps_invulnerable <= 0:
                self.barre_vie.perdre_vies(1)
                self.sons.hit.play()
                self.temps_invulnerable = self.delai_invulnerabilite
                

# =============================================================================
#  FIN DE PARTIE
# =============================================================================

    # Retourne True quand les vies tombent a zero, pour sortir de la boucle.
    def game_over(self,screen,sons):
        if self.barre_vie.vies <= 0:
            sons.stopper_musique()
            sons.game_over.play()

            self.fond.afficher(screen)
            game_over_screen(screen, self.score.value)

            pygame.display.flip()
            pygame.time.wait(3000)

            running = False
            return True