# 坦克大战游戏 - 项目设计文档

## 1. 系统架构

```mermaid
flowchart TD
    subgraph Game["游戏核心"]
        Main[主程序入口] --> GameEngine[游戏引擎]
        GameEngine --> StateManager[状态管理器]
        StateManager --> MenuState[菜单状态]
        StateManager --> PlayState[游戏状态]
        StateManager --> PauseState[暂停状态]
        StateManager --> GameOverState[结束状态]
    end
    
    subgraph Logic["游戏逻辑层"]
        PlayState --> LevelManager[关卡管理器]
        PlayState --> CollisionSystem[碰撞系统]
        PlayState --> ScoreSystem[计分系统]
        LevelManager --> MapLoader[地图加载器]
    end
    
    subgraph Entities["实体层"]
        CollisionSystem --> Player[玩家坦克]
        CollisionSystem --> Enemy[敌方坦克]
        CollisionSystem --> Bullet[子弹]
        CollisionSystem --> Wall[墙壁]
        CollisionSystem --> Base[基地]
    end
    
    subgraph Render["渲染层"]
        GameEngine --> Renderer[渲染器]
        Renderer --> SpriteManager[精灵管理]
        Renderer --> UIRenderer[UI渲染]
        Renderer --> EffectRenderer[特效渲染]
    end
    
    subgraph Audio["音频层"]
        GameEngine --> AudioManager[音频管理器]
        AudioManager --> BGM[背景音乐]
        AudioManager --> SFX[音效]
    end
```

## 2. 类图设计

```mermaid
classDiagram
    class Game {
        -screen: Surface
        -clock: Clock
        -state_manager: StateManager
        -running: bool
        +run()
        +handle_events()
        +update()
        +render()
    }
    
    class StateManager {
        -states: dict
        -current_state: State
        +change_state(state_name)
        +update()
        +render()
    }
    
    class State {
        <<abstract>>
        +enter()
        +exit()
        +handle_events()
        +update()
        +render()
    }
    
    class Tank {
        <<abstract>>
        -x: int
        -y: int
        -direction: Direction
        -speed: int
        -health: int
        +move()
        +shoot()
        +take_damage()
    }
    
    class PlayerTank {
        -lives: int
        -power_level: int
        +handle_input()
        +upgrade()
    }
    
    class EnemyTank {
        -tank_type: EnemyType
        -ai: AIBehavior
        +update_ai()
    }
    
    class Bullet {
        -owner: Tank
        -damage: int
        -speed: int
        +update()
        +check_collision()
    }
    
    class Wall {
        -wall_type: WallType
        -destructible: bool
        +take_damage()
    }
    
    class Level {
        -map_data: list
        -enemies: list
        -walls: list
        -base: Base
        +load()
        +spawn_enemy()
    }
    
    Tank <|-- PlayerTank
    Tank <|-- EnemyTank
    State <|-- MenuState
    State <|-- PlayState
    State <|-- PauseState
    State <|-- GameOverState
    Game --> StateManager
    StateManager --> State
    PlayState --> Level
    Level --> Tank
    Level --> Wall
    Tank --> Bullet
```

## 3. 游戏功能清单

### 3.1 核心功能
| 功能模块 | 功能点 | 描述 |
|---------|-------|------|
| 玩家控制 | 移动 | WASD/方向键控制坦克四向移动 |
| 玩家控制 | 射击 | 空格键/J键发射子弹 |
| 敌人AI | 巡逻 | 敌方坦克自动巡逻移动 |
| 敌人AI | 攻击 | 敌方坦克自动瞄准射击 |
| 碰撞系统 | 墙壁碰撞 | 坦克/子弹与墙壁的碰撞检测 |
| 碰撞系统 | 实体碰撞 | 坦克之间、子弹与坦克的碰撞 |
| 关卡系统 | 关卡加载 | 从配置文件加载关卡地图 |
| 关卡系统 | 关卡进度 | 多关卡递进，难度递增 |

### 3.2 游戏元素
| 元素 | 类型 | 特性 |
|-----|------|------|
| 砖墙 | 可破坏 | 子弹可摧毁 |
| 钢墙 | 不可破坏 | 子弹无法摧毁 |
| 草地 | 装饰 | 可穿越，提供隐蔽 |
| 水域 | 障碍 | 坦克不可通过，子弹可穿越 |
| 基地 | 目标 | 被摧毁则游戏失败 |
| 道具 | 增益 | 星星(升级)、坦克(加命)、炸弹(清屏) |

