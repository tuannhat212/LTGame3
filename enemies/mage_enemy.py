import pygame
import random
from enemies.enemy import Enemy
from entities.projectile import Explosion
# Ensure ZombieEnemy is in the correct path
from enemies.zombie_enemy import ZombieEnemy 

class MageEnemy(Enemy):
    def __init__(self, x, y, w=40, h=60, player=None, boss = False):
        super().__init__(x, y, w, h, player)
        
        # Stats
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.player = player
        self.health = 4
        self.speed = 120
        self.jump = -500
        self.team = "enemy"
        self.form = "mage"
        self.effects = []
        self.invincibility_timer = 0
        self.parry_timer = 0
        # Timers
        self.cast_cd = 3.0       # Time between choosing actions
        self.cast_timer = 0      # Delay while "charging" a spell
        self.after_effect_timer = 0 # Linger effect for drawing
        
        # State
        self.state = "IDLE"      # IDLE, CASTING, RECOVERY
        self.pending_action = None
        self.teleport_target = None
        self.effect_pos = pygame.Vector2(0, 0)
        
        # Movement
        self.vx = 0
        self.vy = 0
        self.on_ground = False

        self.is_boss = boss
        if self.is_boss:
            self.w *= 1.5
            self.h *= 1.5
            self.health *= 10

    def behavior(self, dt, player, attack_system, projectiles, entities):
        if self.is_stunned:
            self.state = "IDLE"
            self.cast_timer = 0
            return
        dx = player.x - self.x
        if abs(dx) > 1200:
            self.state = "IDLE"
            self.cast_timer = 0
            return
            
        # --- STATE: CASTING (Frozen in place while magic happens) ---
        if self.state == "CASTING":
            self.vx = 0
            self.cast_timer -= dt
            if self.cast_timer <= 0:
                self.execute_action(player, projectiles, entities)
                self.state = "RECOVERY"
                self.after_effect_timer = 0.8 # Draw portal for 0.8s after teleport
            return

        # --- STATE: RECOVERY (Short pause after spell) ---
        if self.state == "RECOVERY":
            self.vx = 0
            self.after_effect_timer -= dt
            if self.after_effect_timer <= 0:
                self.state = "IDLE"
                self.cast_cd = 4.0 # Reset cooldown
            return

        # --- STATE: IDLE (Moving and choosing) ---
        # Run away if player is too close
        if abs(dx) < 250:
            self.vx = (-1 if dx > 0 else 1) * self.speed
        else:
            self.vx = (1 if dx > 0 else -1) * self.speed

        self.cast_cd -= dt
        if self.cast_cd <= 0:
            self.prepare_action(player, entities)
        if (random.randint(0,100) < 5 or abs(self.y - player.y) < 10) and self.on_ground: 
            self.vy = self.jump
            self.on_ground = False

    def prepare_action(self, player, entities):
        self.pending_action = random.choice(["summon", "explosion", "teleport"])
        
        if self.pending_action == "teleport":
            # Find a non-mage ally to drop on the player
            candidates = [e for e in entities if e.team == "enemy" and e is not self and e.form != "mage"]
            if not candidates:
                self.pending_action = "explosion" # Fallback
            else:
                self.teleport_target = random.choice(candidates)
                # Set where the portal will appear (above player)
                self.effect_pos = pygame.Vector2(player.x, player.y - 100)
        
        self.state = "CASTING"
        self.cast_timer = 1.2 # Time spent chanting

    def execute_action(self, player, projectiles, entities):
        if self.pending_action == "summon":
            numb = random.randint(1,2)
            if self.is_boss: numb = random.randint(3, 6)
            for _ in range(numb):
                z = ZombieEnemy(self.x + random.randint(-40, 40), self.y)
                entities.append(z)
            if self.is_boss: entities.append(MageEnemy(self.x + random.randint(-40, 40), self.y, player=self.player, boss=False))
        elif self.pending_action == "explosion":
            # Spawn explosion directly on player
            projectiles.append(Explosion(player.rect.centerx, player.rect.centery, 80, 10))
            if self.is_boss:
                for i in range(random.randint(3,10)):
                    projectiles.append(Explosion(player.rect.centerx + random.randint(-100, 100), player.rect.centery + random.randint(-100, 100), 80, 2))


        elif self.pending_action == "teleport":
            if self.teleport_target and self.teleport_target.health > 0:
                # Actual movement happens here
                self.teleport_target.x = self.effect_pos.x
                self.teleport_target.y = self.effect_pos.y
                self.teleport_target.vy = 0 # Prevent fall speed carryover
                

    def update(self, dt, blocks, player, attack_system, projectiles, entities):
        self.is_stunned = False
        
        # Handle Status Effects
        for e in self.effects[:]:
            if e.update(self, dt):
                self.effects.remove(e)
            elif hasattr(e, "name") and e.name == "stun":
                self.is_stunned = True

        if self.health <= 0: return True

        self.behavior(dt, player, attack_system, projectiles, entities)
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
        # Physics
        self.vy += 1000 * dt
        self.y += self.vy * dt
        self.resolve_collision(blocks, dt)
        self.x += self.vx * dt

        return False
    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def take_damage(self, dmg):
        if self.invincibility_timer > 0: 
            return
        self.health -= dmg
        self.invincibility_timer = 0.2

    def draw(self, screen, camera):
        # Draw the Mage
        color = (150, 50, 255) if self.state == "IDLE" else (255, 255, 100)
        pygame.draw.rect(screen, color, camera.apply(self.rect))

        # --- DRAW TELEPORT PORTAL (The "Pending" Drawing) ---
        # This draws while casting AND after the teleport happens
        if (self.pending_action == "teleport") or self.after_effect_timer > 0:
            
            # Pulse effect
            timer_val = self.cast_timer if self.state == "CASTING" else self.after_effect_timer
            scale = 1.0 + (0.3 * abs(pygame.time.get_ticks() % 1000 - 500) / 500)
            
            # Calculate alpha based on timer (fade out)
            alpha = 255
            if self.after_effect_timer > 0:
                alpha = int(255 * (self.after_effect_timer / 0.8))

            portal_rect = pygame.Rect(self.player.x, self.player.y, 100 * scale, 30 * scale)
            portal_rect.center = (self.player.x + self.w//2, self.player.y + self.h)
            
            # Drawing a simple ellipse for the "portal"
            portal_surf = pygame.Surface((portal_rect.width, portal_rect.height), pygame.SRCALPHA)
            pygame.draw.ellipse(portal_surf, (100, 0, 255, alpha), (0, 0, portal_rect.width, portal_rect.height), 3)
            screen.blit(portal_surf, camera.apply(portal_rect))

    