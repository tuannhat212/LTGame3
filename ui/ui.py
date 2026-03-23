import pygame

class UI:
    def __init__(self):
        self.font = pygame.font.SysFont("arial", 24)
        self.big_font = pygame.font.SysFont("arial", 48)

    # ------------------------
    # HEALTH + LIVES
    # ------------------------
    def draw_player_ui(self, screen, player):

        bar_w = 200
        bar_h = 20
        x, y = 20, 20

        # avoid division issues
        if player.max_health <= 0:
            return

        # ratios
        health_ratio = max(player.health, 0) / player.max_health
        shield_ratio = player.shield / player.max_health

        # ------------------------
        # BACKGROUND (missing health)
        # ------------------------
        pygame.draw.rect(screen, (100, 0, 0), (x, y, bar_w, bar_h))

        # ------------------------
        # HEALTH (red)
        # ------------------------
        pygame.draw.rect(
            screen,
            (255, 0, 0),
            (x, y, bar_w * health_ratio, bar_h)
        )

        # ------------------------
        # SHIELD (white overlay)
        # ------------------------
        pygame.draw.rect(
            screen,
            (255, 255, 255),
            (x + bar_w * health_ratio, y, bar_w * shield_ratio, bar_h)
        )

        # outline (clean look)
        pygame.draw.rect(screen, (255,255,255), (x, y, bar_w, bar_h), 2)

        # ------------------------
        # LIVES
        # ------------------------
        text = self.font.render(f"Lives: {player.life}", True, (255,255,255))
        screen.blit(text, (20, 50))

    # ------------------------
    # SCORE
    # ------------------------
    def draw_score(self, screen, score):

        text = self.font.render(f"Score: {score}", True, (255,255,255))
        screen.blit(text, (screen.get_width() - 150, 20))

    # ------------------------
    # PAUSE SCREEN
    # ------------------------
    def draw_pause(self, screen):

        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0,0,0,150))  # transparent dark

        text = self.big_font.render("PAUSED", True, (255,255,255))
        screen.blit(text, (screen.get_width()//2 - 100, screen.get_height()//2 - 50))

    # ------------------------
    # MENU
    # ------------------------
    def draw_menu(self, screen):

        screen.fill((20,20,30))

        title = self.big_font.render("KNIGHT'S BATTLE", True, (255,255,255))
        start = self.font.render("Press ANY keys to Start", True, (200,200,200))
        stuff1 = self.font.render("w,a,s,d to move", True, (200,200,200)) 
        stuff2 = self.font.render("1,2,3 to change form", True, (200,200,200))
        stuff3 = self.font.render("left click to attack", True, (200,200,200)) 

        center_x = screen.get_width() // 2

        screen.blit(title, title.get_rect(center=(center_x, 150)))
        screen.blit(start, start.get_rect(center=(center_x, 300)))
        screen.blit(stuff1, stuff1.get_rect(center=(center_x, 400)))
        screen.blit(stuff2, stuff2.get_rect(center=(center_x, 450)))
        screen.blit(stuff3, stuff3.get_rect(center=(center_x, 500)))

    def draw_gameover(self, screen, score):

        screen.fill((20,20,30))

        title = self.big_font.render("KNIGHT'S BATTLE", True, (255,255,255))
        start = self.font.render("Press ANY keys to Restart", True, (200,200,200))
        stuff1 = self.font.render(f"Your score: {score}" , True, (200,200,200)) 

        center_x = screen.get_width() // 2

        screen.blit(title, title.get_rect(center=(center_x, 150)))
        screen.blit(start, start.get_rect(center=(center_x, 300)))
        screen.blit(stuff1, stuff1.get_rect(center=(center_x, 400)))
