"""系统托盘管理"""
from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QAction, QPixmap, QPainter, QColor, QFont
from PyQt6.QtCore import QRect

from app.task_manager import manager
from ui.task_edit_dialog import TaskEditDialog
from ui.reminder_worker import ReminderWorker


class TrayIcon(QSystemTrayIcon):
    """系统托盘图标"""

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window

        # 使用 emoji 作为临时图标
        self.setIcon(self._create_icon())
        self.setToolTip("小猫待办 · Task To-Do")

        # 创建右键菜单
        self._create_menu()

        # 单击/双击事件
        self.activated.connect(self._on_activated)

        # 启动提醒检查后台线程
        self._reminder_worker = ReminderWorker(manager, interval_ms=30000)
        self._reminder_worker.reminder_triggered.connect(self._on_reminder)
        self._reminder_worker.start()

    def _create_icon(self):
        """创建临时图标（emoji小猫）"""
        pixmap = QPixmap(64, 64)
        pixmap.fill(QColor(0, 0, 0, 0))

        painter = QPainter(pixmap)
        font = QFont("Segoe UI Emoji", 40)
        painter.setFont(font)
        painter.drawText(QRect(0, 0, 64, 64), 0x84, "🐱")
        painter.end()

        return QIcon(pixmap)

    def _create_menu(self):
        self._tray_menu = QMenu()

        self._action_show = QAction("🐱 显示主窗口", self._tray_menu)
        self._action_show.triggered.connect(self._show_window)
        self._tray_menu.addAction(self._action_show)

        self._action_add = QAction("📝 快速创建任务", self._tray_menu)
        self._action_add.triggered.connect(self._quick_add_task)
        self._tray_menu.addAction(self._action_add)

        self._tray_menu.addSeparator()

        self._action_exit = QAction("🚪 退出程序", self._tray_menu)
        self._action_exit.triggered.connect(self._exit_app)
        self._tray_menu.addAction(self._action_exit)

        self.setContextMenu(self._tray_menu)

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._show_window()

    def _show_window(self):
        """显示主窗口"""
        self.main_window.show()
        self.main_window.raise_()
        self.main_window.activateWindow()

    def _quick_add_task(self):
        dialog = TaskEditDialog(self.main_window)
        if dialog.exec() == TaskEditDialog.DialogCode.Accepted:
            self.main_window._load_filtered_tasks()
            self._show_window()

    def _exit_app(self):
        """退出程序（含确认对话框）"""
        from PyQt6.QtWidgets import QApplication, QMessageBox
        reply = QMessageBox.question(
            None,
            "退出小猫待办",
            "确定要退出小猫待办吗？\n任务数据会自动保存。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._reminder_worker.stop()
            self.hide()
            QApplication.instance().quit()

    def _on_reminder(self, task_id: int, task_title: str):
        """提醒触发回调"""
        self.showMessage(
            "⏰ 任务提醒",
            f"「{task_title}」已到提醒时间！",
            QSystemTrayIcon.MessageIcon.Information,
            5000,
        )
