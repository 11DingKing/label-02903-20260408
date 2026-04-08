"""爆炸效果渲染器 — 负责爆炸的视觉呈现，与碰撞逻辑解耦"""
import pygame


class ExplosionRenderer:
    """爆炸效果渲染器

    从 CollisionSystem.explosions 读取逻辑数据并渲染视觉效果。
    渲染层只负责绘制，不修改数据。
    """

    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0,
             explosions: list = None):
        """绘制所有爆炸效果

        Args:
            explosions: 来自 CollisionSystem 的爆炸事件列表
        """
        if not explosions:
            return

        for exp in explosions:
            x = exp['x'] + offset_x
            y = exp['y'] + offset_y
            frame = exp['frame']

            if exp['size'] == 'small':
                max_radius = 20
            elif exp['size'] == 'medium':
                max_radius = 35
            else:
                max_radius = 50

            progress = frame / exp['max_frames']

            if progress < 0.5:
                radius = int(max_radius * (progress * 2))
                alpha = 255
            else:
                radius = max_radius
                alpha = int(255 * (1 - (progress - 0.5) * 2))

            # 多层爆炸颜色
            colors = [
                (255, 255, 200),
                (255, 200, 50),
                (255, 100, 0),
                (200, 50, 0),
            ]

            cx = x + 24
            cy = y + 24
            for i, color in enumerate(colors):
                r = max(1, radius - i * (radius // 4))
                a = max(0, min(255, alpha - i * 30))
                exp_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                pygame.draw.circle(exp_surf, (*color, a), (r, r), r)
                surface.blit(exp_surf, (cx - r, cy - r))
