"""游戏结束状态"""
import pygame
from .base_state import State
from ..settings import WINDOW_WIDTH, WINDOW_HEIGHT, COLORS
from ..utils.font_manager import get_font


class GameOverState(State):
    """游戏结束状态"""
    
    def __init__(self, game):
        super().__init__(game)
        self.selected_option = 0
        self.options = ['重新开始', '返回菜单']
        self.font = None
        self.small_font = None
        self.title_font = None
        self.animation_frame = 0
        self.is_victory = False
        self.final_score = 0
        self.stats = {}
        
    def enter(self):
        """进入游戏结束状态"""
        self.selected_option = 0
        self.font = get_font(36)
        self.small_font = get_font(28)
        self.title_font = get_font(64)
        
    def exit(self):
        """退出游戏结束状态"""
        pass
    
    def set_result(self, is_victory: bool, score: int, stats: dict):
        """设置游戏结果"""
        self.is_victory = is_victory
        self.final_score = score
        self.stats = stats
    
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
                elif event.key == pygame.K_r:
                    self.game.start_game(0)
    
    def _select_option(self):
        """选择选项"""
        if self.selected_option == 0:
            # 重新开始
            self.game.start_game(0)
        elif self.selected_option == 1:
            # 返回菜单
            self.game.change_state('menu')
    
    def update(self, dt: float):
        """更新动画"""
        self.animation_frame += 1
    
    def render(self, surface: pygame.Surface):
        """渲染游戏结束界面"""
        # 背景
        surface.fill(COLORS['background'])
        
        # 标题
        if self.is_victory:
            title = "胜利！"
            title_color = COLORS['gold']
        else:
            title = "游戏结束"
            title_color = COLORS['accent']
        
        title_surface = self.title_font.render(title, True, title_color)
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 100))
        surface.blit(title_surface, title_rect)
        
        # 统计面板
        panel_width = 400
        panel_height = 300
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = 150
        
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(surface, COLORS['panel'], panel_rect)
        pygame.draw.rect(surface, COLORS['gold'], panel_rect, 2)
        
        # 统计信息
        stats_y = panel_y + 30
        
        # 最终分数
        score_text = self.font.render(f"最终分数: {self.final_score}", True, COLORS['gold'])
        score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, stats_y))
        surface.blit(score_text, score_rect)
        
        # 击杀统计
        stats_y += 50
        kills_title = self.small_font.render("击杀统计:", True, COLORS['text'])
        surface.blit(kills_title, (panel_x + 30, stats_y))
        
        stats_y += 35
        kill_types = [
            ('普通坦克', self.stats.get('kills', {}).get('basic', 0), (200, 200, 200)),
            ('快速坦克', self.stats.get('kills', {}).get('fast', 0), (255, 200, 100)),
            ('重型坦克', self.stats.get('kills', {}).get('heavy', 0), (100, 200, 100)),
            ('装甲坦克', self.stats.get('kills', {}).get('armor', 0), (200, 100, 100)),
        ]
        
        for name, count, color in kill_types:
            # 坦克图标
            pygame.draw.rect(surface, color, (panel_x + 40, stats_y, 20, 20))
            
            # 名称和数量
            text = self.small_font.render(f"{name}: {count}", True, COLORS['text'])
            surface.blit(text, (panel_x + 70, stats_y))
            
            # 分数
            score = count * {'basic': 100, 'fast': 200, 'heavy': 300, 'armor': 400}.get(
                name.replace('坦克', '').strip(), 100
            )
            
            stats_y += 30
        
        # 总击杀
        total_kills = self.stats.get('total_kills', 0)
        total_text = self.small_font.render(f"总击杀: {total_kills}", True, COLORS['gold'])
        surface.blit(total_text, (panel_x + 30, stats_y + 10))
        
        # 菜单选项
        menu_y = panel_y + panel_height + 40
        for i, option in enumerate(self.options):
            color = COLORS['gold'] if i == self.selected_option else COLORS['text']
            
            if i == self.selected_option:
                if (self.animation_frame // 15) % 2 == 0:
                    option_text = "▶ " + option + " ◀"
                else:
                    option_text = "  " + option
            else:
                option_text = "  " + option
            
            option_surface = self.font.render(option_text, True, color)
            option_rect = option_surface.get_rect(center=(WINDOW_WIDTH // 2, menu_y + i * 50))
            
            if i == self.selected_option:
                bg_rect = option_rect.inflate(30, 10)
                pygame.draw.rect(surface, COLORS['panel'], bg_rect)
                pygame.draw.rect(surface, COLORS['gold'], bg_rect, 2)
            
            surface.blit(option_surface, option_rect)
        
        # 提示
        hint_text = "按 R 快速重新开始"
        hint_surface = self.small_font.render(hint_text, True, (120, 120, 120))
        hint_rect = hint_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 40))
        surface.blit(hint_surface, hint_rect)
