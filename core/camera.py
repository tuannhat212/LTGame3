class Camera:

    def __init__(self, width, height):
        self.x = 0
        self.y = 0

        self.width = width
        self.height = height

    def update(self, target):
        # center camera on player (horizontal only)
        self.x = target.x - self.width // 2

        # optional clamp (don’t go negative)
        if self.x < 0:
            self.x = 0

    def apply(self, rect):
        return rect.move(-self.x, -self.y)