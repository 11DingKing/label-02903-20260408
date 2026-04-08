"""游戏说明状态"""
import pygame
import math
from .base_state import State
from ..settings import WINDOW_WIDTH, WINDOW_HEIGHT, COLORS
from ..utils.font_manager import get_font


class HelpState(State):
    """游戏说明状态"""
    
    def __init__(self, game):
        super().__init__(game)
        self.font = None
        self.title_font = None
        self.small_font = None
        self.scroll_offset = 0
        self.max_scroll = 0
        self.animation_time = 0
        self.enter_progress = 0
        
    def enter(self):
        """进入说明页面"""
        self.font = get_font(28)
        self.title_font = get_font(48)
        self.small_font = get_font(22)
        self.scroll_offset = 0
        self.animation_time = 0
        self.enter_progress = 0
        
    def exit(self):
        """退出说明页面"""
        pass
    
    def handle_events(self, events: list):
        """处理事件"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE]:
                    self.game.change_state('menu')
                elif event.key in [pygame.K_UP, pygame.K_w]:
                    self.scroll_offset = max(0, self.scroll_offset - 30)
                elif event.key in [pygame.K_DOWN, pygame.K_s]:
                    self.scroll_offset = min(self.max_scroll, self.scroll_offset + 30)
    
    def update(self, dt: float):
        """更新动画"""
        self.animation_time += 1
        self.enter_progress = min(1.0, self.enter_progress + 0.05)
    
    def render(self, surface: pygame.Surface):
        """渲染说明页面"""
        # 背景
        surface.fill(COLORS['background'])
        
        # 绘制装饰网格
        self._draw_grid(surface)
        
        # 主面板
        panel_margin = 40
        panel_x = panel_margin
        panel_y = 60
        panel_width = WINDOW_WIDTH - panel_margin * 2
        panel_height = WINDOW_HEIGHT - 120
        
        # 面板背景
        panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surface, (25, 30, 45, 240), 
                        (0, 0, panel_width, panel_height), border_radius=15)
        pygame.draw.rect(panel_surface, COLORS['gold'], 
                        (0, 0, panel_width, panel_height), 3, border_radius=15)
        surface.blit(panel_surface, (panel_x, panel_y))
        
        # 标题
        title = self.title_font.render("游戏说明", True, COLORS['gold'])
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, panel_y + 35))
        surface.blit(title, title_rect)
        
        # 分隔线
        pygame.draw.line(surface, COLORS['gold'], 
                        (panel_x + 30, panel_y + 65), 
                        (panel_x + panel_width - 30, panel_y + 65), 2)
        
        # 内容区域
        content_x = panel_x + 30
        content_y = panel_y + 80
        content_width = panel_width - 60
        content_height = panel_height - 120
        
        # 创建内容裁剪区域 - 使用不透明背景避免残影
        content_surface = pygame.Surface((content_width, content_height))
        content_surface.fill((25, 30, 45))  # 与面板背景色一致
        
        # 绘制内容
        y_offset = -self.scroll_offset
        y_offset = self._draw_section(content_surface, "操作说明", y_offset, content_width, [
            ("W / ↑", "向上移动"),
            ("S / ↓", "向下移动"),
            ("A / ←", "向左移动"),
            ("D / →", "向右移动"),
            ("空格 / J", "发射子弹"),
            ("P / ESC", "暂停游戏"),
            ("R", "重新开始"),
        ])
        
        y_offset = self._draw_section(content_surface, "敌人类型", y_offset + 20, content_width, [
            ("普通坦克", "速度慢，生命值1，100分"),
            ("快速坦克", "速度快，生命值1，200分"),
            ("重型坦克", "速度慢，生命值3，300分"),
            ("装甲坦克", "速度中，生命值4，400分"),
        ])
        
        y_offset = self._draw_section(content_surface, "道具效果", y_offset + 20, content_width, [
            ("星星", "升级火力，提高射速"),
            ("坦克", "增加一条生命"),
            ("炸弹", "清除屏幕上所有敌人"),
            ("护盾", "获得10秒无敌时间"),
            ("时钟", "冻结敌人8秒"),
        ])
        
        y_offset = self._draw_section(content_surface, "地形说明", y_offset + 20, content_width, [
            ("砖墙", "可被子弹摧毁"),
            ("钢墙", "无法被摧毁"),
            ("草地", "可穿越，提供隐蔽"),
            ("水域", "坦克无法通过"),
        ])
        
        y_offset = self._draw_section(content_surface, "游戏目标", y_offset + 20, content_width, [
            ("保护基地", "基地被摧毁则游戏失败"),
            ("消灭敌人", "消灭所有敌方坦克"),
            ("通关挑战", "完成全部5个关卡"),
        ])
        
        # 计算最大滚动
        self.max_scroll = max(0, y_offset + self.scroll_offset - content_height + 50)
        
        surface.blit(content_surface, (content_x, content_y))
        
        # 滚动指示器
        if self.max_scroll > 0:
            self._draw_scrollbar(surface, panel_x + panel_width - 20, content_y, 
                               10, content_height)
        
        # 底部提示
        hint_y = panel_y + panel_height - 35
        hint = self.small_font.render("按 ESC 或 Enter 返回主菜单  |  ↑↓ 滚动", True, (120, 120, 120))
        hint_rect = hint.get_rect(center=(WINDOW_WIDTH // 2, hint_y))
        surface.blit(hint, hint_rect)
    
    def _draw_grid(self, surface: pygame.Surface):
        """绘制背景网格"""
        grid_color = (35, 40, 55)
        for x in range(0, WINDOW_WIDTH, 40):
            pygame.draw.line(surface, grid_color, (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, 40):
            pygame.draw.line(surface, grid_color, (0, y), (WINDOW_WIDTH, y))
    
    def _draw_section(self, surface: pygame.Surface, title: str, y: int, 
                     width: int, items: list) -> int:
        """绘制一个说明区块"""
        if y > surface.get_height() + 50:
            return y + len(items) * 38 + 55
        
        if y > -50:
            # 区块标题带装饰
            pygame.draw.rect(surface, COLORS['gold'], (0, y + 2, 4, 24), border_radius=2)
            
            title_surface = self.font.render(title, True, COLORS['gold'])
            surface.blit(title_surface, (12, y))
            
            # 下划线
            line_end = 12 + title_surface.get_width() + 30
            pygame.draw.line(surface, COLORS['gold'], (12, y + 32), (line_end, y + 32), 2)
        
        y += 48
        
        for key, desc in items:
            if -35 < y < surface.get_height() + 35:
                self._draw_key_item(surface, key, desc, 15, y)
            y += 38
        
        return y
    
    def _draw_key_item(self, surface: pygame.Surface, key: str, desc: str, x: int, y: int):
        """绘制单个按键项目 - 胶囊样式，无黑边"""
        # 按键文字
        key_surface = self.small_font.render(key, True, (255, 255, 255))
        key_text_width = key_surface.get_width()
        key_text_height = key_surface.get_height()
        
        # 胶囊尺寸
        padding_x = 16
        padding_y = 6
        capsule_width = key_text_width + padding_x * 2
        capsule_height = key_text_height + padding_y * 2
        radius = capsule_height // 2
        
        # 直接在目标surface上绘制，避免黑边
        # 底色填充（不透明）
        pygame.draw.rect(surface, (40, 50, 75), 
                        (x, y, capsule_width, capsule_height), 
                        border_radius=radius)
        
        # 边框 - 青蓝色
        border_color = (80, 160, 220)
        pygame.draw.rect(surface, border_color, 
                        (x, y, capsule_width, capsule_height), 
                        2, border_radius=radius)
        
        # 绘制文字（居中）
        text_x = x + (capsule_width - key_text_width) // 2
        text_y = y + (capsule_height - key_text_height) // 2
        surface.blit(key_surface, (text_x, text_y))
        
        # 连接箭头
        arrow_x = x + capsule_width + 15
        arrow_y = y + capsule_height // 2
        arrow_color = (100, 110, 130)
        pygame.draw.polygon(surface, arrow_color, [
            (arrow_x, arrow_y),
            (arrow_x - 8, arrow_y - 5),
            (arrow_x - 8, arrow_y + 5)
        ])
        
        # 描述文字
        desc_surface = self.small_font.render(desc, True, COLORS['text'])
        desc_x = arrow_x + 12
        desc_y = y + (capsule_height - desc_surface.get_height()) // 2
        surface.blit(desc_surface, (desc_x, desc_y))
    
    def _draw_scrollbar(self, surface: pygame.Surface, x: int, y: int, 
                       width: int, height: int):
        """绘制滚动条"""
        pygame.draw.rect(surface, (40, 45, 60), (x, y, width, height), border_radius=5)
        
        if self.max_scroll > 0:
            thumb_height = max(30, height * height // (height + self.max_scroll))
            thumb_y = y + (height - thumb_height) * self.scroll_offset // self.max_scroll
            
            thumb_color = COLORS['gold'] if self.scroll_offset > 0 else (80, 85, 100)
            pygame.draw.rect(surface, thumb_color, 
                           (x, thumb_y, width, thumb_height), border_radius=5)
