import pygame
WIDTH = 600
HEIGHT = 400

class Entity:
    def update(self,game):
        pass
    def draw(self,screen):
        pass
    
class MovingEntity(Entity):
    CELL_SIZE = 20
    DEFAULT_SPEED = 10

    def __init__(self):
        self._dx = self.CELL_SIZE
        self._dy = 0
    @classmethod
    def set_cell_size(cls, size):
        if not isinstance(size, int):
            raise ValueError("le Size,doit etre entier !")
    def set_speed(cls, speed):
        pass
    
    def set_direction(cls, dx,dy):
        pass

class Snake(MovingEntity):
    def __init__(self, x, y):
        super().__init__()
        self._body = [(x, y)]
        self._grow_pending = 0
                







pygame.init()

screen = pygame.display.set_mode((600, 400))

pygame.draw.rect(screen, "red", (500, 500, 60, 20))

pygame.display.flip()

pygame.time.wait(5000)

pygame.quit()