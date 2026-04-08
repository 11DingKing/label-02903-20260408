"""字体管理器 - 支持中文显示"""
import pygame
import os


class FontManager:
    """字体管理器"""

    _instance = None
    _initialized = False

    # 项目根目录
    _PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    # 中文字体搜索路径
    FONT_PATHS = [
        # 项目内置字体（首选）
        os.path.join(_PROJECT_ROOT, 'assets', 'fonts', 'NotoSansSC-Regular.ttf'),
        # macOS 系统字体
        '/System/Library/Fonts/PingFang.ttc',
        '/System/Library/Fonts/STHeiti Light.ttc',
        '/Library/Fonts/Arial Unicode.ttf',
        # Linux 系统字体
        '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
        '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
        '/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf',
        # Windows 系统字体
        'C:/Windows/Fonts/msyh.ttc',
        'C:/Windows/Fonts/simhei.ttf',
    ]

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if FontManager._initialized:
            return

        self.chinese_font_path = None
        self._find_chinese_font()
        FontManager._initialized = True

    def _find_chinese_font(self):
        """查找可用的中文字体"""
        for path in self.FONT_PATHS:
            if os.path.exists(path):
                self.chinese_font_path = path
                return

        # 如果没找到，使用 pygame 默认字体
        self.chinese_font_path = None

    def get_font(self, size: int, bold: bool = False) -> pygame.font.Font:
        """获取字体"""
        try:
            if self.chinese_font_path:
                font = pygame.font.Font(self.chinese_font_path, size)
                font.set_bold(bold)
                return font
        except Exception:
            pass

        # 回退到默认字体
        return pygame.font.Font(None, size)

    def has_chinese_support(self) -> bool:
        """检查是否支持中文"""
        return self.chinese_font_path is not None


# 全局字体管理器
font_manager = FontManager()


def get_font(size: int, bold: bool = False) -> pygame.font.Font:
    """便捷函数 - 获取字体"""
    return font_manager.get_font(size, bold)
