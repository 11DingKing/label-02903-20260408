"""玩家坦克"""
import pygame
from .tank import Tank
from ..settings import Direction, COLORS, PLAYER_SPEED, PLAYER_LIVES


class PlayerTank(Tank):
    """玩家控制的坦克"""
    
    def __init__(self, x: int, y: int):
        super().__init__(x, y, COLORS['player'], PLAYER_SPEED, health=1)
        self.lives = PLAYER_LIVES
        self.power_level = 0  # 0-3 升级等级
        self.shield_time = 0  # 护盾剩余时间
        self.spawn_x = x
        self.spawn_y = y
        self.respawn_timer = 0
        self.invincible_time = 3000  # 重生无敌时间
        self.spawn_time = pygame.time.get_ticks()
        
    def handle_input(self, keys: pygame.key.ScancodeWrapper, walls: list = None, 
                     tanks: list = None, collision_checker=None):
        """处理玩家输入
        
        Args:
            keys: 按键状态
            walls: 墙壁列表（向后兼容）
            tanks: 坦克列表（向后兼容）
            collision_checker: 碰撞检测函数（推荐使用）
        """
        if not self.alive:
            return
            
        dx, dy = 0, 0
        
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy = -1
            self.direction = Direction.UP
        elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy = 1
            self.direction = Direction.DOWN
        elif keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx = -1
            self.direction = Direction.LEFT
        elif keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx = 1
            self.direction = Direction.RIGHT
            
        if dx != 0 or dy != 0:
            self.move(dx, dy, walls, tanks, collision_checker=collision_checker)
    
    def shoot(self, current_time: int):
        """发射子弹（根据等级可能发射多颗）"""
        bullet = super().shoot(current_time)
        if bullet:
            # 根据等级提升子弹威力
            if self.power_level >= 2:
                bullet.damage = 2
            if self.power_level >= 3:
                bullet.speed = 12
        return bullet
    
    def upgrade(self):
        """升级坦克"""
        if self.power_level < 3:
            self.power_level += 1
            # 升级效果
            if self.power_level == 1:
                self.shoot_cooldown = 400
            elif self.power_level == 2:
                self.shoot_cooldown = 300
            elif self.power_level == 3:
                self.shoot_cooldown = 250
                self.speed = PLAYER_SPEED + 1
    
    def add_shield(self, duration: int = 10000):
        """添加护盾"""
        self.shield_time = pygame.time.get_ticks() + duration
    
    def is_invincible(self, current_time: int) -> bool:
        """检查是否无敌"""
        # 重生无敌
        if current_time - self.spawn_time < self.invincible_time:
            return True
        # 护盾无敌
        if current_time < self.shield_time:
            return True
        return False
    
    def take_damage(self, damage: int = 1):
        """受到伤害"""
        current_time = pygame.time.get_ticks()
        if self.is_invincible(current_time):
            return False
            
        self.alive = False
        self.lives -= 1
        return True
    
    def respawn(self):
        """重生"""
        if self.lives > 0:
            self.x = self.spawn_x
            self.y = self.spawn_y
            self.rect.x = self.spawn_x
            self.rect.y = self.spawn_y
            self.direction = Direction.UP
            self.alive = True
            self.health = 1
            self.spawn_time = pygame.time.get_ticks()
            # 重生后降级
            self.power_level = max(0, self.power_level - 1)
            self.shoot_cooldown = 500 - self.power_level * 50
            return True
        return False
    
    def update(self, current_time: int):
        """更新玩家状态"""
        pass
    
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        """绘制玩家坦克"""
        if not self.alive:
            return
            
        super().draw(surface, offset_x, offset_y)
        
        current_time = pygame.time.get_ticks()
        
        # 绘制无敌效果
        if self.is_invincible(current_time):
            # 闪烁的护盾效果
            if (current_time // 100) % 2 == 0:
                shield_rect = pygame.Rect(
                    self.x + offset_x - 4,
                    self.y + offset_y - 4,
                    self.size + 8,
                    self.size + 8
                )
                pygame.draw.rect(surface, COLORS['gold'], shield_rect, 2)
        
        # 绘制等级标识
        if self.power_level > 0:
            star_x = self.x + offset_x + self.size // 2
            star_y = self.y + offset_y + self.size + 2
            for i in range(self.power_level):
                pygame.draw.circle(surface, COLORS['gold'], 
                                 (star_x - 8 + i * 8, star_y), 3)
