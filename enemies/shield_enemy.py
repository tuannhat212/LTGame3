from combat.attack import Attack
from enemies.enemy import Enemy
from settings import *
import pygame
class ShieldEnemy(Enemy):
    _ANIMATIONS = None
    def __init__(self, x, y, w = 40, h = 60, player=None, boss = False):
        super().__init__(x,y,w,h,player)
        self.x = x
        self.y = y
        self.w = w * 1.5
        self.h = h * 1.5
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
        self.dead = True
        self.on_ground = False
        self.recover_time = 4
        self.form = "shield"
        self.face = 1
        self.health = 10
        self.team = "enemy"
        self.count = 0
        self.death_timer = 1
        self.is_boss = boss
        if self.is_boss:
            self.w *= 1.5
            self.h *= 1.5
            self.health *= 10

        self.ent = None
        if ShieldEnemy._ANIMATIONS is None:
            self._load_animations()

        self.current_anim = "idle"
        self.anim_index = 0
        self.anim_timer = 0
        self.anim_speed = 0.1  # heavy enemy → slower

        self.facing_right = True

        # animation states
        self.attacking = False
        self.attack_anim_timer = 0

        # grounding fix
        self.visual_height = int(self.h * 1.2)

    def _load_animations(self):
        try:
            ShieldEnemy._ANIMATIONS = {
                "idle": [],
                "walk": [],
                "attack": [],
                "death": []
            }

            def load_sheet(path, frame_count):
                sheet = pygame.image.load(path).convert_alpha()
                fw = sheet.get_width() // 13
                fh = sheet.get_height()
                frames = []
                for i in range(13):
                    rect = pygame.Rect((i%frame_count) * fw, 0, fw, fh)
                    frames.append(sheet.subsurface(rect))
                return frames

            ShieldEnemy._ANIMATIONS["idle"] = load_sheet("assets/shield/idle.png", 4)
            ShieldEnemy._ANIMATIONS["walk"] = load_sheet("assets/shield/walk.png", 12)
            ShieldEnemy._ANIMATIONS["attack"] = load_sheet("assets/shield/attack.png", 13)
            ShieldEnemy._ANIMATIONS["death"] = load_sheet("assets/shield/die.png", 13)

        except Exception as e:
            print("Shield animation load error:", e)
            fallback = pygame.Surface((self.w, self.h))
            fallback.fill((50, 100, 200))
            ShieldEnemy._ANIMATIONS = {
                "idle": [fallback],
                "walk": [fallback],
                "attack": [fallback],
                "death": [fallback]
            }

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
        if (abs(dy) > 100 or random.randint(0,100) < 5) and self.on_ground and not self.attacking and self.current_anim != "idle": 
            self.vy += self.jump
            self.on_ground = False
        # attack in range
        if abs(dx) < 80 and abs(player.x-self.x) < self.h * 2 and self.attack_cd <= 0 and self.recover_time > 0:
            self.attacking = True
            self.attack_anim_timer = 2  # heavier attack
            attack_system.spawn_attack(
                    Attack(self, "shield", self.direction)
                )
            self.recover_time = -4
        
    def update_animation(self, dt, player):
        if self.attacking:
            self.current_anim = "attack"
            self.attack_anim_timer -= dt
            if self.attack_anim_timer <= 0:
                self.attacking = False

        elif self.health <= 0:
            self.current_anim = "death"

        elif self.recover_time < 0:
            self.current_anim = "idle"   # stunned / recovering

        elif abs(self.vx) > 10:
            self.current_anim = "walk"

        else:
            self.current_anim = "idle"

        frames = ShieldEnemy._ANIMATIONS[self.current_anim]

        self.anim_timer += dt
        if self.anim_timer >= self.anim_speed:
            self.anim_timer = 0
            self.anim_index = (self.anim_index + 1) % len(frames)

        # facing
        if self.x > player.x and self.current_anim == "walk":
            self.facing_right = False
        elif self.current_anim == "walk":
            self.facing_right = True
            
    def update(self, dt, blocks, player, attack_system, projectiles, entities):
        self.update_animation(dt, player)
        self.is_stunned = False
        for e in self.effects:
            if e.update(self, dt):
                #("asdf")
                self.effects.remove(e)
            else:
                #("najka")
                if e.name == "stun": self.is_stunned = True 
        if self.health <= 0: 
            if self.dead:
                self.anim_index = 0
                self.dead = False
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
        self.face = 1 if self.facing_right else -1
        side = self.player.x - self.x
        self.recover_time = 4
        if self.invincibility_timer <= 0:
            if side*self.face < 0:
                self.health -= dmg*4
                print(self.face)
            else:
                self.health -= dmg
                from enemies.sword_enemy import SwordEnemy
                self.ent.append(SwordEnemy(self.x, self.y, player=self.player))

            self.invincibility_timer = 1 if self.is_boss else 0.2

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def draw(self, screen, camera):
        frames = ShieldEnemy._ANIMATIONS[self.current_anim]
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
                draw_rect.bottom - self.visual_height * 0.7 
            )
        )