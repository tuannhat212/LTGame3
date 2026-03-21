from settings import *
import pygame
from combat.attack import Attack
from entities.entity import Entity
class Player(Entity):

    def __init__(self, x, y, w = 40, h = 60):

        super().__init__(x,y,w,h)
        self.x = x
        self.y = y
        self.w = 40
        self.h = 60
        self.max_health = 100
        self.health = self.max_health
        self.vx = 0
        self.vy = 0
        self.effects = []
        self.speed = 300
        self.jump = -500
        self.is_stunned = False
        self.on_ground = False

        self.form = "sword"
        self.face = 1
        self.attack_cd = 0
        self.team = "player"

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def switch_form(self, num):
        forms = ["sword", "bow", "shield"]
        self.form = forms[num]

    def update(self, dt, blocks):
        if self.health < 0: return True
        x_col, y_col = self.resolve_collision(blocks, dt)
        self.vy += GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.vx > 0:
            if self.on_ground:
                self.vx -= FRICTION
        if self.vx < 0:
            if self.on_ground:
                self.vx += FRICTION

        m_x, m_y = pygame.mouse.get_pos()
        keys = pygame.key.get_pressed()
        if m_x < self.x: self.face = -1
        if m_x > self.x: self.face = 1
        
        # parry window
        if self.parry_timer > 0:
            self.parry_timer -= dt

        # invincibility
        if self.invincibility_timer > 0:
            self.invincibility_timer -= dt

        # update effects
        for e in self.effects:
            if e.update(self, dt):
                self.effects.remove(e)
                self.is_stunned = False
            else:
                if e.name == "stun": self.is_stunned = True 

        if self.attack_cd > 0:
            self.attack_cd -= dt

        if keys[pygame.K_1] and not self.is_stunned:
            self.switch_form(0)

        if keys[pygame.K_2] and not self.is_stunned:
            self.switch_form(1)

        if keys[pygame.K_3] and not self.is_stunned:
            self.switch_form(2)

        if keys[pygame.K_a] and not self.is_stunned:
            self.vx = -self.speed

        if keys[pygame.K_d] and not self.is_stunned:
            self.vx = self.speed
        
        if keys[pygame.K_s] and not self.is_stunned:
            self.vx = 0
            self.face = 1

        if keys[pygame.K_w] and self.on_ground:
            self.vy = self.jump
        return False

    def attack(self, attack_system, pos, projectiles):
        if self.is_stunned or self.attack_cd > 0: return
        if self.form == "shield": self.attack_cd = 1.5
        if self.form == "sword": self.attack_cd = 0.5
        attack = Attack(
            owner=self,
            form=self.form,
            direction=self.face,
            posx=pygame.mouse.get_pos()[0],
            posy=pygame.mouse.get_pos()[1]
        )
        if self.form == "bow":
            self.attack_cd = 0.3
            attack_system.fire_arrow(attack, projectiles)
            return
        attack_system.spawn_attack(attack)

    def take_damage(self, dmg):
        print(self.health)
        if self.invincibility_timer > 0: 
            return
        self.health -= dmg
        self.invincibility_timer = 0.2

    def draw(self, screen, camera):
        pygame.draw.rect(screen, (100, 200, 255), camera.apply(self.rect))