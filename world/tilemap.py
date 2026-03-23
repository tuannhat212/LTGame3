import pygame
from world.block import Block

# Kích thước mỗi ô trong bản đồ (pixel)
TILE_SIZE = 50

# Kích thước bản đồ (200 ô)
MAP_WIDTH = 200
MAP_HEIGHT = 48

# Khởi tạo một mảng bản đồ mẫu
LEVEL_MAP_GRID = []

# Tạo trần nhà
LEVEL_MAP_GRID.append(list("X" * MAP_WIDTH))

# Tạo các dòng trống ở giữa với hai bức tường ở hai bên
for _ in range(MAP_HEIGHT - 2):
    LEVEL_MAP_GRID.append(list("X" + " " * (MAP_WIDTH - 2) + "X"))

# Thêm sàn nhà dưới cùng ĐẶC RUỘT, AN TOÀN
LEVEL_MAP_GRID.append(list("X" * MAP_WIDTH))

# --- HÀM HỖ TRỢ XÂY DỰNG NHANH ---
def add_platform(x, y, length, tile_type="X"):
    """Vẽ một dải bệ đỡ nằm ngang"""
    for i in range(length):
        if x + i < MAP_WIDTH - 1:
            LEVEL_MAP_GRID[y][x + i] = tile_type

def add_chest(x, y):
    """Đặt rương báu"""
    if x < MAP_WIDTH - 1 and y < MAP_HEIGHT - 1:
        LEVEL_MAP_GRID[y][x] = "C"

def add_lever(x, y):
    """Đặt rương báu"""
    if x < MAP_WIDTH - 1 and y < MAP_HEIGHT - 1:
        LEVEL_MAP_GRID[y][x] = "L"

# ==========================================
# THIẾT KẾ ĐỊA HÌNH MỚI (MỞ, DỄ NHẢY, THOÁNG ĐÃNG)
# ==========================================

# 1. KHU VỰC KHỞI ĐẦU: Các bậc thang thấp, dễ nhảy
add_platform(10, 44, 5)  # Bậc 1
add_platform(17, 41, 5)  # Bậc 2 (Cách 2 ô dọc, 2 ô ngang)
add_platform(24, 38, 5)  # Bậc 3
add_chest(26, 37)        # Rương 1

# Bậc thang đi xuống từ từ
add_platform(32, 40, 4)
add_platform(38, 43, 4)

add_platform(45, 42, 6)
add_platform(53, 39, 6)
add_chest(55, 38)        # Rương 2

add_platform(61, 36, 10) # Đảo lớn trên cao
add_chest(65, 35)        # Rương 3
add_chest(67, 35)        # Rương 4

add_platform(74, 38, 6)  # Bậc đi xuống
add_platform(82, 41, 6)
add_platform(90, 44, 6)

add_platform(100, 41, 8) # Tầng 1
add_platform(110, 36, 8) # Tầng 2
add_platform(100, 31, 8) # Tầng 3 (Nhảy ngược lại)
add_chest(103, 30)       # Rương 5

add_platform(115, 42, 5) # Bệ hạ cánh xuống đất an toàn
add_platform(122, 45, 5)

add_platform(145, 38, 5) # Bệ né chiêu 1
add_platform(160, 35, 5) # Bệ né chiêu 2 (cao hơn)
add_platform(175, 38, 5) # Bệ né chiêu 3

add_chest(191, 46)
add_chest(193, 46)
add_chest(195, 46)
add_lever(26,36)
# ==========================================
LEVEL_MAP = []
for row in LEVEL_MAP_GRID:
    LEVEL_MAP.append("".join(row))

class TileMap:
    def __init__(self):
        self.blocks = []
        self.map_width = 0
        self.map_height = 0
        self.load_map(LEVEL_MAP)

    def load_map(self, map_data):
        self.map_height = len(map_data) * TILE_SIZE
        self.map_width = len(map_data[0]) * TILE_SIZE if self.map_height > 0 else 0

        for row_idx, row in enumerate(map_data):
            for col_idx, tile in enumerate(row):
                x = col_idx * TILE_SIZE
                y = row_idx * TILE_SIZE

                if tile == "X":
                    self.blocks.append(Block(x, y, TILE_SIZE, TILE_SIZE, "solid"))
                elif tile == "B":
                    self.blocks.append(Block(x, y, TILE_SIZE, TILE_SIZE, "breakable"))
                elif tile == "C":
                    self.blocks.append(Block(x, y, TILE_SIZE, TILE_SIZE, "chest"))
                elif tile == "L":
                    self.blocks.append(Block(x, y, TILE_SIZE, TILE_SIZE, "lever"))

    def get_blocks(self):
        return self.blocks

    def update(self, player):
        pass