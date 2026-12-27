####### CODE IA #######
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"   # pas de vraie fenêtre pendant les tests

import pygame
import pytest
from snake import Snake, Food, Game, MovingEntity, WIDTH, HEIGHT


class FakeGame:
    """Faux jeu minimal pour tester Snake.update sans Pygame."""
    def __init__(self, snake, food):
        self.snake = snake
        self.food = food
        self.score = 0
        self.game_over = False
        self.won = False


@pytest.fixture(autouse=True)
def remise_a_zero():
    yield
    MovingEntity.set_cell_size(20)
    MovingEntity.set_speed(10)


@pytest.fixture
def jeu():
    g = Game()
    yield g
    pygame.quit()


def toutes_les_cases():
    return [(x, y) for x in range(0, WIDTH, 20) for y in range(0, HEIGHT, 20)]


def poster_touche(touche):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=touche))


# ---------- Mouvement et direction ----------

def test_mouvement_une_case_par_tick():
    snake = Snake(100, 100)
    game = FakeGame(snake, Food(300, 300))
    snake.update(game)
    assert snake.head() == (120, 100)
    assert len(snake.body()) == 1


def test_changement_de_direction():
    snake = Snake(100, 100)
    game = FakeGame(snake, Food(300, 300))
    assert snake.set_direction(0, 20) is True
    snake.update(game)
    assert snake.head() == (100, 120)


def test_direction_invalide():
    snake = Snake(100, 100)
    for dx, dy in [(20, 20), (0, 0), (40, 0)]:
        with pytest.raises(ValueError):
            snake.set_direction(dx, dy)


def test_demi_tour_refuse_si_plusieurs_segments():
    snake = Snake(100, 100)
    game = FakeGame(snake, Food(300, 300))
    snake.grow(1)
    snake.update(game)                      # longueur 2
    assert len(snake.body()) == 2
    assert snake.set_direction(-20, 0) is False
    snake.update(game)
    assert snake.head() == (140, 100)       # a continué vers la droite


def test_demi_tour_accepte_si_un_seul_segment():
    snake = Snake(100, 100)
    assert snake.set_direction(-20, 0) is True


# ---------- Nourriture ----------

def test_nourriture_mangee():
    snake = Snake(100, 100)
    food = Food(120, 100)
    game = FakeGame(snake, food)
    snake.update(game)
    assert game.score == 1
    assert len(snake.body()) == 2
    assert snake.head() == (120, 100)
    assert food.pos() not in snake.body()


def test_nourriture_toujours_hors_du_corps():
    food = Food(0, 0)
    occupe = [(x, 100) for x in range(0, WIDTH, 20)]   # une rangée entière
    for _ in range(200):
        assert food.respawn(occupe) is True
        assert food.pos() not in occupe


def test_grille_pleine_sans_boucle_infinie():
    food = Food(0, 0)
    assert food.respawn(toutes_les_cases()) is False
    assert food.pos() == (None, None)


def test_victoire_quand_la_grille_est_remplie():
    # Serpent en zigzag qui occupe toutes les cases sauf une, devant sa tête.
    cases = []
    for ligne, y in enumerate(range(0, HEIGHT, 20)):
        xs = list(range(0, WIDTH, 20))
        if ligne % 2 == 0:
            xs.reverse()
        cases += [(x, y) for x in xs]
    snake = Snake(0, 0)
    snake._body = list(reversed(cases[:-1]))   # la tête est cases[-2]
    food = Food(*cases[-1])
    game = FakeGame(snake, food)
    snake.update(game)
    assert game.won is True
    assert game.game_over is True
    assert food.pos() == (None, None)


# ---------- Collisions ----------

@pytest.mark.parametrize("x, y, dx, dy", [
    (WIDTH - 20, 100, 20, 0),    # mur de droite
    (0, 100, -20, 0),            # mur de gauche
    (100, 0, 0, -20),            # mur du haut
    (100, HEIGHT - 20, 0, 20),   # mur du bas
])
def test_collision_mur(x, y, dx, dy):
    snake = Snake(x, y)
    game = FakeGame(snake, Food(300, 300))
    snake.set_direction(dx, dy)
    snake.update(game)
    assert game.game_over is True
    assert snake.body() == ((x, y),)        # corps resté valide


def test_collision_corps():
    snake = Snake(100, 100)
    snake._body = [(100, 100), (120, 100), (120, 120), (100, 120), (80, 120)]
    game = FakeGame(snake, Food(300, 300))
    snake.set_direction(0, 20)               # la tête va sur (100, 120)
    snake.update(game)
    assert game.game_over is True
    assert len(snake.body()) == 5            # corps inchangé


def test_la_case_de_la_queue_est_libre():
    snake = Snake(100, 100)
    snake._body = [(100, 100), (120, 100), (120, 120), (100, 120)]
    game = FakeGame(snake, Food(300, 300))
    snake.set_direction(0, 20)               # la tête va sur la case de la queue
    snake.update(game)
    assert game.game_over is False
    assert snake.head() == (100, 120)


# ---------- Réglages ----------

@pytest.mark.parametrize("valeur", [30, 3, 60, 20.5, "20"])
def test_taille_de_case_refusee(valeur):
    with pytest.raises(ValueError):
        MovingEntity.set_cell_size(valeur)


@pytest.mark.parametrize("valeur", [0, 31, 10.5, "10"])
def test_vitesse_refusee(valeur):
    with pytest.raises(ValueError):
        MovingEntity.set_speed(valeur)


def test_reglages_valides():
    MovingEntity.set_cell_size(25)
    MovingEntity.set_speed(15)
    assert MovingEntity.CELL_SIZE == 25
    assert MovingEntity.DEFAULT_SPEED == 15


# ---------- Game : GAME OVER, rejouer, fermeture ----------

def test_etat_stable_apres_game_over(jeu):
    jeu.snake._body = [(WIDTH - 20, 100)]
    jeu.update()
    assert jeu.game_over is True
    corps, score = jeu.snake.body(), jeu.score
    for _ in range(5):
        jeu.update()
    assert jeu.snake.body() == corps
    assert jeu.score == score


def test_fleches_ignorees_apres_game_over(jeu):
    jeu.game_over = True
    avant = (jeu.snake._dx, jeu.snake._dy)
    poster_touche(pygame.K_UP)
    jeu.handle_events()
    assert (jeu.snake._dx, jeu.snake._dy) == avant


def test_rejouer_avec_r(jeu):
    jeu.score = 5
    jeu.game_over = True
    poster_touche(pygame.K_r)
    jeu.handle_events()
    assert jeu.score == 0
    assert jeu.game_over is False
    assert len(jeu.snake.body()) == 1


def test_echap_quitte(jeu):
    poster_touche(pygame.K_ESCAPE)
    jeu.handle_events()
    assert jeu.running is False


def test_fermeture_propre_de_la_fenetre():
    g = Game()
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    g.run()
    assert pygame.get_init() is False