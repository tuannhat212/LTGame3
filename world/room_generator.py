from world.block import Block
import random

class RoomGenerator:

    def generate(self, index):

        blocks = []

        # --- FLOOR ---
        for i in range(20):
            blocks.append(Block(i * 100, 500, 100, 100, "solid"))

        # --- SIMPLE PLATFORMS ---
        for _ in range(5):
            x = random.randint(100, 1800)
            y = random.randint(250, 450)
            blocks.append(Block(x, y, 120, 20, "solid"))

        # --- BREAKABLE BLOCKS ---
        for _ in range(3):
            x = random.randint(200, 1700)
            y = random.randint(200, 400)
            blocks.append(Block(x, y, 80, 20, "breakable"))

        # --- CHEST ---
        if random.random() < 0.5:
            blocks.append(Block(800, 460, 40, 40, "chest"))

        # --- LEVER ---
        if random.random() < 0.3:
            blocks.append(Block(1200, 460, 40, 40, "lever"))

        return blocks