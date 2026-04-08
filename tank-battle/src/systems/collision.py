"""碰撞检测系统 — 统一处理所有碰撞逻辑（子弹、移动、道具）

架构说明：
- 系统层不直接导入实体类，使用 duck typing 和属性检测
- 通过 player 参数传入玩家引用，避免循环依赖
- 提供 check_movement_collision 静态方法供状态层调用
"""
import pygame


class CollisionSystem:
    """碰撞检测系统"""

    def __init__(self):
        self.explosions = []  # 爆炸事件列表（逻辑数据）

    def check_bullet_collisions(self, bullets: list, walls: list, tanks: list,
                                 base, player) -> dict:
        """检查子弹碰撞
        
        使用 duck typing 判断坦克类型：
        - 玩家坦克有 lives 属性
        - 敌人坦克有 enemy_type 和 score_value 属性
        """
        results = {
            'destroyed_walls': [],
            'destroyed_enemies': [],
            'player_hit': False,
            'base_destroyed': False,
            'score': 0
        }

        for bullet in bullets:
            if not bullet.alive:
                continue

            # 与墙壁碰撞
            for wall in walls:
                if wall.alive and wall.blocks_bullet and bullet.rect.colliderect(wall.rect):
                    bullet.destroy()
                    if wall.take_damage(bullet.damage):
                        results['destroyed_walls'].append(wall)
                        self._add_explosion(wall.x, wall.y, 'small')
                    break

            if not bullet.alive:
                continue

            # 与基地碰撞
            if base and base.alive and bullet.rect.colliderect(base.rect):
                bullet.destroy()
                base.take_damage()
                results['base_destroyed'] = True
                self._add_explosion(base.x, base.y, 'large')
                continue

            # 与坦克碰撞
            for tank in tanks:
                if tank.alive and bullet.rect.colliderect(tank.rect):
                    if bullet.owner == tank:
                        continue

                    bullet.destroy()

                    # 使用 duck typing 判断坦克类型
                    is_player = tank is player or hasattr(tank, 'lives')
                    is_enemy = hasattr(tank, 'enemy_type') and hasattr(tank, 'score_value')
                    bullet_from_player = bullet.owner is player or hasattr(bullet.owner, 'lives')

                    if is_player:
                        if tank.take_damage(bullet.damage):
                            results['player_hit'] = True
                            self._add_explosion(tank.x, tank.y, 'medium')
                    elif is_enemy and bullet_from_player:
                        if tank.take_damage(bullet.damage):
                            results['destroyed_enemies'].append(tank)
                            results['score'] += tank.score_value
                            self._add_explosion(tank.x, tank.y, 'medium')
                    break

        return results

    def check_powerup_collisions(self, player, powerups: list) -> list:
        """检查道具碰撞"""
        collected = []
        if not player or not player.alive:
            return collected
        for powerup in powerups:
            if powerup.alive and player.rect.colliderect(powerup.rect):
                powerup_type = powerup.collect()
                collected.append(powerup_type)
        return collected

    @staticmethod
    def check_movement_collision(new_rect: pygame.Rect, walls: list,
                                  tanks: list = None, exclude_tank=None) -> bool:
        """检查移动碰撞
        
        这是一个纯函数，不依赖任何实体类导入。
        供状态层创建碰撞检测器时使用。

        Args:
            new_rect: 移动后的矩形区域
            walls: 墙壁列表
            tanks: 坦克列表（可选）
            exclude_tank: 需要排除的坦克（通常是自身）

        Returns:
            True 表示发生碰撞，False 表示无碰撞
        """
        # 墙壁碰撞检测
        for wall in walls:
            if wall.alive and wall.blocks_tank and new_rect.colliderect(wall.rect):
                return True

        # 其他坦克碰撞检测
        if tanks:
            for tank in tanks:
                if tank is not exclude_tank and tank.alive and new_rect.colliderect(tank.rect):
                    return True

        return False

    @staticmethod
    def create_collision_checker(walls: list, tanks: list):
        """创建碰撞检测器函数（工厂方法）
        
        返回一个闭包函数，供 Tank.move() 使用。
        这样实体层不需要知道 CollisionSystem 的存在。
        
        Args:
            walls: 墙壁列表
            tanks: 坦克列表
            
        Returns:
            collision_checker 函数，签名为 (new_rect, exclude_tank) -> bool
        """
        def checker(new_rect: pygame.Rect, exclude_tank) -> bool:
            return CollisionSystem.check_movement_collision(
                new_rect, walls, tanks, exclude_tank
            )
        return checker

    # ── 爆炸事件（逻辑层数据） ──

    def _add_explosion(self, x: int, y: int, size: str = 'medium'):
        """记录爆炸事件"""
        self.explosions.append({
            'x': x, 'y': y, 'size': size,
            'frame': 0, 'max_frames': 20
        })

    def update_explosions(self):
        """更新爆炸事件帧"""
        for explosion in self.explosions[:]:
            explosion['frame'] += 1
            if explosion['frame'] >= explosion['max_frames']:
                self.explosions.remove(explosion)


