#!/usr/bin/env python3
"""
坦克大战 - Tank Battle
一个使用 Pygame 开发的经典坦克大战游戏

操作说明:
- WASD / 方向键: 移动坦克
- 空格 / J: 发射子弹
- P / ESC: 暂停游戏
- R: 重新开始（游戏结束时）

作者: Tank Battle Team
版本: 1.0.0
"""

import sys
import os

# 确保可以导入 src 模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.game import Game


def main():
    """程序入口"""
    print("=" * 50)
    print("       坦克大战 - Tank Battle")
    print("=" * 50)
    print("\n操作说明:")
    print("  WASD / 方向键 - 移动坦克")
    print("  空格 / J      - 发射子弹")
    print("  P / ESC       - 暂停游戏")
    print("  R             - 重新开始")
    print("\n" + "=" * 50)
    print("游戏启动中...\n")
    
    # 创建并运行游戏
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
