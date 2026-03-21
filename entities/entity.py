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

        for b in blocks:

            if not b.solid:
                continue

            if not self.rect.colliderect(b.rect):
                continue

            # overlap distances
            overlap_left   = (self.x + self.w) - b.x
            overlap_right  = (b.x + b.w) - self.x
            overlap_top    = (self.y + self.h) - b.y
            overlap_bottom = (b.y + b.h) - self.y

            # smallest overlap decides collision axis
            min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

            # --- HORIZONTAL COLLISION ---
            if min_overlap == overlap_left or min_overlap == overlap_right:

                hit_x = True

                # only push if actually inside (not just touching)
                if min_overlap > 1:

                    if overlap_left < overlap_right:
                        self.x = b.x - self.w
                    else:
                        self.x = b.x + b.w

                self.vx = 0

            # --- VERTICAL COLLISION ---
            else:

                hit_y = True

                if min_overlap > 1:

                    # landing
                    if overlap_top < overlap_bottom:
                        self.y = b.y - self.h
                        self.on_ground = True

                    # hitting ceiling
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