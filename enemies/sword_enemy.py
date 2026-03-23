from combat.attack import Attack
from enemies.enemy import Enemy
from settings import *
import pygame
class SwordEnemy(Enemy):
    _ANIMATIONS = None
    def __init__(self, x, y, w = 40, h = 60, player=None, boss= False):
        super().__init__(x,y,w,h,player)
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.is_boss = boss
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
        self.dead = True
        self.form = "sword"
        self.face = 1
        self.health = 4
        self.team = "enemy"
        self.count = 0
        self.death_timer = 0.6
        if SwordEnemy._ANIMATIONS is None or True:
            self._load_animations()

            self.current_anim = "idle"
            self.anim_index = 0
            self.anim_timer = 0
            self.anim_speed = 0.08  # faster than zombie

            self.facing_right = True

            # attack animation control
            self.attacking = False
            self.attack_anim_timer = 0

            # visual grounding fix
            self.visual_height = int(self.h * 1.2)

    def _load_animations(self):
        try:
            SwordEnemy._ANIMATIONS = {
                "idle": [],
                "run": [],
                "attack": [],
                "death": []
            }

            def load_sheet(path, frame_count):
                sheet = pygame.image.load(path).convert_alpha()
                fw = sheet.get_width() // frame_count
                fh = sheet.get_height()
                frames = []
                for i in range(13):
                    rect = pygame.Rect((i % frame_count) * fw, 0, fw, fh)
                    frames.append(sheet.subsurface(rect))
                return frames

            SwordEnemy._ANIMATIONS["idle"] = load_sheet("assets/sword/idle.png", 8)
            SwordEnemy._ANIMATIONS["run"] = load_sheet("assets/sword/walk.png", 10)
            SwordEnemy._ANIMATIONS["attack"] = load_sheet("assets/sword/attack.png", 10)
            SwordEnemy._ANIMATIONS["death"] = load_sheet("assets/sword/die.png", 13)

        except Exception as e:
            print("Sword animation load error:", e)
            fallback = pygame.Surface((self.w, self.h))
            fallback.fill((200, 50, 50))
            SwordEnemy._ANIMATIONS = {
                "idle": [fallback],
                "run": [fallback],
                "attack": [fallback],
                "death": [fallback]
            }

    def update_animation(self, dt, player):
        if self.attacking:
            self.current_anim = "attack"
            self.attack_anim_timer -= dt
            if self.attack_anim_timer <= 0:
                self.attacking = False

        elif self.health <= 0:
            self.current_anim = "death"

        elif abs(self.vx) > 20:
            self.current_anim = "run"

        else:
            self.current_anim = "idle"

        frames = SwordEnemy._ANIMATIONS[self.current_anim]

        self.anim_timer += dt
        if self.anim_timer >= self.anim_speed:
            self.anim_timer = 0
            self.anim_index = (self.anim_index + 1) % len(frames)

        # facing
        if self.x > player.x:
            self.facing_right = False
        else:
            self.facing_right = True

    def behavior(self, dt, player, attack_system, projectiles):
        if self.is_stunned: return
        import random
        dx = player.x - self.x
        dy = player.y - self.y
        if abs(dx)> 1000: return
        self.direction = 1 if dx > 0 else -1
        if abs(dx) > 50: self.vx = self.direction * self.speed
        if (abs(dy) > 100 or random.randint(0,100) < 5) and self.on_ground: 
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
                self.attacking = True
                self.attack_anim_timer = 0.3   # fast slash
            else:
                self.attack_cd = 1.5
                self.count = 0

    def update(self, dt, blocks, player, attack_system, projectiles, entities):
        self.update_animation(dt, player)
        self.is_stunned = False
        for e in self.effects:
            if e.update(self, dt):
                self.effects.remove(e)
                self.is_stunned = False
            else:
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
        self.invincibility_timer = 1 if self.is_boss else 0.2

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def draw(self, screen, camera):
        frames = SwordEnemy._ANIMATIONS[self.current_anim]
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