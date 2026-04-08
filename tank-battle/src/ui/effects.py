"""视觉效果系统 - 粒子、动画、过渡效果"""
import pygame
import math
import random
from ..settings import COLORS
from ..utils.font_manager import get_font


class Particle:
    """单个粒子"""
    
    def __init__(self, x: float, y: float, color: tuple, 
                 vx: float = 0, vy: float = 0, 
                 size: float = 4, lifetime: int = 60,
                 gravity: float = 0, fade: bool = True):
        self.x = x
        self.y = y
        self.color = color
        self.vx = vx
        self.vy = vy
        self.size = size
        self.original_size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.gravity = gravity
        self.fade = fade
        self.alive = True
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.lifetime -= 1
        
        if self.fade:
            progress = self.lifetime / self.max_lifetime
            self.size = self.original_size * progress
        
        if self.lifetime <= 0:
            self.alive = False
    
    def draw(self, surface: pygame.Surface):
        if not self.alive or self.size < 1:
            return
        
        alpha = int(255 * (self.lifetime / self.max_lifetime)) if self.fade else 255
        color = (*self.color[:3], alpha) if len(self.color) == 3 else self.color
        
        # 创建带透明度的表面
        particle_surface = pygame.Surface((int(self.size * 2), int(self.size * 2)), pygame.SRCALPHA)
        pygame.draw.circle(particle_surface, color, 
                          (int(self.size), int(self.size)), int(self.size))
        surface.blit(particle_surface, (int(self.x - self.size), int(self.y - self.size)))


class ParticleSystem:
    """粒子系统管理器"""
    
    def __init__(self):
        self.particles = []
    
    def emit_explosion(self, x: float, y: float, color: tuple = None, count: int = 20):
        """发射爆炸粒子"""
        colors = color or [(255, 200, 50), (255, 100, 0), (255, 50, 0), (200, 200, 200)]
        if not isinstance(colors, list):
            colors = [colors]
        
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2, 8)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            c = random.choice(colors)
            size = random.uniform(3, 8)
            lifetime = random.randint(20, 40)
            
            self.particles.append(Particle(x, y, c, vx, vy, size, lifetime, 0.1))
    
    def emit_sparkle(self, x: float, y: float, color: tuple, count: int = 5):
        """发射闪光粒子"""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1, 3)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 2
            size = random.uniform(2, 4)
            lifetime = random.randint(15, 30)
            
            self.particles.append(Particle(x, y, color, vx, vy, size, lifetime, 0.05))
    
    def emit_trail(self, x: float, y: float, color: tuple):
        """发射尾迹粒子"""
        for _ in range(2):
            offset_x = random.uniform(-3, 3)
            offset_y = random.uniform(-3, 3)
            size = random.uniform(2, 4)
            lifetime = random.randint(10, 20)
            
            self.particles.append(Particle(
                x + offset_x, y + offset_y, color, 
                0, 0, size, lifetime, 0, True
            ))
    
    def emit_powerup(self, x: float, y: float, color: tuple):
        """发射道具收集粒子"""
        for i in range(12):
            angle = (i / 12) * math.pi * 2
            speed = 4
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            
            self.particles.append(Particle(x, y, color, vx, vy, 5, 30, -0.1))
    
    def update(self):
        for particle in self.particles[:]:
            particle.update()
            if not particle.alive:
                self.particles.remove(particle)
    
    def draw(self, surface: pygame.Surface):
        for particle in self.particles:
            particle.draw(surface)
    
    def clear(self):
        self.particles.clear()


