"""主窗口"""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QComboBox, QPushButton, QLabel,
    QScrollArea, QFrame, QSizePolicy, QSpacerItem,
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QPoint, QObject, QEvent
from PyQt6.QtGui import QAction, QIcon, QMouseEvent

from app.task_manager import manager
from ui.styles import COLORS
from ui.task_card import TaskCard
from ui.task_edit_dialog import TaskEditDialog
from ui.task_detail_dialog import TaskDetailDialog


class MainWindow(QMainWindow):
    """主窗口"""

    task_updated = pyqtSignal()  # 任务变更信号

    def __init__(self):
        super().__init__()
        self.tray = None
        self._drag_pos = None  # 用于窗口拖拽
        self._init_ui()
        self._load_tasks()

    def set_tray(self, tray):
        self.tray = tray

    # ── UI 构建 ────────────────────────────────────────

    def _init_ui(self):
        self.setWindowTitle("小猫待办 · Task To-Do")
        self.setFixedSize(400, 620)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # 中心容器（带圆角背景）
        central = QWidget()
        central.setObjectName("centralWidget")
        central.setStyleSheet(f"""
            QWidget#centralWidget {{
                background-color: {COLORS["bg_warm"]};
                border-radius: 16px;
                border: 1px solid {COLORS["light_gray"]};
            }}
        """)
        self.setCentralWidget(central)

        # 安装事件过滤器以支持窗口拖拽
        central.installEventFilter(self)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 自定义标题栏
        layout.addWidget(self._create_title_bar())

        # 小猫装饰区域
        layout.addWidget(self._create_cat_banner())

        # 搜索与筛选栏
        layout.addWidget(self._create_search_bar())
        # 筛选标签栏
        layout.addWidget(self._create_filter_bar())

        # 任务列表
        layout.addWidget(self._create_task_list_area())

        # 底部状态栏
        layout.addWidget(self._create_status_bar())

    def _create_title_bar(self) -> QWidget:
        """创建自定义标题栏"""
        bar = QFrame()
        bar.setFixedHeight(44)
        bar.setStyleSheet(f"""
            QFrame {{
                background: transparent;
                border-top-left-radius: 16px;
                border-top-right-radius: 16px;
            }}
        """)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(16, 0, 8, 0)

        # 小猫图标 + 标题
        title_label = QLabel("🐱 小猫待办")
        title_label.setStyleSheet(f"""
            font-size: 15px;
            font-weight: bold;
            color: {COLORS["dark_gray"]};
            background: transparent;
        """)
        layout.addWidget(title_label)
        layout.addStretch()

        # 最小化按钮
        btn_min = QPushButton("─")
        btn_min.setFixedSize(32, 28)
        btn_min.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COLORS["text_secondary"]};
                font-size: 16px;
                border-radius: 6px;
                padding: 0;
            }}
            QPushButton:hover {{
                background: {COLORS["light_gray"]};
            }}
        """)
        btn_min.clicked.connect(self.hide)
        layout.addWidget(btn_min)

        # 关闭按钮（最小化到托盘）
        btn_close = QPushButton("✕")
        btn_close.setFixedSize(32, 28)
        btn_close.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {COLORS["text_secondary"]};
                font-size: 16px;
                border-radius: 6px;
                padding: 0;
            }}
            QPushButton:hover {{
                background: {COLORS["accent_pink"]};
                color: white;
            }}
        """)
        btn_close.clicked.connect(self.hide)
        layout.addWidget(btn_close)

        return bar

    def _create_cat_banner(self) -> QWidget:
        """创建小猫装饰横幅"""
        from ui.cat_mascot import CatMascot

        banner = QWidget()
        banner.setFixedHeight(36)
        banner.setStyleSheet("background: transparent;")

        layout = QHBoxLayout(banner)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(8)

        # 问候语
        from datetime import datetime
        hour = datetime.now().hour
        if hour < 6:
            greeting = "🌙 夜深了"
        elif hour < 9:
            greeting = "🌅 早上好"
        elif hour < 12:
            greeting = "☀️ 上午好"
        elif hour < 14:
            greeting = "🌤 中午好"
        elif hour < 18:
            greeting = "🌻 下午好"
        else:
            greeting = "🌆 晚上好"

        greet_label = QLabel(f"{greeting}，今天也要加油哦~")
        greet_label.setStyleSheet(f"font-size: 12px; color: {COLORS['text_secondary']}; background: transparent;")
        layout.addWidget(greet_label)
        layout.addStretch()

        # 小猫图标
        cat = CatMascot(size=32)
        layout.addWidget(cat)

        return banner

    def _create_search_bar(self) -> QWidget:
        """创建搜索与筛选栏"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(container)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(8)

        # 搜索框
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 搜索任务...")
        self.search_input.setFixedHeight(36)
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLORS["white"]};
                border: 1.5px solid {COLORS["mid_gray"]};
                border-radius: 10px;
                padding: 6px 12px;
                font-size: 13px;
            }}
            QLineEdit:focus {{
                border-color: {COLORS["primary_blue"]};
            }}
        """)
        self.search_input.textChanged.connect(self._on_search)
        layout.addWidget(self.search_input)

        # 分类筛选
        self.category_filter = QComboBox()
        self.category_filter.addItems(["全部", "工作", "生活"])
        self.category_filter.setFixedHeight(36)
        self.category_filter.setStyleSheet(f"""
            QComboBox {{
                background-color: {COLORS["white"]};
                border: 1.5px solid {COLORS["mid_gray"]};
                border-radius: 10px;
                padding: 6px 10px;
                font-size: 13px;
                min-width: 70px;
            }}
            QComboBox:hover {{ border-color: {COLORS["primary_blue"]}; }}
            QComboBox::drop-down {{ border: none; width: 20px; }}
            QComboBox QAbstractItemView {{
                background: {COLORS["white"]};
                border: 1px solid {COLORS["mid_gray"]};
                border-radius: 8px;
                selection-background-color: {COLORS["primary_blue"]};
            }}
        """)
        self.category_filter.currentTextChanged.connect(self._on_filter)
        layout.addWidget(self.category_filter)

        return container

    def _create_filter_bar(self) -> QWidget:
        """创建时间/状态筛选标签栏"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(container)
        layout.setContentsMargins(12, 0, 12, 6)
        layout.setSpacing(6)

        self.filter_buttons = []
        self._active_date_filter = "all"

        filters = [
            ("all", "全部"),
            ("this_week", "📅 本周"),
            ("this_month", "📆 本月"),
            ("completed", "✅ 已完成"),
            ("active", "📋 未完成"),
        ]

        for key, label in filters:
            btn = QPushButton(label)
            btn.setFixedHeight(28)
            btn.setCheckable(True)
            btn.setProperty("filter_key", key)
            is_active = (key == "all")
            btn.setChecked(is_active)
            btn.setStyleSheet(self._filter_btn_style(is_active))
            btn.clicked.connect(lambda checked, k=key, b=btn: self._on_filter_clicked(k, b))
            self.filter_buttons.append(btn)
            layout.addWidget(btn)

        layout.addStretch()
        return container

    def _create_task_list_area(self) -> QWidget:
        """创建任务列表区域"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(8, 0, 8, 0)
        layout.setSpacing(0)

        # 滚动区域
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setStyleSheet("background: transparent;")

        # 任务列表容器
        self.task_list_widget = QWidget()
        self.task_list_widget.setStyleSheet("background: transparent;")
        self.task_list_layout = QVBoxLayout(self.task_list_widget)
        self.task_list_layout.setContentsMargins(4, 4, 4, 4)
        self.task_list_layout.setSpacing(8)
        self.task_list_layout.addStretch()

        self.scroll_area.setWidget(self.task_list_widget)
        layout.addWidget(self.scroll_area)

        return container

    def _create_status_bar(self) -> QWidget:
        """创建底部状态栏"""
        bar = QFrame()
        bar.setFixedHeight(48)
        bar.setStyleSheet(f"""
            QFrame {{
                background: transparent;
                border-top: 1px solid {COLORS["light_gray"]};
                border-bottom-left-radius: 16px;
                border-bottom-right-radius: 16px;
            }}
        """)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(16, 0, 16, 0)

        # 统计标签
        self.status_label = QLabel("共 0 个任务")
        self.status_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px; background: transparent;")
        layout.addWidget(self.status_label)
        layout.addStretch()

        # 新建任务按钮
        btn_add = QPushButton("+ 新建任务")
        btn_add.setFixedHeight(34)
        btn_add.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS["primary_blue"]};
                color: {COLORS["dark_gray"]};
                border: none;
                border-radius: 10px;
                padding: 6px 16px;
                font-size: 13px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background-color: #95CCDE; }}
            QPushButton:pressed {{ background-color: #82C0D4; }}
        """)
        btn_add.clicked.connect(self._on_add_task)
        layout.addWidget(btn_add)

        return bar

    # ── 数据加载 ────────────────────────────────────────

    def _load_tasks(self, keyword: str = "", category: str = "all"):
        """加载并渲染任务列表（供外部直接调用）"""
        # 重置筛选
        self._active_date_filter = "all"
        for btn in self.filter_buttons:
            key = btn.property("filter_key")
            btn.setStyleSheet(self._filter_btn_style(key == "all"))
        self._load_filtered_tasks()

    def _render_tasks(self, tasks):
        """渲染任务卡片到列表"""
        # 清空旧卡片
        for i in reversed(range(self.task_list_layout.count())):
            item = self.task_list_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
            elif item.spacerItem():
                self.task_list_layout.removeItem(item)

        # 渲染卡片
        for task in tasks:
            card = TaskCard(task)
            card.clicked.connect(self._on_task_clicked)
            card.status_changed.connect(self._on_task_status_changed)
            card.edit_requested.connect(self._on_task_edit)
            card.delete_requested.connect(self._on_task_delete)
            card.refresh_requested.connect(lambda: self._load_filtered_tasks())
            self.task_list_layout.addWidget(card)

        self.task_list_layout.addStretch()

        # 更新统计
        counts = manager.get_task_counts()
        self.status_label.setText(f"共 {counts['total']} 个任务 · 进行中 {counts['active']}")

    # ── 事件处理 ────────────────────────────────────────

    def _on_search(self, text: str):
        self._load_filtered_tasks()

    def _on_filter(self, text: str):
        self._load_filtered_tasks()

    def _filter_btn_style(self, active: bool) -> str:
        """筛选按钮样式"""
        if active:
            return f"""
                QPushButton {{
                    background: {COLORS["primary_blue"]};
                    color: {COLORS["dark_gray"]};
                    border: none;
                    border-radius: 14px;
                    padding: 4px 12px;
                    font-size: 12px;
                    font-weight: bold;
                }}
            """
        else:
            return f"""
                QPushButton {{
                    background: {COLORS["light_gray"]};
                    color: {COLORS["text_secondary"]};
                    border: none;
                    border-radius: 14px;
                    padding: 4px 12px;
                    font-size: 12px;
                }}
                QPushButton:hover {{
                    background: #E4E4E4;
                    color: {COLORS["dark_gray"]};
                }}
            """

    def _on_filter_clicked(self, key: str, clicked_btn):
        """筛选标签点击"""
        # 更新按钮样式
        for btn in self.filter_buttons:
            btn.setStyleSheet(self._filter_btn_style(btn.property("filter_key") == key))
        # 加载任务
        self._active_date_filter = key
        self._load_filtered_tasks()

    def _load_filtered_tasks(self):
        """根据当前所有筛选条件加载任务"""
        keyword = self.search_input.text()
        category = self.category_filter.currentText()
        cat_map = {"全部": "all", "工作": "work", "生活": "life"}
        date_range = self._active_date_filter

        if date_range in ("completed", "active"):
            tasks = manager.get_all_tasks(
                category_filter=cat_map.get(category, "all"),
                status_filter=date_range,
            )
        elif keyword:
            tasks = manager.search_tasks(keyword)
            # 再手动过滤分类和时间
            if cat_map.get(category, "all") != "all":
                tasks = [t for t in tasks if t.category == cat_map[category]]
            if date_range == "this_week":
                from datetime import datetime, timedelta
                now = datetime.now()
                monday = now - timedelta(days=now.weekday())
                monday = monday.replace(hour=0, minute=0, second=0)
                sunday = monday + timedelta(days=6, hours=23, minutes=59, seconds=59)
                tasks = [t for t in tasks if t.due_date and monday.isoformat() <= t.due_date <= sunday.isoformat()]
            elif date_range == "this_month":
                from datetime import datetime, timedelta
                now = datetime.now()
                first = now.replace(day=1, hour=0, minute=0, second=0)
                if now.month == 12:
                    last = now.replace(year=now.year+1, month=1, day=1) - timedelta(seconds=1)
                else:
                    last = now.replace(month=now.month+1, day=1) - timedelta(seconds=1)
                tasks = [t for t in tasks if t.due_date and first.isoformat() <= t.due_date <= last.isoformat()]
        else:
            tasks = manager.get_all_tasks(
                category_filter=cat_map.get(category, "all"),
                date_range=date_range,
            )

        self._render_tasks(tasks)

    def _on_add_task(self):
        dialog = TaskEditDialog(self)
        if dialog.exec() == TaskEditDialog.DialogCode.Accepted:
            self._load_filtered_tasks()

    def _on_task_clicked(self, task_id: int):
        dialog = TaskDetailDialog(task_id, self)
        dialog.edit_requested.connect(self._on_detail_edit_requested)
        if dialog.exec() == TaskDetailDialog.DialogCode.Accepted:
            self._load_filtered_tasks()

    def _on_detail_edit_requested(self, task_id: int):
        """从详情页触发的编辑请求"""
        task = manager.get_task_by_id(task_id)
        if task:
            dialog = TaskEditDialog(self, task=task)
            if dialog.exec() == TaskEditDialog.DialogCode.Accepted:
                self._load_filtered_tasks()
                # 重新打开详情页
                detail_dialog = TaskDetailDialog(task_id, self)
                detail_dialog.edit_requested.connect(self._on_detail_edit_requested)
                detail_dialog.exec()
                self._load_filtered_tasks()

    def _on_task_status_changed(self, task_id: int, completed: bool):
        if completed:
            # 检查是否为周期任务
            task = manager.get_task_by_id(task_id)
            if task and task.recurrence:
                manager.complete_recurring_task(task_id)
            else:
                manager.update_task(task_id, status="completed")
        else:
            manager.update_task(task_id, status="pending")
        self._load_filtered_tasks()

    def _on_task_edit(self, task_id: int):
        task = manager.get_task_by_id(task_id)
        if task:
            dialog = TaskEditDialog(self, task=task)
            if dialog.exec() == TaskEditDialog.DialogCode.Accepted:
                self._load_filtered_tasks()

    def _on_task_delete(self, task_id: int):
        """删除任务（含确认对话框）"""
        from PyQt6.QtWidgets import QMessageBox
        task = manager.get_task_by_id(task_id)
        if task is None:
            return
        reply = QMessageBox.question(
            self,
            "删除任务",
            f"确定要删除任务「{task.title}」吗？\n此操作不可恢复。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            manager.delete_task(task_id)
            self._load_filtered_tasks()

    # ── 窗口拖拽（通过事件过滤器实现）──────────────────

    def _is_click_on_button(self, pos) -> bool:
        """检查点击位置是否在 QPushButton 上"""
        widget = self.centralWidget().childAt(pos)
        while widget is not None:
            if isinstance(widget, QPushButton):
                return True
            widget = widget.parentWidget()
        return False

    def eventFilter(self, obj: QObject, event: QEvent):
        """事件过滤器：捕获标题栏区域的鼠标拖拽（不拦截按钮点击）"""
        if event.type() == QEvent.Type.MouseButtonPress:
            e = event
            if e.button() == Qt.MouseButton.LeftButton and e.position().y() <= 80:
                # 不拦截标题栏按钮（最小化/关闭）的点击
                if self._is_click_on_button(e.position().toPoint()):
                    return super().eventFilter(obj, event)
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
