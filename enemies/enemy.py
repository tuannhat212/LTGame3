import random
from settings import *
from entities.entity import *
from combat.attack import Attack
import pygame
class Enemy(Entity):

    def __init__(self, x, y, w, h, player):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.player = player

    def update(self, dt, blocks):
        super().update(dt, blocks)

    def behavior(self, player):
        pass

    def take_damage(self, attack):
        pass

    def attack(self, attack_system, pos):
        pass

    def draw(self):
        pass

    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

# class Enemy(Entity):

#     def __init__(self, x, y):
#         super().__init__(x,y)
#         self.x = x
#         self.y = y
#         self.w = 40
#         self.h = 60

#         self.vx = 0
#         self.vy = 0

#         self.speed = 100

#         self.health = 3
#         self.team = "enemy"

#         self.on_ground = False

#         self.ai_timer = 0
#         self.attack_cd = 0

#         self.direction = 1

#     @property
#     def rect(self):
#         import pygame
#         return pygame.Rect(self.x, self.y, self.w, self.h)

#     def update(self, dt, player, blocks, attack_system, projectiles):
#         self.ai_timer += dt

#         if self.attack_cd > 0:
#             self.attack_cd -= dt

#         self.behavior(dt, player, attack_system, projectiles)

#         # gravity
#         self.vy += GRAVITY * dt
#         if not self.on_ground:
#             self.vx -= FRICTION
#         # move
#         self.x += self.vx * dt
#         self.y += self.vy * dt

#         self.resolve_collision(blocks)

#     def behavior(self, dt, player, attack_system, projectiles):
#         pass

#     def take_damage(self, dmg):
#         self.health -= dmg

#     def resolve_collision(self, blocks):
#         # reuse your collision system here
#         pass