class Toast:
    """Toast 提示消息"""
    
    def __init__(self, text: str, color: tuple = None, duration: int = 2000,
                 icon: str = None, position: str = 'top'):
        self.text = text
        self.color = color or COLORS['gold']
        self.duration = duration
        self.icon = icon
        self.position = position
        self.start_time = pygame.time.get_ticks()
        self.alive = True
        
        # 动画参数
        self.y_offset = -50 if position == 'top' else 50
        self.alpha = 0
        self.scale = 0.8
        
        # 字体
        self.font = get_font(28)
        self.icon_font = get_font(32)
    
    def update(self):
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.start_time
        progress = elapsed / self.duration
        
        if progress >= 1:
            self.alive = False
            return
        
        # 入场动画 (0-0.2)
        if progress < 0.2:
            t = progress / 0.2
            self.y_offset = -50 * (1 - self._ease_out_back(t)) if self.position == 'top' else 50 * (1 - self._ease_out_back(t))
            self.alpha = int(255 * t)
            self.scale = 0.8 + 0.2 * self._ease_out_back(t)
        # 保持 (0.2-0.8)
        elif progress < 0.8:
            self.y_offset = 0
            self.alpha = 255
            self.scale = 1.0
        # 出场动画 (0.8-1.0)
        else:
            t = (progress - 0.8) / 0.2
            self.y_offset = -30 * t if self.position == 'top' else 30 * t
            self.alpha = int(255 * (1 - t))
            self.scale = 1.0 - 0.2 * t
    
    def _ease_out_back(self, t: float) -> float:
        """缓动函数 - 回弹效果"""
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * pow(t - 1, 3) + c1 * pow(t - 1, 2)
    
    def draw(self, surface: pygame.Surface, center_x: int, base_y: int):
        if not self.alive or self.alpha <= 0:
            return
        
        # 渲染文本
        text_surface = self.font.render(self.text, True, self.color)
        
        # 计算尺寸
        padding_x = 20
        padding_y = 12
        icon_width = 30 if self.icon else 0
        
        width = text_surface.get_width() + padding_x * 2 + icon_width
        height = text_surface.get_height() + padding_y * 2
        
        # 应用缩放
        scaled_width = int(width * self.scale)
        scaled_height = int(height * self.scale)
        
        # 创建 Toast 表面
        toast_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        
        # 背景 (圆角矩形效果)
        bg_color = (30, 30, 50, min(220, self.alpha))
        pygame.draw.rect(toast_surface, bg_color, (0, 0, width, height), border_radius=8)
        
        # 边框
        border_color = (*self.color[:3], min(180, self.alpha))
        pygame.draw.rect(toast_surface, border_color, (0, 0, width, height), 2, border_radius=8)
        
        # 图标
        if self.icon:
            icon_surface = self.icon_font.render(self.icon, True, self.color)
            toast_surface.blit(icon_surface, (padding_x - 5, padding_y))
        
        # 文本
        text_x = padding_x + icon_width
        toast_surface.blit(text_surface, (text_x, padding_y))
        
        # 缩放
        if self.scale != 1.0:
            toast_surface = pygame.transform.scale(toast_surface, (scaled_width, scaled_height))
        
        # 设置透明度
        toast_surface.set_alpha(self.alpha)
        
        # 绘制位置
        x = center_x - scaled_width // 2
        y = base_y + int(self.y_offset)
        
        surface.blit(toast_surface, (x, y))


class ToastManager:
    """Toast 管理器"""
    
    def __init__(self):
        self.toasts = []
        self.max_toasts = 5
    
    def show(self, text: str, color: tuple = None, duration: int = 2000,
             icon: str = None, position: str = 'top'):
        """显示 Toast"""
        # 限制数量
        if len(self.toasts) >= self.max_toasts:
            self.toasts.pop(0)
        
        toast = Toast(text, color, duration, icon, position)
        self.toasts.append(toast)
    
    def success(self, text: str, duration: int = 2000):
        """成功提示"""
        self.show(text, COLORS['player'], duration, "✓")
    
    def warning(self, text: str, duration: int = 2000):
        """警告提示"""
        self.show(text, COLORS['gold'], duration, "!")
    
    def error(self, text: str, duration: int = 2500):
        """错误提示"""
        self.show(text, COLORS['accent'], duration, "✗")
    
    def info(self, text: str, duration: int = 2000):
        """信息提示"""
        self.show(text, COLORS['text'], duration, "i")
    
    def update(self):
        for toast in self.toasts[:]:
            toast.update()
            if not toast.alive:
                self.toasts.remove(toast)
    
    def draw(self, surface: pygame.Surface, center_x: int, base_y: int = 80):
        for i, toast in enumerate(self.toasts):
            y = base_y + i * 50
            toast.draw(surface, center_x, y)


