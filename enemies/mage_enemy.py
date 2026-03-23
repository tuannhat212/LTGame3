import pygame
import random
from enemies.enemy import Enemy
from entities.projectile import Explosion
from enemies.zombie_enemy import ZombieEnemy 

class MageEnemy(Enemy):
    # Class variable to store frames so they are only loaded once
    _WALK_FRAMES = None
    _ATTACK_FRAMES = None
    _WALK_FRAMES = None
    _DIE_FRAMES = None

    def __init__(self, x, y, w=40, h=60, player=None, boss=False):
        super().__init__(x, y, w, h, player)
        self.x = x
        self.y = y
        self.h = h
        self.w = w
        self.player = player
        # --- Stats & State ---
        self.health = 4
        self.speed = 120
        self.jump = -500
        self.team = "enemy"
        self.form = "mage"
        self.effects = []
        self.invincibility_timer = 0
        self.parry_timer = 0
        
        self.cast_cd = 3.0       
        self.cast_timer = 0      
        self.after_effect_timer = 0 
        self.state = "IDLE"      
        self.pending_action = None
        self.teleport_target = None
        self.effect_pos = pygame.Vector2(0, 0)
        
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.is_boss = boss
        if self.is_boss:
            self.w *= 1.5
            self.h *= 1.5
            self.health *= 10

        # --- Animation Logic ---
        if MageEnemy._WALK_FRAMES is None:
            self._load_animation_frames()
        
        self.anim_index = 0
        self.anim_timer = 0
        self.anim_speed = 0.08 # Adjust for faster/slower walking
        self.facing_right = True
        self.death_timer = 3

    def _load_animation_frames(self):
        """Slices the 13-frame skeleton walk sheet."""
        try:
            sheet = pygame.image.load("assets/mage/walk.png").convert_alpha()
            frame_count = 10
            fw = sheet.get_width() // frame_count
            fh = sheet.get_height()
            
            MageEnemy._WALK_FRAMES = []
            MageEnemy._ATTACK_FRAMES = []
            MageEnemy._IDLE_FRAMES = []
            MageEnemy._DIE_FRAMES = []
            for i in range(frame_count):
                rect = pygame.Rect(i * fw, 0, fw, fh)
                frame = sheet.subsurface(rect)
                # Scale the sprite slightly larger than the hitbox for better visuals
                scaled_frame = pygame.transform.scale(frame, (int(self.w * 2.2), int(self.h * 1.2)))
                MageEnemy._WALK_FRAMES.append(scaled_frame)
            sheet = pygame.image.load("assets/mage/attack.png").convert_alpha()
            frame_count = 20
            fw = sheet.get_width() // frame_count
            fh = sheet.get_height()
            for i in range(frame_count):
                rect = pygame.Rect(i * fw, 0, fw, fh)
                frame = sheet.subsurface(rect)
                # Scale the sprite slightly larger than the hitbox for better visuals
                scaled_frame = pygame.transform.scale(frame, (int(self.w * 2.2), int(self.h * 1.2)))
                MageEnemy._ATTACK_FRAMES.append(scaled_frame)
            sheet = pygame.image.load("assets/mage/idle.png").convert_alpha()
            frame_count = 50
            fw = sheet.get_width() // frame_count
            fh = sheet.get_height()
            for i in range(frame_count):
                rect = pygame.Rect(i * fw, 0, fw, fh)
                frame = sheet.subsurface(rect)
                # Scale the sprite slightly larger than the hitbox for better visuals
                scaled_frame = pygame.transform.scale(frame, (int(self.w * 2.2), int(self.h * 1.2)))
                MageEnemy._IDLE_FRAMES.append(scaled_frame)
            sheet = pygame.image.load("assets/mage/die.png").convert_alpha()
            frame_count = 52
            fw = sheet.get_width() // frame_count
            fh = sheet.get_height()
            for i in range(frame_count):
                rect = pygame.Rect(i * fw, 0, fw, fh)
                frame = sheet.subsurface(rect)
                # Scale the sprite slightly larger than the hitbox for better visuals
                scaled_frame = pygame.transform.scale(frame, (int(self.w * 2.2), int(self.h * 1.2)))
                MageEnemy._DIE_FRAMES.append(scaled_frame)
        except Exception as e:
            print(f"Error loading Mage animation: {e}")
            # Fallback: create a purple surface if image is missing
            fallback = pygame.Surface((self.w, self.h))
            fallback.fill((150, 50, 255))
            MageEnemy._WALK_FRAMES = [fallback]

    def update_animation(self, dt):
        """Increments frames and determines facing direction."""
        self.anim_timer += dt
        if self.anim_timer >= self.anim_speed and self.state == "WALKING":
            self.anim_timer = 0
            self.anim_index = (self.anim_index + 1) % len(MageEnemy._WALK_FRAMES)
        if self.anim_timer >= self.anim_speed and self.state == "IDLE":
            self.anim_timer = 0
            self.anim_index = (self.anim_index + 1) % len(MageEnemy._IDLE_FRAMES)
        if self.anim_timer >= self.anim_speed * 3 and self.state == "CASTING":
            self.anim_timer = 0
            self.anim_index = (self.anim_index + 1) % len(MageEnemy._ATTACK_FRAMES)
        if self.anim_timer >= self.anim_speed and self.state == "DIE":
            self.anim_timer = 0
            self.anim_index = (self.anim_index + 1) % len(MageEnemy._DIE_FRAMES)
        
        # Update facing direction based on horizontal velocity
        if self.vx > 0:
            self.facing_right = True
        elif self.vx < 0:
            self.facing_right = False

    def behavior(self, dt, player, attack_system, projectiles, entities):
        # ... [Keep your existing behavior logic here] ...
        if self.is_stunned:
            self.state = "IDLE"
            self.cast_timer = 0
            return
        dx = player.x - self.x
        if abs(dx) > 1200:
            self.state = "IDLE"
            self.cast_timer = 0
            return
            
        if abs(self.vx) > 10 and self.state!="CASTING":
            self.state = "WALKING" 

        if self.state == "CASTING":
            self.vx = 0
            self.cast_timer -= dt
            if self.cast_timer <= 0:
                self.execute_action(player, projectiles, entities)
                self.state = "RECOVERY"
                self.after_effect_timer = 0.8
            return

        if self.state == "RECOVERY":
            self.vx = 0
            self.after_effect_timer -= dt
            if self.after_effect_timer <= 0:
                self.state = "IDLE"
                self.cast_cd = 4.0
            return
        if not self.state == "CASTING":
            if abs(dx) < 350:
                self.vx = (-1 if dx > 0 else 1) * self.speed
            if abs(dx)> 500:
                self.vx = (1 if dx > 0 else -1) * self.speed

        self.cast_cd -= dt
        if self.cast_cd <= 0:
            self.prepare_action(player, entities)
            
        if (random.randint(0,100) < 5 or abs(self.y - player.y) < 100) and self.on_ground and not self.state == "CASTING": 
            self.vy = self.jump
            self.on_ground = False

    def prepare_action(self, player, entities):
        # ... [Keep your existing prepare_action logic] ...
        self.pending_action = random.choice(["summon", "explosion", "teleport"])
        if self.pending_action == "teleport":
            candidates = [e for e in entities if e.team == "enemy" and e is not self and e.form != "mage"]
            if not candidates: self.pending_action = "explosion"
            else:
                self.teleport_target = random.choice(candidates)
                self.effect_pos = pygame.Vector2(player.x, player.y - 100)
        self.state = "CASTING"
        self.cast_timer = 1.2

    def execute_action(self, player, projectiles, entities):
        # ... [Keep your existing execute_action logic] ...
        if self.pending_action == "summon":
            numb = random.randint(1,2)
            if self.is_boss: numb = random.randint(3, 6)
            for _ in range(numb):
                entities.append(ZombieEnemy(self.x + random.randint(-40, 40), self.y))
            if self.is_boss: entities.append(MageEnemy(self.x + random.randint(-40, 40), self.y, player=self.player, boss=False))
        elif self.pending_action == "explosion":
            projectiles.append(Explosion(player.rect.centerx, player.rect.centery, 80, 10))
            if not self.is_boss: return
            for i in range(random.randint(5,10)):
                projectiles.append(Explosion(player.rect.centerx + random.randint(20,100), player.rect.centery + random.randint(20,100), 80, 10))
                
        elif self.pending_action == "teleport":
            if self.teleport_target and self.teleport_target.health > 0:
                self.teleport_target.x = self.effect_pos.x
                self.teleport_target.y = self.effect_pos.y
                self.teleport_target.vy = 0

    def update(self, dt, blocks, player, attack_system, projectiles, entities):
    # 1. Update Animation FIRST so it runs even if dead
        self.update_animation(dt)

        if self.health <= 0:
            self.set_state("DIE") # Use the setter
            self.vx = 0
            self.death_timer -= dt
            return self.death_timer <= 0 

        # 2. Logic to return to IDLE (Missing in your code)
        if abs(self.vx) < 10 and self.state == "WALKING":
            self.set_state("IDLE")
        elif abs(self.vx) >= 10 and self.state == "IDLE":
            self.set_state("WALKING")
        self.is_stunned = False
        for e in self.effects[:]:
            if e.update(self, dt): self.effects.remove(e)
            elif hasattr(e, "name") and e.name == "stun": self.is_stunned = True

        if self.health <= 0:
            self.state = "DIE"
            if self.death_timer > 0:
                self.death_timer -= dt
                return False
            else:
                return True

        self.behavior(dt, player, attack_system, projectiles, entities)
        self.update_animation(dt) # Run animation timer

        if self.invincibility_timer > 0: self.invincibility_timer -= dt
        
        # Physics
        self.vy += 1000 * dt
        self.y += self.vy * dt
        self.resolve_collision(blocks, dt)
        self.x += self.vx * dt

        return False
    def take_damage(self, dmg):
        if self.invincibility_timer <= 0:
            self.health -= dmg
            self.invincibility_timer = 1 if self.is_boss else 0.2
        else:
            return
    def set_state(self, new_state):
        if self.state != new_state:
            self.state = new_state
            self.anim_index = 0  # Restart animation for the new state
            self.anim_timer = 0
            
    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def draw(self, screen, camera):
        # 1. Pick the correct list based on state
        anim_dict = {
            "IDLE": MageEnemy._IDLE_FRAMES,
            "WALKING": MageEnemy._WALK_FRAMES,
            "CASTING": MageEnemy._ATTACK_FRAMES,
            "RECOVERY": MageEnemy._IDLE_FRAMES,
            "DIE": MageEnemy._DIE_FRAMES
        }
        
        # Fallback to Idle if state not found
        current_list = anim_dict.get(self.state, MageEnemy._IDLE_FRAMES)
        
        # Prevent crash if index is out of bounds during transition
        idx = self.anim_index % len(current_list)
        base_frame = current_list[idx]
        frame = base_frame
        frame = pygame.transform.scale(base_frame, (int(self.w * 2.2 * 1.5), int(self.h * 1.2 * 1.5)))
        # 2. Handle Flip
        if not self.facing_right:
            frame = pygame.transform.flip(frame, True, False)
        
        # 3. Handle Casting Tint (Turn golden/yellow while charging)
        if self.state == "CASTING":
            frame = frame.copy()
            # This creates a magical glow effect
            frame.fill((100, 100, 0, 100), special_flags=pygame.BLEND_RGBA_ADD)

        # 4. Draw the Sprite centered over the hitbox
        # We offset draw position so the character stands inside the hitbox rect
        draw_rect = camera.apply(self.rect)
        screen.blit(frame, (draw_rect.x - self.w // 2, draw_rect.y - 12))

        # --- Portal Drawing ---
        if (self.pending_action == "teleport") or self.after_effect_timer > 0:
            scale = 1.0 + (0.3 * abs(pygame.time.get_ticks() % 1000 - 500) / 500)
            alpha = 255
            if self.after_effect_timer > 0:
                alpha = int(255 * (self.after_effect_timer / 0.8))

            portal_rect = pygame.Rect(0, 0, 100 * scale, 30 * scale)
            portal_rect.center = (self.player.x + self.player.w//2, self.player.y + self.player.h)
            
            portal_surf = pygame.Surface((int(portal_rect.width), int(portal_rect.height)), pygame.SRCALPHA)
            pygame.draw.ellipse(portal_surf, (150, 50, 255, alpha), (0, 0, portal_rect.width, portal_rect.height), 3)
            screen.blit(portal_surf, camera.apply(portal_rect))