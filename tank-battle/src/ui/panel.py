"""面板组件"""
import pygame
from ..settings import COLORS
from ..utils.font_manager import get_font


class Panel:
    """UI面板"""
    
    def __init__(self, x: int, y: int, width: int, height: int, title: str = ""):
        self.rect = pygame.Rect(x, y, width, height)
        self.title = title
        self.bg_color = COLORS['panel']
        self.border_color = COLORS['gold']
        self.title_color = COLORS['gold']
        self.font = get_font(28)
        self.children = []
        
    def add_child(self, child):
        """添加子组件"""
        self.children.append(child)
        
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        for child in self.children:
            if hasattr(child, 'handle_event'):
                child.handle_event(event)
    
    def draw(self, surface: pygame.Surface):
        """绘制面板"""
        # 背景
        pygame.draw.rect(surface, self.bg_color, self.rect)
        
        # 边框
        pygame.draw.rect(surface, self.border_color, self.rect, 2)
        
        # 标题
        if self.title:
            title_surface = self.font.render(self.title, True, self.title_color)
            title_rect = title_surface.get_rect(
                centerx=self.rect.centerx,
                top=self.rect.top + 10
            )
            surface.blit(title_surface, title_rect)
            
            # 标题下划线
            line_y = title_rect.bottom + 5
            pygame.draw.line(surface, self.border_color,
                           (self.rect.x + 20, line_y),
                           (self.rect.right - 20, line_y), 1)
        
        # 绘制子组件
        for child in self.children:
            if hasattr(child, 'draw'):
                child.draw(surface)
