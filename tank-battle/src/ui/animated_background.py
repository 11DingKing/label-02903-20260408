"""动态背景效果"""
import pygame
import math
import random
from ..settings import COLORS, WINDOW_WIDTH, WINDOW_HEIGHT
from ..utils.font_manager import get_font


class Star:
    """背景星星"""
    
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.size = random.uniform(1, 3)
        self.brightness = random.uniform(0.3, 1.0)
        self.twinkle_speed = random.uniform(0.02, 0.05)
        self.twinkle_offset = random.uniform(0, math.pi * 2)
    
    def update(self, time: float):
        self.brightness = 0.5 + 0.5 * math.sin(time * self.twinkle_speed + self.twinkle_offset)
    
    def draw(self, surface: pygame.Surface):
        alpha = int(255 * self.brightness)
        color = (200, 200, 255, alpha)
        
        star_surface = pygame.Surface((int(self.size * 2 + 2), int(self.size * 2 + 2)), pygame.SRCALPHA)
        pygame.draw.circle(star_surface, color, 
                          (int(self.size + 1), int(self.size + 1)), int(self.size))
        surface.blit(star_surface, (int(self.x - self.size), int(self.y - self.size)))


class GridLine:
    """网格线"""
    
    def __init__(self, y: float, speed: float):
        self.y = y
        self.speed = speed
        self.alpha = random.randint(20, 60)
    
    def update(self):
        self.y += self.speed
        if self.y > WINDOW_HEIGHT:
            self.y = -10
            self.alpha = random.randint(20, 60)
    
    def draw(self, surface: pygame.Surface, width: int):
        line_surface = pygame.Surface((width, 1), pygame.SRCALPHA)
        line_surface.fill((100, 150, 255, self.alpha))
        surface.blit(line_surface, (0, int(self.y)))


