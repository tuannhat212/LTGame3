from .entity import Entity
from combat.attack import Attack

class Enemy(Entity):

    def __init__(self, x, y, blocks):
        super().__init__(x, y, blocks)

    def update(self, dt, blocks):
        pass

    def behavior(self, player):
        pass