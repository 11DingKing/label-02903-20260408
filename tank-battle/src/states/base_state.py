"""游戏状态基类"""
from abc import ABC, abstractmethod
import pygame


class State(ABC):
    """游戏状态抽象基类"""
    
    def __init__(self, game):
        self.game = game
        
    @abstractmethod
    def enter(self):
        """进入状态时调用"""
        pass
    
    @abstractmethod
    def exit(self):
        """退出状态时调用"""
        pass
    
    @abstractmethod
    def handle_events(self, events: list):
        """处理事件"""
        pass
    
    @abstractmethod
    def update(self, dt: float):
        """更新状态"""
        pass
    
    @abstractmethod
    def render(self, surface: pygame.Surface):
        """渲染状态"""
        pass
