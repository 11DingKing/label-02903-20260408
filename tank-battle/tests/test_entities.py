"""测试实体模块"""
import unittest
import sys
import os

# 设置 SDL 为虚拟驱动，避免需要显示器
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
pygame.init()

from src.settings import Direction, TILE_SIZE, COLORS, PowerUpType
from src.entities.player import PlayerTank
from src.entities.enemy import EnemyTank
from src.entities.bullet import Bullet
from src.entities.wall import BrickWall, SteelWall, GrassWall, WaterWall
from src.entities.base import Base
from src.entities.powerup import PowerUp


class TestPlayerTank(unittest.TestCase):
    """测试玩家坦克"""
    
    def setUp(self):
        self.player = PlayerTank(100, 100)
    
    def test_initialization(self):
        """测试初始化"""
        self.assertEqual(self.player.x, 100)
        self.assertEqual(self.player.y, 100)
        self.assertTrue(self.player.alive)
        self.assertEqual(self.player.lives, 3)
        self.assertEqual(self.player.power_level, 0)
        self.assertEqual(self.player.direction, Direction.UP)
    
    def test_rect_position(self):
        """测试碰撞矩形位置"""
        self.assertEqual(self.player.rect.x, 100)
        self.assertEqual(self.player.rect.y, 100)
    
    def test_move_without_collision(self):
        """测试无碰撞时移动"""
        initial_y = self.player.y
        # 不提供碰撞检测器，应该可以自由移动
        result = self.player.move(0, 1)
        self.assertTrue(result)
        self.assertEqual(self.player.y, initial_y + self.player.speed)
    
    def test_move_with_collision_checker_no_collision(self):
        """测试使用碰撞检测器 - 无碰撞"""
        initial_x = self.player.x
        # 提供一个总是返回 False（无碰撞）的检测器
        no_collision = lambda rect, exclude: False
        result = self.player.move(1, 0, collision_checker=no_collision)
        self.assertTrue(result)
        self.assertEqual(self.player.x, initial_x + self.player.speed)
    
    def test_move_with_collision_checker_has_collision(self):
        """测试使用碰撞检测器 - 有碰撞"""
        initial_x = self.player.x
        # 提供一个总是返回 True（有碰撞）的检测器
        has_collision = lambda rect, exclude: True
        result = self.player.move(1, 0, collision_checker=has_collision)
        self.assertFalse(result)
        self.assertEqual(self.player.x, initial_x)  # 位置不变
    
    def test_move_boundary_check(self):
        """测试边界检测"""
        # 移动到边界外
        self.player.x = 0
        result = self.player.move(-1, 0)
        self.assertFalse(result)
        self.assertEqual(self.player.x, 0)
    
    def test_upgrade(self):
        """测试升级功能"""
        initial_cooldown = self.player.shoot_cooldown
        self.player.upgrade()
        self.assertEqual(self.player.power_level, 1)
        self.assertLess(self.player.shoot_cooldown, initial_cooldown)
        
        self.player.upgrade()
        self.assertEqual(self.player.power_level, 2)
        
        self.player.upgrade()
        self.assertEqual(self.player.power_level, 3)
        
        # 不能超过3级
        self.player.upgrade()
        self.assertEqual(self.player.power_level, 3)
    
    def test_take_damage_with_invincibility(self):
        """测试无敌状态下受伤"""
        # 刚生成时有无敌时间
        result = self.player.take_damage()
        self.assertFalse(result)  # 无敌状态不受伤
        self.assertTrue(self.player.alive)
    
    def test_respawn(self):
        """测试重生"""
        self.player.alive = False
        self.player.x = 200
        self.player.y = 200
        
        result = self.player.respawn()
        self.assertTrue(result)
        self.assertTrue(self.player.alive)
        self.assertEqual(self.player.x, self.player.spawn_x)
        self.assertEqual(self.player.y, self.player.spawn_y)
    
    def test_respawn_no_lives(self):
        """测试无生命时重生"""
        self.player.lives = 0
        self.player.alive = False
        
        result = self.player.respawn()
        self.assertFalse(result)
        self.assertFalse(self.player.alive)
    
    def test_add_shield(self):
        """测试添加护盾"""
        self.player.add_shield(5000)
        self.assertGreater(self.player.shield_time, pygame.time.get_ticks())


