"""道具类"""
import pygame
import math
from ..settings import TILE_SIZE, COLORS, PowerUpType


class PowerUp:
    """游戏道具"""
    
    def __init__(self, x: int, y: int, powerup_type: str):
        self.x = x
        self.y = y
        self.powerup_type = powerup_type
        self.size = TILE_SIZE - 8
        self.alive = True
        self.rect = pygame.Rect(x, y, self.size, self.size)
        self.spawn_time = pygame.time.get_ticks()
        self.duration = 10000  # 10秒后消失
        self.animation_frame = 0
        
        # 道具颜色
        self.colors = {
            PowerUpType.STAR: COLORS['gold'],
            PowerUpType.TANK: COLORS['player'],
            PowerUpType.BOMB: COLORS['accent'],
            PowerUpType.SHIELD: (100, 200, 255),
            PowerUpType.TIMER: (200, 100, 255),
        }
        
    def update(self, current_time: int):
        """更新道具状态"""
        self.animation_frame += 1
        
        # 检查是否过期
        if current_time - self.spawn_time > self.duration:
            self.alive = False
            
    def collect(self):
        """被收集"""
        self.alive = False
        return self.powerup_type
    
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        """绘制道具"""
        if not self.alive:
            return
            
        x = self.x + offset_x
        y = self.y + offset_y
        
        # 闪烁效果
        if (self.animation_frame // 10) % 2 == 0:
            alpha = 255
        else:
            alpha = 200
            
        color = self.colors.get(self.powerup_type, COLORS['gold'])
        
        # 背景光晕
        glow_size = self.size + 8 + int(math.sin(self.animation_frame * 0.1) * 4)
        glow_rect = pygame.Rect(
            x - 4 - int(math.sin(self.animation_frame * 0.1) * 2),
            y - 4 - int(math.sin(self.animation_frame * 0.1) * 2),
            glow_size, glow_size
        )
        pygame.draw.rect(surface, (color[0] // 3, color[1] // 3, color[2] // 3), glow_rect)
        
        # 道具背景
        pygame.draw.rect(surface, (40, 40, 60), (x, y, self.size, self.size))
        pygame.draw.rect(surface, color, (x, y, self.size, self.size), 2)
        
        # 绘制道具图标
        center_x = x + self.size // 2
        center_y = y + self.size // 2
        
        if self.powerup_type == PowerUpType.STAR:
            # 星星
            self._draw_star(surface, center_x, center_y, 12, color)
            
        elif self.powerup_type == PowerUpType.TANK:
            # 坦克图标
            pygame.draw.rect(surface, color, (center_x - 8, center_y - 6, 16, 12))
            pygame.draw.rect(surface, color, (center_x - 2, center_y - 12, 4, 8))
            
        elif self.powerup_type == PowerUpType.BOMB:
            # 炸弹
            pygame.draw.circle(surface, color, (center_x, center_y + 2), 10)
            pygame.draw.line(surface, COLORS['gold'], 
                           (center_x, center_y - 8), (center_x + 4, center_y - 14), 2)
            
        elif self.powerup_type == PowerUpType.SHIELD:
            # 盾牌
            pygame.draw.polygon(surface, color, [
                (center_x, center_y - 12),
                (center_x + 10, center_y - 6),
                (center_x + 10, center_y + 4),
                (center_x, center_y + 12),
                (center_x - 10, center_y + 4),
                (center_x - 10, center_y - 6)
            ], 2)
            
        elif self.powerup_type == PowerUpType.TIMER:
            # 时钟
            pygame.draw.circle(surface, color, (center_x, center_y), 10, 2)
            pygame.draw.line(surface, color, (center_x, center_y), (center_x, center_y - 6), 2)
            pygame.draw.line(surface, color, (center_x, center_y), (center_x + 4, center_y + 2), 2)
    
    def _draw_star(self, surface, cx, cy, size, color):
        """绘制五角星"""
        points = []
        for i in range(5):
            # 外点
            angle = math.radians(i * 72 - 90)
            points.append((
                cx + int(size * math.cos(angle)),
                cy + int(size * math.sin(angle))
            ))
            # 内点
            angle = math.radians(i * 72 - 90 + 36)
            points.append((
                cx + int(size * 0.4 * math.cos(angle)),
                cy + int(size * 0.4 * math.sin(angle))
            ))
        pygame.draw.polygon(surface, color, points)
