from settings import *
import pygame
from combat.attack import Attack
from entities.entity import Entity

# --- HÀM HỖ TRỢ CẮT SPRITE SHEET ---
def load_sprite_sheet(path, num_frames, scale=2):
    try:
        sheet = pygame.image.load(path).convert_alpha()
        sheet_w, sheet_h = sheet.get_size()
        frame_w = sheet_w // num_frames 
        frame_h = sheet_h
        
        frames = []
        for i in range(num_frames):
            # Cắt từng ô vuông
            frame = sheet.subsurface(pygame.Rect(i * frame_w, 0, frame_w, frame_h))
            # Phóng to ảnh cho vừa với game
            frame = pygame.transform.scale(frame, (frame_w * scale, frame_h * scale))
            frames.append(frame)
        return frames
    except Exception as e:
        print(f"Lỗi không tải được ảnh {path}: {e}")
        surf = pygame.Surface((40, 60))
        surf.fill((255, 0, 0))
        return [surf]

class FloatingText:
    def __init__(self, text, duration=2.0):
        self.text = text
        self.timer = duration
        self.duration = duration
        self.alpha = 255

    def update(self, dt):
        self.timer -= dt
        if self.timer < 0.5:
            self.alpha = int(255 * (self.timer / 0.5))
            self.alpha = max(self.alpha, 0)

    def is_dead(self):
        return self.timer <= 0
    
