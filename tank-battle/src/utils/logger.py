"""日志管理模块"""
import logging
import os
from datetime import datetime


class GameLogger:
    """游戏日志管理器"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if GameLogger._initialized:
            return
        
        # 创建日志目录
        log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        # 日志文件名
        log_file = os.path.join(log_dir, f'game_{datetime.now().strftime("%Y%m%d")}.log')
        
        # 配置根日志器
        self.logger = logging.getLogger('TankBattle')
        self.logger.setLevel(logging.DEBUG)
        
        # 文件处理器
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_format)
        
        # 添加处理器
        if not self.logger.handlers:
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
        
        GameLogger._initialized = True
        self.logger.info("=" * 50)
        self.logger.info("游戏日志系统初始化完成")
    
    def debug(self, message: str):
        self.logger.debug(message)
    
    def info(self, message: str):
        self.logger.info(message)
    
    def warning(self, message: str):
        self.logger.warning(message)
    
    def error(self, message: str):
        self.logger.error(message)
    
    def critical(self, message: str):
        self.logger.critical(message)
    
    # 游戏特定日志方法
    def log_game_start(self):
        self.info("游戏启动")
    
    def log_game_quit(self):
        self.info("游戏退出")
    
    def log_level_start(self, level: int):
        self.info(f"开始关卡 {level + 1}")
    
    def log_level_complete(self, level: int, score: int):
        self.info(f"关卡 {level + 1} 完成，当前分数: {score}")
    
    def log_player_death(self, lives_remaining: int):
        self.warning(f"玩家死亡，剩余生命: {lives_remaining}")
    
    def log_enemy_killed(self, enemy_type: str, score: int):
        self.debug(f"击杀敌人: {enemy_type}, 获得分数: {score}")
    
    def log_powerup_collected(self, powerup_type: str):
        self.info(f"获得道具: {powerup_type}")
    
    def log_game_over(self, final_score: int, is_victory: bool):
        result = "胜利" if is_victory else "失败"
        self.info(f"游戏结束 - {result}，最终分数: {final_score}")
    
    def log_high_score(self, score: int):
        self.info(f"新最高分: {score}")
    
    def log_error(self, context: str, error: Exception):
        self.error(f"{context}: {type(error).__name__} - {str(error)}")


# 全局日志实例
logger = GameLogger()