### 3.3 敌人类型
| 类型 | 速度 | 生命值 | 特性 |
|-----|------|-------|------|
| 普通坦克 | 慢 | 1 | 基础敌人 |
| 快速坦克 | 快 | 1 | 移动速度快 |
| 重型坦克 | 慢 | 3 | 需要多次击中 |
| 装甲坦克 | 中 | 4 | 最强敌人 |

## 4. UI/UX 规范

### 4.1 配色方案
```
主色调: #1a1a2e (深蓝黑 - 背景)
次色调: #16213e (深蓝 - 面板)
强调色: #e94560 (红色 - 警告/敌人)
玩家色: #4ecca3 (青绿 - 玩家相关)
文字色: #eaeaea (浅灰 - 主文字)
辅助色: #ffc107 (金黄 - 得分/道具)
```

### 4.2 字体规范
- 标题: 32px, Bold
- 副标题: 24px, Medium
- 正文: 16px, Regular
- 提示: 14px, Light

### 4.3 界面布局
```
+------------------------------------------+
|              TANK BATTLE                  |
|            [游戏标题区域]                  |
+------------------------------------------+
|  +----------------+  +----------------+   |
|  |                |  |   SCORE: 0     |   |
|  |                |  |   LEVEL: 1     |   |
|  |   游戏区域     |  |   LIVES: 3     |   |
|  |   (624x624)    |  |                |   |
|  |                |  |   敌人剩余:    |   |
|  |                |  |   [图标显示]   |   |
|  +----------------+  +----------------+   |
+------------------------------------------+
|           [状态栏/提示信息]               |
+------------------------------------------+
```

## 5. 技术实现

### 5.1 技术栈
- **语言**: Python 3.11+
- **游戏框架**: Pygame 2.5+
- **打包工具**: PyInstaller
- **容器化**: Docker

### 5.2 项目结构
```
tank-battle/
├── src/
│   ├── __init__.py
│   ├── main.py              # 程序入口
│   ├── game.py              # 游戏主类
│   ├── settings.py          # 配置常量
│   ├── states/              # 游戏状态
│   │   ├── __init__.py
│   │   ├── base_state.py
│   │   ├── menu_state.py
│   │   ├── play_state.py
│   │   ├── pause_state.py
│   │   └── gameover_state.py
│   ├── entities/            # 游戏实体
│   │   ├── __init__.py
│   │   ├── tank.py
│   │   ├── player.py
│   │   ├── enemy.py
│   │   ├── bullet.py
│   │   ├── wall.py
│   │   ├── base.py
│   │   └── powerup.py
│   ├── systems/             # 游戏系统
│   │   ├── __init__.py
│   │   ├── collision.py
│   │   ├── level.py
│   │   └── score.py
│   ├── ui/                  # UI组件
│   │   ├── __init__.py
│   │   ├── button.py
│   │   ├── panel.py
│   │   └── hud.py
│   └── utils/               # 工具类
│       ├── __init__.py
│       ├── sprite_sheet.py
│       └── audio.py
├── assets/                  # 资源文件
│   ├── images/
│   ├── sounds/
│   └── levels/
├── tests/                   # 测试文件
├── docs/                    # 文档
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 6. 关卡设计

### 6.1 地图编码
```
0 = 空地
1 = 砖墙
2 = 钢墙
3 = 草地
4 = 水域
5 = 冰面
9 = 基地
P = 玩家出生点
E = 敌人出生点
```

### 6.2 示例关卡 (Level 1)
```
E 0 0 0 0 0 E 0 0 0 0 0 E
0 0 1 1 0 0 0 0 0 1 1 0 0
0 0 1 1 0 0 0 0 0 1 1 0 0
0 0 0 0 0 1 1 1 0 0 0 0 0
1 1 0 0 0 1 1 1 0 0 0 1 1
0 0 0 1 1 0 0 0 1 1 0 0 0
0 0 0 1 1 0 0 0 1 1 0 0 0
1 1 0 0 0 0 0 0 0 0 0 1 1
0 0 0 0 1 1 1 1 1 0 0 0 0
0 0 1 0 1 0 0 0 1 0 1 0 0
0 0 1 0 0 0 0 0 0 0 1 0 0
0 0 0 0 0 1 1 1 0 0 0 0 0
0 0 0 0 0 1 9 1 0 0 0 0 P
```

## 7. 操作说明

| 按键 | 功能 |
|-----|------|
| W / ↑ | 向上移动 |
| S / ↓ | 向下移动 |
| A / ← | 向左移动 |
| D / → | 向右移动 |
| Space / J | 发射子弹 |
| P / ESC | 暂停游戏 |
| Enter | 确认选择 |
| R | 重新开始(游戏结束时) |