class AnimatedBackground:
    """动态背景管理器"""
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.time = 0
        
        # 星星
        self.stars = [Star(random.randint(0, width), random.randint(0, height)) 
                     for _ in range(50)]
        
        # 网格线
        self.grid_lines = [GridLine(i * 40, random.uniform(0.3, 0.8)) 
                          for i in range(height // 40 + 2)]
        
        # 渐变颜色
        self.gradient_offset = 0
    
    def update(self):
        self.time += 1
        self.gradient_offset = (self.gradient_offset + 0.5) % 360
        
        for star in self.stars:
            star.update(self.time)
        
        for line in self.grid_lines:
            line.update()
    
    def draw(self, surface: pygame.Surface):
        # 绘制渐变背景
        self._draw_gradient(surface)
        
        # 绘制网格线
        for line in self.grid_lines:
            line.draw(surface, self.width)
        
        # 绘制星星
        for star in self.stars:
            star.draw(surface)
    
    def _draw_gradient(self, surface: pygame.Surface):
        """绘制动态渐变背景"""
        # 先填充基础颜色确保没有空隙
        surface.fill(COLORS['background'])
        
        # 基础颜色
        base_color = COLORS['background']
        
        for y in range(0, self.height, 4):
            progress = y / self.height
            
            # 添加微妙的颜色变化
            wave = math.sin((y + self.gradient_offset) * 0.02) * 10
            
            r = max(0, min(255, base_color[0] + int(wave)))
            g = max(0, min(255, base_color[1] + int(wave * 0.5)))
            b = max(0, min(255, base_color[2] + int(progress * 20)))
            
            # 画4像素高的矩形而不是1像素的线
            pygame.draw.rect(surface, (r, g, b), (0, y, self.width, 4))


class MenuTank:
    """菜单装饰坦克"""
    
    def __init__(self, x: float, y: float, direction: int = 0):
        self.x = x
        self.y = y
        self.direction = direction
        self.hover_offset = 0
        self.hover_speed = 0.05
        self.time = random.uniform(0, math.pi * 2)
        self.color = COLORS['player']
        self.size = 40
    
    def update(self):
        self.time += self.hover_speed
        self.hover_offset = math.sin(self.time) * 5
    
    def draw(self, surface: pygame.Surface):
        x = self.x
        y = self.y + self.hover_offset
        
        # 阴影
        shadow_surface = pygame.Surface((self.size + 10, self.size + 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surface, (0, 0, 0, 50), 
                           (5, self.size - 5, self.size, 15))
        surface.blit(shadow_surface, (x - 5, y))
        
        # 坦克主体
        body_color = self.color
        track_color = (60, 60, 60)
        barrel_color = (80, 80, 80)
        
        # 履带
        pygame.draw.rect(surface, track_color, (x, y, 8, self.size))
        pygame.draw.rect(surface, track_color, (x + self.size - 8, y, 8, self.size))
        
        # 履带纹理
        for i in range(5):
            ty = y + 4 + i * 8
            pygame.draw.line(surface, (40, 40, 40), (x, ty), (x + 8, ty), 2)
            pygame.draw.line(surface, (40, 40, 40), (x + self.size - 8, ty), (x + self.size, ty), 2)
        
        # 身体
        pygame.draw.rect(surface, body_color, (x + 6, y + 6, self.size - 12, self.size - 12))
        
        # 高光
        highlight = (min(255, body_color[0] + 40), 
                    min(255, body_color[1] + 40), 
                    min(255, body_color[2] + 40))
        pygame.draw.line(surface, highlight, (x + 8, y + 8), (x + self.size - 8, y + 8), 2)
        pygame.draw.line(surface, highlight, (x + 8, y + 8), (x + 8, y + self.size - 8), 2)
        
        # 炮塔
        turret_size = 20
        turret_x = x + (self.size - turret_size) // 2
        turret_y = y + (self.size - turret_size) // 2
        pygame.draw.rect(surface, body_color, (turret_x, turret_y, turret_size, turret_size))
        pygame.draw.rect(surface, (0, 0, 0), (turret_x, turret_y, turret_size, turret_size), 1)
        
        # 炮管
        barrel_length = 20
        barrel_width = 6
        center_x = x + self.size // 2
        center_y = y + self.size // 2
        
        if self.direction == 0:  # 上
            pygame.draw.rect(surface, barrel_color, 
                           (center_x - barrel_width // 2, y - barrel_length + 10, 
                            barrel_width, barrel_length))
        elif self.direction == 1:  # 右
            pygame.draw.rect(surface, barrel_color,
                           (x + self.size - 10, center_y - barrel_width // 2,
                            barrel_length, barrel_width))
        elif self.direction == 2:  # 下
            pygame.draw.rect(surface, barrel_color,
                           (center_x - barrel_width // 2, y + self.size - 10,
                            barrel_width, barrel_length))
        else:  # 左
            pygame.draw.rect(surface, barrel_color,
                           (x - barrel_length + 10, center_y - barrel_width // 2,
                            barrel_length, barrel_width))


class TitleText:
    """动态标题文字"""
    
    def __init__(self, text: str, x: int, y: int, font_size: int = 72):
        self.text = text
        self.x = x
        self.y = y
        self.font = get_font(font_size)
        self.time = 0
        self.letter_offsets = [random.uniform(0, math.pi * 2) for _ in text]
    
    def update(self):
        self.time += 0.1
    
    def draw(self, surface: pygame.Surface):
        total_width = 0
        letter_surfaces = []
        
        # 预渲染每个字母
        for i, char in enumerate(self.text):
            letter_surface = self.font.render(char, True, COLORS['gold'])
            letter_surfaces.append(letter_surface)
            total_width += letter_surface.get_width()
        
        # 绘制每个字母（带波浪效果）
        current_x = self.x - total_width // 2
        
        for i, (char, letter_surface) in enumerate(zip(self.text, letter_surfaces)):
            # 波浪偏移
            wave_offset = math.sin(self.time + self.letter_offsets[i]) * 5
            
            # 颜色渐变
            hue_shift = (self.time * 20 + i * 30) % 360
            color = self._hsv_to_rgb(hue_shift, 0.3, 1.0)
            
            # 重新渲染带颜色的字母
            colored_surface = self.font.render(char, True, color)
            
            # 绘制阴影
            shadow_surface = self.font.render(char, True, (0, 0, 0))
            surface.blit(shadow_surface, (current_x + 3, self.y + wave_offset + 3))
            
            # 绘制字母
            surface.blit(colored_surface, (current_x, self.y + wave_offset))
            
            current_x += letter_surface.get_width()
    
    def _hsv_to_rgb(self, h: float, s: float, v: float) -> tuple:
        """HSV 转 RGB"""
        h = h / 360
        if s == 0:
            return (int(v * 255), int(v * 255), int(v * 255))
        
        i = int(h * 6)
        f = (h * 6) - i
        p = v * (1 - s)
        q = v * (1 - s * f)
        t = v * (1 - s * (1 - f))
        
        i = i % 6
        if i == 0:
            r, g, b = v, t, p
        elif i == 1:
            r, g, b = q, v, p
        elif i == 2:
            r, g, b = p, v, t
        elif i == 3:
            r, g, b = p, q, v
        elif i == 4:
            r, g, b = t, p, v
        else:
            r, g, b = v, p, q
        
        return (int(r * 255), int(g * 255), int(b * 255))
