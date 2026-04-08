"""游戏进行状态"""
import pygame
import random
from .base_state import State
from ..settings import (WINDOW_WIDTH, WINDOW_HEIGHT, COLORS, 
                        GAME_AREA_X, GAME_AREA_Y, GAME_AREA_WIDTH, GAME_AREA_HEIGHT,
                        PowerUpType)
from ..systems.level import LevelManager
from ..systems.collision import CollisionSystem
from ..systems.score import ScoreSystem
from ..entities.powerup import PowerUp
from ..utils.logger import logger
from ..ui.effects import ParticleSystem, ToastManager, FloatingText, PulseEffect
from ..ui.explosion_renderer import ExplosionRenderer
from ..utils.font_manager import get_font


class PlayState(State):
    """游戏进行状态"""
    
    def __init__(self, game):
        super().__init__(game)
        self.level_manager = LevelManager()
        self.collision_system = CollisionSystem()
        self.explosion_renderer = ExplosionRenderer()
        self.score_system = ScoreSystem()
        self.bullets = []
        self.powerups = []
        self.current_level = 0
        self.paused = False
        self.game_over = False
        self.victory = False
        self.freeze_enemies = False
        self.freeze_timer = 0
        
        # 关卡过渡状态
        self.level_transition = False
        self.level_transition_timer = 0
        self.level_transition_duration = 3000  # 3秒过渡
        self.next_level = 0
        
        # 关卡完成延迟（等待最后一个敌人爆炸动画）
        self.level_complete_pending = False
        self.level_complete_timer = 0
        self.level_complete_delay = 1500  # 1.5秒等待爆炸动画
        
        # UI 字体
        self.font = None
        self.small_font = None
        
        # 视觉效果
        self.particles = None
        self.toast_manager = None
        self.floating_texts = []
        self.pulse_effects = []
        self.screen_shake = 0
        self.shake_intensity = 0
        
    def enter(self):
        """进入游戏状态"""
        self.font = get_font(32)
        self.small_font = get_font(24)
        self.bullets = []
        self.powerups = []
        self.paused = False
        self.game_over = False
        self.victory = False
        self.level_complete_pending = False
        
        # 初始化视觉效果
        self.particles = ParticleSystem()
        self.toast_manager = ToastManager()
        self.floating_texts = []
        self.pulse_effects = []
        
    def exit(self):
        """退出游戏状态"""
        pass
    
    def start_level(self, level_num: int):
        """开始关卡"""
        self.current_level = level_num
        self.bullets = []
        self.powerups = []
        self.game_over = False
        self.victory = False
        self.freeze_enemies = False
        self.freeze_timer = 0
        self.level_transition = False
        self.level_complete_pending = False
        self.level_complete_timer = 0
        
        if not self.level_manager.load_level(level_num):
            # 所有关卡完成
            self.victory = True
            self.toast_manager.success("恭喜通关！", 3000)
            logger.log_game_over(self.score_system.score, True)
            return False
        
        logger.log_level_start(level_num)
        self.toast_manager.warning(f"第 {level_num + 1} 关", 2000)
        return True
    
    def handle_events(self, events: list):
        """处理事件"""
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.game_over or self.victory:
                        self.game.change_state('menu')
                    else:
                        self.game.change_state('pause')
                elif event.key == pygame.K_p:
                    if not self.game_over and not self.victory:
                        self.game.change_state('pause')
                elif event.key == pygame.K_r:
                    if self.game_over or self.victory:
                        self.score_system.reset()
                        self.start_level(0)
                elif event.key in [pygame.K_SPACE, pygame.K_j]:
                    self._player_shoot()
    
    def _player_shoot(self):
        """玩家射击"""
        player = self.level_manager.player
        if player and player.alive:
            current_time = pygame.time.get_ticks()
            bullet = player.shoot(current_time)
            if bullet:
                self.bullets.append(bullet)
                self.game.audio.play_sound('shoot')
    
    def update(self, dt: float):
        """更新游戏状态"""
        if self.game_over or self.victory:
            return
        
        # 关卡过渡期间只更新视觉效果
        if self.level_transition:
            elapsed = pygame.time.get_ticks() - self.level_transition_timer
            if elapsed >= self.level_transition_duration:
                if not self.start_level(self.next_level):
                    self.victory = True
            self._update_effects()
            return
        
        # 关卡完成等待爆炸动画播放
        if self.level_complete_pending:
            elapsed = pygame.time.get_ticks() - self.level_complete_timer
            self._update_effects()
            self.collision_system.update_explosions()
            self.particles.update()
            if elapsed >= self.level_complete_delay:
                self.level_complete_pending = False
                self.level_transition = True
                self.level_transition_timer = pygame.time.get_ticks()
                self.next_level = self.current_level + 1
                self.toast_manager.success(f"第 {self.current_level + 1} 关完成！", 2500)
            return
            
        current_time = pygame.time.get_ticks()
        
        # 更新关卡（生成敌人、清理死亡敌人）
        self.level_manager.update(current_time)
        
        # 获取游戏对象
        player = self.level_manager.player
        enemies = self.level_manager.enemies
        walls = self.level_manager.walls
        base = self.level_manager.base
        
        # 创建碰撞检测器（由状态层负责协调，实体层通过依赖注入使用）
        all_tanks = enemies + ([player] if player else [])
        collision_checker = CollisionSystem.create_collision_checker(walls, all_tanks)
        
        # 处理玩家输入
        keys = pygame.key.get_pressed()
        if player and player.alive:
            player.handle_input(keys, collision_checker=collision_checker)
            player.update(current_time)
        
        # 更新敌人
        if self.freeze_enemies:
            # 检查冻结是否结束
            if current_time > self.freeze_timer:
                self.freeze_enemies = False
                self.toast_manager.info("敌人解冻", 1500)
        else:
            for enemy in enemies:
                if enemy.alive:
                    player_pos = (player.x, player.y) if player and player.alive else None
                    bullet = enemy.update(current_time, walls, all_tanks, player_pos,
                                         collision_checker=collision_checker)
                    if bullet:
                        self.bullets.append(bullet)
        
        # 更新子弹
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_out_of_bounds(GAME_AREA_WIDTH, GAME_AREA_HEIGHT):
                bullet.destroy()
        
        # 清理死亡子弹
        self.bullets = [b for b in self.bullets if b.alive]
        
        # 碰撞检测
        collision_results = self.collision_system.check_bullet_collisions(
            self.bullets, walls, enemies + [player] if player else enemies, base, player
        )
        
        # 处理碰撞结果
        if collision_results['score'] > 0:
            for enemy in collision_results['destroyed_enemies']:
                self.score_system.add_score(enemy.score_value, enemy.enemy_type)
                logger.log_enemy_killed(enemy.enemy_type, enemy.score_value)
                
                # 视觉效果
                ex = enemy.x + enemy.size // 2
                ey = enemy.y + enemy.size // 2
                self.particles.emit_explosion(
                    GAME_AREA_X + ex, GAME_AREA_Y + ey,
                    [(255, 200, 50), (255, 100, 0), (255, 50, 0)], 25
                )
                self._add_floating_text(ex, ey, f"+{enemy.score_value}", COLORS['gold'])
                self._add_screen_shake(8)
                self.game.audio.play_sound('explosion')
                
                # 随机掉落道具
                if random.random() < 0.2:
                    self._spawn_powerup(enemy.x, enemy.y)
        
        if collision_results['player_hit']:
            if player and not player.alive:
                if player.lives > 0:
                    logger.log_player_death(player.lives)
                    self.toast_manager.error(f"剩余生命: {player.lives}", 2000)
                    self._add_screen_shake(15)
                    self.game.audio.play_sound('hit')
                    player.respawn()
                else:
                    self.game_over = True
                    logger.log_game_over(self.score_system.score, False)
                    self.toast_manager.error("游戏结束", 3000)
                    self.game.audio.play_sound('game_over')
        
        if collision_results['base_destroyed']:
            self.game_over = True
            logger.log_game_over(self.score_system.score, False)
            logger.warning("基地被摧毁")
            self.toast_manager.error("基地被摧毁！", 3000)
            self._add_screen_shake(20)
            self.game.audio.play_sound('game_over')
            self.game.audio.play_sound('explosion')
        
        # 更新爆炸效果
        self.collision_system.update_explosions()
        
        # 更新道具
        for powerup in self.powerups[:]:
            powerup.update(current_time)
        self.powerups = [p for p in self.powerups if p.alive]
        
        # 检查道具收集
        if player and player.alive:
            collected = self.collision_system.check_powerup_collisions(player, self.powerups)
            for powerup_type in collected:
                self._apply_powerup(powerup_type, player)
        
        # 检查关卡完成 — 延迟触发，等待爆炸动画
        if not self.level_complete_pending and not self.level_transition and self.level_manager.is_level_complete():
            logger.log_level_complete(self.current_level, self.score_system.score)
            
            # 最后一个敌人的大爆炸效果
            self.particles.emit_explosion(
                GAME_AREA_X + GAME_AREA_WIDTH // 2, GAME_AREA_Y + GAME_AREA_HEIGHT // 2,
                [(255, 255, 100), (255, 200, 50), (255, 150, 0)], 40
            )
            self._add_screen_shake(15)
            
            # 进入等待状态，让爆炸动画播放完
            self.level_complete_pending = True
            self.level_complete_timer = pygame.time.get_ticks()
            self.game.audio.play_sound('level_complete')
        
        # 更新视觉效果
        self._update_effects()
    
    def _spawn_powerup(self, x: int, y: int):
        """生成道具"""
        powerup_types = [
            PowerUpType.STAR,
            PowerUpType.TANK,
            PowerUpType.BOMB,
            PowerUpType.SHIELD,
            PowerUpType.TIMER
        ]
        powerup_type = random.choice(powerup_types)
        powerup = PowerUp(x, y, powerup_type)
        self.powerups.append(powerup)
    
    def _apply_powerup(self, powerup_type: str, player):
        """应用道具效果"""
        logger.log_powerup_collected(powerup_type)
        self.game.audio.play_sound('powerup')
        
        # 道具收集粒子效果
        px = player.x + player.size // 2
        py = player.y + player.size // 2
        
        if powerup_type == PowerUpType.STAR:
            player.upgrade()
            self.toast_manager.success("火力升级！", 2000)
            self.particles.emit_powerup(GAME_AREA_X + px, GAME_AREA_Y + py, COLORS['gold'])
        elif powerup_type == PowerUpType.TANK:
            player.lives += 1
            self.toast_manager.success("+1 生命", 2000)
            self.particles.emit_powerup(GAME_AREA_X + px, GAME_AREA_Y + py, COLORS['player'])
        elif powerup_type == PowerUpType.BOMB:
            # 清除所有敌人
            for enemy in self.level_manager.enemies:
                if enemy.alive:
                    enemy.alive = False
                    self.score_system.add_score(enemy.score_value // 2, enemy.enemy_type)
                    # 爆炸效果
                    ex = enemy.x + enemy.size // 2
                    ey = enemy.y + enemy.size // 2
                    self.particles.emit_explosion(GAME_AREA_X + ex, GAME_AREA_Y + ey)
            self.toast_manager.warning("全屏清除！", 2000)
            self._add_screen_shake(12)
        elif powerup_type == PowerUpType.SHIELD:
            player.add_shield(10000)
            self.toast_manager.info("护盾激活！", 2000)
            self._add_pulse_effect(px, py, (100, 200, 255))
        elif powerup_type == PowerUpType.TIMER:
            self.freeze_enemies = True
            self.freeze_timer = pygame.time.get_ticks() + 8000
            self.toast_manager.info("敌人冻结！", 2000)
            self.particles.emit_powerup(GAME_AREA_X + px, GAME_AREA_Y + py, (200, 100, 255))
    
    def _add_floating_text(self, x: int, y: int, text: str, color: tuple):
        """添加浮动文字"""
        self.floating_texts.append(FloatingText(x, y, text, color))
    
    def _add_pulse_effect(self, x: int, y: int, color: tuple):
        """添加脉冲效果"""
        self.pulse_effects.append(PulseEffect(x, y, color, 60))
    
    def _add_screen_shake(self, intensity: int):
        """添加屏幕震动"""
        self.shake_intensity = max(self.shake_intensity, intensity)
    
    def _update_effects(self):
        """更新视觉效果"""
        # 更新粒子
        self.particles.update()
        
        # 更新 Toast
        self.toast_manager.update()
        
        # 更新浮动文字
        for ft in self.floating_texts[:]:
            ft.update()
            if not ft.alive:
                self.floating_texts.remove(ft)
        
        # 更新脉冲效果
        for pulse in self.pulse_effects[:]:
            pulse.update()
            if not pulse.alive:
                self.pulse_effects.remove(pulse)
        
        # 更新屏幕震动
        if self.shake_intensity > 0:
            self.shake_intensity *= 0.9
            if self.shake_intensity < 0.5:
                self.shake_intensity = 0
    
    def render(self, surface: pygame.Surface):
        """渲染游戏"""
        # 计算屏幕震动偏移
        shake_x = random.randint(-int(self.shake_intensity), int(self.shake_intensity)) if self.shake_intensity > 0 else 0
        shake_y = random.randint(-int(self.shake_intensity), int(self.shake_intensity)) if self.shake_intensity > 0 else 0
        
        # 背景
        surface.fill(COLORS['background'])
        
        # 游戏区域背景
        game_area_rect = pygame.Rect(GAME_AREA_X + shake_x, GAME_AREA_Y + shake_y, 
                                     GAME_AREA_WIDTH, GAME_AREA_HEIGHT)
        pygame.draw.rect(surface, COLORS['black'], game_area_rect)
        pygame.draw.rect(surface, COLORS['panel'], game_area_rect, 3)
        
        offset_x = GAME_AREA_X + shake_x
        offset_y = GAME_AREA_Y + shake_y
        
        # 绘制墙壁
        for wall in self.level_manager.walls:
            wall.draw(surface, offset_x, offset_y)
        
        # 绘制基地
        if self.level_manager.base:
            self.level_manager.base.draw(surface, offset_x, offset_y)
        
        # 绘制道具
        for powerup in self.powerups:
            powerup.draw(surface, offset_x, offset_y)
        
        # 绘制敌人
        for enemy in self.level_manager.enemies:
            enemy.draw(surface, offset_x, offset_y)
        
        # 绘制玩家
        if self.level_manager.player:
            self.level_manager.player.draw(surface, offset_x, offset_y)
        
        # 绘制子弹
        for bullet in self.bullets:
            bullet.draw(surface, offset_x, offset_y)
        
        # 绘制爆炸效果
        self._draw_explosions(surface, offset_x, offset_y)
        
        # 绘制草地（在坦克上层）
        for wall in self.level_manager.walls:
            if hasattr(wall, 'wall_type') and wall.wall_type == 3:  # GRASS
                wall.draw(surface, offset_x, offset_y)
        
        # 绘制浮动文字
        for ft in self.floating_texts:
            ft.draw(surface, offset_x, offset_y)
        
        # 绘制脉冲效果
        for pulse in self.pulse_effects:
            pulse.draw(surface, offset_x, offset_y)
        
        # 绘制粒子
        self.particles.draw(surface)
        
        # 绘制UI面板
        self._render_ui(surface)
        
        # 绘制 Toast
        self.toast_manager.draw(surface, GAME_AREA_X + GAME_AREA_WIDTH // 2, 70)
        
        # 游戏结束/胜利覆盖层
        if self.game_over or self.victory:
            self._render_overlay(surface)
        
        # 关卡过渡弹窗
        if self.level_transition:
            self._render_level_transition(surface)
        
        # 关卡完成等待期间显示提示
        if self.level_complete_pending:
            self._render_level_complete_flash(surface)
    
    def _render_ui(self, surface: pygame.Surface):
        """渲染右侧状态面板"""
        panel_x = GAME_AREA_X + GAME_AREA_WIDTH + 20
        panel_y = GAME_AREA_Y
        panel_w = WINDOW_WIDTH - panel_x - 20
        panel_h = GAME_AREA_HEIGHT
        pad = 14  # 内边距

        # 面板背景
        panel_surface = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel_surface.fill((20, 24, 40, 210))
        surface.blit(panel_surface, (panel_x, panel_y))
        pygame.draw.rect(surface, (50, 55, 75),
                         (panel_x, panel_y, panel_w, panel_h), 1, border_radius=4)

        # 字体
        label_font = get_font(14)
        value_font = get_font(26, bold=True)
        small_font = get_font(18, bold=True)

        left = panel_x + pad
        right = panel_x + panel_w - pad
        content_w = panel_w - pad * 2
        half_w = content_w // 2

        # ── 分数 / 最高分 ──
        y = panel_y + pad
        # 标签行
        lbl_score = label_font.render("分数", True, (100, 105, 120))
        lbl_hi = label_font.render("最高分", True, (100, 105, 120))
        surface.blit(lbl_score, (left, y))
        surface.blit(lbl_hi, (right - lbl_hi.get_width(), y))
        # 数值行
        y += 18
        val_score = value_font.render(f"{self.score_system.score:,}", True, COLORS['gold'])
        val_hi = small_font.render(f"{self.score_system.high_score:,}", True, (140, 145, 160))
        surface.blit(val_score, (left, y))
        surface.blit(val_hi, (right - val_hi.get_width(), y + 4))

        # 分隔线
        y += 34
        pygame.draw.line(surface, (45, 50, 68), (left, y), (right, y), 1)

        # ── 关卡 / 生命 ──
        y += 10
        lbl_lv = label_font.render("关卡", True, (100, 105, 120))
        lbl_life = label_font.render("生命", True, (100, 105, 120))
        surface.blit(lbl_lv, (left, y))
        surface.blit(lbl_life, (left + half_w, y))
        y += 18
        val_lv = small_font.render(f"{self.current_level + 1}", True, COLORS['player'])
        surface.blit(val_lv, (left, y))
        # 心形图标
        player = self.level_manager.player
        lives = player.lives if player else 0
        for i in range(lives):
            self._draw_heart(surface, left + half_w + i * 20, y + 1, COLORS['accent'])

        # 分隔线
        y += 28
        pygame.draw.line(surface, (45, 50, 68), (left, y), (right, y), 1)

        # ── 敌人剩余 ──
        y += 10
        remaining = self.level_manager.get_remaining_enemies()
        lbl_enemy = label_font.render(f"敌人  {remaining}", True, (100, 105, 120))
        surface.blit(lbl_enemy, (left, y))
        # 图标网格
        y += 20
        cols = max(1, content_w // 18)
        for i in range(min(remaining, 24)):
            row = i // cols
            col = i % cols
            ix = left + col * 18
            iy = y + row * 18
            pygame.draw.rect(surface, COLORS['accent'], (ix, iy, 12, 12), border_radius=2)

        # ── 底部操作提示 ──
        hints = [("WASD", "移动"), ("Space", "射击"), ("ESC", "暂停")]
        hint_font = get_font(12)
        line_h = 22
        hy = panel_y + panel_h - pad - len(hints) * line_h - 2
        # 分隔线
        pygame.draw.line(surface, (45, 50, 68), (left, hy - 8), (right, hy - 8), 1)

        for key, desc in hints:
            ks = hint_font.render(key, True, COLORS['gold'])
            kw = ks.get_width() + 16  # 足够的内边距
            kh = 18
            # 按键胶囊
            key_bg = pygame.Surface((kw, kh), pygame.SRCALPHA)
            pygame.draw.rect(key_bg, (38, 42, 58, 180), (0, 0, kw, kh), border_radius=4)
            pygame.draw.rect(key_bg, (60, 65, 85), (0, 0, kw, kh), 1, border_radius=4)
            surface.blit(key_bg, (left, hy))
            # 文字居中
            text_x = left + (kw - ks.get_width()) // 2
            text_y = hy + (kh - ks.get_height()) // 2
            surface.blit(ks, (text_x, text_y))
            # 描述文字
            ds = hint_font.render(desc, True, (110, 115, 130))
            surface.blit(ds, (left + kw + 8, hy + (kh - ds.get_height()) // 2))
            hy += line_h

        # 顶部标题栏
        self._draw_title_bar(surface)

    def _draw_explosions(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0):
        """绘制爆炸效果 — 委托给 ExplosionRenderer"""
        self.explosion_renderer.draw(surface, offset_x, offset_y,
                                     self.collision_system.explosions)
    
    def _draw_heart(self, surface: pygame.Surface, x: int, y: int, color: tuple):
        """绘制心形图标 (16x16)"""
        points = [
            (x + 8, y + 4),
            (x + 12, y),
            (x + 16, y + 4),
            (x + 16, y + 8),
            (x + 8, y + 16),
            (x, y + 8),
            (x, y + 4),
            (x + 4, y),
        ]
        pygame.draw.polygon(surface, color, points)
    
    
    def _draw_title_bar(self, surface: pygame.Surface):
        """绘制标题栏"""
        # 渐变背景
        title_bar = pygame.Surface((WINDOW_WIDTH, 50), pygame.SRCALPHA)
        for y in range(50):
            alpha = 220 - int(y * 1.5)
            pygame.draw.line(title_bar, (*COLORS['panel'][:3], alpha), (0, y), (WINDOW_WIDTH, y))
        surface.blit(title_bar, (0, 0))
        
        # 底部发光线
        pygame.draw.line(surface, COLORS['gold'], (0, 49), (WINDOW_WIDTH, 49), 2)
        
        # 标题
        game_title = self.font.render("TANK BATTLE", True, COLORS['gold'])
        title_rect = game_title.get_rect(center=(WINDOW_WIDTH // 2, 25))
        surface.blit(game_title, title_rect)
    
    def _render_level_complete_flash(self, surface: pygame.Surface):
        """渲染关卡完成瞬间的闪光效果"""
        elapsed = pygame.time.get_ticks() - self.level_complete_timer
        progress = min(1.0, elapsed / self.level_complete_delay)
        
        # 渐入的半透明白色闪光
        if progress < 0.3:
            alpha = int(80 * (progress / 0.3))
        else:
            alpha = int(80 * (1.0 - (progress - 0.3) / 0.7))
        
        if alpha > 0:
            flash = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            flash.fill((255, 255, 200, alpha))
            surface.blit(flash, (0, 0))
    
    def _render_level_transition(self, surface: pygame.Surface):
        """渲染关卡过渡弹窗"""
        import math
        elapsed = pygame.time.get_ticks() - self.level_transition_timer
        progress = min(1.0, elapsed / self.level_transition_duration)
        
        # 半透明背景
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        alpha = int(160 * min(1.0, progress * 3))
        overlay.fill((0, 0, 0, alpha))
        surface.blit(overlay, (0, 0))
        
        # 弹窗面板
        panel_width = 360
        panel_height = 200
        panel_x = (WINDOW_WIDTH - panel_width) // 2
        panel_y = (WINDOW_HEIGHT - panel_height) // 2
        
        # 入场动画 - 从小到大
        scale = min(1.0, progress * 4)
        if scale < 1.0:
            actual_w = int(panel_width * scale)
            actual_h = int(panel_height * scale)
            panel_x = (WINDOW_WIDTH - actual_w) // 2
            panel_y = (WINDOW_HEIGHT - actual_h) // 2
        else:
            actual_w = panel_width
            actual_h = panel_height
        
        # 面板背景
        panel = pygame.Surface((actual_w, actual_h), pygame.SRCALPHA)
        pygame.draw.rect(panel, (25, 30, 50, 240), (0, 0, actual_w, actual_h), border_radius=15)
        pygame.draw.rect(panel, COLORS['gold'], (0, 0, actual_w, actual_h), 3, border_radius=15)
        surface.blit(panel, (panel_x, panel_y))
        
        if scale >= 1.0:
            # 标题
            title_font = get_font(48)
            title = title_font.render("关卡完成!", True, COLORS['gold'])
            title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, panel_y + 55))
            surface.blit(title, title_rect)
            
            # 分隔线
            pygame.draw.line(surface, COLORS['gold'],
                           (panel_x + 30, panel_y + 85), (panel_x + panel_width - 30, panel_y + 85), 2)
            
            # 下一关信息
            info_font = get_font(32)
            next_text = info_font.render(f"即将进入第 {self.next_level + 1} 关", True, COLORS['text'])
            next_rect = next_text.get_rect(center=(WINDOW_WIDTH // 2, panel_y + 120))
            surface.blit(next_text, next_rect)
            
            # 倒计时进度条
            bar_width = panel_width - 80
            bar_height = 8
            bar_x = panel_x + 40
            bar_y = panel_y + 155
            
            # 背景条
            pygame.draw.rect(surface, (50, 55, 70), (bar_x, bar_y, bar_width, bar_height), border_radius=4)
            
            # 进度条
            fill_width = int(bar_width * progress)
            if fill_width > 0:
                pygame.draw.rect(surface, COLORS['gold'], (bar_x, bar_y, fill_width, bar_height), border_radius=4)
            
            # 倒计时文字
            remaining_sec = max(0, (self.level_transition_duration - elapsed) / 1000)
            countdown_font = get_font(18)
            countdown = countdown_font.render(f"{remaining_sec:.1f}s", True, (120, 120, 120))
            countdown_rect = countdown.get_rect(center=(WINDOW_WIDTH // 2, bar_y + 22))
            surface.blit(countdown, countdown_rect)
    
    def _render_overlay(self, surface: pygame.Surface):
        """渲染结束覆盖层"""
        # 半透明背景
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        surface.blit(overlay, (0, 0))

        # 标题
        if self.victory:
            title = "恭喜通关"
            color = COLORS['gold']
        else:
            title = "游戏结束"
            color = COLORS['accent']

        title_font = get_font(56)
        center_x = WINDOW_WIDTH // 2

        # 标题阴影 + 正文
        shadow = title_font.render(title, True, (0, 0, 0))
        title_surface = title_font.render(title, True, color)
        title_rect = title_surface.get_rect(center=(center_x, WINDOW_HEIGHT // 2 - 100))
        surface.blit(shadow, (title_rect.x + 2, title_rect.y + 2))
        surface.blit(title_surface, title_rect)

        # 标题下方装饰线
        line_w = 180
        line_y = title_rect.bottom + 10
        pygame.draw.line(surface, (*color[:3],), 
                        (center_x - line_w // 2, line_y), (center_x + line_w // 2, line_y), 2)

        # 统计面板
        panel_width = 320
        panel_height = 140
        panel_x = center_x - panel_width // 2
        panel_y = line_y + 20

        panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surface, (25, 28, 45, 220), (0, 0, panel_width, panel_height), border_radius=10)
        pygame.draw.rect(panel_surface, (60, 65, 85), (0, 0, panel_width, panel_height), 1, border_radius=10)
        surface.blit(panel_surface, (panel_x, panel_y))

        # 分数 — 居中
        label_font = get_font(20)
        value_font = get_font(36)
        small_value_font = get_font(22)

        score_label = label_font.render("最终分数", True, (130, 130, 140))
        score_label_rect = score_label.get_rect(center=(center_x, panel_y + 25))
        surface.blit(score_label, score_label_rect)

        score_value = value_font.render(f"{self.score_system.score:,}", True, COLORS['gold'])
        score_value_rect = score_value.get_rect(center=(center_x, panel_y + 58))
        surface.blit(score_value, score_value_rect)

        # 分隔线
        sep_y = panel_y + 82
        pygame.draw.line(surface, (60, 65, 85), (panel_x + 30, sep_y), (panel_x + panel_width - 30, sep_y), 1)

        # 击杀统计 — 居中
        total_kills = self.score_system.get_total_kills()
        kills_text = small_value_font.render(f"击杀 {total_kills} 个敌人", True, (170, 170, 180))
        kills_rect = kills_text.get_rect(center=(center_x, panel_y + 110))
        surface.blit(kills_text, kills_rect)

        # 新纪录标记
        if self.score_system.score >= self.score_system.high_score and self.score_system.score > 0:
            record_font = get_font(18)
            record = record_font.render("NEW RECORD", True, COLORS['gold'])
            record_rect = record.get_rect(center=(center_x, panel_y - 14))
            surface.blit(record, record_rect)

        # 底部按钮 — 自适应宽度
        hint_y = panel_y + panel_height + 28
        btn_font = get_font(22)
        btn_h = 38
        btn_gap = 24

        r_label = "R  重新开始"
        esc_label = "ESC  菜单"

        r_text = btn_font.render(r_label, True, COLORS['player'])
        esc_text = btn_font.render(esc_label, True, COLORS['text'])

        r_w = r_text.get_width() + 28
        esc_w = esc_text.get_width() + 28
        total_btn_w = r_w + btn_gap + esc_w
        btn_start_x = center_x - total_btn_w // 2

        # R 按钮
        r_btn = pygame.Surface((r_w, btn_h), pygame.SRCALPHA)
        pygame.draw.rect(r_btn, (40, 45, 60, 200), (0, 0, r_w, btn_h), border_radius=btn_h // 2)
        pygame.draw.rect(r_btn, COLORS['player'], (0, 0, r_w, btn_h), 2, border_radius=btn_h // 2)
        r_text_rect = r_text.get_rect(center=(r_w // 2, btn_h // 2))
        r_btn.blit(r_text, r_text_rect)
        surface.blit(r_btn, (btn_start_x, hint_y))

        # ESC 按钮
        esc_btn = pygame.Surface((esc_w, btn_h), pygame.SRCALPHA)
        pygame.draw.rect(esc_btn, (40, 45, 60, 200), (0, 0, esc_w, btn_h), border_radius=btn_h // 2)
        pygame.draw.rect(esc_btn, (120, 120, 130), (0, 0, esc_w, btn_h), 2, border_radius=btn_h // 2)
        esc_text_rect = esc_text.get_rect(center=(esc_w // 2, btn_h // 2))
        esc_btn.blit(esc_text, esc_text_rect)
        surface.blit(esc_btn, (btn_start_x + r_w + btn_gap, hint_y))
