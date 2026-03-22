class Camera:

    def __init__(self, width, height):
        self.x = 0
        self.y = 0
        self.offset_x = 0
        self.offset_y = 0
        self.width = width
        self.height = height

    def update(self, player):
        deadzone_w = 200
        deadzone_h = 150

        player_x = player.rect.centerx
        player_y = player.rect.centery

        left = self.offset_x + self.width//2 - deadzone_w//2
        right = self.offset_x + self.width//2 + deadzone_w//2
        top = self.offset_y + self.height//2 - deadzone_h//2
        bottom = self.offset_y + self.height//2 + deadzone_h//2

        if player_x < left:
            self.offset_x = player_x - self.width//2 + deadzone_w//2
        elif player_x > right:
            self.offset_x = player_x - self.width//2 - deadzone_w//2

        if player_y < top:
            self.offset_y = player_y - self.height//2 + deadzone_h//2
        elif player_y > bottom:
            self.offset_y = player_y - self.height//2 - deadzone_h//2

    def apply(self, rect):
        return rect.move(int(-self.offset_x), int(-self.offset_y))
    
    def screen_to_world(self, pos):
        return (
            pos[0] + self.offset_x,
            pos[1] + self.offset_y
        )