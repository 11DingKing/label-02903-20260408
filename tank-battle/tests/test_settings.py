"""测试配置模块"""
import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.settings import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS, TILE_SIZE,
    GAME_AREA_WIDTH, GAME_AREA_HEIGHT,
    COLORS, ENEMY_TYPES, PLAYER_SPEED, BULLET_SPEED,
    Direction, TileType, PowerUpType, GameState
)


class TestSettings(unittest.TestCase):
    """测试游戏配置"""
    
    def test_window_dimensions(self):
        """测试窗口尺寸有效"""
        self.assertGreater(WINDOW_WIDTH, 0)
        self.assertGreater(WINDOW_HEIGHT, 0)
        self.assertGreaterEqual(WINDOW_WIDTH, 800)
        self.assertGreaterEqual(WINDOW_HEIGHT, 600)
    
    def test_fps_valid(self):
        """测试帧率有效"""
        self.assertGreater(FPS, 0)
        self.assertLessEqual(FPS, 120)
    
    def test_tile_size(self):
        """测试瓦片尺寸"""
        self.assertGreater(TILE_SIZE, 0)
        self.assertEqual(TILE_SIZE % 8, 0)  # 应该是8的倍数
    
    def test_game_area(self):
        """测试游戏区域尺寸"""
        self.assertGreater(GAME_AREA_WIDTH, 0)
        self.assertGreater(GAME_AREA_HEIGHT, 0)
        self.assertLessEqual(GAME_AREA_WIDTH, WINDOW_WIDTH)
        self.assertLessEqual(GAME_AREA_HEIGHT, WINDOW_HEIGHT)
    
    def test_colors_defined(self):
        """测试颜色定义完整"""
        required_colors = ['background', 'panel', 'accent', 'player', 'text', 
                          'gold', 'brick', 'steel', 'grass', 'water']
        for color_name in required_colors:
            self.assertIn(color_name, COLORS)
            color = COLORS[color_name]
            self.assertIsInstance(color, tuple)
            self.assertEqual(len(color), 3)
            for component in color:
                self.assertGreaterEqual(component, 0)
                self.assertLessEqual(component, 255)
    
    def test_enemy_types_defined(self):
        """测试敌人类型定义完整"""
        required_types = ['basic', 'fast', 'heavy', 'armor']
        for enemy_type in required_types:
            self.assertIn(enemy_type, ENEMY_TYPES)
            config = ENEMY_TYPES[enemy_type]
            self.assertIn('speed', config)
            self.assertIn('health', config)
            self.assertIn('color', config)
            self.assertIn('score', config)
            self.assertGreater(config['speed'], 0)
            self.assertGreater(config['health'], 0)
            self.assertGreater(config['score'], 0)
    
    def test_player_speed(self):
        """测试玩家速度"""
        self.assertGreater(PLAYER_SPEED, 0)
        self.assertLessEqual(PLAYER_SPEED, 10)
    
    def test_bullet_speed(self):
        """测试子弹速度"""
        self.assertGreater(BULLET_SPEED, 0)
        self.assertGreater(BULLET_SPEED, PLAYER_SPEED)
    
    def test_direction_enum(self):
        """测试方向枚举"""
        self.assertEqual(Direction.UP, 0)
        self.assertEqual(Direction.RIGHT, 1)
        self.assertEqual(Direction.DOWN, 2)
        self.assertEqual(Direction.LEFT, 3)
    
    def test_tile_type_enum(self):
        """测试瓦片类型枚举"""
        self.assertEqual(TileType.EMPTY, 0)
        self.assertEqual(TileType.BRICK, 1)
        self.assertEqual(TileType.STEEL, 2)
        self.assertEqual(TileType.GRASS, 3)
        self.assertEqual(TileType.WATER, 4)
        self.assertEqual(TileType.BASE, 9)
    
    def test_powerup_type_enum(self):
        """测试道具类型枚举"""
        self.assertEqual(PowerUpType.STAR, 'star')
        self.assertEqual(PowerUpType.TANK, 'tank')
        self.assertEqual(PowerUpType.BOMB, 'bomb')
        self.assertEqual(PowerUpType.SHIELD, 'shield')
        self.assertEqual(PowerUpType.TIMER, 'timer')
    
    def test_game_state_enum(self):
        """测试游戏状态枚举"""
        self.assertEqual(GameState.MENU, 'menu')
        self.assertEqual(GameState.PLAYING, 'playing')
        self.assertEqual(GameState.PAUSED, 'paused')
        self.assertEqual(GameState.GAME_OVER, 'game_over')


if __name__ == '__main__':
    unittest.main()
