"""任务卡片组件"""
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel, QCheckBox, QPushButton, QMenu
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QAction, QFont

from app.models import Task
from ui.styles import COLORS


class TaskCard(QFrame):
    """任务卡片"""

    clicked = pyqtSignal(int)              # 点击卡片 → task_id
    status_changed = pyqtSignal(int, bool) # 状态变更 → task_id, completed
    edit_requested = pyqtSignal(int)       # 编辑请求 → task_id
    delete_requested = pyqtSignal(int)     # 删除请求 → task_id
    refresh_requested = pyqtSignal()       # 刷新请求（切换复杂模式等）

    def __init__(self, task: Task):
        super().__init__()
        self.task = task
        self._init_ui()

    def _init_ui(self):
        self.setFixedHeight(72)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet(self._card_style())

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(10)

        # 左侧：完成复选框
        self.checkbox = QCheckBox()
        self.checkbox.setChecked(self.task.status == "completed")
        self.checkbox.setStyleSheet("background: transparent;")
        self.checkbox.toggled.connect(lambda checked: self.status_changed.emit(self.task.id, checked))
        self.checkbox.toggled.connect(lambda: self.setStyleSheet(self._card_style()))
        layout.addWidget(self.checkbox)

        # 中间：任务信息
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)

        # 标题行
        title_row = QHBoxLayout()
        title_row.setSpacing(6)

        title_label = QLabel(self.task.title)
        title_label.setStyleSheet(f"""
            font-size: 14px;
            font-weight: bold;
            color: {COLORS["dark_gray"]};
            background: transparent;
        """)
        if self.task.status == "completed":
            title_label.setStyleSheet(f"""
                font-size: 14px;
                color: {COLORS["completed_text"]};
                background: transparent;
                text-decoration: line-through;
            """)
        title_row.addWidget(title_label)

        # 分类标签
        cat_color = COLORS["cat_work"] if self.task.category == "work" else COLORS["cat_life"]
        cat_text = "工作" if self.task.category == "work" else "生活"
        cat_label = QLabel(cat_text)
        cat_label.setFixedHeight(20)
        cat_label.setStyleSheet(f"""
            background-color: {cat_color};
            color: {COLORS["dark_gray"]};
            border-radius: 6px;
            padding: 2px 8px;
            font-size: 11px;
            font-weight: bold;
        """)
        title_row.addWidget(cat_label)
        title_row.addStretch()

        info_layout.addLayout(title_row)

        # 详情行
        detail_row = QHBoxLayout()
        detail_row.setSpacing(8)

        # 优先级
        prio_map = {"high": ("🔴 高", COLORS["priority_high"]), "medium": ("🟡 中", COLORS["priority_medium"]), "low": ("🟢 低", COLORS["priority_low"])}
        prio_text, _ = prio_map.get(self.task.priority, ("中", COLORS["priority_medium"]))
        prio_label = QLabel(prio_text)
        prio_label.setStyleSheet(f"font-size: 11px; color: {COLORS['text_secondary']}; background: transparent;")
        detail_row.addWidget(prio_label)

        # 截止日期
        if self.task.due_date:
            due_label = QLabel(f"📅 {self.task.due_date[:10]}")
            due_label.setStyleSheet(f"font-size: 11px; color: {COLORS['text_secondary']}; background: transparent;")
            detail_row.addWidget(due_label)

        # 周期任务标记
        recur_map = {"daily": "🔄 每天", "weekly": "🔄 每周", "monthly": "🔄 每月"}
        if self.task.recurrence in recur_map:
            recur_label = QLabel(recur_map[self.task.recurrence])
            recur_label.setStyleSheet(f"font-size: 11px; color: {COLORS['accent_orange']}; background: transparent;")
            detail_row.addWidget(recur_label)

        # 复杂任务标记
        if self.task.is_complex:
            complex_label = QLabel("📋 详细")
            complex_label.setStyleSheet(f"font-size: 11px; color: {COLORS['primary_blue']}; background: transparent;")
            detail_row.addWidget(complex_label)

        detail_row.addStretch()
        info_layout.addLayout(detail_row)

        layout.addLayout(info_layout)

        # 右侧：详情箭头
        arrow = QLabel("›")
        arrow.setStyleSheet(f"font-size: 20px; color: {COLORS['mid_gray']}; background: transparent;")
        layout.addWidget(arrow)

    def _card_style(self) -> str:
        """根据完成状态返回卡片样式"""
        if self.task.status == "completed":
            bg = COLORS["completed_bg"]
            border = COLORS["light_gray"]
        else:
            bg = COLORS["bg_card"]
            border = COLORS["light_gray"]

        return f"""
            QFrame {{
                background-color: {bg};
                border: 1px solid {border};
                border-radius: 12px;
            }}
            QFrame:hover {{
                background-color: {COLORS["bg_card_hover"]};
            }}
        """

    def mousePressEvent(self, event):
        """点击卡片打开详情"""
        if event.button() == Qt.MouseButton.LeftButton:
            # 不要点到复选框时也触发
            if not self.checkbox.geometry().contains(event.pos()):
                self.clicked.emit(self.task.id)
        elif event.button() == Qt.MouseButton.RightButton:
            self._show_context_menu(event.globalPosition().toPoint())
        super().mousePressEvent(event)

    def _show_context_menu(self, pos):
        """右键菜单"""
        menu = QMenu()
        menu.setStyleSheet(f"""
            QMenu {{
                background: {COLORS["white"]};
                border: 1px solid {COLORS["light_gray"]};
                border-radius: 8px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 8px 24px;
                border-radius: 6px;
            }}
            QMenu::item:selected {{
                background: {COLORS["primary_blue"]};
            }}
        """)

        edit_action = QAction("✏️ 编辑任务")
        edit_action.triggered.connect(lambda: self.edit_requested.emit(self.task.id))
        menu.addAction(edit_action)

        # 切换复杂模式
        complex_text = "📋 关闭详细模式" if self.task.is_complex else "📋 开启详细模式"
        complex_action = QAction(complex_text)
        complex_action.triggered.connect(self._toggle_complex)
        menu.addAction(complex_action)

        menu.addSeparator()

        delete_action = QAction("🗑️ 删除任务")
        delete_action.triggered.connect(lambda: self.delete_requested.emit(self.task.id))
        menu.addAction(delete_action)

        menu.exec(pos)

    def _toggle_complex(self):
        """切换复杂任务模式"""
        from app.task_manager import manager
        manager.update_task(self.task.id, is_complex=not self.task.is_complex)
        self.task.is_complex = not self.task.is_complex
        self.refresh_requested.emit()
