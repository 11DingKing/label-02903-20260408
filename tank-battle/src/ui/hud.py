"""HUD (抬头显示) 组件"""
import pygame
from ..settings import COLORS
from ..utils.font_manager import get_font


class HUD:
    """游戏HUD"""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        self.rect = pygame.Rect(x, y, width, height)
        self.font = get_font(24)
        self.large_font = get_font(32)
        
        # 显示数据
        self.score = 0
        self.high_score = 0
        self.level = 1
        self.lives = 3
        self.enemies_remaining = 0
        
    def update_data(self, score: int, high_score: int, level: int, 
                   lives: int, enemies: int):
        """更新显示数据"""
        self.score = score
        self.high_score = high_score
        self.level = level
        self.lives = lives
        self.enemies_remaining = enemies
    
    def draw(self, surface: pygame.Surface):
        """绘制HUD"""
        x = self.rect.x
        y = self.rect.y
        
        # 背景
        pygame.draw.rect(surface, COLORS['panel'], self.rect)
        pygame.draw.rect(surface, COLORS['gold'], self.rect, 2)
        
        # 标题
        title = self.large_font.render("状态", True, COLORS['gold'])
        surface.blit(title, (x + 20, y + 15))
        
        # 分隔线
        pygame.draw.line(surface, COLORS['gold'], 
                        (x + 10, y + 45), (x + self.rect.width - 10, y + 45), 1)
        
        # 分数
        score_text = self.font.render(f"分数: {self.score}", True, COLORS['text'])
        surface.blit(score_text, (x + 20, y + 60))
        
        # 最高分
        high_text = self.font.render(f"最高: {self.high_score}", True, COLORS['gold'])
        surface.blit(high_text, (x + 20, y + 85))
        
        # 关卡
        level_text = self.font.render(f"关卡: {self.level}", True, COLORS['text'])
        surface.blit(level_text, (x + 20, y + 120))
        
        # 生命
        lives_text = self.font.render(f"生命:", True, COLORS['player'])
        surface.blit(lives_text, (x + 20, y + 155))
        
        # 生命图标
        for i in range(self.lives):
            icon_x = x + 80 + i * 22
            icon_y = y + 155
            pygame.draw.rect(surface, COLORS['player'], (icon_x, icon_y, 18, 18))
            pygame.draw.rect(surface, COLORS['black'], (icon_x, icon_y, 18, 18), 1)
        
        # 敌人剩余
        enemies_text = self.font.render(f"敌人:", True, COLORS['accent'])
        surface.blit(enemies_text, (x + 20, y + 190))
        
        # 敌人图标网格
        icon_start_y = y + 215
        for i in range(min(self.enemies_remaining, 20)):
            row = i // 5
            col = i % 5
            icon_x = x + 20 + col * 22
            icon_y = icon_start_y + row * 22
            pygame.draw.rect(surface, COLORS['accent'], (icon_x, icon_y, 18, 18))
            pygame.draw.rect(surface, COLORS['black'], (icon_x, icon_y, 18, 18), 1)
