class StatusEffect:
    def __init__(self, duration):
        self.duration = duration
        self.elapsed = 0
        self.name = None

    def update(self, dt):
        self.elapsed += dt
        return self.elapsed >= self.duration


class DamageOverTime(StatusEffect):
    def __init__(self, damage_per_second, duration, tick=1.0):
        super().__init__(duration)
        self.damage_per_second = damage_per_second
        self.tick = tick
        self.timer = 0

    def update(self, entity, dt):

        self.timer += dt
        self.elapsed += dt

        while self.timer >= self.tick:
            self.timer -= self.tick
            print("infect deal: ", self.damage_per_second * 0.1)
            entity.take_damage(self.damage_per_second * 0.1)

        return self.elapsed >= self.duration


class Infection(DamageOverTime):
    def __init__(self, stacks):
        super().__init__(damage_per_second = stacks, duration=10)
        self.name = "infect"


class Burn(DamageOverTime):
    def __init__(self, stacks):
        super().__init__(damage_per_second=(self.damage_per_second + stacks) * 0.1, duration=2)
        self.name = "burn"

class Stun(StatusEffect):
    def __init__(self, duration):
        self.duration = duration
        self.elapsed = 0
        self.name = "stun"

    def update(self, entity, dt):
        entity.is_stunned = True
        self.elapsed += dt
        return self.elapsed >= self.duration