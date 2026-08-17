# -*- coding: utf-8 -*-
"""
零件加工记录提取工具 — 程序入口。
运行：python main.py
"""

import sys
import os

# 把项目根目录加入 sys.path（兼容直接运行和打包后运行）
if getattr(sys, '_MEIPASS', None):
    # PyInstaller 打包环境
    sys.path.insert(0, sys._MEIPASS)
else:
    # 开发环境
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    from gui.app_window import AppWindow
    app = AppWindow()
    app.run()


if __name__ == "__main__":
    main()