class TestEnemyTank(unittest.TestCase):
    """测试敌方坦克"""
    
    def test_basic_enemy(self):
        """测试普通敌人"""
        enemy = EnemyTank(100, 100, 'basic')
        self.assertEqual(enemy.enemy_type, 'basic')
        self.assertEqual(enemy.health, 1)
        self.assertEqual(enemy.score_value, 100)
        self.assertTrue(enemy.alive)
    
    def test_fast_enemy(self):
        """测试快速敌人"""
        enemy = EnemyTank(100, 100, 'fast')
        self.assertEqual(enemy.enemy_type, 'fast')
        self.assertEqual(enemy.health, 1)
        self.assertEqual(enemy.score_value, 200)
        self.assertGreater(enemy.speed, 2)
    
    def test_heavy_enemy(self):
        """测试重型敌人"""
        enemy = EnemyTank(100, 100, 'heavy')
        self.assertEqual(enemy.enemy_type, 'heavy')
        self.assertEqual(enemy.health, 3)
        self.assertEqual(enemy.score_value, 300)
    
    def test_armor_enemy(self):
        """测试装甲敌人"""
        enemy = EnemyTank(100, 100, 'armor')
        self.assertEqual(enemy.enemy_type, 'armor')
        self.assertEqual(enemy.health, 4)
        self.assertEqual(enemy.score_value, 400)
    
    def test_take_damage(self):
        """测试受伤"""
        enemy = EnemyTank(100, 100, 'heavy')
        
        result = enemy.take_damage(1)
        self.assertFalse(result)  # 还没死
        self.assertEqual(enemy.health, 2)
        
        result = enemy.take_damage(2)
        self.assertTrue(result)  # 死了
        self.assertFalse(enemy.alive)
    
    def test_direction_delta(self):
        """测试方向增量"""
        enemy = EnemyTank(100, 100, 'basic')
        
        enemy.direction = Direction.UP
        dx, dy = enemy._get_direction_delta()
        self.assertEqual((dx, dy), (0, -1))
        
        enemy.direction = Direction.DOWN
        dx, dy = enemy._get_direction_delta()
        self.assertEqual((dx, dy), (0, 1))
        
        enemy.direction = Direction.LEFT
        dx, dy = enemy._get_direction_delta()
        self.assertEqual((dx, dy), (-1, 0))
        
        enemy.direction = Direction.RIGHT
        dx, dy = enemy._get_direction_delta()
        self.assertEqual((dx, dy), (1, 0))


class TestBullet(unittest.TestCase):
    """测试子弹"""
    
    def setUp(self):
        self.player = PlayerTank(100, 100)
    
    def test_initialization(self):
        """测试初始化"""
        bullet = Bullet(50, 50, Direction.UP, self.player)
        self.assertEqual(bullet.x, 50)
        self.assertEqual(bullet.y, 50)
        self.assertEqual(bullet.direction, Direction.UP)
        self.assertEqual(bullet.owner, self.player)
        self.assertTrue(bullet.alive)
    
    def test_movement_up(self):
        """测试向上移动"""
        bullet = Bullet(50, 50, Direction.UP, self.player)
        initial_y = bullet.y
        bullet.update()
        self.assertLess(bullet.y, initial_y)
    
    def test_movement_down(self):
        """测试向下移动"""
        bullet = Bullet(50, 50, Direction.DOWN, self.player)
        initial_y = bullet.y
        bullet.update()
        self.assertGreater(bullet.y, initial_y)
    
    def test_movement_left(self):
        """测试向左移动"""
        bullet = Bullet(50, 50, Direction.LEFT, self.player)
        initial_x = bullet.x
        bullet.update()
        self.assertLess(bullet.x, initial_x)
    
    def test_movement_right(self):
        """测试向右移动"""
        bullet = Bullet(50, 50, Direction.RIGHT, self.player)
        initial_x = bullet.x
        bullet.update()
        self.assertGreater(bullet.x, initial_x)
    
    def test_out_of_bounds(self):
        """测试出界检测"""
        bullet = Bullet(-10, 50, Direction.LEFT, self.player)
        self.assertTrue(bullet.is_out_of_bounds(100, 100))
        
        bullet = Bullet(50, 50, Direction.UP, self.player)
        self.assertFalse(bullet.is_out_of_bounds(100, 100))
    
    def test_destroy(self):
        """测试销毁"""
        bullet = Bullet(50, 50, Direction.UP, self.player)
        bullet.destroy()
        self.assertFalse(bullet.alive)


