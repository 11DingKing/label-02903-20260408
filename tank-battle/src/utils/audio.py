"""音频管理器 — 程序化生成音效，无需外部音频文件"""
import pygame
import math


class AudioManager:
    """音频管理器"""
    
    def __init__(self):
        self.initialized = False
        self.sounds = {}
        self.sfx_volume = 0.3
        self.muted = False
        
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.initialized = True
            self._generate_sounds()
        except Exception:
            pass
    
    def _generate_sounds(self):
        """程序化生成所有音效"""
        if not self.initialized:
            return
        try:
            self.sounds['shoot'] = self._synth(0.08, lambda t: math.sin(2 * math.pi * max(100, 800 - t * 6000) * t) * 0.6)
            self.sounds['hit'] = self._synth(0.06, lambda t: math.sin(2 * math.pi * 300 * t) * 0.4)
            self.sounds['powerup'] = self._synth(0.2, lambda t: math.sin(2 * math.pi * (400 + t * 2000) * t) * 0.5, attack=True)
            self.sounds['menu_move'] = self._synth(0.04, lambda t: math.sin(2 * math.pi * 600 * t) * 0.3)
            self.sounds['menu_select'] = self._synth(0.15, lambda t: math.sin(2 * math.pi * (500 + t * 1000) * t) * 0.5, attack=True)
            self.sounds['game_over'] = self._synth(0.5, lambda t: math.sin(2 * math.pi * max(80, 400 - t * 300) * t) * 0.5)
            self.sounds['explosion'] = self._make_explosion()
            self.sounds['level_complete'] = self._make_level_complete()
        except Exception:
            self.sounds = {}
    
    def _synth(self, duration, wave_fn, attack=False):
        """合成单音音效"""
        sr = 22050
        n = int(sr * duration)
        buf = bytearray(n * 2)
        for i in range(n):
            t = i / sr
            val = wave_fn(t)
            # 包络
            if attack:
                env = min(1.0, t / 0.01) * max(0, 1.0 - t / duration)
            else:
                env = max(0, 1.0 - t / duration)
            sample = int(max(-32767, min(32767, val * env * 32767 * self.sfx_volume)))
            buf[i * 2] = sample & 0xFF
            buf[i * 2 + 1] = (sample >> 8) & 0xFF
        snd = pygame.mixer.Sound(buffer=bytes(buf))
        return snd
    
    def _make_explosion(self):
        """爆炸音效 — 低频 + 噪声"""
        import random
        rng = random.Random(42)
        sr = 22050
        dur = 0.25
        n = int(sr * dur)
        noise = [rng.uniform(-1, 1) for _ in range(n)]
        buf = bytearray(n * 2)
        for i in range(n):
            t = i / sr
            env = max(0, 1.0 - t / dur)
            val = (noise[i] * 0.4 + math.sin(2 * math.pi * 60 * t) * 0.5) * 0.6 * env
            sample = int(max(-32767, min(32767, val * 32767 * self.sfx_volume)))
            buf[i * 2] = sample & 0xFF
            buf[i * 2 + 1] = (sample >> 8) & 0xFF
        return pygame.mixer.Sound(buffer=bytes(buf))
    
    def _make_level_complete(self):
        """过关音效 — 上升和弦"""
        sr = 22050
        dur = 0.35
        n = int(sr * dur)
        buf = bytearray(n * 2)
        for i in range(n):
            t = i / sr
            env = min(1.0, t / 0.01) * max(0, 1.0 - t / dur)
            val = (math.sin(2 * math.pi * 523 * t) * 0.3 +
                   math.sin(2 * math.pi * 659 * t) * 0.3 +
                   math.sin(2 * math.pi * 784 * t) * 0.2) * env
            sample = int(max(-32767, min(32767, val * 32767 * self.sfx_volume)))
            buf[i * 2] = sample & 0xFF
            buf[i * 2 + 1] = (sample >> 8) & 0xFF
        return pygame.mixer.Sound(buffer=bytes(buf))
    
    def play_sound(self, name: str):
        """播放音效"""
        if not self.initialized or self.muted:
            return
        if name in self.sounds:
            self.sounds[name].play()
    
    def toggle_mute(self):
        """切换静音"""
        self.muted = not self.muted
        return self.muted
    
    def cleanup(self):
        """清理资源"""
        if self.initialized:
            try:
                pygame.mixer.quit()
            except Exception:
                pass
