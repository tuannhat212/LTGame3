from combat.attack import Attack
from enemies.enemy import Enemy
from settings import *
import pygame
class SwordEnemy(Enemy):

    def __init__(self, x, y, w = 40, h = 60, player=None):
        super().__init__(x,y,w,h,player)
        self.x = x
        self.y = y
        self.w = w
        self.h = h

        self.vx = 0
        self.vy = 0
        self.effects = []
        self.invincibility_timer = 0
        self.parry_timer = 0
        self.attack_cd = 0
        self.is_stunned = False
        self.speed = 300
        self.jump = -500

        self.on_ground = False

        self.form = "sword"
        self.face = 1
        self.health = 4
        self.team = "enemy"
        self.count = 0
        self.death_timer = 2

    def behavior(self, dt, player, attack_system, projectiles):
        if self.is_stunned: return
        import random
        dx = player.x - self.x
        dy = player.y - self.y
        if abs(dx)> 1000: return
        self.direction = 1 if dx > 0 else -1
        if abs(dx) > 50: self.vx = self.direction * self.speed
        if (abs(dy) > 10 or random.randint(0,100) < 5) and self.on_ground: 
            self.vy += self.jump
            self.on_ground = False
        # attack in range
        if abs(dx) < 80 and abs(player.x-self.x) < self.h * 2 and self.attack_cd <= 0:

            if self.count < 4:
                attack_system.spawn_attack(
                    Attack(self, "sword", self.direction)
                )
                self.count += 1
                self.attack_cd = 0.5
            else:
                self.attack_cd = 1.5
                self.count = 0

    def update(self, dt, blocks, player, attack_system, projectiles, entities):
        self.is_stunned = False
        for e in self.effects:
            if e.update(self, dt):
                self.effects.remove(e)
                self.is_stunned = False
            else:
                if e.name == "stun": self.is_stunned = True 
        if self.health <= 0: 
            if self.death_timer <= 0:
                return True
            self.death_timer -= dt
            return False
        if self.attack_cd > 0: self.attack_cd -= dt 
        super().update(dt, blocks)
        self.behavior(dt, player, attack_system, projectiles)
        # parry window
        if self.parry_timer > 0:
            self.parry_timer -= dt

        # invincibility
        if self.invincibility_timer > 0:
            self.invincibility_timer -= dt
        
        # update effects
        for effect in self.effects[:]:
            finished = effect.update(self, dt)
            if finished:
                self.effects.remove(effect)

        
        x_col, y_col = self.resolve_collision(blocks, dt)
        self.vy += GRAVITY * dt
        self.y += self.vy * dt
        if self.vx > 0:
            if self.on_ground:
                self.vx -= FRICTION
        if self.vx < 0:
            if self.on_ground:
                self.vx += FRICTION
        if self.is_stunned:
            return
        self.x += self.vx * dt
        return False

    def take_damage(self, dmg):
        if self.invincibility_timer > 0: 
            return
        self.health -= dmg
        self.invincibility_timer = 0.2

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def draw(self, screen, camera):
        pygame.draw.rect(screen, (100, 0, 255), camera.apply(self.rect))