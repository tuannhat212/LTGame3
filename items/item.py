class Item:
    def __init__(self, player):
        pass

class Potion(Item):
    def __init__(self, player, eff):
        if player.health + 10*eff > player.max_health:
            player.health = player.max_health
        else:
            player.health  = player.health + 10*eff

        self.name = "Potions"

class Totem(Item):
    def __init__(self, player, eff):
        player.life += 1

        self.name = "Totem"

class Shield(Item):
    def __init__(self, player, eff):
        player.shield += 50 * eff

        self.name = "Shield"

class Amulet(Item):
    def __init__(self, player, eff):
        player.max_health += 5 * eff

        self.name = "Amulet"

class Cleanse(Item):
    def __init__(self, player, eff):
        player.effects = []
        self.name = "Cleanse"


