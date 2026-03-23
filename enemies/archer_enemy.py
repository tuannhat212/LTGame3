from combat.attack import Attack
from enemies.enemy import Enemy
from settings import *
import pygame
import random

class ArcherEnemy(Enemy):

    _ANIMATIONS = None

    def __init__(self, x, y, w=40, h=60, player=None, boss=False):
        super().__init__(x, y, w, h, player)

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

        self.speed = 50
        self.jump = -500
        self.player = player
        self.on_ground = False

        self.form = "bow"
        self.face = 1
        self.health = 2
        self.team = "enemy"
        self.death_timer = 2

        self.is_boss = boss
        if self.is_boss:
            self.w *= 1.5
            self.h *= 1.5
            self.health *= 10
            

        # --- Animation ---
        if ArcherEnemy._ANIMATIONS is None:
            self._load_animations()

        self.current_anim = "idle"
        self.anim_index = 0
        self.anim_timer = 0
        self.anim_speed = 0.1

        self.facing_right = True
        self.visual_height = int(self.h * 1.2)

        # --- Attack Animation Control ---
        self.attacking = False
        self.attack_anim_time = 0
        self.attack_anim_duration = 0.5  # adjust to match your sprite

    def _load_animations(self):
        try:
            ArcherEnemy._ANIMATIONS = {
                "idle": [],
                "walk": [],
                "attack": [],
                "death": []
            }

            def load_sheet(path, frame_count):
                frames = []
                for i in range(7):
                    s = i % frame_count + 1
                    path_real = path + str(s) + ".png"
                    sheet = pygame.image.load(path_real).convert_alpha()
                    rect = pygame.Rect(0, 0, 32, 32)
                    frames.append(sheet.subsurface(rect))
                return frames

            ArcherEnemy._ANIMATIONS["idle"] = load_sheet("assets/archer/idle ", 2)
            ArcherEnemy._ANIMATIONS["walk"] = load_sheet("assets/archer/walk ", 2)
            ArcherEnemy._ANIMATIONS["attack"] = load_sheet("assets/archer/attack ", 7)
            ArcherEnemy._ANIMATIONS["death"] = load_sheet("assets/archer/die ", 1)

        except Exception as e:
            print("Archer animation load error:", e)
            fallback = pygame.Surface((self.w, self.h))
            fallback.fill((50, 200, 50))
            ArcherEnemy._ANIMATIONS = {
                "idle": [fallback],
                "walk": [fallback],
                "attack": [fallback],
                "death": [fallback]
            }

    def behavior(self, dt, player, attack_system, projectiles):
        if self.is_stunned:
            return

        dx = player.x - self.x
        dy = player.y - self.y

        if abs(dx) > 1000:
            return

        self.direction = 1 if dx > 0 else -1

        # Keep distance logic
        if self.is_boss:
            if abs(dx) < 600:
                self.vx -= self.direction * self.speed * dt
            else:
                self.vx += self.direction * self.speed * dt

        # Jump logic
        if (abs(dy) > 100 or random.randint(0, 100) < 5) and self.on_ground:
            self.vy += self.jump
            self.on_ground = False

        # Start attack (but DO NOT fire yet)
        if abs(dx) < 1000 and self.attack_cd <= 0 and not self.attacking:
            self.attacking = True
            self.attack_anim_time = self.attack_anim_duration
            self.attack_cd = 1.5 if not self.is_boss else 1

    def update_animation(self, dt, player):
        if self.health <= 0:
            self.current_anim = "death"

        elif self.attacking:
            self.current_anim = "attack"

        elif abs(self.vx) > 10:
            self.current_anim = "walk"

        else:
            self.current_anim = "idle"

        frames = ArcherEnemy._ANIMATIONS[self.current_anim]

        self.anim_timer += dt
        if self.anim_timer >= self.anim_speed:
            self.anim_timer = 0
            self.anim_index = (self.anim_index + 1) % len(frames)

        self.facing_right = self.x < player.x

    def update(self, dt, blocks, player, attack_system, projectiles, entities):
        self.is_stunned = False
        self.invincibility_timer -= dt
        # Effects
        for e in self.effects[:]:
            if e.update(self, dt):
                self.effects.remove(e)
            elif e.name == "stun":
                self.is_stunned = True

        # Death
        if self.health <= 0:
            if self.death_timer <= 0:
                return True
            self.death_timer -= dt
            return False

        if self.attack_cd > 0:
            self.attack_cd -= dt

        super().update(dt, blocks)
        self.behavior(dt, player, attack_system, projectiles)

        # 🔥 Attack fires AFTER animation
        if self.attacking:
            self.attack_anim_time -= dt

            if self.attack_anim_time <= 0:
                self.attacking = False

                attack = Attack(
                    owner=self,
                    form=self.form,
                    direction=self.direction,
                    posx=player.x,
                    posy=player.y
                )
                attack_system.fire_arrow(attack, projectiles)

                if self.is_boss:
                    for i in range(10):
                        attack = Attack(
                            owner=self,
                            form=self.form,
                            direction=self.direction,
                            posx=player.x + random.randint(-50, 50),
                            posy=player.y + random.randint(-100, 100)
                        )
                        attack_system.fire_arrow(attack, projectiles)

        self.update_animation(dt, player)

        # Physics
        self.vy += GRAVITY * dt
        self.y += self.vy * dt

        if self.vx > 0 and self.on_ground:
            self.vx -= FRICTION
        if self.vx < 0 and self.on_ground:
            self.vx += FRICTION

        if not self.is_stunned:
            self.x += self.vx * dt

        return False

    def take_damage(self, dmg):
        print(self.health)
        if self.invincibility_timer > 0:
            return
        self.health -= dmg
        self.invincibility_timer = 1 if self.is_boss else 0.2

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def draw(self, screen, camera):
        frames = ArcherEnemy._ANIMATIONS[self.current_anim]
        base_frame = frames[self.anim_index]

        frame = pygame.transform.scale(
            base_frame,
            (int(self.w * 2.2), int(self.h * 1.2))
        )

        if not self.facing_right:
            frame = pygame.transform.flip(frame, True, False)


        draw_rect = camera.apply(self.rect)

        screen.blit(
            frame,
            (
                draw_rect.centerx - frame.get_width() // 2,
                draw_rect.bottom - self.visual_height
            )
        )