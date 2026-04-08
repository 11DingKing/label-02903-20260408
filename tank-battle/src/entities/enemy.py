"""敌方坦克"""
import pygame
import random
from .tank import Tank
from ..settings import Direction, ENEMY_TYPES, GAME_AREA_WIDTH, GAME_AREA_HEIGHT


class EnemyTank(Tank):
    """敌方AI坦克"""
    
    def __init__(self, x: int, y: int, enemy_type: str = 'basic'):
        config = ENEMY_TYPES.get(enemy_type, ENEMY_TYPES['basic'])
        super().__init__(x, y, config['color'], config['speed'], config['health'])
        self.enemy_type = enemy_type
        self.score_value = config['score']
        self.direction = Direction.DOWN
        
        # AI 行为参数
        self.move_timer = 0
        self.move_duration = random.randint(500, 2000)
        self.shoot_chance = 0.02  # 每帧射击概率
        self.change_direction_chance = 0.01
        
        # 闪烁效果（刚生成时）
        self.spawn_time = pygame.time.get_ticks()
        self.spawn_blink_duration = 1000
        
    def update(self, current_time: int, walls: list = None, tanks: list = None, 
               player_pos: tuple = None, collision_checker=None):
        """更新敌人AI
        
        Args:
            current_time: 当前时间
            walls: 墙壁列表（向后兼容）
            tanks: 坦克列表（向后兼容）
            player_pos: 玩家位置
            collision_checker: 碰撞检测函数（推荐使用）
        """
        if not self.alive:
            return None
            
        bullet = None
        
        # 移动逻辑
        self.move_timer += 16  # 假设60fps
        
        if self.move_timer >= self.move_duration or random.random() < self.change_direction_chance:
            self._change_direction(player_pos)
            self.move_timer = 0
            self.move_duration = random.randint(500, 2000)
        
        # 尝试移动
        dx, dy = self._get_direction_delta()
        if not self.move(dx, dy, walls, tanks, collision_checker=collision_checker):
            # 碰到障碍物，换方向
            self._change_direction(player_pos)
        
        # 射击逻辑
        if random.random() < self.shoot_chance:
            bullet = self.shoot(current_time)
            
        return bullet
    
    def _get_direction_delta(self) -> tuple:
        """获取当前方向的移动增量"""
        if self.direction == Direction.UP:
            return 0, -1
        elif self.direction == Direction.DOWN:
            return 0, 1
        elif self.direction == Direction.LEFT:
            return -1, 0
        else:
            return 1, 0
    
    def _change_direction(self, player_pos: tuple = None):
        """改变方向"""
        # 有一定概率朝向玩家
        if player_pos and random.random() < 0.3:
            self._aim_at_player(player_pos)
        else:
            # 随机方向
            self.direction = random.choice([
                Direction.UP, Direction.DOWN, 
                Direction.LEFT, Direction.RIGHT
            ])
    
    def _aim_at_player(self, player_pos: tuple):
        """瞄准玩家"""
        px, py = player_pos
        dx = px - self.x
        dy = py - self.y
        
        if abs(dx) > abs(dy):
            self.direction = Direction.RIGHT if dx > 0 else Direction.LEFT
        else:
            self.direction = Direction.DOWN if dy > 0 else Direction.UP
    
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        """绘制敌方坦克"""
        if not self.alive:
            return
            
        current_time = pygame.time.get_ticks()
        
        # 生成时闪烁效果
        if current_time - self.spawn_time < self.spawn_blink_duration:
            if (current_time // 100) % 2 == 0:
                return
        
        super().draw(surface, offset_x, offset_y)
        
        # 绘制敌人类型标识
        x = self.x + offset_x
        y = self.y + offset_y
        
        if self.enemy_type == 'fast':
            # 快速坦克 - 闪电标记
            pygame.draw.line(surface, (255, 255, 0),
                           (x + self.size // 2 - 4, y + self.size // 2 - 6),
                           (x + self.size // 2 + 4, y + self.size // 2 + 6), 2)
        elif self.enemy_type == 'heavy':
            # 重型坦克 - 盾牌标记
            pygame.draw.circle(surface, (100, 200, 100),
                             (x + self.size // 2, y + self.size // 2), 6, 2)
        elif self.enemy_type == 'armor':
            # 装甲坦克 - 星星标记
            pygame.draw.polygon(surface, (255, 100, 100), [
                (x + self.size // 2, y + self.size // 2 - 6),
                (x + self.size // 2 + 6, y + self.size // 2 + 6),
                (x + self.size // 2 - 6, y + self.size // 2 + 6)
            ], 2)