class TestWalls(unittest.TestCase):
    """测试墙壁"""
    
    def test_brick_wall(self):
        """测试砖墙"""
        wall = BrickWall(0, 0)
        self.assertTrue(wall.alive)
        self.assertTrue(wall.destructible)
        self.assertTrue(wall.blocks_tank)
        self.assertTrue(wall.blocks_bullet)
        self.assertEqual(wall.health, 2)
        
        # 受伤但不死
        result = wall.take_damage(1)
        self.assertFalse(result)
        self.assertEqual(wall.health, 1)
        
        # 再次受伤，死亡
        result = wall.take_damage(1)
        self.assertTrue(result)
        self.assertFalse(wall.alive)
    
    def test_steel_wall(self):
        """测试钢墙"""
        wall = SteelWall(0, 0)
        self.assertTrue(wall.alive)
        self.assertFalse(wall.destructible)
        self.assertTrue(wall.blocks_tank)
        self.assertTrue(wall.blocks_bullet)
        
        # 不可破坏
        result = wall.take_damage(10)
        self.assertFalse(result)
        self.assertTrue(wall.alive)
    
    def test_grass_wall(self):
        """测试草地"""
        wall = GrassWall(0, 0)
        self.assertFalse(wall.blocks_tank)
        self.assertFalse(wall.blocks_bullet)
    
    def test_water_wall(self):
        """测试水域"""
        wall = WaterWall(0, 0)
        self.assertTrue(wall.blocks_tank)
        self.assertFalse(wall.blocks_bullet)


class TestBase(unittest.TestCase):
    """测试基地"""
    
    def test_initialization(self):
        """测试初始化"""
        base = Base(100, 100)
        self.assertEqual(base.x, 100)
        self.assertEqual(base.y, 100)
        self.assertTrue(base.alive)
    
    def test_take_damage(self):
        """测试受伤"""
        base = Base(100, 100)
        result = base.take_damage()
        self.assertTrue(result)
        self.assertFalse(base.alive)


class TestPowerUp(unittest.TestCase):
    """测试道具"""
    
    def test_initialization(self):
        """测试初始化"""
        powerup = PowerUp(100, 100, PowerUpType.STAR)
        self.assertEqual(powerup.x, 100)
        self.assertEqual(powerup.y, 100)
        self.assertEqual(powerup.powerup_type, PowerUpType.STAR)
        self.assertTrue(powerup.alive)
    
    def test_collect(self):
        """测试收集"""
        powerup = PowerUp(100, 100, PowerUpType.BOMB)
        result = powerup.collect()
        self.assertEqual(result, PowerUpType.BOMB)
        self.assertFalse(powerup.alive)
    
    def test_all_powerup_types(self):
        """测试所有道具类型"""
        types = [PowerUpType.STAR, PowerUpType.TANK, PowerUpType.BOMB,
                PowerUpType.SHIELD, PowerUpType.TIMER]
        for ptype in types:
            powerup = PowerUp(0, 0, ptype)
            self.assertEqual(powerup.powerup_type, ptype)
            self.assertIn(ptype, powerup.colors)


if __name__ == '__main__':
    unittest.main()
