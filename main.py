"""轻量桌面任务待办管理器 - 程序入口"""
import sys
import os

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from app.database import init_db
from ui.styles import GLOBAL_STYLE
from ui.main_window import MainWindow
from ui.tray_icon import TrayIcon


def main():
    # 初始化数据库
    init_db()

    # 创建应用
    app = QApplication(sys.argv)
    app.setApplicationName("TaskToDoManager")
    app.setQuitOnLastWindowClosed(False)  # 关闭窗口不退出，保留托盘

    # 设置默认字体
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)

    # 应用全局样式
    app.setStyleSheet(GLOBAL_STYLE)

    # 创建主窗口
    window = MainWindow()

    # 创建系统托盘（传入主窗口引用）
    tray = TrayIcon(window)
    tray.show()
    window.set_tray(tray)

    # 显示主窗口
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
