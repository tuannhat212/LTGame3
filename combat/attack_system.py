from items.item import *
import pygame
ATTACK_DATA = {

    "sword": {
        "delay": 0.15,
        "duration": 0.1,
        "damage": 2,
        "size": (60, 40),
        "multi_hit": True,
    },

    "bow": {
        "delay": 0,
        "projectile": True,
        "damage": 1
    },

    "shield": {
        "delay": 0.25,
        "duration": 0.75,
        "damage": 2,
        "size": (70, 100),
        "multi_hit": True,
        "break_block": True
    },

    "zombie":{
        "delay": 0.15,
        "duration": 0.1,
        "damage": 2,
        "size": (60, 40),
        "multi_hit": True,
    },

    "mage": {
        "delay": 0,
        "projectile": True,
        "damage": 1
    },

    "jouster":{
        "delay": 0,
        "duration": 0.1,
        "damage": 5,
        "size": (180, 180),
        "multi_hit": True,
    }
}

class AttackSystem:

    def __init__(self):
        self.attacks = []

    def spawn_attack(self, attack):

        data = ATTACK_DATA[attack.form]

        attack.delay = data.get("delay", 0)
        attack.duration = data.get("duration", 0)
        attack.damage = data.get("damage", 0)
        attack.hitbox_size = data.get("size", (0, 0))
        attack.multi_hit = data.get("multi_hit", False)

        attack.projectile = data.get("projectile", False)
        attack.break_block = data.get("break_block", False)

        self.attacks.append(attack)

    def update(self, entities, blocks, projectiles, dt, player = None):

        for attack in self.attacks[:]:

            attack.timer += dt

            # handle projectile
            if attack.projectile:
                self.spawn_projectile(attack, projectiles)
                self.attacks.remove(attack)
                continue

            # delay before hitbox appears
            if attack.timer < attack.delay:
                continue

            attack.active = True

            # end attack
            if attack.timer > attack.delay + attack.duration:
                self.attacks.remove(attack)
                continue

            # build hitbox
            rect = self.build_hitbox(attack)

            for entity in entities:

                if entity is attack.owner:
                    continue

                if entity.team == attack.owner.team:
                    continue

                if not attack.multi_hit and entity in attack.hit_entities:
                    continue

                if rect.colliderect(entity.rect):

                    entity.take_damage(attack.damage)
                    
                    attack.hit_entities.add(entity)

                    # optional: apply status
                    if attack.form == "zombie":
                        entity.infect(1)

                    if attack.form == "shield":
                        entity.stun(0.5)
                    
                    if attack.form == "jouster":
                        entity.stun(2)
                        entity.vy -= 50

             # --- BLOCK COLLISION ---
            for block in blocks:

                if not block.rect.colliderect(rect):
                    continue

                # breakable
                result = block.take_damage(attack.damage, attack)

                if result == "destroy":
                    blocks.remove(block)
                    continue

                result = block.interact(attack)
                if result == "open_chest":
                    if attack.owner == player: 
                        import random
                        item = random.choice(["Totem","Shield","Potion"])
                        
                        if item == "Potion":
                            Potion(player, 1) 
                            player.new_item("Potion")
                        if item == "Totem":
                            Totem(player, 1)
                            player.new_item("Totem")
                        if item == "Shield":
                            Shield(player, 1)
                            player.new_item("Shield")
                        if item == "Cleanse":
                            Cleanse(player, 1)
                            player.new_item("Cleanse")
                        if item == "Amulet":
                            Amulet(player, 1)
                            player.new_item("Amulet")

                if result == "toggle_lever":
                    # trigger event
                    import random
                    flag = True
                    for block in blocks:
                        if block.type == "chest" and flag:
                            if block.opened == True and flag:
                                block.opened = False
                            elif flag:
                                player.new_item("nope")
                                flag = False
                        if block.type == "lever":
                            block.x = random.randint(100,9850)
                            block.y = 2290
                    if flag: player.new_item("reset")

    def build_hitbox(self, attack):

        w, h = attack.hitbox_size
        owner = attack.owner

        if attack.direction == 1:
            return pygame.Rect(owner.x + owner.w, owner.y, w, h)
        else:
            return pygame.Rect(owner.x - w, owner.y, w, h)

    def spawn_projectile(self, attack, projectiles):
        if attack.form == "bow": self.fire_arrow(attack, projectiles)
        else: self.fire_cannonball(attack, projectiles)

    def fire_arrow(self, attack, projectiles):
        from entities.projectile import Arrow
        arrow = Arrow(
            attack.owner.x,
            attack.owner.y,
            attack.posx,
            attack.posy,
            attack.direction,
            attack.owner
        )
        projectiles.append(arrow)

    def fire_cannonball(self, attack, projectiles):
        from entities.projectile import CannonBall
        ball = CannonBall(
            attack.owner.x,
            attack.owner.y,
            attack.posx,
            attack.posy,
            attack.direction,
            attack.owner
        )

        projectiles.append(ball)