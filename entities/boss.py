from .enemy import Enemy

class Boss(Enemy):

    def __init__(self, x, y):
        super().__init__(x, y)
        self.is_boss = True