class Player(Entity):

    def __init__(self, x, y, w = 40, h = 60):

        super().__init__(x,y,w,h)
        self.x = x
        self.y = y
        self.w = 40  # Chiều rộng Hitbox (khung va chạm)
        self.h = 60  # Chiều cao Hitbox
        self.max_health = 100
        self.health = self.max_health
        self.vx = 0
        self.vy = 0
        self.effects = []
        self.speed = 300
        self.jump = -500
        self.is_stunned = False
        self.on_ground = False

        self.max_jumps = 2                  
        self.jumps_left = self.max_jumps    
        self.is_w_pressed = False           

        self.form = "sword"
        self.face = 1
        self.attack_cd = 0
        self.team = "player"
        self.life = 0
        self.shield = 0
        self.camera = None
        self.inventory = []
        self.messages = []
        self.is_boss = False
        # ==========================================
        # HỆ THỐNG HOẠT ẢNH (ANIMATION)
        # ==========================================
        self.current_state = "idle"  
        self.frame_index = 0         
        self.animation_speed = 10   
        
        self.animations = {
            "shield": { 
                "idle": load_sprite_sheet("assets/player/Knight/knight_idle.png", num_frames=8, scale=1),
                "walk": load_sprite_sheet("assets/player/Knight/knight_walk.png", num_frames=6, scale=1),
                "attack": load_sprite_sheet("assets/player/Knight/knight_attack.png", num_frames=4, scale=1)
            },
            "sword": { 
                "idle": load_sprite_sheet("assets/player/Jouster/jouster_idle.png", num_frames=12, scale=1),
                "walk": load_sprite_sheet("assets/player/Jouster/jouster_walk.png", num_frames=6, scale=1),
                "attack": load_sprite_sheet("assets/player/Jouster/jouster_attack.png", num_frames=3, scale=1)
            },
            "bow": { 
                "idle": load_sprite_sheet("assets/player/Archer/archer_idle.png", num_frames=6, scale=1),
                "walk": load_sprite_sheet("assets/player/Archer/archer_walk.png", num_frames=4, scale=1),
                "attack": load_sprite_sheet("assets/player/Archer/archer_attack.png", num_frames=8, scale=1)
            }
        }

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def switch_form(self, num):
        forms = ["sword", "bow", "shield"]
        self.form = forms[num]

    def update(self, dt, blocks):
        for msg in self.messages:
            msg.update(dt)

        self.messages = [m for m in self.messages if not m.is_dead()]
        if self.shield > 0:
            self.shield -= dt
        if self.health <= 0:
            if self.life > 0:
                self.life -= 1
                self.health = 30
                return False
            return True
        
        self.vy += GRAVITY * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        
        x_col, y_col = self.resolve_collision(blocks, dt)

        if self.on_ground:
            self.jumps_left = self.max_jumps

        m_x, m_y = pygame.mouse.get_pos()
        keys = pygame.key.get_pressed()
        
        # Quay mặt theo hướng di chuyển 
        if self.vx < 0: self.face = -1
        elif self.vx > 0: self.face = 1
        
        if self.parry_timer > 0:
            self.parry_timer -= dt

        if self.invincibility_timer > 0:
            self.invincibility_timer -= dt

        for e in self.effects:
            if e.update(self, dt):
                self.effects.remove(e)
                self.is_stunned = False
            else:
                if e.name == "stun": self.is_stunned = True 

        if self.attack_cd > 0:
            self.attack_cd -= dt

        if keys[pygame.K_1] and not self.is_stunned:
            self.switch_form(0)
        if keys[pygame.K_2] and not self.is_stunned:
            self.switch_form(1)
        if keys[pygame.K_3] and not self.is_stunned:
            self.switch_form(2)

        # Di chuyển và Ma sát
        if not self.is_stunned:
            if keys[pygame.K_a]:
                self.vx = -self.speed
            elif keys[pygame.K_d]:
                self.vx = self.speed
            else:
                if self.on_ground:
                    if self.vx > 0:
                        self.vx -= FRICTION
                        if self.vx < 0: self.vx = 0
                    elif self.vx < 0:
                        self.vx += FRICTION
                        if self.vx > 0: self.vx = 0
            
            if keys[pygame.K_s]:
                self.vx = 0

        # Nhảy đúp
        if keys[pygame.K_w] and not self.is_stunned:
            if not self.is_w_pressed and self.jumps_left > 0:
                self.vy = self.jump
                self.jumps_left -= 1
            self.is_w_pressed = True  
        else:
            self.is_w_pressed = False 

        # ==========================================
        # CẬP NHẬT TRẠNG THÁI HOẠT ẢNH
        # ==========================================
        # 1. Nếu đang hồi chiêu -> Chạy animation Tấn công
        if self.attack_cd > 0:
            new_state = "attack"
        # 2. Nếu đang có vận tốc ngang lớn -> Chạy animation Đi bộ
        elif abs(self.vx) > 10:
            new_state = "walk"
        # 3. Còn lại -> Chạy animation Đứng im
        else:
            new_state = "idle"

        # Nếu đổi trạng thái (ví dụ từ đi bộ sang tấn công), reset lại từ khung hình số 0
        if new_state != self.current_state:
            self.current_state = new_state
            self.frame_index = 0

        # Tăng khung hình dựa theo thời gian (dt)
        if self.current_state == "attack" and self.form == "bow":
            self.frame_index += self.animation_speed * dt * 3
        else: self.frame_index += self.animation_speed * dt
        # ==========================================

        return False

    def attack(self, attack_system, pos, projectiles):
        if self.is_stunned or self.attack_cd > 0: return
        if self.form == "shield": self.attack_cd = 1
        if self.form == "sword": self.attack_cd = 0.5
        
        # Reset frame về 0 để chiếu lại animation đánh từ đầu
        self.frame_index = 0 
        
        mx, my = pygame.mouse.get_pos()
        world_x, world_y = self.camera.screen_to_world((mx, my))
        
        # Quay mặt về hướng đánh
        self.face = 1 if world_x - self.x >= 0 else -1
        
        attack = Attack(
            owner=self,
            form=self.form,
            direction=self.face,
            posx=world_x,
            posy=world_y
        )
        if self.form == "bow":
            self.attack_cd = 0.3
            attack_system.fire_arrow(attack, projectiles)
            return
        attack_system.spawn_attack(attack)

    def take_damage(self, dmg):
        if self.shield > 0:
            self.shield -= dmg
        if self.invincibility_timer > 0: 
            return
        self.health -= dmg
        self.invincibility_timer = 0.2

    def new_item(self, item_name):
        if item_name == "reset":
            msg = FloatingText(f"You reset all chests")
        elif item_name == "nope":
            msg = FloatingText(f"You have not found all chest, it did not reset")
        else:
            self.inventory.append(item_name)
            msg = FloatingText(f"You found a {item_name}")
        self.messages.append(msg)

    def draw(self, screen, camera):
        def draw_messages(screen, camera, font  = pygame.font.SysFont("arial", 24)):
            base_x = self.rect.centerx
            base_y = self.rect.top - 30
            for i, msg in enumerate(self.messages):
                text_surf = font.render(msg.text, True, (255,255,255))
                text_surf.set_alpha(msg.alpha)
                draw_pos = camera.apply(pygame.Rect(base_x, base_y - i * 25, 0, 0))
                screen.blit(text_surf, (draw_pos.x - text_surf.get_width()//2, draw_pos.y))
                
        draw_messages(screen, self.camera)
        if self.camera is None: self.camera = camera
        
        # ==========================================
        # VẼ HOẠT ẢNH LÊN MÀN HÌNH (Đã thêm Offset)
        # ==========================================
        frames = self.animations[self.form][self.current_state]
        frame_idx = int(self.frame_index) % len(frames)
        current_image = frames[frame_idx]

        if self.face == -1:
            current_image = pygame.transform.flip(current_image, True, False)

        draw_rect = camera.apply(self.rect)
        
        # Tăng số này lên nếu nhân vật lơ lửng 
        # Giảm số này xuống nếu chân nhân vật bị lún xuống đất
        offset_y = 70
        if self.form == "sword":    
            offset_y = 140
        # Căn chỉnh hình ảnh cộng thêm khoảng offset_y vào trục Y
        img_rect = current_image.get_rect(midbottom=(draw_rect.midbottom[0], draw_rect.bottom + offset_y))
        
        screen.blit(current_image, img_rect)
        
        # Mở dòng này (bỏ dấu #) để xem lại khung va chạm màu đỏ, giúp bạn căn chỉnh offset dễ hơn
        pygame.draw.rect(screen, (255, 0, 0), draw_rect, 1)
        