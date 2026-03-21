import pygame
from settings import *
from entities.player import Player
from combat.attack_system import AttackSystem
from world.room_generator import RoomGenerator
from core.camera import Camera
from enemies.sword_enemy import SwordEnemy
from enemies.zombie_enemy import ZombieEnemy
from enemies.shield_enemy import ShieldEnemy
from enemies.archer_enemy import ArcherEnemy
from enemies.jouster_enemy import JousterEnemy
from enemies.mage_enemy import MageEnemy
from entities.projectile import *
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

player = Player(200, 300)
enemy_1 = ZombieEnemy(400, 300)
enemy_2 = SwordEnemy(400, 300)
enemy_3 = ShieldEnemy(400,300, player=player)
enemy_4 = ArcherEnemy(400,300,player=player)
enemy_5 = JousterEnemy(400,300, player=player)
enemy_6 = MageEnemy(400,300,player=player)
attack_system = AttackSystem()
room_gen = RoomGenerator()

blocks = room_gen.generate(0)
entities = [enemy_6, enemy_1]
projectiles = ProjectileSystem()
state = "playing"
running = True

cam = Camera(WIDTH, HEIGHT)
while running:
    dt = clock.tick(FPS) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                player.attack(attack_system, pygame.mouse.get_pos(), projectiles)

    # --- UPDATE ---
    for e in entities:
        if e.form != "mage":
            if e.update(dt, blocks, player, attack_system, projectiles):
                entities.remove(e)
        else:
            if e.update(dt, blocks, player, attack_system, projectiles, entities):
                entities.remove(e)
    projectiles.update(dt, entities + [player], blocks)

    if player.update(dt, blocks):
        state = "Game over"
    attack_system.update(entities + [player], blocks, projectiles, dt)

    # --- DRAW ---
    screen.fill((30, 30, 40))

    for b in blocks:
        b.draw(screen, cam)

    for e in entities:
        e.draw(screen, cam)

    projectiles.draw(screen, cam)

    player.draw(screen, cam)

    # debug: draw hitboxes
    for atk in attack_system.attacks:
        if atk.active:
            rect = attack_system.build_hitbox(atk)
            pygame.draw.rect(screen, (255, 0, 0), rect, 2)
    pygame.display.flip()

pygame.quit()