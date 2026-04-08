"""子弹类"""
import pygame
from ..settings import Direction, BULLET_SPEED, COLORS


class Bullet:
    """子弹"""
    
    def __init__(self, x: int, y: int, direction: int, owner):
        self.x = x
        self.y = y
        self.direction = direction
        self.owner = owner
        self.speed = BULLET_SPEED
        self.damage = 1
        self.size = 8
        self.alive = True
        self.rect = pygame.Rect(x, y, self.size, self.size)
        
        # 根据方向设置速度分量
        self.dx = 0
        self.dy = 0
        if direction == Direction.UP:
            self.dy = -1
        elif direction == Direction.DOWN:
            self.dy = 1
        elif direction == Direction.LEFT:
            self.dx = -1
        else:
            self.dx = 1
    
    def update(self):
        """更新子弹位置"""
        if not self.alive:
            return
            
        self.x += self.dx * self.speed
        self.y += self.dy * self.speed
        self.rect.x = self.x
        self.rect.y = self.y
    
    def is_out_of_bounds(self, width: int, height: int) -> bool:
        """检查是否出界"""
        return (self.x < 0 or self.x > width or 
                self.y < 0 or self.y > height)
    
    def destroy(self):
        """销毁子弹"""
        self.alive = False
    
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        """绘制子弹 — 带发光和尾焰"""
        if not self.alive:
            return

        x = int(self.x + offset_x)
        y = int(self.y + offset_y)
        s = self.size

        from .player import PlayerTank
        if isinstance(self.owner, PlayerTank):
            color = COLORS['player']
        else:
            color = COLORS['accent']

        light = (min(255, color[0] + 60), min(255, color[1] + 60), min(255, color[2] + 60))

        # 发光光晕
        glow = pygame.Surface((s + 6, s + 6), pygame.SRCALPHA)
        pygame.draw.rect(glow, (*color, 50), (0, 0, s + 6, s + 6), border_radius=3)
        surface.blit(glow, (x - 3, y - 3))

        # 子弹主体
        pygame.draw.rect(surface, color, (x, y, s, s), border_radius=2)
        # 高光
        pygame.draw.rect(surface, light, (x + 1, y + 1, s - 3, s - 3), 1, border_radius=1)

        # 尾焰
        trail = (255, 200, 80, 120)
        trail_surf = pygame.Surface((4, 4), pygame.SRCALPHA)
        pygame.draw.rect(trail_surf, trail, (0, 0, 4, 4), border_radius=1)
        if self.direction == Direction.UP:
            surface.blit(trail_surf, (x + 2, y + s))
        elif self.direction == Direction.DOWN:
            surface.blit(trail_surf, (x + 2, y - 4))
        elif self.direction == Direction.LEFT:
            surface.blit(trail_surf, (x + s, y + 2))
        else:
            surface.blit(trail_surf, (x - 4, y + 2))
