"""关卡管理系统 — 数据驱动，从外部 JSON 加载关卡配置"""
import json
import os
import random
import pygame
from ..settings import TILE_SIZE
from ..entities.wall import BrickWall, SteelWall, GrassWall, WaterWall, IceWall
from ..entities.base import Base
from ..entities.player import PlayerTank
from ..entities.enemy import EnemyTank


class LevelManager:
    """关卡管理器"""

    # 关卡数据文件路径
    _DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)))), 'data')
    _LEVELS_FILE = os.path.join(_DATA_DIR, 'levels.json')

    def __init__(self):
        self.current_level = 0
        self.walls = []
        self.base = None
        self.player = None
        self.enemies = []
        self.enemy_spawn_queue = []
        self.enemy_spawn_points = []
        self.player_spawn_point = (0, 0)
        self.spawn_timer = 0
        self.spawn_interval = 3000
        self.max_enemies_on_screen = 4
        self._levels = self._load_levels_data()

    def _load_levels_data(self) -> list:
        """从 JSON 文件加载关卡数据"""
        try:
            with open(self._LEVELS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('levels', [])
        except (FileNotFoundError, json.JSONDecodeError):
            # 回退到内置默认关卡
            return self._get_fallback_levels()

    def _get_fallback_levels(self) -> list:
        """内置回退关卡（当 JSON 文件不可用时）"""
        return [{
            'name': 'Default Level',
            'enemies': [['basic', 4], ['fast', 2]],
            'map': [
                "E 0 0 0 0 0 E 0 0 0 0 0 E",
                "0 0 1 1 0 0 0 0 0 1 1 0 0",
                "0 0 1 1 0 0 0 0 0 1 1 0 0",
                "0 0 0 0 0 1 1 1 0 0 0 0 0",
                "1 1 0 0 0 1 1 1 0 0 0 1 1",
                "0 0 0 1 1 0 0 0 1 1 0 0 0",
                "0 0 0 1 1 0 0 0 1 1 0 0 0",
                "1 1 0 0 0 0 0 0 0 0 0 1 1",
                "0 0 0 0 1 1 1 1 1 0 0 0 0",
                "0 0 1 0 1 0 0 0 1 0 1 0 0",
                "0 0 1 0 0 0 0 0 0 0 1 0 0",
                "0 0 0 0 0 1 1 1 0 0 0 0 0",
                "0 0 0 0 0 1 9 1 0 0 0 0 P",
            ]
        }]

    def load_level(self, level_num: int) -> bool:
        """加载关卡"""
        if level_num >= len(self._levels):
            return False

        self.current_level = level_num
        level_data = self._levels[level_num]

        # 清空现有数据
        self.walls = []
        self.enemies = []
        self.enemy_spawn_points = []
        self.enemy_spawn_queue = []

        # 解析地图
        map_data = level_data['map']

        for row_idx, row in enumerate(map_data):
            tiles = row.split()
            for col_idx, tile in enumerate(tiles):
                x = col_idx * TILE_SIZE
                y = row_idx * TILE_SIZE

                if tile == '1':
                    self.walls.append(BrickWall(x, y))
                elif tile == '2':
                    self.walls.append(SteelWall(x, y))
                elif tile == '3':
                    self.walls.append(GrassWall(x, y))
                elif tile == '4':
                    self.walls.append(WaterWall(x, y))
                elif tile == '5':
                    self.walls.append(IceWall(x, y))
                elif tile == '9':
                    self.base = Base(x, y)
                elif tile == 'P':
                    self.player_spawn_point = (x, y)
                elif tile == 'E':
                    self.enemy_spawn_points.append((x, y))

        # 创建玩家
        px, py = self.player_spawn_point
        self.player = PlayerTank(px, py)

        # 准备敌人生成队列
        for enemy_type, count in level_data['enemies']:
            for _ in range(count):
                self.enemy_spawn_queue.append(enemy_type)

        random.shuffle(self.enemy_spawn_queue)

        # 初始生成敌人
        for _ in range(min(2, len(self.enemy_spawn_queue))):
            self._spawn_enemy()

        return True

    def _spawn_enemy(self):
        """生成敌人"""
        if not self.enemy_spawn_queue:
            return None

        if len(self.enemies) >= self.max_enemies_on_screen:
            return None

        spawn_point = random.choice(self.enemy_spawn_points)

        spawn_rect = pygame.Rect(spawn_point[0], spawn_point[1], TILE_SIZE, TILE_SIZE)
        for enemy in self.enemies:
            if enemy.alive and enemy.rect.colliderect(spawn_rect):
                return None
        if self.player and self.player.alive and self.player.rect.colliderect(spawn_rect):
            return None

        enemy_type = self.enemy_spawn_queue.pop(0)
        enemy = EnemyTank(spawn_point[0], spawn_point[1], enemy_type)
        self.enemies.append(enemy)
        return enemy

    def update(self, current_time: int):
        """更新关卡状态"""
        if current_time - self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = current_time
            self._spawn_enemy()

        self.enemies = [e for e in self.enemies if e.alive]

        for wall in self.walls:
            if hasattr(wall, 'update'):
                wall.update()

    def is_level_complete(self) -> bool:
        """检查关卡是否完成"""
        return (len(self.enemy_spawn_queue) == 0 and
                len([e for e in self.enemies if e.alive]) == 0)

    def get_remaining_enemies(self) -> int:
        """获取剩余敌人数量"""
        return len(self.enemy_spawn_queue) + len([e for e in self.enemies if e.alive])

    def get_total_levels(self) -> int:
        """获取总关卡数"""
        return len(self._levels)
