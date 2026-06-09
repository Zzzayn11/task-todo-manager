"""任务详情弹窗（含时间线日志）"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QTextEdit, QComboBox, QPushButton, QFrame, QWidget,
    QScrollArea, QSizePolicy,
)
from PyQt6.QtCore import Qt, QEvent, QObject, pyqtSignal
from PyQt6.QtGui import QMouseEvent

from app.task_manager import manager
from app.models import Task
from ui.styles import COLORS
from ui.timeline_widget import TimelineWidget, LOG_TYPE_INFO


class TaskDetailDialog(QDialog):
    """任务详情对话框"""

    edit_requested = pyqtSignal(int)  # 编辑请求 → task_id

    def __init__(self, task_id: int, parent=None):
        super().__init__(parent)
        self.task_id = task_id
        self.task = manager.get_task_by_id(task_id)
        self.logs = manager.get_timeline_logs(task_id)
        self._drag_pos = None
        self._init_ui()

    def _init_ui(self):
        if not self.task:
            self.reject()
            return

        self.setWindowTitle(f"任务详情 - {self.task.title}")
        self.setFixedSize(420, 580)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setModal(True)

        # 外容器
        outer = QFrame()
        outer.setObjectName("dialogBg")
        outer.setStyleSheet(f"""
            QFrame#dialogBg {{
                background-color: {COLORS["white"]};
                border-radius: 16px;
                border: 1px solid {COLORS["light_gray"]};
            }}
        """)
        outer_layout = QVBoxLayout(outer)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        # 标题栏
        title_bar = QFrame()
        title_bar.setFixedHeight(48)
        title_bar.setStyleSheet("background: transparent; border-top-left-radius: 16px; border-top-right-radius: 16px;")
        tb_layout = QHBoxLayout(title_bar)
        tb_layout.setContentsMargins(18, 0, 8, 0)

        tb_title = QLabel("📋 任务详情")
        tb_title.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {COLORS['dark_gray']}; background: transparent;")
        tb_layout.addWidget(tb_title)
        tb_layout.addStretch()

        btn_close = QPushButton("✕")
        btn_close.setFixedSize(32, 28)
        btn_close.setStyleSheet(f"""
            QPushButton {{
                background: {COLORS['light_gray']};
                color: {COLORS['dark_gray']};
                font-size: 15px;
                font-weight: bold;
                border-radius: 14px;
            }}
            QPushButton:hover {{
                background: {COLORS['accent_pink']};
                color: white;
            }}
        """)
        btn_close.clicked.connect(self.accept)
        tb_layout.addWidget(btn_close)

        outer_layout.addWidget(title_bar)

        # 分隔线
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background: {COLORS['light_gray']};")
        outer_layout.addWidget(sep)

        # 可滚动内容区
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        content_widget = QWidget()
        content_widget.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(18, 14, 18, 14)
        content_layout.setSpacing(10)

        # ── 任务信息面板 ──
        info_panel = self._create_info_panel()
        content_layout.addWidget(info_panel)

        # ── 时间线日志区域（仅复杂任务） ──
        if self.task.is_complex:
            timeline_section = self._create_timeline_section()
            content_layout.addWidget(timeline_section)

        scroll.setWidget(content_widget)
        outer_layout.addWidget(scroll)

        # 最终布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(outer)

        # 安装事件过滤器以支持对话框拖拽
        self.installEventFilter(self)

    def _create_info_panel(self) -> QFrame:
        """创建任务信息面板"""
        panel = QFrame()
        panel.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS["bg_warm"]};
                border-radius: 12px;
                border: 1px solid {COLORS["light_gray"]};
            }}
        """)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)

        # 标题
        title = QLabel(self.task.title)
        title.setWordWrap(True)
        title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['dark_gray']}; background: transparent;")
        layout.addWidget(title)

        # 信息行
        rows = [
            ("📂 分类", "工作" if self.task.category == "work" else "生活"),
            ("⭐ 优先级", {"high": "高", "medium": "中", "low": "低"}.get(self.task.priority, "中")),
            ("📅 截止", self.task.due_date[:10] if self.task.due_date else "未设置"),
            ("⏰ 提醒", self.task.reminder_time[:16] if self.task.reminder_enabled else "未启用"),
            ("🕐 创建", self.task.created_at),
            ("✅ 状态", {"pending": "待办", "in_progress": "进行中", "completed": "已完成"}.get(self.task.status, "待办")),
        ]
        if self.task.recurrence:
            recur_label = {"daily": "每天", "weekly": "每周", "monthly": "每月"}.get(self.task.recurrence, "")
            rows.append(("🔄 重复", recur_label))
        if self.task.completed_at:
            rows.append(("🏁 完成", self.task.completed_at))

        for label_text, value_text in rows:
            row = QHBoxLayout()
            row.setSpacing(6)
            lbl = QLabel(label_text)
            lbl.setFixedWidth(65)
            lbl.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']}; background: transparent;")
            row.addWidget(lbl)
            val = QLabel(value_text)
            val.setStyleSheet(f"font-size: 12px; color: {COLORS['dark_gray']}; background: transparent;")
            row.addWidget(val)
            row.addStretch()
            layout.addLayout(row)

        # 编辑按钮
        btn_edit = QPushButton("✏️ 编辑任务")
        btn_edit.setFixedHeight(34)
        btn_edit.setStyleSheet(f"""
            QPushButton {{
                background: {COLORS["primary_blue"]};
                color: {COLORS["dark_gray"]};
                border-radius: 10px;
                font-size: 13px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background: #95CCDE; }}
        """)
        btn_edit.clicked.connect(lambda: self.edit_requested.emit(self.task_id))
        layout.addWidget(btn_edit)

        # 备注
        if self.task.notes:
            notes_label = QLabel(f"💬 备注：{self.task.notes}")
            notes_label.setWordWrap(True)
            notes_label.setStyleSheet(f"font-size: 12px; color: {COLORS['dark_gray']}; background: transparent; padding-top: 4px;")
            layout.addWidget(notes_label)

        return panel

    def _create_timeline_section(self) -> QWidget:
        """创建时间线日志区域"""
        section = QWidget()
        section.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(section)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(8)

        # 标题
        header = QLabel("📋 过程时间线")
        header.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {COLORS['dark_gray']}; background: transparent;")
        layout.addWidget(header)

        # 时间线组件
        timeline = TimelineWidget(self.logs)
        layout.addWidget(timeline)

        # ── 添加新日志 ──
        add_section = QFrame()
        add_section.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS["bg_warm"]};
                border-radius: 10px;
                border: 1px solid {COLORS["light_gray"]};
            }}
        """)
        add_layout = QVBoxLayout(add_section)
        add_layout.setContentsMargins(10, 10, 10, 10)
        add_layout.setSpacing(6)

        add_label = QLabel("添加过程记录")
        add_label.setStyleSheet(f"font-size: 12px; font-weight: bold; color: {COLORS['dark_gray']}; background: transparent;")
        add_layout.addWidget(add_label)

        # 日志内容输入
        self.log_input = QTextEdit()
        self.log_input.setPlaceholderText("记录进展、问题或思考...")
        self.log_input.setFixedHeight(56)
        self.log_input.setStyleSheet(f"""
            QTextEdit {{
                background: {COLORS["white"]};
                border: 1px solid {COLORS["mid_gray"]};
                border-radius: 8px;
                padding: 6px 10px;
                font-size: 12px;
            }}
            QTextEdit:focus {{ border-color: {COLORS["primary_blue"]}; }}
        """)
        add_layout.addWidget(self.log_input)

        # 类型选择 + 提交按钮
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(8)

        self.log_type_combo = QComboBox()
        for log_type, info in LOG_TYPE_INFO.items():
            self.log_type_combo.addItem(f"{info['icon']} {info['label']}", log_type)
        self.log_type_combo.setFixedHeight(32)
        self.log_type_combo.setStyleSheet(f"""
            QComboBox {{
                background: {COLORS["white"]};
                border: 1px solid {COLORS["mid_gray"]};
                border-radius: 8px;
                padding: 4px 10px;
                font-size: 12px;
            }}
            QComboBox::drop-down {{ border: none; }}
        """)
        bottom_row.addWidget(self.log_type_combo)

        btn_submit = QPushButton("发送")
        btn_submit.setFixedSize(64, 32)
        btn_submit.setStyleSheet(f"""
            QPushButton {{
                background: {COLORS["primary_blue"]};
                color: white;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background: #95CCDE; }}
        """)
        btn_submit.clicked.connect(self._add_log)
        bottom_row.addWidget(btn_submit)

        add_layout.addLayout(bottom_row)
        layout.addWidget(add_section)

        return section

    def _add_log(self):
        """添加时间线日志"""
        content = self.log_input.toPlainText().strip()
        if not content:
            return

        log_type = self.log_type_combo.currentData()
        manager.add_timeline_log(self.task_id, content, log_type)

        # 刷新时间线
        self.log_input.clear()
        self.logs = manager.get_timeline_logs(self.task_id)

        # 重新构建对话框（简单的刷新方式）
        self.accept()
        dialog = TaskDetailDialog(self.task_id, self.parent())
        dialog.exec()

    def eventFilter(self, obj: QObject, event: QEvent):
        """事件过滤器：标题栏拖拽"""
        if event.type() == QEvent.Type.MouseButtonPress:
            e = event
            if e.button() == Qt.MouseButton.LeftButton and e.position().y() <= 48:
                self._drag_pos = e.globalPosition().toPoint()
                return True
        elif event.type() == QEvent.Type.MouseMove:
            e = event
            if self._drag_pos is not None and e.buttons() == Qt.MouseButton.LeftButton:
                delta = e.globalPosition().toPoint() - self._drag_pos
                self.move(self.x() + delta.x(), self.y() + delta.y())
                self._drag_pos = e.globalPosition().toPoint()
                return True
        elif event.type() == QEvent.Type.MouseButtonRelease:
            self._drag_pos = None
        return super().eventFilter(obj, event)
