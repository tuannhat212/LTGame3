import pygame

class UI:
    def __init__(self):
        self.font = pygame.font.SysFont("arial", 24)
        self.big_font = pygame.font.SysFont("arial", 48)

    # ------------------------
    # HEALTH + LIVES
    # ------------------------
    def draw_player_ui(self, screen, player):

        # health bar
        bar_w = 200
        bar_h = 20

        health_ratio = player.health / player.max_health

        pygame.draw.rect(screen, (100, 0, 0), (20, 20, bar_w, bar_h))
        pygame.draw.rect(screen, (255, 0, 0), (20, 20, bar_w * health_ratio, bar_h))

        # lives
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
        screen.blit(overlay, (0,0))

        text = self.big_font.render("PAUSED", True, (255,255,255))
        screen.blit(text, (screen.get_width()//2 - 100, screen.get_height()//2 - 50))

    # ------------------------
    # MENU
    # ------------------------
    def draw_menu(self, screen):

        screen.fill((20,20,30))

        title = self.big_font.render("MY GAME", True, (255,255,255))
        start = self.font.render("Press ENTER to Start", True, (200,200,200))

        screen.blit(title, (screen.get_width()//2 - 120, 150))
        screen.blit(start, (screen.get_width()//2 - 130, 300))