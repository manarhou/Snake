## Lancement
python -m pip install -r requirements.txt
python snake.py

## Règles pour jouer 

- Le serpent avance tout seul, les flèches pour changer de direction
- Quand le serpent mange la nourriture le score passe à +1
- La victoire est quand on remplit toute la grille

## Tests 
python -m pytest

les tests sont dans le script test_snake.py. Le fichier `test_snake.py` a été généré par l'IA (Claude) à partir de la liste des tests demandée dans l'énoncé. Il est signalé par le marqueur
`####### CODE IA #######` en tête de fichier. Je l'ai lu, lancé et vérifié
sur mon code. Les tests de `Game` utilisent un pilote vidéo factice (`SDL_VIDEODRIVER=dummy`) pour ne pas ouvrir de fenêtre, et un faux jeu (`FakeGame`) sert à tester `Snake.update` sans Pygame.


## Utilisation de l'IA

J'ai utilisé Claude et chatGpt comme aide pédagogique pendant ce TP :

Explications des notions (méthodes de classe, héritage, validation), relecture de mon code et conseils de structure.

Le code généré ou fourni par l'IA est signalé dans `snake.py` par le marqueur `####### CODE IA #######`. 


J'ai relu, compris et testé chaque partie, et je peux les expliquer
et les modifier.

## Réponses aux questions

**1. Rôles de Snake, Food et Game**
`Snake` gère son corps, sa direction, son déplacement et ses collisions.
`Food` gère sa position sur une case libre. `Game` orchestre : il crée les objets, lit les événements, appelle `update` et `draw` de chaque entité.

**2. Exemple où l'accès direct à `snake._body` casse le jeu**
Si du code extérieur fait `snake._body.clear()` ou `snake._body.pop()` jusqu'à vider la liste, `head()` lève une `IndexError`. De même, ajouter une position hors de la grille ou en double crée un corps invalide. C'est pour cela que `body()` renvoie un tuple (copie non modifiable) et que seule la classe `Snake` modifie `_body`.

**3. Interface partagée et polymorphisme**
`Food` et `Snake` partagent l'interface d'`Entity` : `update(game)` et `draw(screen)`. Le polymorphisme est dans `Game.update` et `Game.draw`.

**4. Pourquoi `Food.update()` existe alors que Food est immobile**


**5. Responsabilités factorisées par MovingEntity**
La direction (`_dx`, `_dy`), la taille de case et la vitesse par défaut, la validation des réglages (`set_cell_size`, `set_speed`) et la validation d'un déplacement cardinal (`set_direction`). `Snake` en hérite et ajoute ce qui lui est propre.

**6. Pourquoi CELL_SIZE et DEFAULT_SPEED sont des attributs de classe**
Parce que ce sont des réglages communs à tout le jeu.

**7. Valeur refusée par `set_cell_size()`**
`30` est refusé car il ne divise pas 400 (400 / 30 n'est pas entier).
`3` (trop petit), `60` (trop grand), `20.5` ou `"20"` (pas des entiers).

**8. Pourrait-on éviter l'héritage ?**
Oui, on peut écrire `Snake` et `Food` séparément sans héritage, c'est plus simple, mais on va perdre le code partagé (direction, réglages) et les méthodes communes qui permet à `Game` de traiter toutes les entités de la même façon.

## Améliorations possibles

Pause, menu, obstacles, gestion des meilleurs scores, stratégie automatique,
position de départ calculée selon la taille de case.