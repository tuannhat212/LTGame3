import pygame

class Block:

    def __init__(self, x, y, w, h, block_type="solid", related_block = None):

        self.x = x
        self.y = y
        self.w = w
        self.h = h

        self.type = block_type

        self.health = None
        self.solid = True
        self.breakable = False

        self.related_block = related_block
        self.setup()

    def setup(self):

        if self.type == "solid":
            self.solid = True

        elif self.type == "breakable":
            self.solid = True
            self.breakable = True
            self.health = 3   # lower for testing

        elif self.type == "chest":
            self.solid = True
            self.opened = False

        elif self.type == "lever":
            self.solid = False
            self.state = False

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def take_damage(self, amount, attack=None):

        if not self.breakable:
            return

        # only shield can break
        if attack and not attack.break_block:
            return

        self.health -= amount

        if self.health <= 0:
            return "destroy"

    def interact(self, attack=None):

        if self.type == "chest" and not self.opened:
            self.opened = True
            return "open_chest"

        if self.type == "lever":
            self.state = not self.state

            return "toggle_lever"

    def draw(self, screen, camera):
        color = (0,0,0)
        if self.type == "breakable":
            color = (200, 120, 80)
        elif self.type == "chest":
            color = (220, 200, 60 if not self.opened else 120)
        elif self.type == "lever":
            color = (100, 220, 100 if self.state else 60)
        pygame.draw.rect(screen, color, camera.apply(self.rect))