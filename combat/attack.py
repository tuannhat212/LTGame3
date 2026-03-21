import pygame

class Attack:

    def __init__(self, owner, form, direction, duration=0.1, team="player", posx = None, posy = None):
        self.owner = owner
        self.duration = duration
        self.team = team
        self.form = form
        self.direction = direction
        self.timer = 0
        self.active = True
        self.hit_entities = set()
        self.posx = posx
        self.posy = posy

    def update(self, dt):
        self.duration -= dt