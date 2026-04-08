"""墙壁类"""
import pygame
from ..settings import TILE_SIZE, COLORS, TileType


class Wall:
    """墙壁基类"""
    
    def __init__(self, x: int, y: int, wall_type: int):
        self.x = x
        self.y = y
        self.wall_type = wall_type
        self.size = TILE_SIZE
        self.alive = True
        self.rect = pygame.Rect(x, y, self.size, self.size)
        self.blocks_tank = True
        self.blocks_bullet = True
        self.destructible = False
        
    def take_damage(self, damage: int = 1) -> bool:
        """受到伤害"""
        if self.destructible:
            self.alive = False
            return True
        return False
    
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        """绘制墙壁"""
        if not self.alive:
            return
        # 子类实现具体绘制
        pass


class BrickWall(Wall):
    """砖墙 - 可破坏"""
    
    def __init__(self, x: int, y: int):
        super().__init__(x, y, TileType.BRICK)
        self.destructible = True
        self.health = 2
        
    def take_damage(self, damage: int = 1) -> bool:
        """受到伤害"""
        self.health -= damage
        if self.health <= 0:
            self.alive = False
            return True
        return False
    
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        if not self.alive:
            return
            
        x = self.x + offset_x
        y = self.y + offset_y
        
        # 砖墙纹理
        brick_color = COLORS['brick']
        mortar_color = (100, 70, 40)
        
        pygame.draw.rect(surface, brick_color, (x, y, self.size, self.size))
        
        # 绘制砖块纹理
        brick_h = self.size // 4
        brick_w = self.size // 2
        
        for row in range(4):
            offset = brick_w // 2 if row % 2 == 1 else 0
            for col in range(3):
                bx = x + col * brick_w - offset
                by = y + row * brick_h
                if bx >= x and bx + brick_w <= x + self.size:
                    pygame.draw.rect(surface, mortar_color, 
                                   (bx, by, brick_w, brick_h), 1)
        
        # 如果受损，显示裂痕
        if self.health < 2:
            pygame.draw.line(surface, (50, 30, 20),
                           (x + 5, y + 5), (x + self.size - 5, y + self.size - 5), 2)
            pygame.draw.line(surface, (50, 30, 20),
                           (x + self.size - 5, y + 5), (x + 5, y + self.size - 5), 2)


class SteelWall(Wall):
    """钢墙 - 不可破坏"""
    
    def __init__(self, x: int, y: int):
        super().__init__(x, y, TileType.STEEL)
        self.destructible = False
        
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        if not self.alive:
            return
            
        x = self.x + offset_x
        y = self.y + offset_y
        
        # 钢墙
        pygame.draw.rect(surface, COLORS['steel'], (x, y, self.size, self.size))
        
        # 金属纹理
        highlight = (180, 180, 180)
        shadow = (80, 80, 80)
        
        # 高光
        pygame.draw.line(surface, highlight, (x, y), (x + self.size, y), 2)
        pygame.draw.line(surface, highlight, (x, y), (x, y + self.size), 2)
        
        # 阴影
        pygame.draw.line(surface, shadow, (x + self.size, y), (x + self.size, y + self.size), 2)
        pygame.draw.line(surface, shadow, (x, y + self.size), (x + self.size, y + self.size), 2)
        
        # 铆钉
        rivet_color = (60, 60, 60)
        rivet_size = 4
        margin = 8
        pygame.draw.circle(surface, rivet_color, (x + margin, y + margin), rivet_size)
        pygame.draw.circle(surface, rivet_color, (x + self.size - margin, y + margin), rivet_size)
        pygame.draw.circle(surface, rivet_color, (x + margin, y + self.size - margin), rivet_size)
        pygame.draw.circle(surface, rivet_color, (x + self.size - margin, y + self.size - margin), rivet_size)


class GrassWall(Wall):
    """草地 - 可穿越，提供隐蔽"""
    
    def __init__(self, x: int, y: int):
        super().__init__(x, y, TileType.GRASS)
        self.blocks_tank = False
        self.blocks_bullet = False
        self.destructible = False
        
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        x = self.x + offset_x
        y = self.y + offset_y
        
        # 草地背景
        pygame.draw.rect(surface, (20, 80, 20), (x, y, self.size, self.size))
        
        # 草叶纹理
        grass_colors = [(34, 139, 34), (50, 160, 50), (30, 120, 30)]
        import random
        random.seed(self.x * 100 + self.y)  # 固定随机种子保持一致
        
        for _ in range(20):
            gx = x + random.randint(2, self.size - 4)
            gy = y + random.randint(2, self.size - 4)
            color = random.choice(grass_colors)
            pygame.draw.line(surface, color, (gx, gy + 6), (gx, gy), 2)


class WaterWall(Wall):
    """水域 - 坦克不可通过，子弹可穿越"""
    
    def __init__(self, x: int, y: int):
        super().__init__(x, y, TileType.WATER)
        self.blocks_tank = True
        self.blocks_bullet = False
        self.destructible = False
        self.animation_frame = 0
        
    def update(self):
        """更新动画"""
        self.animation_frame = (self.animation_frame + 1) % 60
        
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        x = self.x + offset_x
        y = self.y + offset_y
        
        # 水面
        pygame.draw.rect(surface, COLORS['water'], (x, y, self.size, self.size))
        
        # 波纹效果
        wave_offset = (self.animation_frame // 10) % 3
        wave_color = (100, 180, 255)
        
        for i in range(3):
            wy = y + 10 + i * 14 + wave_offset * 2
            pygame.draw.arc(surface, wave_color,
                          (x + 4, wy, self.size - 8, 8),
                          0, 3.14, 2)


class IceWall(Wall):
    """冰面 - 可通过但会滑行"""
    
    def __init__(self, x: int, y: int):
        super().__init__(x, y, TileType.ICE)
        self.blocks_tank = False
        self.blocks_bullet = False
        self.destructible = False
        
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        x = self.x + offset_x
        y = self.y + offset_y
        
        # 冰面
        pygame.draw.rect(surface, COLORS['ice'], (x, y, self.size, self.size))
        
        # 冰面反光
        highlight = (220, 240, 255)
        pygame.draw.line(surface, highlight, (x + 5, y + 5), (x + 15, y + 15), 2)
        pygame.draw.line(surface, highlight, (x + 25, y + 10), (x + 35, y + 20), 2)
        pygame.draw.line(surface, highlight, (x + 10, y + 30), (x + 20, y + 40), 2)
