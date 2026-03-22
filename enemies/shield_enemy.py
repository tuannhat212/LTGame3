from combat.attack import Attack
from enemies.enemy import Enemy
from settings import *
import pygame
class ShieldEnemy(Enemy):

    def __init__(self, x, y, w = 40, h = 60, player=None, boss = False):
        super().__init__(x,y,w,h,player)
        self.x = x
        self.y = y
        self.w = w
        self.h = h  
        self.player = player
        self.vx = 0
        self.vy = 0
        self.effects = []
        self.invincibility_timer = 0
        self.parry_timer = 0
        self.attack_cd = 0
        self.is_stunned = False
        self.speed = 200
        self.jump = -500

        self.on_ground = False
        self.recover_time = 4
        self.form = "shield"
        self.face = 1
        self.health = 4
        self.team = "enemy"
        self.count = 0
        self.death_timer = 2
        self.is_boss = boss
        if self.is_boss:
            self.w *= 1.5
            self.h *= 1.5
            self.health *= 10

        self.ent = None

    def behavior(self, dt, player, attack_system, projectiles, entites):
        self.recover_time += dt
        if self.is_stunned: return
        import random
        dx = player.x - self.x
        dy = player.y - self.y
        if abs(dx)> 1000: return
        if self.recover_time > 0:
            self.direction = 1 if dx > 0 else -1
            if abs(dx) > 50: self.vx = self.direction * self.speed
        if (abs(dy) > 10 or random.randint(0,100) < 5) and self.on_ground: 
            self.vy += self.jump
            self.on_ground = False
        # attack in range
        if abs(dx) < 80 and abs(player.x-self.x) < self.h * 2 and self.attack_cd <= 0 and self.recover_time > 0:

            attack_system.spawn_attack(
                    Attack(self, "shield", self.direction)
                )
            self.recover_time = -4
        

    def update(self, dt, blocks, player, attack_system, projectiles, entities):
        self.is_stunned = False
        for e in self.effects:
            if e.update(self, dt):
                #("asdf")
                self.effects.remove(e)
            else:
                #("najka")
                if e.name == "stun": self.is_stunned = True 
        if self.health <= 0: 
            if self.death_timer <= 0:
                return True
            self.death_timer -= dt
            return False
        if self.attack_cd > 0: self.attack_cd -= dt 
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
        super().update(dt, blocks)
        self.behavior(dt, player, attack_system, projectiles, entities)
        self.ent = entities
        
        x_col, y_col = self.resolve_collision(blocks, dt)
        self.vy += GRAVITY * dt
        self.y += self.vy * dt
        if self.recover_time < 0: self.vx = 0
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
        side = self.player.x - self.x
        self.recover_time = 4
        if self.invincibility_timer <= 0:
            if side*self.face < 0:
                self.health -= dmg*4
            else:
                self.health -= dmg
                from enemies.sword_enemy import SwordEnemy
                self.ent.append(SwordEnemy(self.x, self.y, self.player))

            self.invincibility_timer = 0.2

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def draw(self, screen, camera):
        pygame.draw.rect(screen, (100, 0, 255), camera.apply(self.rect))