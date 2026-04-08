"""坦克基类"""
import pygame
from abc import ABC, abstractmethod
from ..settings import Direction, TILE_SIZE, COLORS, GAME_AREA_WIDTH, GAME_AREA_HEIGHT


class Tank(ABC):
    """坦克抽象基类"""
    
    def __init__(self, x: int, y: int, color: tuple, speed: int = 2, health: int = 1):
        self.x = x
        self.y = y
        self.color = color
        self.speed = speed
        self.health = health
        self.max_health = health
        self.direction = Direction.UP
        self.size = TILE_SIZE - 8
        self.alive = True
        self.last_shot_time = 0
        self.shoot_cooldown = 500
        self.rect = pygame.Rect(x, y, self.size, self.size)
        
    def move(self, dx: int, dy: int, walls: list = None, tanks: list = None,
             collision_checker=None):
        """移动坦克

        实体层只负责基本移动和边界检测。
        碰撞检测通过依赖注入的 collision_checker 函数实现，由调用方提供。
        
        Args:
            dx: X方向移动增量 (-1, 0, 1)
            dy: Y方向移动增量 (-1, 0, 1)
            walls: 墙壁列表（向后兼容，当 collision_checker 为 None 时使用）
            tanks: 坦克列表（向后兼容，当 collision_checker 为 None 时使用）
            collision_checker: 碰撞检测函数，签名为 (new_rect, exclude_tank) -> bool
                               返回 True 表示发生碰撞
        
        Returns:
            bool: 移动是否成功
        """
        if not self.alive:
            return False

        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed

        # 边界检测（实体自身职责）
        if new_x < 0 or new_x + self.size > GAME_AREA_WIDTH:
            return False
        if new_y < 0 or new_y + self.size > GAME_AREA_HEIGHT:
            return False

        new_rect = pygame.Rect(new_x, new_y, self.size, self.size)

        # 碰撞检测（通过依赖注入，解耦实体层与系统层）
        if collision_checker is not None:
            if collision_checker(new_rect, self):
                return False
        elif walls is not None:
            # 向后兼容：当没有提供 collision_checker 时，使用简单的内联检测
            for wall in walls:
                if wall.alive and wall.blocks_tank and new_rect.colliderect(wall.rect):
                    return False
            if tanks:
                for tank in tanks:
                    if tank is not self and tank.alive and new_rect.colliderect(tank.rect):
                        return False

        self.x = new_x
        self.y = new_y
        self.rect.x = new_x
        self.rect.y = new_y
        return True
    
    def can_shoot(self, current_time: int) -> bool:
        """检查是否可以射击"""
        return current_time - self.last_shot_time >= self.shoot_cooldown
    
    def shoot(self, current_time: int):
        """发射子弹"""
        if not self.can_shoot(current_time) or not self.alive:
            return None
            
        self.last_shot_time = current_time
        
        # 计算子弹起始位置
        bullet_size = 8
        if self.direction == Direction.UP:
            bx = self.x + self.size // 2 - bullet_size // 2
            by = self.y - bullet_size
        elif self.direction == Direction.DOWN:
            bx = self.x + self.size // 2 - bullet_size // 2
            by = self.y + self.size
        elif self.direction == Direction.LEFT:
            bx = self.x - bullet_size
            by = self.y + self.size // 2 - bullet_size // 2
        else:  # RIGHT
            bx = self.x + self.size
            by = self.y + self.size // 2 - bullet_size // 2
            
        from .bullet import Bullet
        return Bullet(bx, by, self.direction, self)
    
    def take_damage(self, damage: int = 1):
        """受到伤害"""
        self.health -= damage
        if self.health <= 0:
            self.alive = False
            return True
        return False
    
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        """绘制坦克 — 精细像素风格"""
        if not self.alive:
            return

        x = self.x + offset_x
        y = self.y + offset_y
        s = self.size

        # 颜色变体
        base = self.color
        dark = (max(0, base[0] - 50), max(0, base[1] - 50), max(0, base[2] - 50))
        light = (min(255, base[0] + 40), min(255, base[1] + 40), min(255, base[2] + 40))
        track_base = (55, 55, 55)
        track_dark = (35, 35, 35)
        barrel_base = (90, 90, 90)
        barrel_light = (120, 120, 120)

        # ── 履带 ──
        if self.direction in [Direction.UP, Direction.DOWN]:
            # 左履带
            pygame.draw.rect(surface, track_base, (x, y + 2, 10, s - 4))
            pygame.draw.rect(surface, track_dark, (x, y + 2, 10, s - 4), 1)
            for i in range(0, s - 4, 6):
                pygame.draw.line(surface, track_dark, (x + 1, y + 2 + i), (x + 9, y + 2 + i), 1)
            # 右履带
            pygame.draw.rect(surface, track_base, (x + s - 10, y + 2, 10, s - 4))
            pygame.draw.rect(surface, track_dark, (x + s - 10, y + 2, 10, s - 4), 1)
            for i in range(0, s - 4, 6):
                pygame.draw.line(surface, track_dark, (x + s - 9, y + 2 + i), (x + s - 1, y + 2 + i), 1)
        else:
            # 上履带
            pygame.draw.rect(surface, track_base, (x + 2, y, s - 4, 10))
            pygame.draw.rect(surface, track_dark, (x + 2, y, s - 4, 10), 1)
            for i in range(0, s - 4, 6):
                pygame.draw.line(surface, track_dark, (x + 2 + i, y + 1), (x + 2 + i, y + 9), 1)
            # 下履带
            pygame.draw.rect(surface, track_base, (x + 2, y + s - 10, s - 4, 10))
            pygame.draw.rect(surface, track_dark, (x + 2, y + s - 10, s - 4, 10), 1)
            for i in range(0, s - 4, 6):
                pygame.draw.line(surface, track_dark, (x + 2 + i, y + s - 9), (x + 2 + i, y + s - 1), 1)

        # ── 车体 ──
        body_rect = pygame.Rect(x + 8, y + 8, s - 16, s - 16)
        pygame.draw.rect(surface, base, body_rect)
        # 顶部/左侧高光
        pygame.draw.line(surface, light, (body_rect.left, body_rect.top),
                         (body_rect.right - 1, body_rect.top), 1)
        pygame.draw.line(surface, light, (body_rect.left, body_rect.top),
                         (body_rect.left, body_rect.bottom - 1), 1)
        # 底部/右侧阴影
        pygame.draw.line(surface, dark, (body_rect.left, body_rect.bottom - 1),
                         (body_rect.right - 1, body_rect.bottom - 1), 1)
        pygame.draw.line(surface, dark, (body_rect.right - 1, body_rect.top),
                         (body_rect.right - 1, body_rect.bottom - 1), 1)

        # ── 炮塔 ──
        turret_s = s // 3
        tx = x + (s - turret_s) // 2
        ty = y + (s - turret_s) // 2
        pygame.draw.rect(surface, light, (tx, ty, turret_s, turret_s))
        pygame.draw.rect(surface, dark, (tx, ty, turret_s, turret_s), 1)

        # ── 炮管 ──
        cx = x + s // 2
        cy = y + s // 2
        blen = s // 2 + 6
        bw = 6
        if self.direction == Direction.UP:
            br = pygame.Rect(cx - bw // 2, y - 2, bw, blen)
        elif self.direction == Direction.DOWN:
            br = pygame.Rect(cx - bw // 2, cy, bw, blen)
        elif self.direction == Direction.LEFT:
            br = pygame.Rect(x - 2, cy - bw // 2, blen, bw)
        else:
            br = pygame.Rect(cx, cy - bw // 2, blen, bw)
        pygame.draw.rect(surface, barrel_base, br)
        # 炮管高光
        if self.direction in [Direction.UP, Direction.DOWN]:
            pygame.draw.line(surface, barrel_light, (br.left + 1, br.top), (br.left + 1, br.bottom), 1)
        else:
            pygame.draw.line(surface, barrel_light, (br.left, br.top + 1), (br.right, br.top + 1), 1)

        # ── 血条 ──
        if self.health < self.max_health:
            hw = s
            hh = 3
            hx = x
            hy = y - 6
            pygame.draw.rect(surface, (60, 20, 20), (hx, hy, hw, hh))
            cw = int(hw * (self.health / self.max_health))
            pygame.draw.rect(surface, COLORS['green'], (hx, hy, cw, hh))
    
    @abstractmethod
    def update(self, *args, **kwargs):
        """更新坦克状态"""
        pass
