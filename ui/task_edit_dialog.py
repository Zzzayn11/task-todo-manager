"""任务创建/编辑弹窗"""
from datetime import datetime

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QTextEdit, QComboBox, QCheckBox,
    QPushButton, QDateEdit, QSpinBox, QGroupBox, QFrame, QWidget,
)
from PyQt6.QtCore import Qt, QDate, QEvent, QObject
from PyQt6.QtGui import QMouseEvent

from app.models import Task
from app.task_manager import manager
from ui.styles import COLORS


class TaskEditDialog(QDialog):
    """任务创建/编辑对话框"""

    def __init__(self, parent=None, task: Task = None):
        super().__init__(parent)
        self.task = task
        self.is_edit = task is not None
        self._drag_pos = None
        self._init_ui()

        if self.task:
            self._load_task_data()

    def _init_ui(self):
        title_text = "编辑任务" if self.is_edit else "新建任务"
        self.setWindowTitle(title_text)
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
        tb_layout.setContentsMargins(20, 0, 8, 0)

        tb_title = QLabel(title_text)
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
        btn_close.clicked.connect(self.reject)
        tb_layout.addWidget(btn_close)

        outer_layout.addWidget(title_bar)

        # 分隔线
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background: {COLORS['light_gray']};")
        outer_layout.addWidget(sep)

        # 内容区域
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 16, 20, 16)
        content_layout.setSpacing(12)

        # 任务名称
        content_layout.addWidget(self._field_label("任务名称"))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("输入任务名称...")
        self.title_input.setFixedHeight(38)
        content_layout.addWidget(self.title_input)

        # 分类 + 优先级（同一行）
        row1 = QHBoxLayout()
        row1.setSpacing(12)
        left1 = QVBoxLayout()
        left1.setSpacing(4)
        left1.addWidget(self._field_label("分类"))
        self.category_combo = QComboBox()
        self.category_combo.addItems(["工作", "生活"])
        self.category_combo.setFixedHeight(36)
        left1.addWidget(self.category_combo)
        row1.addLayout(left1)

        right1 = QVBoxLayout()
        right1.setSpacing(4)
        right1.addWidget(self._field_label("优先级"))
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["🔴 高", "🟡 中", "🟢 低"])
        self.priority_combo.setFixedHeight(36)
        right1.addWidget(self.priority_combo)
        row1.addLayout(right1)
        content_layout.addLayout(row1)

        # 截止日期 + 提醒时间
        row2 = QHBoxLayout()
        row2.setSpacing(12)
        left2 = QVBoxLayout()
        left2.setSpacing(4)
        left2.addWidget(self._field_label("截止日期"))
        self.due_date_edit = QDateEdit()
        self.due_date_edit.setCalendarPopup(True)
        self.due_date_edit.setMinimumDate(QDate(2000, 1, 1))
        self.due_date_edit.setDate(self.due_date_edit.minimumDate())
        self.due_date_edit.setFixedHeight(36)
        self.due_date_edit.setSpecialValueText("——")
        left2.addWidget(self.due_date_edit)
        row2.addLayout(left2)

        right2 = QVBoxLayout()
        right2.setSpacing(4)
        self.reminder_field_label = self._field_label("提醒时间：暂不提醒")
        right2.addWidget(self.reminder_field_label)

        # 时间选择容器（时 · 分 滑动选择）
        self.reminder_time_widget = QWidget()
        self.reminder_time_widget.setVisible(False)
        time_layout = QHBoxLayout(self.reminder_time_widget)
        time_layout.setContentsMargins(0, 0, 0, 0)
        time_layout.setSpacing(6)

        spin_style = f"""
            QSpinBox {{
                background: {COLORS["white"]};
                border: 1.5px solid {COLORS["mid_gray"]};
                border-radius: 10px;
                padding: 5px 28px 5px 10px;
                font-size: 13px;
                min-width: 72px;
            }}
            QSpinBox:hover {{ border-color: {COLORS["primary_blue"]}; }}
            QSpinBox:focus {{ border-color: {COLORS["primary_blue"]}; }}
            QSpinBox::up-button {{
                subcontrol-origin: margin;
                subcontrol-position: top right;
                width: 26px;
                height: 16px;
                margin: 1px 2px 0 0;
                background: {COLORS["light_gray"]};
                border-top-right-radius: 9px;
                border-left: 1px solid {COLORS["mid_gray"]};
            }}
            QSpinBox::up-button:hover {{
                background: {COLORS["primary_blue"]};
            }}
            QSpinBox::down-button {{
                subcontrol-origin: margin;
                subcontrol-position: bottom right;
                width: 26px;
                height: 16px;
                margin: 0 2px 1px 0;
                background: {COLORS["light_gray"]};
                border-bottom-right-radius: 9px;
                border-left: 1px solid {COLORS["mid_gray"]};
            }}
            QSpinBox::down-button:hover {{
                background: {COLORS["primary_blue"]};
            }}
            QSpinBox::up-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-bottom: 6px solid {COLORS["dark_gray"]};
                width: 0;
                height: 0;
            }}
            QSpinBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid {COLORS["dark_gray"]};
                width: 0;
                height: 0;
            }}
        """

        self.hour_spin = QSpinBox()
        self.hour_spin.setRange(0, 23)
        self.hour_spin.setValue(9)
        self.hour_spin.setSuffix(" 时")
        self.hour_spin.setFixedHeight(36)
        self.hour_spin.setStyleSheet(spin_style)
        time_layout.addWidget(self.hour_spin)

        sep_label = QLabel("·")
        sep_label.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {COLORS['mid_gray']}; background: transparent;")
        sep_label.setFixedWidth(16)
        sep_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        time_layout.addWidget(sep_label)

        self.minute_spin = QSpinBox()
        self.minute_spin.setRange(0, 59)
        self.minute_spin.setValue(0)
        self.minute_spin.setSingleStep(5)
        self.minute_spin.setSuffix(" 分")
        self.minute_spin.setFixedHeight(36)
        self.minute_spin.setStyleSheet(spin_style)
        time_layout.addWidget(self.minute_spin)

        right2.addWidget(self.reminder_time_widget)
        row2.addLayout(right2)
        content_layout.addLayout(row2)

        # 提醒开关
        self.reminder_check = QCheckBox("启用提醒")
        self.reminder_check.toggled.connect(self._on_reminder_toggled)
        content_layout.addWidget(self.reminder_check)

        # 备注
        content_layout.addWidget(self._field_label("备注"))
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("添加备注...")
        self.notes_input.setFixedHeight(72)
        content_layout.addWidget(self.notes_input)

        # 复杂任务开关
        self.complex_check = QCheckBox("标记为复杂任务（启用时间线日志功能）")
        content_layout.addWidget(self.complex_check)

        # 周期重复
        row3 = QHBoxLayout()
        row3.setSpacing(12)
        left3 = QVBoxLayout()
        left3.setSpacing(4)
        left3.addWidget(self._field_label("周期重复"))
        self.recurrence_combo = QComboBox()
        self.recurrence_combo.addItems(["不重复", "每天", "每周", "每月"])
        self.recurrence_combo.setFixedHeight(36)
        left3.addWidget(self.recurrence_combo)
        row3.addLayout(left3)

        right3 = QVBoxLayout()
        right3.setSpacing(4)
        right3.addWidget(self._field_label("重复截止日"))
        self.recurrence_end_edit = QDateEdit()
        self.recurrence_end_edit.setCalendarPopup(True)
        self.recurrence_end_edit.setMinimumDate(QDate(2000, 1, 1))
        self.recurrence_end_edit.setDate(self.recurrence_end_edit.minimumDate())
        self.recurrence_end_edit.setFixedHeight(36)
        self.recurrence_end_edit.setSpecialValueText("不限")
        right3.addWidget(self.recurrence_end_edit)
        row3.addLayout(right3)
        content_layout.addLayout(row3)

        outer_layout.addWidget(content)
        outer_layout.addStretch()

        # 底部按钮
        btn_bar = QHBoxLayout()
        btn_bar.setContentsMargins(20, 0, 20, 20)
        btn_bar.setSpacing(12)

        btn_cancel = QPushButton("取消")
        btn_cancel.setFixedHeight(38)
        btn_cancel.setStyleSheet(f"""
            QPushButton {{ background: {COLORS['light_gray']}; color: {COLORS['dark_gray']}; border-radius: 10px; font-size: 14px; }}
            QPushButton:hover {{ background: #E4E4E4; }}
        """)
        btn_cancel.clicked.connect(self.reject)
        btn_bar.addWidget(btn_cancel)

        btn_save = QPushButton("保存")
        btn_save.setFixedHeight(38)
        btn_save.setStyleSheet(f"""
            QPushButton {{ background: {COLORS['primary_blue']}; color: white; border-radius: 10px; font-size: 14px; font-weight: bold; }}
            QPushButton:hover {{ background: #95CCDE; }}
        """)
        btn_save.clicked.connect(self._on_save)
        btn_bar.addWidget(btn_save)

        outer_layout.addLayout(btn_bar)

        # 最终布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(outer)

        # 安装事件过滤器以支持对话框拖拽
        self.installEventFilter(self)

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

    def _field_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet(f"font-size: 12px; font-weight: bold; color: {COLORS['text_secondary']}; background: transparent;")
        return lbl

    def _on_reminder_toggled(self, checked: bool):
        """提醒开关切换"""
        self.reminder_time_widget.setVisible(checked)
        self.reminder_field_label.setText("提醒时间" if checked else "提醒时间：暂不提醒")
        # 启用提醒时，若截止日期仍为默认"——"，自动设为今天
        if checked and self.due_date_edit.date() <= self.due_date_edit.minimumDate():
            self.due_date_edit.setDate(QDate.currentDate())

    def _load_task_data(self):
        """加载已有任务数据到表单"""
        self.title_input.setText(self.task.title)
        self.category_combo.setCurrentText("工作" if self.task.category == "work" else "生活")
        prio_map = {"high": 0, "medium": 1, "low": 2}
        self.priority_combo.setCurrentIndex(prio_map.get(self.task.priority, 1))

        if self.task.due_date:
            try:
                dt = datetime.fromisoformat(self.task.due_date)
                self.due_date_edit.setDate(QDate(dt.year, dt.month, dt.day))
            except ValueError:
                self.due_date_edit.setDate(self.due_date_edit.minimumDate())
        else:
            self.due_date_edit.setDate(self.due_date_edit.minimumDate())

        self.reminder_check.setChecked(self.task.reminder_enabled)
        if self.task.reminder_enabled and self.task.reminder_time:
            try:
                dt = datetime.fromisoformat(self.task.reminder_time)
                self.hour_spin.setValue(dt.hour)
                self.minute_spin.setValue(dt.minute)
            except ValueError:
                pass

        self.notes_input.setPlainText(self.task.notes)
        self.complex_check.setChecked(self.task.is_complex)

        # 周期重复
        recur_map = {"": 0, "daily": 1, "weekly": 2, "monthly": 3}
        self.recurrence_combo.setCurrentIndex(recur_map.get(self.task.recurrence, 0))
        if self.task.recurrence_end_date:
            try:
                dt = datetime.fromisoformat(self.task.recurrence_end_date)
                self.recurrence_end_edit.setDate(QDate(dt.year, dt.month, dt.day))
            except ValueError:
                self.recurrence_end_edit.setDate(self.recurrence_end_edit.minimumDate())
        else:
            self.recurrence_end_edit.setDate(self.recurrence_end_edit.minimumDate())

    def _on_save(self):
        """保存任务"""
        title = self.title_input.text().strip()
        if not title:
            return  # TODO: 显示错误提示

        category = "work" if self.category_combo.currentText() == "工作" else "life"
        prio_map = {0: "high", 1: "medium", 2: "low"}
        priority = prio_map.get(self.priority_combo.currentIndex(), "medium")

        due_date = ""
        qd = self.due_date_edit.date()
        if qd.isValid() and qd > self.due_date_edit.minimumDate():
            due_date = datetime(qd.year(), qd.month(), qd.day()).isoformat()

        reminder_enabled = self.reminder_check.isChecked()
        reminder_time = ""
        if reminder_enabled:
            hour = self.hour_spin.value()
            minute = self.minute_spin.value()
            if due_date:
                # 使用截止日期
                reminder_time = datetime(qd.year(), qd.month(), qd.day(), hour, minute).isoformat()
            else:
                # 没有截止日期时使用今天
                today = datetime.now()
                reminder_time = datetime(today.year, today.month, today.day, hour, minute).isoformat()

        notes = self.notes_input.toPlainText().strip()
        is_complex = self.complex_check.isChecked()

        # 周期重复
        recur_map = {0: "", 1: "daily", 2: "weekly", 3: "monthly"}
        recurrence = recur_map.get(self.recurrence_combo.currentIndex(), "")
        recurrence_end_date = ""
        red = self.recurrence_end_edit.date()
        if red.isValid() and red > self.recurrence_end_edit.minimumDate():
            recurrence_end_date = datetime(red.year(), red.month(), red.day()).isoformat()

        if self.is_edit:
            manager.update_task(
                self.task.id,
                title=title, category=category, priority=priority,
                due_date=due_date, reminder_enabled=reminder_enabled,
                reminder_time=reminder_time, notes=notes, is_complex=is_complex,
                recurrence=recurrence, recurrence_end_date=recurrence_end_date,
            )
        else:
            manager.create_task(
                title=title, category=category, priority=priority,
                due_date=due_date, reminder_enabled=reminder_enabled,
                reminder_time=reminder_time, notes=notes, is_complex=is_complex,
                recurrence=recurrence, recurrence_end_date=recurrence_end_date,
            )

        self.accept()
