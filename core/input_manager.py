import pygame

class InputManager:

    def __init__(self):
        self.keys = None
        self.mouse = None

    def update(self):
        self.keys = pygame.key.get_pressed()
        self.mouse = pygame.mouse.get_pos()
