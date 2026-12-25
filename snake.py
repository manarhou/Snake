import pygame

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







pygame.init()

screen = pygame.display.set_mode((600, 400))

pygame.draw.rect(screen, "red", (500, 500, 60, 20))

pygame.display.flip()

pygame.time.wait(5000)

pygame.quit()