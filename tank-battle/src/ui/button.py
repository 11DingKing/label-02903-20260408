"""按钮组件"""
import pygame
from ..settings import COLORS
from ..utils.font_manager import get_font


class Button:
    """可点击按钮"""
    
    def __init__(self, x: int, y: int, width: int, height: int, 
                 text: str, callback=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.hovered = False
        self.pressed = False
        self.enabled = True
        
        # 颜色
        self.normal_color = COLORS['panel']
        self.hover_color = (40, 50, 70)
        self.pressed_color = (30, 40, 60)
        self.disabled_color = (50, 50, 50)
        self.border_color = COLORS['gold']
        self.text_color = COLORS['text']
        
        # 字体
        self.font = get_font(28)
        
    def handle_event(self, event: pygame.event.Event) -> bool:
        """处理事件"""
        if not self.enabled:
            return False
            
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
            
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.hovered:
                self.pressed = True
                
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1 and self.pressed and self.hovered:
                self.pressed = False
                if self.callback:
                    self.callback()
                return True
            self.pressed = False
            
        return False
    
    def draw(self, surface: pygame.Surface):
        """绘制按钮"""
        # 确定颜色
        if not self.enabled:
            bg_color = self.disabled_color
        elif self.pressed:
            bg_color = self.pressed_color
        elif self.hovered:
            bg_color = self.hover_color
        else:
            bg_color = self.normal_color
        
        # 绘制背景
        pygame.draw.rect(surface, bg_color, self.rect)
        
        # 绘制边框
        border_color = self.border_color if self.enabled else (80, 80, 80)
        pygame.draw.rect(surface, border_color, self.rect, 2)
        
        # 绘制文字
        text_color = self.text_color if self.enabled else (100, 100, 100)
        text_surface = self.font.render(self.text, True, text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
        
        # 悬停效果
        if self.hovered and self.enabled:
            highlight = pygame.Surface((self.rect.width, 2))
            highlight.fill(COLORS['gold'])
            surface.blit(highlight, (self.rect.x, self.rect.y))
