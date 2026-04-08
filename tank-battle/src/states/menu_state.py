"""主菜单状态 - 带动画效果"""
import pygame
import math
from .base_state import State
from ..settings import WINDOW_WIDTH, WINDOW_HEIGHT, COLORS
from ..ui.animated_background import AnimatedBackground, TitleText
from ..ui.effects import ParticleSystem
from ..utils.font_manager import get_font


class MenuButton:
    """菜单按钮 - 胶囊风格"""
    
    def __init__(self, x: int, y: int, text: str, width: int = 260, height: int = 48):
        self.x = x
        self.y = y
        self.text = text
        self.width = width
        self.height = height
        self.selected = False
        self.hover_progress = 0
        self.click_scale = 1.0
        self.glow_time = 0
        self.font = get_font(30)
    
    def update(self):
        target = 1.0 if self.selected else 0.0
        self.hover_progress += (target - self.hover_progress) * 0.15
        self.click_scale += (1.0 - self.click_scale) * 0.2
        if self.selected:
            self.glow_time += 0.08
    
    def click(self):
        self.click_scale = 0.92
    
    def draw(self, surface: pygame.Surface):
        scale = self.click_scale + self.hover_progress * 0.03
        actual_w = int(self.width * scale)
        actual_h = int(self.height * scale)
        x = self.x - actual_w // 2
        y = self.y - actual_h // 2
        pad = 12
        btn_surface = pygame.Surface((actual_w + pad * 2, actual_h + pad * 2), pygame.SRCALPHA)
        
        # 外层光晕（选中时）
        if self.hover_progress > 0.05:
            glow_alpha = int(25 * self.hover_progress + 12 * math.sin(self.glow_time))
            glow_color = (*COLORS['gold'][:3], max(0, glow_alpha))
            for i in range(2, 0, -1):
                r = pygame.Rect(pad - i * 3, pad - i * 3, actual_w + i * 6, actual_h + i * 6)
                pygame.draw.rect(btn_surface, glow_color, r, border_radius=actual_h // 2 + i * 3)
        
        # 背景 — 胶囊形
        bg_alpha = int(120 + self.hover_progress * 80)
        bg_r = int(25 + self.hover_progress * 15)
        bg_g = int(32 + self.hover_progress * 10)
        bg_b = int(55 + self.hover_progress * 5)
        bg_color = (bg_r, bg_g, bg_b, bg_alpha)
        btn_rect = pygame.Rect(pad, pad, actual_w, actual_h)
        pygame.draw.rect(btn_surface, bg_color, btn_rect, border_radius=actual_h // 2)
        
        # 内部顶部高光
        if self.hover_progress > 0.1:
            hl_alpha = int(40 * self.hover_progress)
            hl_rect = pygame.Rect(pad + 4, pad + 2, actual_w - 8, actual_h // 3)
            hl_surface = pygame.Surface((hl_rect.width, hl_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(hl_surface, (255, 255, 255, hl_alpha), 
                           (0, 0, hl_rect.width, hl_rect.height), border_radius=actual_h // 4)
            btn_surface.blit(hl_surface, hl_rect.topleft)
        
        # 边框 — 胶囊形，选中时金色渐变
        border_r = int(70 + self.hover_progress * 185)
        border_g = int(75 + self.hover_progress * 118)
        border_b = int(90 - self.hover_progress * 60)
        border_alpha = int(100 + self.hover_progress * 155)
        border_color = (border_r, border_g, border_b, border_alpha)
        pygame.draw.rect(btn_surface, border_color, btn_rect, 2, border_radius=actual_h // 2)
        
        # 文字
        text_r = int(180 + self.hover_progress * 75)
        text_g = int(185 + self.hover_progress * 70)
        text_b = int(195 - self.hover_progress * 95)
        text_color = (text_r, text_g, text_b)
        text_surface = self.font.render(self.text, True, text_color)
        text_rect = text_surface.get_rect(center=(pad + actual_w // 2, pad + actual_h // 2))
        btn_surface.blit(text_surface, text_rect)
        
        # 选中指示器 — 左侧小圆点 + 右侧小圆点
        if self.hover_progress > 0.3:
            dot_alpha = int(255 * min(1.0, (self.hover_progress - 0.3) / 0.4))
            dot_color = (*COLORS['gold'][:3], dot_alpha)
            pulse = 1 + 0.3 * math.sin(self.glow_time * 2)
            dot_r = int(3 * pulse)
            # 左侧
            pygame.draw.circle(btn_surface, dot_color, (pad + 16, pad + actual_h // 2), dot_r)
            # 右侧
            pygame.draw.circle(btn_surface, dot_color, (pad + actual_w - 16, pad + actual_h // 2), dot_r)
        
        surface.blit(btn_surface, (x - pad, y - pad))


class MenuState(State):
    """主菜单状态"""
    
    def __init__(self, game):
        super().__init__(game)
        self.selected_option = 0
        self.buttons = []
        self.background = None
        self.title = None
        self.tanks = []
        self.particles = None
        self.animation_time = 0
        self.enter_animation = 0
        
    def enter(self):
        """进入菜单"""
        self.selected_option = 0
        self.animation_time = 0
        self.enter_animation = 0
        
        # 初始化背景
        self.background = AnimatedBackground(WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # 初始化标题
        self.title = TitleText("TANK BATTLE", WINDOW_WIDTH // 2, 80)
        
        # 初始化粒子系统
        self.particles = ParticleSystem()
        
        # 初始化按钮 — 居中偏下，减少底部空白
        button_y_start = 300
        button_spacing = 68
        options = ['开始游戏', '游戏说明', '退出游戏']
        
        self.buttons = []
        for i, text in enumerate(options):
            btn = MenuButton(WINDOW_WIDTH // 2, button_y_start + i * button_spacing, text)
            self.buttons.append(btn)
        
        self.buttons[0].selected = True
        
        # 装饰坦克 — 只保留上方两个
        self.tanks = []
        
    def exit(self):
        pass
    
    def handle_events(self, events: list):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_UP, pygame.K_w]:
                    self._change_selection(-1)
                elif event.key in [pygame.K_DOWN, pygame.K_s]:
                    self._change_selection(1)
                elif event.key in [pygame.K_RETURN, pygame.K_SPACE]:
                    self._select_option()
    
    def _change_selection(self, direction: int):
        self.buttons[self.selected_option].selected = False
        self.selected_option = (self.selected_option + direction) % len(self.buttons)
        self.buttons[self.selected_option].selected = True
        btn = self.buttons[self.selected_option]
        self.particles.emit_sparkle(btn.x, btn.y, COLORS['gold'], 8)
        self.game.audio.play_sound('menu_move')
    
    def _select_option(self):
        self.buttons[self.selected_option].click()
        btn = self.buttons[self.selected_option]
        self.particles.emit_explosion(btn.x, btn.y, COLORS['gold'], 15)
        self.game.audio.play_sound('menu_select')
        
        if self.selected_option == 0:
            self.game.start_game(0)
        elif self.selected_option == 1:
            self.game.change_state('help')
        elif self.selected_option == 2:
            self.game.quit()
    
    def update(self, dt: float):
        self.animation_time += 1
        self.enter_animation = min(1.0, self.enter_animation + 0.02)
        self.background.update()
        self.title.update()
        for btn in self.buttons:
            btn.update()
        for tank in self.tanks:
            tank.update()
        self.particles.update()
    
    def render(self, surface: pygame.Surface):
        # 背景
        self.background.draw(surface)
        
        # 装饰坦克
        for tank in self.tanks:
            tank.draw(surface)
        
        # 标题
        self.title.draw(surface)
        
        # 副标题
        subtitle_font = get_font(36)
        subtitle = subtitle_font.render("坦克大战", True, COLORS['text'])
        subtitle_rect = subtitle.get_rect(center=(WINDOW_WIDTH // 2, 190))
        subtitle_alpha = int(255 * self.enter_animation)
        subtitle.set_alpha(subtitle_alpha)
        surface.blit(subtitle, subtitle_rect)
        
        # 按钮
        for i, btn in enumerate(self.buttons):
            delay = i * 0.1
            if self.enter_animation > delay:
                btn.draw(surface)
        
        # 粒子
        self.particles.draw(surface)
        
        # 底部提示栏
        self._draw_hints(surface)
        
        # 版本信息
        version_font = get_font(16)
        version = version_font.render("v1.0.0", True, (60, 60, 70))
        surface.blit(version, (WINDOW_WIDTH - 50, WINDOW_HEIGHT - 22))
    
    def _draw_hints(self, surface: pygame.Surface):
        """绘制底部操作提示栏"""
        hint_font = get_font(20)
        bar_height = 40
        bar_y = WINDOW_HEIGHT - bar_height
        
        # 底部半透明条
        bar = pygame.Surface((WINDOW_WIDTH, bar_height), pygame.SRCALPHA)
        bar.fill((15, 18, 30, 160))
        pygame.draw.line(bar, (55, 60, 80), (0, 0), (WINDOW_WIDTH, 0), 1)
        surface.blit(bar, (0, bar_y))
        
        hints = [("↑", None), ("↓", "选择"), ("Enter", "确认")]
        
        # 计算总宽度用于居中
        total_w = 0
        for key, desc in hints:
            ks = hint_font.render(key, True, COLORS['gold'])
            total_w += ks.get_width() + 14
            if desc:
                ds = hint_font.render(desc, True, (140, 140, 150))
                total_w += ds.get_width() + 20
            else:
                total_w += 4
        
        cx = (WINDOW_WIDTH - total_w) // 2
        ty = bar_y + (bar_height - 26) // 2
        
        for key, desc in hints:
            ks = hint_font.render(key, True, COLORS['gold'])
            kw = ks.get_width() + 14
            kh = 26
            
            # 按键胶囊
            key_bg = pygame.Surface((kw, kh), pygame.SRCALPHA)
            pygame.draw.rect(key_bg, (40, 44, 65, 200), (0, 0, kw, kh), border_radius=5)
            pygame.draw.rect(key_bg, (80, 85, 105), (0, 0, kw, kh), 1, border_radius=5)
            surface.blit(key_bg, (cx, ty))
            surface.blit(ks, (cx + 7, ty + 4))
            cx += kw
            
            if desc:
                cx += 6
                ds = hint_font.render(desc, True, (130, 130, 140))
                surface.blit(ds, (cx, ty + 4))
                cx += ds.get_width() + 20
            else:
                cx += 4
