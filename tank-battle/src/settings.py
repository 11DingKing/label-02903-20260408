"""游戏配置常量"""

# 窗口设置
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 700
GAME_TITLE = "坦克大战 - Tank Battle"
FPS = 60

# 游戏区域设置
GAME_AREA_X = 20
GAME_AREA_Y = 60
GAME_AREA_WIDTH = 624
GAME_AREA_HEIGHT = 624
TILE_SIZE = 48

# 颜色定义
COLORS = {
    'background': (26, 26, 46),
    'panel': (22, 33, 62),
    'accent': (233, 69, 96),
    'player': (78, 204, 163),
    'text': (234, 234, 234),
    'gold': (255, 193, 7),
    'brick': (139, 90, 43),
    'steel': (128, 128, 128),
    'grass': (34, 139, 34),
    'water': (30, 144, 255),
    'ice': (173, 216, 230),
    'black': (0, 0, 0),
    'white': (255, 255, 255),
    'red': (255, 0, 0),
    'green': (0, 255, 0),
    'yellow': (255, 255, 0),
}

# 坦克设置
PLAYER_SPEED = 3
PLAYER_LIVES = 3
BULLET_SPEED = 8
SHOOT_COOLDOWN = 500  # 毫秒

# 敌人设置
ENEMY_TYPES = {
    'basic': {'speed': 2, 'health': 1, 'color': (200, 200, 200), 'score': 100},
    'fast': {'speed': 4, 'health': 1, 'color': (255, 200, 100), 'score': 200},
    'heavy': {'speed': 1, 'health': 3, 'color': (100, 200, 100), 'score': 300},
    'armor': {'speed': 2, 'health': 4, 'color': (200, 100, 100), 'score': 400},
}

# 方向枚举
class Direction:
    UP = 0
    RIGHT = 1
    DOWN = 2
    LEFT = 3

# 地图元素
class TileType:
    EMPTY = 0
    BRICK = 1
    STEEL = 2
    GRASS = 3
    WATER = 4
    ICE = 5
    BASE = 9

# 道具类型
class PowerUpType:
    STAR = 'star'      # 升级
    TANK = 'tank'      # 加命
    BOMB = 'bomb'      # 清屏
    SHIELD = 'shield'  # 护盾
    TIMER = 'timer'    # 冻结敌人

# 游戏状态
class GameState:
    MENU = 'menu'
    PLAYING = 'playing'
    PAUSED = 'paused'
    GAME_OVER = 'game_over'
    VICTORY = 'victory'
