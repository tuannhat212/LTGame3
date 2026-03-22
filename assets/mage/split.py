import pygame
import sys

class SkeletonPlayer:
    def __init__(self, image_path, frame_count, speed):
        # 1. Load the sheet
        self.sheet = pygame.image.load(image_path).convert_alpha()
        
        # 2. Calculate frame dimensions
        self.frame_count = frame_count
        self.width = self.sheet.get_width() // frame_count
        self.height = self.sheet.get_height()
        
        # 3. Cut the frames into a list
        self.frames = []
        for i in range(frame_count):
            rect = pygame.Rect(i * self.width, 0, self.width, self.height)
            frame = self.sheet.subsurface(rect)
            
            # Scale it up x3 so it's easier to see
            scaled_frame = pygame.transform.scale(frame, (self.width * 3, self.height * 3))
            self.frames.append(scaled_frame)

        self.index = 0
        self.speed = speed # Lower is faster
        self.counter = 0

    def update(self):
        # Handle animation timing
        self.counter += 1
        if self.counter >= self.speed:
            self.counter = 0
            self.index = (self.index + 1) % self.frame_count
            if self.index == 4: self.index = 0

    def draw(self, surface, x, y):
        surface.blit(self.frames[self.index], (x, y))

def main():
    pygame.init()
    screen = pygame.display.set_mode((600, 400))
    pygame.display.set_caption("Skeleton Animation")
    clock = pygame.time.Clock()

    # Initialize the skeleton (13 frames in your image)
    # Speed of 5 means change frame every 5 game ticks
    skeleton = SkeletonPlayer("attack.png", frame_count=20, speed=10)

    while True:
        screen.fill((50, 50, 50)) # Dark grey background

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # Update logic
        skeleton.update()

        # Draw logic (centered)
        skeleton.draw(screen, 250, 150)

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()