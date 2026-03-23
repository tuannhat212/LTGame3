import pygame
class Entity:

    def __init__(self, x, y, w = 40, h = 60):

        self.x = x
        self.y = y
        self.health = 1
        self.effects = []
        self.w = w
        self.h = h
        self.invincibility_timer = 0
        self.parry_timer = 0

        self.is_stunned = False


    def resolve_collision(self, blocks, dt):

        self.on_ground = False
        hit_x = False
        hit_y = False

        check_rect = pygame.Rect(self.x, self.y, self.w, self.h) 

        for b in blocks:

            if not b.solid:
                continue

            if not check_rect.colliderect(b.rect):
                continue

            # Tính toán khoảng cách chồng lấp (overlap)
            overlap_left   = (self.x + self.w) - b.x
            overlap_right  = (b.x + b.w) - self.x
            overlap_top    = (self.y + self.h) - b.y
            overlap_bottom = (b.y + b.h) - self.y

            # Trục có độ chồng lấp nhỏ nhất sẽ quyết định hướng va chạm
            min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

            # ta sẽ ưu tiên xử lý va chạm trục Y để không chặn vận tốc đi ngang của nhân vật.
            if min_overlap in [overlap_left, overlap_right] and overlap_top < 15:
                min_overlap = overlap_top

            # --- HORIZONTAL COLLISION (Va chạm ngang) ---
            if min_overlap == overlap_left or min_overlap == overlap_right:
                hit_x = True
                if overlap_left < overlap_right:
                    self.x = b.x - self.w
                else:
                    self.x = b.x + b.w
                self.vx = 0

            # --- VERTICAL COLLISION (Va chạm dọc) ---
            else:
                hit_y = True
                if overlap_top < overlap_bottom:
                    self.y = b.y - self.h
                    self.on_ground = True  # Nhận diện mặt đất để có thể nhảy
                else:
                    self.y = b.y + b.h
                self.vy = 0

        return hit_x, hit_y
                    


    def update(self, dt, blocks):
        self.resolve_collision(blocks, dt)


    def take_damage(self, amount):

        if self.invincibility_timer > 0:
            return

        if self.parry_timer > 0:
            if hasattr(self, "attack_system"):
                self.attack_system.attack_cooldown = 0
            return

        self.health -= amount
        self.invincibility_timer = 0.2

        if self.health < 0:
            self.health = 0


    def add_effect(self, effect):

        # stacking rule
        for e in self.effects:
            if type(e) == type(effect):
                if hasattr(e, "damage_per_second"):
                    e.damage_per_second += effect.damage_per_second
                e.duration = max(e.duration, effect.duration)
                return

        self.effects.append(effect)


    def infect(self, stacks):
        from combat.status_effect import Infection
        self.add_effect(Infection(stacks))


    def burn(self, stacks):
        from combat.status_effect import Burn
        self.add_effect(Burn(stacks))


    def stun(self, duration):
        from combat.status_effect import Stun
        self.add_effect(Stun(duration))


    def draw(self, screen):
        pass