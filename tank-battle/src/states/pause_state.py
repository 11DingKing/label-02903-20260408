"""暂停状态 - 带动画效果"""
import pygame
import math
from .base_state import State
from ..settings import WINDOW_WIDTH, WINDOW_HEIGHT, COLORS
from ..utils.font_manager import get_font


class PauseState(State):
    """暂停状态"""
    
    def __init__(self, game):
        super().__init__(game)
        self.selected_option = 0
        self.options = ['继续游戏', '重新开始', '返回菜单']
        self.font = None
        self.small_font = None
        self.animation_time = 0
        self.enter_progress = 0
        
    def enter(self):
        """进入暂停状态"""
        self.selected_option = 0
        self.font = get_font(42)
        self.small_font = get_font(28)
        self.animation_time = 0
        self.enter_progress = 0
        
    def exit(self):
        """退出暂停状态"""
        pass
    
    def handle_events(self, events: list):
        """处理事件"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_UP, pygame.K_w]:
                    self.selected_option = (self.selected_option - 1) % len(self.options)
                elif event.key in [pygame.K_DOWN, pygame.K_s]:
                    self.selected_option = (self.selected_option + 1) % len(self.options)
                elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                    self._select_option()
                elif event.key in [pygame.K_ESCAPE, pygame.K_p]:
                    # 直接继续游戏
                    self.game.change_state('play')
    
    def _select_option(self):
        """选择选项"""
        if self.selected_option == 0:
            # 继续游戏
            self.game.change_state('play')
        elif self.selected_option == 1:
            # 重新开始
            self.game.start_game(0)
        elif self.selected_option == 2:
            # 返回菜单
            self.game.change_state('menu')
    
    def update(self, dt: float):
        """更新动画"""
        self.animation_time += 1
        self.enter_progress = min(1.0, self.enter_progress + 0.08)
    
    def render(self, surface: pygame.Surface):
        """渲染暂停界面"""
        # 先渲染游戏画面（如果有）
        play_state = self.game.states.get('play')
        if play_state:
            play_state.render(surface)
        
        # 半透明覆盖层 - 模糊效果模拟
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        alpha = int(200 * self.enter_progress)
        overlay.fill((0, 0, 0, alpha))
        surface.blit(overlay, (0, 0))
        
        # 暂停面板
        panel_width = 320
        panel_height = 360
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        
        # 面板入场动画
        target_y = (WINDOW_HEIGHT - panel_height) // 2
        panel_y = int(target_y - 50 * (1 - self._ease_out_back(self.enter_progress)))
        
        # 面板背景
        panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        
        # 渐变背景
        for y in range(panel_height):
            progress = y / panel_height
            r = int(25 + progress * 10)
            g = int(30 + progress * 15)
            b = int(50 + progress * 20)
            pygame.draw.line(panel_surface, (r, g, b, 240), (0, y), (panel_width, y))
        
        # 边框
        pygame.draw.rect(panel_surface, COLORS['gold'], (0, 0, panel_width, panel_height), 3, border_radius=15)
        
        # 装饰角
        corner_size = 20
        pygame.draw.line(panel_surface, COLORS['gold'], (0, corner_size), (0, 0), 3)
        pygame.draw.line(panel_surface, COLORS['gold'], (0, 0), (corner_size, 0), 3)
        pygame.draw.line(panel_surface, COLORS['gold'], (panel_width - corner_size, 0), (panel_width, 0), 3)
        pygame.draw.line(panel_surface, COLORS['gold'], (panel_width, 0), (panel_width, corner_size), 3)
        pygame.draw.line(panel_surface, COLORS['gold'], (0, panel_height - corner_size), (0, panel_height), 3)
        pygame.draw.line(panel_surface, COLORS['gold'], (0, panel_height), (corner_size, panel_height), 3)
        pygame.draw.line(panel_surface, COLORS['gold'], (panel_width - corner_size, panel_height), (panel_width, panel_height), 3)
        pygame.draw.line(panel_surface, COLORS['gold'], (panel_width, panel_height - corner_size), (panel_width, panel_height), 3)
        
        surface.blit(panel_surface, (panel_x, panel_y))
        
        # 标题
        title_text = self.font.render("游戏暂停", True, COLORS['gold'])
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, panel_y + 50))
        
        # 标题阴影
        shadow_text = self.font.render("游戏暂停", True, (0, 0, 0))
        surface.blit(shadow_text, (title_rect.x + 2, title_rect.y + 2))
        surface.blit(title_text, title_rect)
        
        # 分隔线
        line_y = panel_y + 85
        pygame.draw.line(surface, COLORS['gold'], 
                        (panel_x + 30, line_y), (panel_x + panel_width - 30, line_y), 2)
        
        # 菜单选项
        menu_y = panel_y + 110
        for i, option in enumerate(self.options):
            is_selected = i == self.selected_option
            
            # 选项背景
            option_rect = pygame.Rect(panel_x + 30, menu_y + i * 60, panel_width - 60, 50)
            
            if is_selected:
                # 选中效果 - 发光背景
                glow_alpha = int(100 + 30 * math.sin(self.animation_time * 0.1))
                glow_surface = pygame.Surface((option_rect.width, option_rect.height), pygame.SRCALPHA)
                pygame.draw.rect(glow_surface, (*COLORS['gold'][:3], glow_alpha), 
                               (0, 0, option_rect.width, option_rect.height), border_radius=8)
                surface.blit(glow_surface, option_rect)
                
                # 边框
                pygame.draw.rect(surface, COLORS['gold'], option_rect, 2, border_radius=8)
                
                # 箭头指示器
                arrow_x = option_rect.x + 15
                arrow_y = option_rect.centery
                arrow_offset = math.sin(self.animation_time * 0.15) * 3
                
                points = [
                    (arrow_x + arrow_offset, arrow_y - 8),
                    (arrow_x + 10 + arrow_offset, arrow_y),
                    (arrow_x + arrow_offset, arrow_y + 8)
                ]
                pygame.draw.polygon(surface, COLORS['gold'], points)
                
                text_color = COLORS['gold']
            else:
                # 未选中背景
                bg_surface = pygame.Surface((option_rect.width, option_rect.height), pygame.SRCALPHA)
                pygame.draw.rect(bg_surface, (40, 45, 60, 150), 
                               (0, 0, option_rect.width, option_rect.height), border_radius=8)
                surface.blit(bg_surface, option_rect)
                
                text_color = COLORS['text']
            
            # 选项文字
            option_text = self.small_font.render(option, True, text_color)
            text_rect = option_text.get_rect(center=option_rect.center)
            surface.blit(option_text, text_rect)
        
        # 底部提示
        hint_y = panel_y + panel_height - 35
        hint_text = get_font(18).render("ESC 继续游戏", True, (100, 100, 100))
        hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH // 2, hint_y))
        surface.blit(hint_text, hint_rect)
    
    def _ease_out_back(self, t: float) -> float:
        """缓动函数 - 回弹效果"""
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * pow(t - 1, 3) + c1 * pow(t - 1, 2)
