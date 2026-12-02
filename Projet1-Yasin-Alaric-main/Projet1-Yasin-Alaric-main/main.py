import sys
import time
import traceback

import pygame
from game import Game
from player import Player
from ressources import chemin

FPS = 60
JOURNAL = chemin("erreur_pygame.log")   # la vraie cause d'un plantage y est ecrite


def noter_erreur(erreur, cause):
    """Ecrit dans JOURNAL la vraie cause d'une erreur interne de pygame."""
    lignes = [
        "date    : " + time.strftime("%Y-%m-%d %H:%M:%S"),
        "python  : " + sys.version.split()[0],
        "pygame  : " + pygame.version.ver + " / SDL " + ".".join(map(str, pygame.version.SDL)),
        "video   : " + str(pygame.display.get_driver()),
        "cause   : " + type(cause).__name__ + " : " + str(cause),
        "",
        "".join(traceback.format_exception(type(erreur), erreur, erreur.__traceback__)),
    ]
    with open(JOURNAL, "a", encoding="utf-8") as fichier:
        fichier.write("\n".join(lignes) + "\n" + "-" * 70 + "\n")
    print("Erreur interne de pygame :", type(cause).__name__, ":", cause)
    print("Detail ecrit dans", JOURNAL)


def lire_evenements(game):
    """pygame.event.get(), sans qu'une erreur interne de pygame arrete le jeu.

    Sous Windows, pygame.event.get() peut lever
        SystemError: <built-in function get> returned a result with an exception set
    Ce message cache la vraie cause, rangee dans __cause__ :
      - KeyboardInterrupt : le programme a ete interrompu (Ctrl+C dans le terminal,
        ou relance alors que le jeu tournait encore) -> on quitte proprement ;
      - autre chose : on l'ecrit dans erreur_pygame.log et le jeu continue.
    """
    try:
        evenements = pygame.event.get()
    except SystemError as erreur:
        cause = erreur.__cause__ or erreur.__context__
        if isinstance(cause, KeyboardInterrupt):
            game.running = False
            return []
        game.echecs_evenements = getattr(game, "echecs_evenements", 0) + 1
        if game.echecs_evenements == 1:
            noter_erreur(erreur, cause)
        if game.echecs_evenements > 300:      # 5 secondes d'echecs d'affilee : on abandonne
            raise
        return []
    game.echecs_evenements = 0
    return evenements

def main():
    game = Game()
    joueur = Player(game, "Alaric")
    game.players.append(joueur)
    game.spawn_ennemy()
    clock = pygame.time.Clock()
    while game.running:
        game.screen.fill((0, 0, 0))
        game.screen.blit(game.background, (0, 0))

        for event in lire_evenements(game):
            if event.type == pygame.QUIT:
                game.running = False

        if not game.game_over:
            joueur.handle_input()
            joueur.update()

            game.update_spawn()
            for ennemi in game.ennemies:
                ennemi.update()
            game.handle_collisions(joueur)
            game.handle_powerups(joueur)
            game.handle_player_collisions(joueur)

        joueur.draw(game.screen)
        for ennemi in game.ennemies:
            ennemi.draw(game.screen)
        for powerup in game.powerups:
            powerup.draw(game.screen)
        game.draw_hud(joueur)

        if game.game_over:
            game.draw_game_over()
        pygame.display.flip()

        clock.tick(FPS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass                # Ctrl+C dans le terminal : arret voulu, pas une erreur
    finally:
        pygame.quit()