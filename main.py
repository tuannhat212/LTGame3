import pygame
from settings import *
from entities.player import Player
from combat.attack_system import AttackSystem
from world.tilemap import TileMap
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
background_img = pygame.image.load("assets/environment-preview.png").convert()
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))

class GameState:
    PLAYING = "playing"
    PAUSED = "paused"
    MENU = "menu"
    GAMEOVER = "game_over"

def reset_game():
    # Khai báo global để các biến này có thể dùng được ở mọi nơi trong file
    global player, attack_system, tile_map, blocks, entities, projectiles, score, cam
    
    player = Player(200, 2200)
    attack_system = AttackSystem()
    
    # Khởi tạo lại bản đồ 
    tile_map = TileMap()
    blocks = tile_map.get_blocks()
    
    # Sinh lại toàn bộ quái vật
    entities = [
        ZombieEnemy(1000, 1500),
        ZombieEnemy(1000, 1500),
        MageEnemy(5500, 1500, player=player, boss=True),
        ArcherEnemy(600, 2200, boss=True,player=player)
    ]
    
    projectiles = ProjectileSystem()
    score = 0
    cam = Camera(WIDTH, HEIGHT)

ui = UI()
game_state = GameState.MENU
running = True

reset_game()
enemy_spawn_time = 10
cam = Camera(WIDTH, HEIGHT)
while running:
    dt = clock.tick(FPS) / 1000
    if enemy_spawn_time < 0:
        import random
        for i in range(random.randint(1,3)):
            enemies = ["z", "sh", "sw", "m", "a"]
            choice = random.choice(enemies)
            appe = None
            if choice == "z":
                appe = ZombieEnemy(player.x, 100, player=player)
            elif choice == "sh":
                appe = ShieldEnemy(player.x, 100, player=player)
            elif choice == "sw":
                appe = SwordEnemy(player.x, 100, player=player)
            elif choice == "m":
                appe = MageEnemy(player.x, 100, boss = True if random.randint(0,100)<5 else False, player=player)
            else:
                appe = ArcherEnemy(player.x, 100, boss = True if random.randint(0,100)<5 else False, player=player)
            entities.append(appe)
            enemy_spawn_time = 10
    else:
        enemy_spawn_time -= dt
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
            if game_state == GameState.MENU or game_state == GameState.GAMEOVER:
                if event.key:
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
                if e.form == "bow": score += 30
                if e.form == "zombie": score += 20
                if e.form == "sword": score += 30
                if e.form == "mage": score += 50
                if e.form == "shield": score += 40
                if e.is_boss: score += 100

        projectiles.update(dt, entities + [player], blocks)
        
        if player.update(dt, blocks):
            reset_game()                
            game_state = GameState.GAMEOVER 

        attack_system.update(entities + [player], blocks, projectiles, dt, player)
        tile_map.update(player)

    # --- DRAW ---
    if game_state == GameState.MENU:
        ui.draw_menu(screen)

    elif game_state == GameState.GAMEOVER:
        ui.draw_gameover(screen, score)

    elif game_state == GameState.PLAYING:
        # world
        screen.blit(background_img, (0, 0))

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
        for block in tile_map.get_blocks():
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

