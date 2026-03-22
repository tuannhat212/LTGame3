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
from ui.ui import *
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

class GameState:
    PLAYING = "playing"
    PAUSED = "paused"
    MENU = "menu"

player = Player(200, 300)
enemy_1 = ZombieEnemy(400, 300)
enemy_2 = SwordEnemy(400, 300)
enemy_3 = ShieldEnemy(400,300, player=player)
enemy_4 = ArcherEnemy(400,300,player=player, boss=True)
enemy_5 = JousterEnemy(400,300, player=player)
enemy_6 = MageEnemy(400,300,player=player, boss=True)
attack_system = AttackSystem()
room_gen = RoomGenerator()

blocks = room_gen.get_blocks()
entities = [enemy_3]
projectiles = ProjectileSystem()
ui = UI()
game_state = GameState.MENU
score = 0
running = True

cam = Camera(WIDTH, HEIGHT)
while running:
    dt = clock.tick(FPS) / 1000

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # ------------------------
        # KEY INPUT
        # ------------------------
        if event.type == pygame.KEYDOWN:

            # ESC → toggle pause
            if event.key == pygame.K_ESCAPE:
                if game_state == GameState.PLAYING:
                    game_state = GameState.PAUSED
                elif game_state == GameState.PAUSED:
                    game_state = GameState.PLAYING

            # ENTER → start game
            if game_state == GameState.MENU:
                if event.key == pygame.K_RETURN:
                    game_state = GameState.PLAYING

        # ------------------------
        # MOUSE INPUT
        # ------------------------
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1 and game_state == GameState.PLAYING:
                player.attack(attack_system, pygame.mouse.get_pos(), projectiles)

    # --- UPDATE ---
    if game_state == GameState.PLAYING:
        for e in entities:
            if e.update(dt, blocks, player, attack_system, projectiles, entities):
                entities.remove(e)

        projectiles.update(dt, entities + [player], blocks)

        if player.update(dt, blocks):
            state = "Game over"
        attack_system.update(entities + [player], blocks, projectiles, dt, player)
        room_gen.update(player)

    # --- DRAW ---
    if game_state == GameState.MENU:
        ui.draw_menu(screen)

    elif game_state == GameState.PLAYING:
        # world
        screen.fill((30, 30, 40))

        for b in blocks:
            b.draw(screen, cam)

        for e in entities:
            e.draw(screen, cam)

        projectiles.draw(screen, cam)
        
        player.draw(screen, cam)
        cam.update(player) 
        # UI
        ui.draw_player_ui(screen, player)
        ui.draw_score(screen, score)

    elif game_state == GameState.PAUSED:
        # draw game frozen underneath
        for block in room_gen.get_blocks():
            block.draw(screen, cam)
        for e in entities:
            e.draw(screen, cam)

        projectiles.draw(screen, cam)
        player.draw(screen, cam)
        
        ui.draw_player_ui(screen, player)
        ui.draw_score(screen, score)

        ui.draw_pause(screen)

    # debug: draw hitboxes
    for atk in attack_system.attacks:
        if atk.active:
            rect = attack_system.build_hitbox(atk)
            pygame.draw.rect(screen, (255, 0, 0), cam.apply(rect), 2)
    pygame.display.flip()

pygame.quit()

