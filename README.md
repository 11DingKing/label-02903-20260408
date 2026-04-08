# 坦克大战 - Tank Battle

一个使用 Python + Pygame 开发的经典坦克大战游戏。

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.5+-green.svg)
![Tests](https://img.shields.io/badge/Tests-85%20passed-brightgreen.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

---

## How to Run

### 一键启动（推荐）

**macOS / Linux:**
```bash
chmod +x start.sh
./start.sh
```

**Windows:**
```cmd
start.bat
```

启动脚本会自动：
- ✅ 检测 Python 版本（要求 3.8+）
- ✅ 未安装时提示自动安装 Python
- ✅ 自动创建虚拟环境
- ✅ 自动安装 Pygame 依赖
- ✅ 自动安装系统依赖（SDL2 等）
- ✅ 启动游戏

### 环境自动安装

脚本具备强大的环境兼容性，遇到缺失依赖会自动处理：

| 系统 | 自动安装方式 |
|------|-------------|
| macOS | Homebrew → `brew install python@3.11` |
| Ubuntu/Debian | apt → `apt-get install python3 python3-pip python3-venv` |
| Fedora | dnf → `dnf install python3 python3-pip` |
| CentOS/RHEL | yum → `yum install python3 python3-pip` |
| Arch Linux | pacman → `pacman -S python python-pip` |
| Windows | winget / Chocolatey / 手动安装指南 |

如果自动安装失败，脚本会显示详细的手动安装指南。

### 运行测试

**macOS / Linux:**
```bash
./start.sh test
```

**Windows:**
```cmd
start.bat test
```

### 手动运行

```bash
cd tank-battle
pip install -r requirements.txt
python -m src.main
```

---

## Services

| 命令 | 描述 |
|------|------|
| `./start.sh` 或 `start.bat` | 启动游戏 |
| `./start.sh test` 或 `start.bat test` | 运行测试（85个用例） |
| `./start.sh help` 或 `start.bat help` | 显示帮助信息 |

---

## 测试账号

本游戏为单机游戏，无需账号登录。

---

## 题目内容

**用户需求：** 坦克大战的应用软件设计与实现，用 Python 代码生成可界面操作的游戏

---

## 质检验收指南

### 快速验收步骤

1. **运行测试**
   ```bash
   # macOS / Linux
   ./start.sh test
   
   # Windows
   start.bat test
   ```
   
2. **验收标准**
   - 85 个测试全部通过
   - 无错误输出
   - 退出码为 0

### 测试覆盖范围

| 测试模块 | 测试数量 | 覆盖内容 |
|---------|---------|---------|
| test_settings | 12 | 配置常量、枚举类型 |
| test_entities | 33 | 坦克、子弹、墙壁、道具、移动碰撞 |
| test_systems | 18 | 关卡、碰撞、计分系统 |
| test_ui | 10 | 按钮、面板、HUD组件 |
| test_integration | 12 | 完整游戏流程 |

### 功能验收清单

- [x] 玩家坦克移动（WASD/方向键）
- [x] 玩家射击（空格/J键）
- [x] 敌人AI巡逻和攻击
- [x] 碰撞检测（子弹、墙壁、坦克）
- [x] 5个关卡递进
- [x] 4种敌人类型
- [x] 5种道具效果
- [x] 最高分记录
- [x] 暂停/继续功能
- [x] 游戏说明页面
- [x] 游戏结束/胜利判定

---

## 游戏介绍

### 游戏特性

- 🎮 经典坦克大战玩法
- 🗺️ 5个精心设计的关卡
- 👾 4种不同类型的敌人
- ⭐ 5种道具增益效果
- 🏆 最高分记录系统
- 🎨 精美的像素风格界面
- ✨ 粒子特效和动画
- 📖 游戏说明帮助页面

### 操作说明

| 按键 | 功能 |
|-----|------|
| W / ↑ | 向上移动 |
| S / ↓ | 向下移动 |
| A / ← | 向左移动 |
| D / → | 向右移动 |
| 空格 / J | 发射子弹 |
| P / ESC | 暂停游戏 |
| R | 重新开始（游戏结束时） |

### 游戏元素

**地形类型：**
| 地形 | 特性 |
|-----|------|
| 🧱 砖墙 | 可被子弹摧毁 |
| 🔩 钢墙 | 不可摧毁 |
| 🌿 草地 | 可穿越，提供隐蔽 |
| 🌊 水域 | 坦克不可通过 |

**敌人类型：**
| 类型 | 速度 | 生命 | 分数 |
|-----|------|------|------|
| 普通坦克 | 慢 | 1 | 100 |
| ⚡ 快速坦克 | 快 | 1 | 200 |
| 🛡️ 重型坦克 | 慢 | 3 | 300 |
| 💎 装甲坦克 | 中 | 4 | 400 |

**道具效果：**
| 道具 | 效果 |
|-----|------|
| ⭐ 星星 | 升级火力 |
| 🚀 坦克 | 增加生命 |
| 💣 炸弹 | 清除所有敌人 |
| 🛡️ 护盾 | 10秒无敌 |
| ⏰ 时钟 | 冻结敌人8秒 |

---

## 项目结构

```
tank-battle/
├── src/
│   ├── main.py              # 程序入口
│   ├── game.py              # 游戏主类
│   ├── settings.py          # 配置常量
│   ├── states/              # 游戏状态
│   │   ├── menu_state.py    # 主菜单
│   │   ├── play_state.py    # 游戏进行
│   │   ├── pause_state.py   # 暂停
│   │   ├── help_state.py    # 游戏说明
│   │   └── gameover_state.py
│   ├── entities/            # 游戏实体
│   │   ├── tank.py          # 坦克基类
│   │   ├── player.py        # 玩家坦克
│   │   ├── enemy.py         # 敌方坦克
│   │   ├── bullet.py        # 子弹
│   │   ├── wall.py          # 墙壁
│   │   ├── base.py          # 基地
│   │   └── powerup.py       # 道具
│   ├── systems/             # 游戏系统
│   │   ├── collision.py     # 碰撞检测
│   │   ├── level.py         # 关卡管理
│   │   └── score.py         # 计分系统
│   ├── ui/                  # UI组件
│   │   ├── effects.py       # 视觉特效
│   │   ├── animated_background.py
│   │   ├── button.py
│   │   ├── panel.py
│   │   └── hud.py
│   └── utils/               # 工具类
│       ├── logger.py        # 日志系统
│       ├── font_manager.py  # 字体管理
│       └── audio.py         # 音频管理
├── tests/                   # 测试文件 (85个用例)
│   ├── test_settings.py
│   ├── test_entities.py
│   ├── test_systems.py
│   ├── test_ui.py
│   └── test_integration.py
├── assets/                  # 资源文件
│   └── fonts/
├── data/                    # 数据文件
│   ├── levels.json          # 关卡配置
│   └── highscore.json       # 最高分记录
├── logs/                    # 日志目录
├── run_tests.py             # 测试运行脚本
└── requirements.txt         # Python 依赖
```

---

## 技术架构

### 技术栈

- **语言**: Python 3.8+
- **游戏框架**: Pygame 2.5+
- **测试框架**: unittest
- **日志**: logging

### 架构设计

游戏采用清晰的分层架构：

```
States (状态层) → Systems (系统层) → Entities (实体层)
                         ↓
                    UI (界面层)
```

- **状态层**: 状态机模式管理游戏流程（菜单、游戏、暂停、帮助、结束）
- **系统层**: 碰撞检测、关卡管理、计分系统
- **实体层**: 坦克、子弹、墙壁、道具等游戏对象
- **界面层**: 按钮、面板、粒子特效、动画背景

### 设计模式

- **状态机模式**: 管理游戏状态切换
- **依赖注入**: 解耦实体层与系统层
- **工厂方法**: 创建碰撞检测器
- **Duck Typing**: 系统层不依赖具体实体类

### 日志系统

游戏运行时会在 `logs/` 目录生成日志文件，记录：
- 游戏启动/退出
- 关卡开始/完成
- 玩家死亡/重生
- 敌人击杀
- 道具收集
- 最高分更新

---

## License

MIT License

---

**label-02903**
