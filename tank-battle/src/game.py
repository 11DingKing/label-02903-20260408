"""游戏主类"""
import pygame
import sys
from .settings import WINDOW_WIDTH, WINDOW_HEIGHT, GAME_TITLE, FPS, COLORS
from .states.menu_state import MenuState
from .states.play_state import PlayState
from .states.pause_state import PauseState
from .states.gameover_state import GameOverState
from .states.help_state import HelpState
from .utils.audio import AudioManager
from .utils.logger import logger


class Game:
    """游戏主类 - 管理游戏循环和状态"""
    
    def __init__(self):
        logger.info("初始化游戏...")
        
        # 初始化 Pygame
        pygame.init()
        pygame.display.set_caption(GAME_TITLE)
        
        # 创建窗口
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        
        logger.debug(f"窗口创建完成: {WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        
        # 音频管理器
        self.audio = AudioManager()
        
        # 游戏状态
        self.states = {}
        self.current_state = None
        self._init_states()
        
        # 默认进入菜单
        self.change_state('menu')
        logger.log_game_start()
    
    def _init_states(self):
        """初始化所有游戏状态"""
        logger.debug("初始化游戏状态...")
        self.states['menu'] = MenuState(self)
        self.states['play'] = PlayState(self)
        self.states['pause'] = PauseState(self)
        self.states['gameover'] = GameOverState(self)
        self.states['help'] = HelpState(self)
        logger.debug("游戏状态初始化完成")
    
    def change_state(self, state_name: str):
        """切换游戏状态"""
        if self.current_state:
            self.current_state.exit()
        
        if state_name in self.states:
            self.current_state = self.states[state_name]
            self.current_state.enter()
            logger.debug(f"切换到状态: {state_name}")
        else:
            logger.error(f"未知状态: {state_name}")
    
    def start_game(self, level: int = 0):
        """开始游戏"""
        logger.info(f"开始新游戏，关卡: {level + 1}")
        play_state = self.states['play']
        play_state.score_system.reset()
        self.change_state('play')
        play_state.start_level(level)
    
    def quit(self):
        """退出游戏"""
        logger.log_game_quit()
        self.running = False
    
    def run(self):
        """游戏主循环"""
        try:
            while self.running:
                # 计算帧时间
                dt = self.clock.tick(FPS) / 1000.0
                
                # 处理事件
                events = pygame.event.get()
                for event in events:
                    if event.type == pygame.QUIT:
                        self.running = False
                
                if not self.running:
                    break
                
                # 更新当前状态
                if self.current_state and self.running:
                    self.current_state.handle_events(events)
                    if self.running:
                        self.current_state.update(dt)
                        self.current_state.render(self.screen)
                
                # 更新显示
                pygame.display.flip()
        except Exception as e:
            logger.error(f"游戏运行异常: {e}")
        finally:
            # 清理
            self.audio.cleanup()
            pygame.quit()
            sys.exit(0)
