import random
from world.block import Block

class RoomGenerator:

    def __init__(self):
        self.rooms = []  # list of (start_x, end_x, blocks)
        self.room_index = 0

        self.spawn_initial_rooms()

    # ------------------------
    # INITIAL SETUP
    # ------------------------
    def spawn_initial_rooms(self):
        x = 0
        for _ in range(3):  # start with 3 rooms
            self.add_room(x)
            x = self.rooms[-1][1]

    # ------------------------
    # ADD ROOM
    # ------------------------
    def add_room(self, start_x):

        width = random.randint(2000, 10000)
        end_x = start_x + width

        blocks = []

        # decide room type
        if self.room_index % 10 == 9:
            room_type = "boss"
        else:
            room_type = random.choice(["puzzle"])

        # --- FLOOR ---
        for x in range(start_x, end_x, 100):
            blocks.append(Block(x, 500, 100, 100, "solid"))

        # --- GENERATION ---
        blocks += self.generate_content(start_x, end_x, room_type)

        self.rooms.append((start_x, end_x, blocks))
        self.room_index += 1

    # ------------------------
    # ROOM CONTENT
    # ------------------------
    def generate_content(self, start_x, end_x, room_type):

        blocks = []

        # platforms
        for _ in range(random.randint(5, 15)):
            x = random.randint(start_x + 100, end_x - 200)
            y = random.randint(200, 450)
            w = random.randint(100, 300)

            block_type = random.choice(["solid", "breakable"])
            blocks.append(Block(x, y, w, 20, block_type))

        # special types
        if room_type == "treasure":
            for _ in range(random.randint(1, 3)):
                x = random.randint(start_x + 100, end_x - 100)
                blocks.append(Block(x, 460, 40, 40, "chest"))

        elif room_type == "parkour":
            for _ in range(3):
                x = random.randint(start_x, end_x)
                blocks.append(Block(x, -100, 40, 600, "breakable"))

        elif room_type == "trap":
            x = start_x
            while x < end_x:
                blocks.append(Block(x, -100, 40, 600, "breakable"))
                x += 600

        elif room_type == "puzzle":
            x = random.randint(start_x + 200, end_x - 200)

            # blocking wall
            z = Block(x + 200, -100, 40, 600, "solid")
            blocks.append(z)
            
            blocks.append(Block(x, 460, 40, 40, "lever", z))

        elif room_type == "boss":
            # arena style
            mid = (start_x + end_x) // 2
            blocks.append(Block(mid - 200, 350, 400, 50, "solid"))

            # cover
            for _ in range(6):
                x = random.randint(start_x, end_x)
                blocks.append(Block(x, 300, 40, 200, random.choice(["solid", "breakable"])))

        return blocks

    # ------------------------
    # UPDATE WORLD
    # ------------------------
    def update(self, player):

        px = player.rect.centerx

        # --- ADD ROOMS RIGHT ---
        while px > self.rooms[-1][1] - 1000:
            self.add_room(self.rooms[-1][1])

        # --- ADD ROOMS LEFT ---
        while px < self.rooms[0][0] + 1000:
            new_start = self.rooms[0][0] - random.randint(2000, 10000)
            self.add_room_left(new_start)

        # --- REMOVE FAR ROOMS ---
        self.rooms = [
            (s, e, b) for (s, e, b) in self.rooms
            if abs((s + e)//2 - px) < 11000
        ]

    # ------------------------
    # ADD LEFT SIDE ROOM
    # ------------------------
    def add_room_left(self, start_x):

        width = random.randint(2000, 10000)
        end_x = start_x + width

        blocks = []

        for x in range(start_x, end_x, 100):
            blocks.append(Block(x, 500, 100, 100, "solid"))

        blocks += self.generate_content(start_x, end_x, "normal")

        self.rooms.insert(0, (start_x, end_x, blocks))

    # ------------------------
    # GET ALL BLOCKS
    # ------------------------
    def get_blocks(self):
        all_blocks = []
        for _, _, blocks in self.rooms:
            all_blocks.extend(blocks)
        return all_blocks