class ScreenTransition:
    """屏幕过渡效果"""
    
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.active = False
        self.progress = 0
        self.duration = 500  # 毫秒
        self.start_time = 0
        self.transition_type = 'fade'
        self.callback = None
        self.phase = 'in'  # 'in' or 'out'
    
    def start(self, transition_type: str = 'fade', callback=None):
        """开始过渡"""
        self.active = True
        self.progress = 0
        self.start_time = pygame.time.get_ticks()
        self.transition_type = transition_type
        self.callback = callback
        self.phase = 'in'
    
    def update(self):
        if not self.active:
            return
        
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.start_time
        
        if self.phase == 'in':
            self.progress = min(1.0, elapsed / (self.duration / 2))
            if self.progress >= 1.0:
                if self.callback:
                    self.callback()
                    self.callback = None
                self.phase = 'out'
                self.start_time = current_time
        else:
            self.progress = 1.0 - min(1.0, elapsed / (self.duration / 2))
            if self.progress <= 0:
                self.active = False
    
    def draw(self, surface: pygame.Surface):
        if not self.active:
            return
        
        if self.transition_type == 'fade':
            self._draw_fade(surface)
        elif self.transition_type == 'circle':
            self._draw_circle(surface)
        elif self.transition_type == 'slide':
            self._draw_slide(surface)
    
    def _draw_fade(self, surface: pygame.Surface):
        alpha = int(255 * self.progress)
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, alpha))
        surface.blit(overlay, (0, 0))
    
    def _draw_circle(self, surface: pygame.Surface):
        max_radius = int(math.sqrt(self.width**2 + self.height**2) / 2)
        radius = int(max_radius * (1 - self.progress))
        
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 255))
        
        if radius > 0:
            pygame.draw.circle(overlay, (0, 0, 0, 0), 
                             (self.width // 2, self.height // 2), radius)
        
        surface.blit(overlay, (0, 0))
    
    def _draw_slide(self, surface: pygame.Surface):
        offset = int(self.width * self.progress)
        overlay = pygame.Surface((offset, self.height))
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))


class FloatingText:
    """浮动文字效果"""
    
    def __init__(self, x: float, y: float, text: str, color: tuple,
                 font_size: int = 24, duration: int = 1000):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.font = get_font(font_size)
        self.duration = duration
        self.start_time = pygame.time.get_ticks()
        self.alive = True
        self.vy = -2
    
    def update(self):
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.start_time
        
        if elapsed >= self.duration:
            self.alive = False
            return
        
        self.y += self.vy
        self.vy *= 0.95  # 减速
    
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        if not self.alive:
            return
        
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.start_time
        progress = elapsed / self.duration
        
        alpha = int(255 * (1 - progress))
        scale = 1.0 + progress * 0.3
        
        text_surface = self.font.render(self.text, True, self.color)
        
        # 缩放
        new_width = int(text_surface.get_width() * scale)
        new_height = int(text_surface.get_height() * scale)
        scaled_surface = pygame.transform.scale(text_surface, (new_width, new_height))
        scaled_surface.set_alpha(alpha)
        
        x = self.x + offset_x - new_width // 2
        y = self.y + offset_y - new_height // 2
        
        surface.blit(scaled_surface, (x, y))


class AnimatedSprite:
    """动画精灵"""
    
    def __init__(self, x: float, y: float, frames: list, frame_duration: int = 100):
        self.x = x
        self.y = y
        self.frames = frames
        self.frame_duration = frame_duration
        self.current_frame = 0
        self.last_frame_time = pygame.time.get_ticks()
        self.loop = True
        self.finished = False
    
    def update(self):
        current_time = pygame.time.get_ticks()
        
        if current_time - self.last_frame_time >= self.frame_duration:
            self.last_frame_time = current_time
            self.current_frame += 1
            
            if self.current_frame >= len(self.frames):
                if self.loop:
                    self.current_frame = 0
                else:
                    self.current_frame = len(self.frames) - 1
                    self.finished = True
    
    def draw(self, surface: pygame.Surface):
        if self.frames:
            surface.blit(self.frames[self.current_frame], (self.x, self.y))


class PulseEffect:
    """脉冲效果"""
    
    def __init__(self, x: float, y: float, color: tuple, max_radius: int = 50):
        self.x = x
        self.y = y
        self.color = color
        self.max_radius = max_radius
        self.radius = 0
        self.alpha = 255
        self.alive = True
        self.speed = 3
    
    def update(self):
        self.radius += self.speed
        self.alpha = int(255 * (1 - self.radius / self.max_radius))
        
        if self.radius >= self.max_radius:
            self.alive = False
    
    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        if not self.alive or self.alpha <= 0:
            return
        
        pulse_surface = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        color = (*self.color[:3], self.alpha)
        pygame.draw.circle(pulse_surface, color, (self.radius, self.radius), self.radius, 3)
        
        x = self.x + offset_x - self.radius
        y = self.y + offset_y - self.radius
        surface.blit(pulse_surface, (x, y))
