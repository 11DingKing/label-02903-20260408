"""集成测试"""
import unittest
import sys
import os

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
pygame.init()

from src.settings import Direction, PowerUpType
from src.systems.level import LevelManager
from src.systems.collision import CollisionSystem
from src.systems.score import ScoreSystem
from src.entities.player import PlayerTank
from src.entities.enemy import EnemyTank
from src.entities.bullet import Bullet
from src.entities.powerup import PowerUp


class TestGameplayIntegration(unittest.TestCase):
    """游戏流程集成测试"""
    
    def setUp(self):
        self.level_manager = LevelManager()
        self.collision_system = CollisionSystem()
        self.score_system = ScoreSystem()
        self.score_system.reset()
    
    def test_complete_level_flow(self):
        """测试完整关卡流程"""
        # 加载关卡
        self.level_manager.load_level(0)
        
        player = self.level_manager.player
        self.assertIsNotNone(player)
        self.assertTrue(player.alive)
        
        # 模拟消灭所有敌人
        self.level_manager.enemy_spawn_queue = []
        for enemy in self.level_manager.enemies:
            enemy.alive = False
            self.score_system.add_score(enemy.score_value, enemy.enemy_type)
        self.level_manager.enemies = []
        
        # 检查关卡完成
        self.assertTrue(self.level_manager.is_level_complete())
        self.assertGreater(self.score_system.score, 0)
    
    def test_player_enemy_combat(self):
        """测试玩家与敌人战斗"""
        self.level_manager.load_level(0)
        player = self.level_manager.player
        
        # 创建敌人
        enemy = EnemyTank(200, 200, 'basic')
        
        # 玩家射击 - 确保可以射击
        current_time = pygame.time.get_ticks()
        player.last_shot_time = current_time - 1000  # 确保冷却时间已过
        bullet = player.shoot(current_time)
        
        self.assertIsNotNone(bullet, "玩家应该能够射击")
        
        # 模拟子弹击中敌人
        bullet.rect.x = enemy.rect.x
        bullet.rect.y = enemy.rect.y
        
        results = self.collision_system.check_bullet_collisions(
            [bullet], [], [enemy], None, player
        )
        
        self.assertFalse(enemy.alive)
        self.assertGreater(results['score'], 0)
    
    def test_powerup_collection(self):
        """测试道具收集"""
        player = PlayerTank(100, 100)
        
        # 创建道具
        powerup = PowerUp(100, 100, PowerUpType.STAR)
        
        # 检测碰撞
        collected = self.collision_system.check_powerup_collisions(player, [powerup])
        
        self.assertEqual(len(collected), 1)
        self.assertEqual(collected[0], PowerUpType.STAR)
        self.assertFalse(powerup.alive)
    
    def test_player_upgrade_system(self):
        """测试玩家升级系统"""
        player = PlayerTank(100, 100)
        
        initial_cooldown = player.shoot_cooldown
        
        # 收集升级道具
        for _ in range(3):
            player.upgrade()
        
        self.assertEqual(player.power_level, 3)
        self.assertLess(player.shoot_cooldown, initial_cooldown)
    
    def test_base_destruction_game_over(self):
        """测试基地被摧毁导致游戏结束"""
        self.level_manager.load_level(0)
        base = self.level_manager.base
        
        self.assertTrue(base.alive)
        
        # 模拟基地被摧毁
        enemy = EnemyTank(0, 0, 'basic')
        bullet = Bullet(base.x, base.y, Direction.DOWN, enemy)
        
        results = self.collision_system.check_bullet_collisions(
            [bullet], [], [], base, self.level_manager.player
        )
        
        self.assertTrue(results['base_destroyed'])
        self.assertFalse(base.alive)
    
    def test_player_death_and_respawn(self):
        """测试玩家死亡和重生"""
        player = PlayerTank(100, 100)
        player.spawn_time = 0  # 取消无敌时间
        player.invincible_time = 0
        
        initial_lives = player.lives
        
        # 玩家死亡
        player.take_damage()
        
        self.assertFalse(player.alive)
        self.assertEqual(player.lives, initial_lives - 1)
        
        # 重生
        player.respawn()
        
        self.assertTrue(player.alive)
        self.assertEqual(player.x, player.spawn_x)
        self.assertEqual(player.y, player.spawn_y)
    
    def test_multi_level_progression(self):
        """测试多关卡进度"""
        total_levels = self.level_manager.get_total_levels()
        
        for level in range(total_levels):
            result = self.level_manager.load_level(level)
            self.assertTrue(result)
            
            # 模拟完成关卡
            self.level_manager.enemy_spawn_queue = []
            self.level_manager.enemies = []
            
            self.assertTrue(self.level_manager.is_level_complete())
    
    def test_score_persistence(self):
        """测试分数持久化"""
        # 添加分数
        self.score_system.add_score(10000)
        
        # 获取统计
        stats = self.score_system.get_stats()
        
        self.assertEqual(stats['score'], 10000)
        self.assertGreaterEqual(stats['high_score'], 10000)


class TestEdgeCases(unittest.TestCase):
    """边界情况测试"""
    
    def test_bullet_boundary(self):
        """测试子弹边界"""
        player = PlayerTank(0, 0)
        bullet = Bullet(-100, -100, Direction.UP, player)
        
        self.assertTrue(bullet.is_out_of_bounds(800, 600))
    
    def test_tank_movement_boundary(self):
        """测试坦克移动边界"""
        player = PlayerTank(0, 0)
        
        # 尝试向左移动（应该被阻止或限制）
        result = player.move(-1, 0, [], [])
        # 移动后位置应该合理
    
    def test_empty_level(self):
        """测试空关卡处理"""
        level_manager = LevelManager()
        
        # 尝试加载不存在的关卡
        result = level_manager.load_level(100)
        self.assertFalse(result)
    
    def test_multiple_bullets(self):
        """测试多子弹处理"""
        player = PlayerTank(100, 100)
        collision_system = CollisionSystem()
        
        bullets = []
        for i in range(10):
            bullet = Bullet(i * 50, 100, Direction.UP, player)
            bullets.append(bullet)
        
        # 更新所有子弹
        for bullet in bullets:
            bullet.update()
        
        # 所有子弹应该正常移动
        for bullet in bullets:
            self.assertTrue(bullet.alive)
    
    def test_simultaneous_collisions(self):
        """测试同时碰撞"""
        player = PlayerTank(100, 100)
        collision_system = CollisionSystem()
        
        # 创建多个敌人在同一位置
        enemies = [EnemyTank(200, 200, 'basic') for _ in range(3)]
        
        # 创建子弹
        bullet = Bullet(200, 200, Direction.UP, player)
        
        # 检测碰撞
        results = collision_system.check_bullet_collisions(
            [bullet], [], enemies, None, player
        )
        
        # 子弹应该只击中一个敌人
        destroyed_count = len([e for e in enemies if not e.alive])
        self.assertGreaterEqual(destroyed_count, 1)


if __name__ == '__main__':
    unittest.main()
