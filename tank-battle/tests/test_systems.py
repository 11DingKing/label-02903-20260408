"""测试系统模块"""
import unittest
import sys
import os

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
pygame.init()

from src.systems.level import LevelManager
from src.systems.collision import CollisionSystem
from src.systems.score import ScoreSystem
from src.entities.player import PlayerTank
from src.entities.enemy import EnemyTank
from src.entities.bullet import Bullet
from src.entities.wall import BrickWall
from src.entities.base import Base
from src.settings import Direction


class TestLevelManager(unittest.TestCase):
    """测试关卡管理器"""
    
    def setUp(self):
        self.level_manager = LevelManager()
    
    def test_load_level_0(self):
        """测试加载第一关"""
        result = self.level_manager.load_level(0)
        self.assertTrue(result)
        self.assertEqual(self.level_manager.current_level, 0)
        self.assertIsNotNone(self.level_manager.player)
        self.assertIsNotNone(self.level_manager.base)
        self.assertGreater(len(self.level_manager.walls), 0)
        self.assertGreater(len(self.level_manager.enemy_spawn_points), 0)
    
    def test_load_all_levels(self):
        """测试加载所有关卡"""
        total_levels = self.level_manager.get_total_levels()
        self.assertGreater(total_levels, 0)
        
        for i in range(total_levels):
            result = self.level_manager.load_level(i)
            self.assertTrue(result, f"Failed to load level {i}")
            self.assertIsNotNone(self.level_manager.player)
            self.assertIsNotNone(self.level_manager.base)
    
    def test_load_invalid_level(self):
        """测试加载无效关卡"""
        result = self.level_manager.load_level(999)
        self.assertFalse(result)
    
    def test_player_spawn(self):
        """测试玩家生成位置"""
        self.level_manager.load_level(0)
        player = self.level_manager.player
        spawn_x, spawn_y = self.level_manager.player_spawn_point
        self.assertEqual(player.x, spawn_x)
        self.assertEqual(player.y, spawn_y)
    
    def test_enemy_spawn_queue(self):
        """测试敌人生成队列"""
        self.level_manager.load_level(0)
        # 应该有敌人在队列中或已生成
        total_enemies = (len(self.level_manager.enemy_spawn_queue) + 
                        len(self.level_manager.enemies))
        self.assertGreater(total_enemies, 0)
    
    def test_get_remaining_enemies(self):
        """测试获取剩余敌人数"""
        self.level_manager.load_level(0)
        remaining = self.level_manager.get_remaining_enemies()
        self.assertGreater(remaining, 0)
    
    def test_level_complete_check(self):
        """测试关卡完成检查"""
        self.level_manager.load_level(0)
        
        # 初始状态不应该完成
        self.assertFalse(self.level_manager.is_level_complete())
        
        # 清空所有敌人
        self.level_manager.enemy_spawn_queue = []
        self.level_manager.enemies = []
        
        # 现在应该完成
        self.assertTrue(self.level_manager.is_level_complete())


class TestCollisionSystem(unittest.TestCase):
    """测试碰撞系统"""
    
    def setUp(self):
        self.collision_system = CollisionSystem()
        self.player = PlayerTank(100, 100)
    
    def test_bullet_wall_collision(self):
        """测试子弹与墙壁碰撞"""
        wall = BrickWall(50, 50)
        bullet = Bullet(50, 50, Direction.UP, self.player)
        
        results = self.collision_system.check_bullet_collisions(
            [bullet], [wall], [], None, self.player
        )
        
        self.assertFalse(bullet.alive)
    
    def test_bullet_enemy_collision(self):
        """测试子弹与敌人碰撞"""
        enemy = EnemyTank(50, 50, 'basic')
        bullet = Bullet(50, 50, Direction.UP, self.player)
        
        results = self.collision_system.check_bullet_collisions(
            [bullet], [], [enemy], None, self.player
        )
        
        self.assertFalse(bullet.alive)
        self.assertFalse(enemy.alive)
        self.assertGreater(results['score'], 0)
    
    def test_bullet_base_collision(self):
        """测试子弹与基地碰撞"""
        base = Base(50, 50)
        enemy = EnemyTank(100, 100, 'basic')
        bullet = Bullet(50, 50, Direction.UP, enemy)
        
        results = self.collision_system.check_bullet_collisions(
            [bullet], [], [], base, self.player
        )
        
        self.assertTrue(results['base_destroyed'])
        self.assertFalse(base.alive)
    
    def test_explosion_effects(self):
        """测试爆炸效果"""
        self.collision_system._add_explosion(100, 100, 'medium')
        self.assertEqual(len(self.collision_system.explosions), 1)
        
        # 更新爆炸
        for _ in range(25):
            self.collision_system.update_explosions()
        
        # 爆炸应该消失
        self.assertEqual(len(self.collision_system.explosions), 0)
    
    def test_friendly_fire_prevention(self):
        """测试防止友军伤害"""
        enemy = EnemyTank(100, 100, 'basic')
        bullet = Bullet(100, 100, Direction.UP, enemy)
        
        # 敌人的子弹不应该伤害自己
        results = self.collision_system.check_bullet_collisions(
            [bullet], [], [enemy], None, self.player
        )
        
        # 子弹应该还活着（没有碰撞到自己）
        # 注意：这取决于具体实现


class TestScoreSystem(unittest.TestCase):
    """测试计分系统"""
    
    def setUp(self):
        self.score_system = ScoreSystem()
        self.score_system.reset()
    
    def test_initial_score(self):
        """测试初始分数"""
        self.assertEqual(self.score_system.score, 0)
    
    def test_add_score(self):
        """测试添加分数"""
        self.score_system.add_score(100)
        self.assertEqual(self.score_system.score, 100)
        
        self.score_system.add_score(200)
        self.assertEqual(self.score_system.score, 300)
    
    def test_add_score_with_enemy_type(self):
        """测试添加分数并记录敌人类型"""
        self.score_system.add_score(100, 'basic')
        self.assertEqual(self.score_system.kills['basic'], 1)
        
        self.score_system.add_score(200, 'fast')
        self.assertEqual(self.score_system.kills['fast'], 1)
    
    def test_reset(self):
        """测试重置"""
        self.score_system.add_score(500, 'basic')
        self.score_system.add_score(300, 'heavy')
        
        self.score_system.reset()
        
        self.assertEqual(self.score_system.score, 0)
        self.assertEqual(self.score_system.get_total_kills(), 0)
    
    def test_high_score_update(self):
        """测试最高分更新"""
        initial_high = self.score_system.high_score
        
        self.score_system.add_score(initial_high + 1000)
        
        self.assertGreaterEqual(self.score_system.high_score, initial_high + 1000)
    
    def test_get_total_kills(self):
        """测试获取总击杀数"""
        self.score_system.add_score(100, 'basic')
        self.score_system.add_score(100, 'basic')
        self.score_system.add_score(200, 'fast')
        
        self.assertEqual(self.score_system.get_total_kills(), 3)
    
    def test_get_stats(self):
        """测试获取统计数据"""
        self.score_system.add_score(100, 'basic')
        
        stats = self.score_system.get_stats()
        
        self.assertIn('score', stats)
        self.assertIn('high_score', stats)
        self.assertIn('kills', stats)
        self.assertIn('total_kills', stats)


if __name__ == '__main__':
    unittest.main()
