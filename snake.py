import pygame
import random 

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
            raise ValueError("la taille doit etre entier !")
        if size > 50 or size < 5:
            raise ValueError("la taille doit etre entre 5 et 50")
        if WIDTH%size != 0 or HEIGHT%size != 0:
            raise ValueError("La taille doit diviser la longueur et la largeur de la fenetre de jeu")
        else :
            cls.CELL_SIZE = size
    @classmethod
    def set_speed(cls, speed):
        if not isinstance(speed, int):
            raise ValueError("la vitesse doit etre entier !")
        if speed > 30 or speed < 1:
            raise ValueError("la vitesse doit etre entre 1 et 30")
        else :
            cls.DEFAULT_SPEED = speed
    def set_direction(self,dx,dy):
        directions = [(0,-self.CELL_SIZE),(-self.CELL_SIZE,0),(0,self.CELL_SIZE),(self.CELL_SIZE,0)]
        if (dx,dy) not in directions :
            raise ValueError("Direction interdit")
        else :
            self._dx = dx
            self._dy = dy

class Snake(MovingEntity):
    def __init__(self, x, y):
        super().__init__()
        self._body = [(x, y)]
        self._grow_pending = 0
    def head(self):
        return self._body[0]
    def body(self):
        return tuple(self._body)
    def grow(self, n=1):
        self._grow_pending += n
    ####### CODE IA #######
    def set_direction(self, dx, dy):
        if len(self._body) > 1 and (dx, dy) == (-self._dx, -self._dy):
            return False
        super().set_direction(dx, dy)
        return True
    ##############
    def update(self, game):
        x, y = self.head()
        new_head = (x+self._dx,y+self._dy)
        ####### CODE IA #######
        ate = new_head == game.food.pos()
        if ate:
            self.grow(1)
        ##############
        if new_head[0] < 0 or new_head[0] >= WIDTH or new_head[1]<0 or new_head[1] >= HEIGHT:
            game.game_over = True
            return
        if self._grow_pending > 0 :
            if (new_head[0], new_head[1]) in self._body:
                game.game_over = True
                return
        else :
            if (new_head[0], new_head[1]) in self._body[:-1]:
                            game.game_over = True
                            return
        self._body.insert(0, new_head)
        if self._grow_pending > 0:
            self._grow_pending -= 1
        else :
            self._body.pop()
        ####### CODE IA #######
        if ate:
            game.score += 1
            if not game.food.respawn(self._body):
                game.won = True
                game.game_over = True
        ##############
    def draw(self, screen):
        for x, y in self.body() :
            pygame.draw.rect(screen, "red", (x,y , self.CELL_SIZE, self.CELL_SIZE))
class Food(Entity):
    def __init__(self, x, y):
        self.x = x
        self.y = y 
        
    def pos(self):
        return (self.x, self.y)
    ####### CODE IA #######
    def respawn(self, occupied):
        cell = MovingEntity.CELL_SIZE
        free_cells = []
        for x in range(0, WIDTH, cell):
            for y in range(0, HEIGHT, cell):
                if (x, y) not in occupied:
                    free_cells.append((x, y))

        if not free_cells:          # grille pleine
            self.x = None
            self.y = None
            return False

        self.x, self.y = random.choice(free_cells)
        return True
    ##########################
    
    def draw(self,screen):
        if self.x is not None and self.y is not None :
            pygame.draw.rect(screen, "green", (self.x, self.y , MovingEntity.CELL_SIZE, MovingEntity.CELL_SIZE))

class Game:
    def __init__(self):    
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.score = 0
        self.snake = Snake(300,200)
        self.food = Food(100, 100)
        self.running = True
        self.entities = [self.food, self.snake]
        self.game_over = False
        self.won = False
        self.food.respawn(self.snake.body())
    ####### CODE IA #######
    def handle_events(self):
        turned = False                      # un seul virage par itération
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

                elif self.game_over and event.key == pygame.K_r:
                    self.reset()

                elif not turned and not self.game_over:
                    cell = MovingEntity.CELL_SIZE
                    if event.key == pygame.K_UP:
                        turned = self.snake.set_direction(0, -cell)
                    elif event.key == pygame.K_DOWN:
                        turned = self.snake.set_direction(0, cell)
                    elif event.key == pygame.K_LEFT:
                        turned = self.snake.set_direction(-cell, 0)
                    elif event.key == pygame.K_RIGHT:
                        turned = self.snake.set_direction(cell, 0)
    def update(self):
        if not self.game_over:
            for e in self.entities:
                e.update(self)

    def draw(self):
        self.screen.fill("black")
        for e in self.entities:
            e.draw(self.screen)

        font = pygame.font.Font(None, 30)
        texte = font.render("Score : " + str(self.score), True, "white")
        self.screen.blit(texte, (10, 10))

        if self.game_over:
            message = "VICTOIRE" if self.won else "GAME OVER"
            message += " - R pour rejouer"
            texte = font.render(message, True, "white")
            self.screen.blit(texte, (WIDTH // 2 - 50, HEIGHT // 2))

        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(MovingEntity.DEFAULT_SPEED)
        pygame.quit()
    
    def reset(self):
        self.score = 0
        self.snake = Snake(300, 200)
        self.food = Food(100, 100)
        self.food.respawn(self.snake.body())
        self.entities = [self.food, self.snake]
        self.game_over = False
        self.won = False
     ##########################        
            
if __name__ == "__main__":
    Game().run()