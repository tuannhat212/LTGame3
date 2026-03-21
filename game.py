import pygame
from settings import FPS
from core.state_manager import StateManager

class Game:
    def __init__(self):
        self.clock = pygame.time.Clock()
        self.running = True
        self.state_manager = StateManager()

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.render()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            self.state_manager.handle_event(event)

    def update(self):
        self.state_manager.update()

    def render(self):
        self.state_manager.render()
        pygame.display.flip()
