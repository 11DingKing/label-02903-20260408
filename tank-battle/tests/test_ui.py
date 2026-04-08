"""测试UI模块"""
import unittest
import sys
import os

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pygame
pygame.init()

from src.ui.button import Button
from src.ui.panel import Panel
from src.ui.hud import HUD


class TestButton(unittest.TestCase):
    """测试按钮组件"""
    
    def setUp(self):
        self.clicked = False
        self.button = Button(100, 100, 200, 50, "Test Button", self.on_click)
    
    def on_click(self):
        self.clicked = True
    
    def test_initialization(self):
        """测试初始化"""
        self.assertEqual(self.button.rect.x, 100)
        self.assertEqual(self.button.rect.y, 100)
        self.assertEqual(self.button.rect.width, 200)
        self.assertEqual(self.button.rect.height, 50)
        self.assertEqual(self.button.text, "Test Button")
        self.assertTrue(self.button.enabled)
    
    def test_hover_detection(self):
        """测试悬停检测"""
        # 模拟鼠标移动到按钮上
        event = pygame.event.Event(pygame.MOUSEMOTION, {'pos': (150, 125)})
        self.button.handle_event(event)
        self.assertTrue(self.button.hovered)
        
        # 模拟鼠标移出按钮
        event = pygame.event.Event(pygame.MOUSEMOTION, {'pos': (0, 0)})
        self.button.handle_event(event)
        self.assertFalse(self.button.hovered)
    
    def test_click_callback(self):
        """测试点击回调"""
        # 先悬停
        event = pygame.event.Event(pygame.MOUSEMOTION, {'pos': (150, 125)})
        self.button.handle_event(event)
        
        # 按下
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {'button': 1, 'pos': (150, 125)})
        self.button.handle_event(event)
        
        # 释放
        event = pygame.event.Event(pygame.MOUSEBUTTONUP, {'button': 1, 'pos': (150, 125)})
        result = self.button.handle_event(event)
        
        self.assertTrue(result)
        self.assertTrue(self.clicked)
    
    def test_disabled_button(self):
        """测试禁用按钮"""
        self.button.enabled = False
        
        # 尝试点击
        event = pygame.event.Event(pygame.MOUSEMOTION, {'pos': (150, 125)})
        self.button.handle_event(event)
        
        event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {'button': 1, 'pos': (150, 125)})
        self.button.handle_event(event)
        
        event = pygame.event.Event(pygame.MOUSEBUTTONUP, {'button': 1, 'pos': (150, 125)})
        result = self.button.handle_event(event)
        
        self.assertFalse(result)
        self.assertFalse(self.clicked)


class TestPanel(unittest.TestCase):
    """测试面板组件"""
    
    def test_initialization(self):
        """测试初始化"""
        panel = Panel(50, 50, 300, 200, "Test Panel")
        self.assertEqual(panel.rect.x, 50)
        self.assertEqual(panel.rect.y, 50)
        self.assertEqual(panel.rect.width, 300)
        self.assertEqual(panel.rect.height, 200)
        self.assertEqual(panel.title, "Test Panel")
    
    def test_add_child(self):
        """测试添加子组件"""
        panel = Panel(50, 50, 300, 200)
        button = Button(60, 60, 100, 30, "Child")
        
        panel.add_child(button)
        
        self.assertEqual(len(panel.children), 1)
        self.assertEqual(panel.children[0], button)


class TestHUD(unittest.TestCase):
    """测试HUD组件"""
    
    def setUp(self):
        self.hud = HUD(0, 0, 200, 400)
    
    def test_initialization(self):
        """测试初始化"""
        self.assertEqual(self.hud.score, 0)
        self.assertEqual(self.hud.level, 1)
        self.assertEqual(self.hud.lives, 3)
    
    def test_update_data(self):
        """测试更新数据"""
        self.hud.update_data(
            score=1500,
            high_score=3000,
            level=3,
            lives=2,
            enemies=5
        )
        
        self.assertEqual(self.hud.score, 1500)
        self.assertEqual(self.hud.high_score, 3000)
        self.assertEqual(self.hud.level, 3)
        self.assertEqual(self.hud.lives, 2)
        self.assertEqual(self.hud.enemies_remaining, 5)


if __name__ == '__main__':
    unittest.main()
