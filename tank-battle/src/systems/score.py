"""计分系统"""
import json
import os
from ..utils.logger import logger


class ScoreSystem:
    """计分系统"""

    def __init__(self):
        self.score = 0
        self.high_score = 0
        self.kills = {
            'basic': 0,
            'fast': 0,
            'heavy': 0,
            'armor': 0
        }
        # 使用 data/ 目录存储数据文件
        self._data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'data')
        os.makedirs(self._data_dir, exist_ok=True)
        self.score_file = os.path.join(self._data_dir, 'highscore.json')
        self._load_high_score()

    def _load_high_score(self):
        """加载最高分"""
        try:
            if os.path.exists(self.score_file):
                with open(self.score_file, 'r') as f:
                    data = json.load(f)
                    self.high_score = data.get('high_score', 0)
        except Exception as e:
            logger.warning(f"加载最高分失败: {e}")
            self.high_score = 0

    def _save_high_score(self):
        """保存最高分"""
        try:
            with open(self.score_file, 'w') as f:
                json.dump({'high_score': self.high_score}, f)
        except Exception as e:
            logger.warning(f"保存最高分失败: {e}")

    def add_score(self, points: int, enemy_type: str = None):
        """添加分数"""
        self.score += points
        if enemy_type and enemy_type in self.kills:
            self.kills[enemy_type] += 1
        if self.score > self.high_score:
            self.high_score = self.score
            self._save_high_score()

    def reset(self):
        """重置分数（保留最高分）"""
        self.score = 0
        self.kills = {
            'basic': 0,
            'fast': 0,
            'heavy': 0,
            'armor': 0
        }

    def get_total_kills(self) -> int:
        """获取总击杀数"""
        return sum(self.kills.values())

    def get_stats(self) -> dict:
        """获取统计数据"""
        return {
            'score': self.score,
            'high_score': self.high_score,
            'kills': dict(self.kills),
            'total_kills': self.get_total_kills()
        }
