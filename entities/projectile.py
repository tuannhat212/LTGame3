import pygame
from settings import *
class Projectile:

    def __init__(self, x, y, direction, owner, speed=500, damage=1):
        import math

        dx = pygame.mouse.get_pos()[0] - x
        dy = pygame.mouse.get_pos()[1] - y

        angle = math.atan2(dy, dx)

        self.vx = math.cos(angle)
        self.vy = math.sin(angle)
        self.x = x
        self.y = y

        self.direction = direction
        self.owner = owner

        self.speed = 1200
        self.damage = damage

        self.alive = True

        self.w = 20
        self.h = 10

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def update(self, dt, entities, blocks):
        pass

    def draw(self, screen, camera):
            angle_deg = math.degrees(math.atan2(self.vy, self.vx))

            # tạo surface tạm đúng size rect
            surf = pygame.Surface(self.rect.size, pygame.SRCALPHA)
            pygame.draw.rect(surf, (255, 255, 0), (0, 0, *self.rect.size))

            # xoay
            rotated = pygame.transform.rotate(surf, -angle_deg)

            # vẽ tại vị trí rect (giữ tâm)
            screen.blit(rotated, rotated.get_rect(center=camera.apply(self.rect).center))

import math

class Arrow(Projectile):
    arrow_image = None

    def __init__(self, x, y, posx, posy, direction, owner):
        y = y+50
        dx = posx  - x
        dy = posy - y
        self.name = "arrow"
        angle = math.atan2(dy, dx)

        vx = math.cos(angle)
        vy = math.sin(angle)
        super().__init__(x, y, 1, owner, speed=600, damage=1)
        if owner.is_boss: self.damage = 5

        self.vx = vx * self.speed
        self.vy = vy * self.speed
        
        # Điều chỉnh kích thước hitbox cho phù hợp với mũi tên
        self.w = 30
        self.h = 3

        if Arrow.arrow_image is None:
            try:
                img = pygame.image.load("assets/player/Archer/arrow.png").convert_alpha()
                Arrow.arrow_image = pygame.transform.scale(img, (self.w, self.h))
            except Exception as e:
                print(f"Lỗi tải ảnh mũi tên: {e}")
                surf = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
                pygame.draw.rect(surf, (255, 255, 0), (0, 0, self.w, self.h))
                Arrow.arrow_image = surf

    def update(self, dt, entities, blocks):
        self.vy += GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        
        # hit entity
        for e in entities:
            if e is self.owner:
                continue
            if e.team == self.owner.team:
                continue

            if self.rect.colliderect(e.rect):
                e.take_damage(self.damage)
                self.alive = False
                return self.alive

        # hit block
        for b in blocks:
            if b.solid and self.rect.colliderect(b.rect):
                self.alive = False
                return self.alive

        return self.alive

    def draw(self, screen, camera):
        angle_deg = math.degrees(math.atan2(self.vy, self.vx))
        surf = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        pygame.draw.rect(surf, (255, 255, 0), (0, 0, *self.rect.size))
        rotated_box = pygame.transform.rotate(surf, -angle_deg)
        draw_rect = camera.apply(self.rect)
        box_rect = rotated_box.get_rect(center=draw_rect.center)
        screen.blit(rotated_box, box_rect)

        if Arrow.arrow_image is not None:
            rotated_image = pygame.transform.rotate(Arrow.arrow_image, -angle_deg)
            img_rect = rotated_image.get_rect(center=draw_rect.center)
            screen.blit(rotated_image, img_rect)
            

class CannonBall(Projectile):

    def __init__(self, x, y, posx, posy, direction, owner):

        dx = posx - x
        dy = posy - y

        angle = math.atan2(dy, dx)

        vx = math.cos(angle)
        vy = math.sin(angle)

        super().__init__(x, y, 0, owner, speed=400, damage=2)

        self.vx = vx * self.speed
        self.vy = vy * self.speed

        self.gravity = GRAVITY

    def update(self, dt, entities, blocks):

        # movement
        self.x += self.vx * dt

        self.vy += self.gravity * dt
        self.y += self.vy * dt

        # hit block → explode
        for b in blocks:
            if b.solid and self.rect.colliderect(b.rect):
                self.alive = False
                return Explosion(self.x, self.y, 80)

        return None
class Explosion:

    def __init__(self, x, y, radius, damage=2):
        self.name = "explosion"
        self.x = x
        self.y = y
        self.radius = radius

        self.damage = damage
        
        self.timer = 3   # delay
        self.alive = True

    def update(self, dt, entities, blocks):
        self.timer -= dt

        # apply damage once
        if self.timer < 1:

            for e in entities:

                dx = e.x - self.x
                dy = e.y - self.y

                dist_sq = dx*dx + dy*dy

                if dist_sq <= self.radius * self.radius:
                    
                    e.take_damage(self.damage)
                    e.vx = -(1 - 1/(dx+1))*30
                    e.vy = -(1 - 1/(dy+1))*30
                    e.stun(1)

            if self.timer < 0:self.alive = False
        if not self.alive: return True

        return True if self.timer <= 0  else False

    def draw(self, screen, camera):
        if self.timer < 1:
            pygame.draw.circle(
                screen,
                (255, 100, 0),
                camera.apply(pygame.Rect(self.x, self.y, 0, 0)).center,
                self.radius)
        pygame.draw.circle(
            screen,
            (255, 100, 0),
            camera.apply(pygame.Rect(self.x, self.y, 0, 0)).center,
            self.radius,
            2
        )

class ProjectileSystem:

    def __init__(self):
        self.projectiles = []
        self.explosions = []

    def update(self, dt, entities, blocks):
        for p in self.projectiles[:]:

            result = p.update(dt, entities, blocks)


            if not p.alive:
                self.projectiles.remove(p)

        for e in self.explosions[:]:
            done = e.update(dt, entities, blocks)

            if done:
                self.explosions.remove(e)
                
    def append(self, proj):
        if proj.name == "arrow":
            self.projectiles.append(proj)
        if proj.name == "explosion":
            self.explosions.append(proj)

    def draw(self, screen, camera):
        for p in self.projectiles:
            p.draw(screen, camera)

        for e in self.explosions:
            e.draw(screen, camera)