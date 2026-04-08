"""基地类"""
import pygame
from ..settings import TILE_SIZE, COLORS


class Base:
    """玩家基地 - 需要保护的目标"""
    
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.size = TILE_SIZE
        self.alive = True
        self.rect = pygame.Rect(x, y, self.size, self.size)
        
    def take_damage(self):
        """基地被摧毁"""
        self.alive = False
        return True
    
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        """绘制基地"""
        x = self.x + offset_x
        y = self.y + offset_y
        
        if self.alive:
            # 绘制鹰标志（基地）
            # 背景
            pygame.draw.rect(surface, (40, 40, 40), (x, y, self.size, self.size))
            
            # 鹰的简化图形
            eagle_color = COLORS['gold']
            center_x = x + self.size // 2
            center_y = y + self.size // 2
            
            # 身体
            pygame.draw.ellipse(surface, eagle_color,
                              (center_x - 12, center_y - 8, 24, 20))
            
            # 头
            pygame.draw.circle(surface, eagle_color,
                             (center_x, center_y - 12), 8)
            
            # 翅膀
            pygame.draw.polygon(surface, eagle_color, [
                (center_x - 8, center_y),
                (center_x - 20, center_y - 10),
                (center_x - 18, center_y + 5)
            ])
            pygame.draw.polygon(surface, eagle_color, [
                (center_x + 8, center_y),
                (center_x + 20, center_y - 10),
                (center_x + 18, center_y + 5)
            ])
            
            # 边框
            pygame.draw.rect(surface, COLORS['gold'], (x, y, self.size, self.size), 2)
        else:
            # 被摧毁的基地
            pygame.draw.rect(surface, (60, 60, 60), (x, y, self.size, self.size))
            
            # 残骸效果
            debris_color = (80, 80, 80)
            pygame.draw.polygon(surface, debris_color, [
                (x + 5, y + self.size - 5),
                (x + 15, y + 10),
                (x + 25, y + self.size - 10)
            ])
            pygame.draw.polygon(surface, debris_color, [
                (x + self.size - 5, y + self.size - 5),
                (x + self.size - 15, y + 15),
                (x + self.size - 25, y + self.size - 8)
            ])
            
            # 火焰效果
            flame_colors = [(255, 100, 0), (255, 200, 0), (255, 50, 0)]
            import random
            for i in range(5):
                fx = x + random.randint(10, self.size - 10)
                fy = y + random.randint(10, self.size - 15)
                color = random.choice(flame_colors)
                pygame.draw.circle(surface, color, (fx, fy), random.randint(3, 6))
            
            pygame.draw.rect(surface, COLORS['red'], (x, y, self.size, self.size), 2)
