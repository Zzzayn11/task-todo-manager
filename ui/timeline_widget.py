"""时间线日志展示组件"""
from typing import List

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QScrollArea
from PyQt6.QtCore import Qt

from app.models import TimelineLog
from ui.styles import COLORS


LOG_TYPE_INFO = {
    "progress": {"label": "进展", "color": COLORS["log_progress"], "icon": "🔄"},
    "problem": {"label": "问题", "color": COLORS["log_problem"], "icon": "⚠️"},
    "solution": {"label": "解决", "color": COLORS["log_solution"], "icon": "✅"},
    "note": {"label": "备注", "color": COLORS["log_note"], "icon": "📝"},
}


class TimelineWidget(QWidget):
    """时间线日志展示组件"""

    def __init__(self, logs: List[TimelineLog] = None):
        super().__init__()
        self.logs = logs or []
        self._init_ui()

    def _init_ui(self):
        self.setStyleSheet("background: transparent;")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        if not self.logs:
            empty_label = QLabel("暂无过程记录，点击下方添加第一条日志吧~")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px; padding: 20px; background: transparent;")
            main_layout.addWidget(empty_label)
            return

        # 有日志时，逐条渲染
        for i, log in enumerate(self.logs):
            main_layout.addWidget(TimelineItem(log, is_last=(i == len(self.logs) - 1)))
            if i < len(self.logs) - 1:
                # 连接线
                line = QFrame()
                line.setFixedWidth(2)
                line.setFixedHeight(8)
                line.setStyleSheet(f"background: {COLORS['mid_gray']}; border: none;")
                spacer = QWidget()
                spacer_layout = QHBoxLayout(spacer)
                spacer_layout.setContentsMargins(19, 0, 0, 0)
                spacer_layout.addWidget(line)
                spacer_layout.addStretch()
                main_layout.addWidget(spacer)


class TimelineItem(QFrame):
    """单条时间线日志"""

    def __init__(self, log: TimelineLog, is_last: bool = False):
        super().__init__()
        self.log = log
        self._init_ui()

    def _init_ui(self):
        self.setStyleSheet("background: transparent; border: none;")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(10)

        # 左侧：时间线圆点
        dot_info = LOG_TYPE_INFO.get(self.log.log_type, LOG_TYPE_INFO["note"])
        dot = QLabel(dot_info["icon"])
        dot.setFixedSize(28, 28)
        dot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dot.setStyleSheet(f"""
            background-color: {dot_info["color"]};
            border-radius: 14px;
            font-size: 14px;
        """)
        layout.addWidget(dot, alignment=Qt.AlignmentFlag.AlignTop)

        # 右侧：内容卡片
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS["white"]};
                border: 1px solid {COLORS["light_gray"]};
                border-radius: 10px;
            }}
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 8, 12, 8)
        card_layout.setSpacing(4)

        # 时间戳 + 类型标签
        header_row = QHBoxLayout()
        header_row.setSpacing(8)

        time_label = QLabel(f"🕐 {self.log.created_at}")
        time_label.setStyleSheet(f"font-size: 11px; color: {COLORS['text_secondary']}; background: transparent;")
        header_row.addWidget(time_label)

        type_label = QLabel(f"{dot_info['icon']} {dot_info['label']}")
        type_label.setStyleSheet(f"""
            font-size: 11px;
            color: {COLORS['dark_gray']};
            background-color: {dot_info['color']};
            border-radius: 6px;
            padding: 2px 8px;
            font-weight: bold;
        """)
        header_row.addWidget(type_label)
        header_row.addStretch()
        card_layout.addLayout(header_row)

        # 日志内容
        content_label = QLabel(self.log.content)
        content_label.setWordWrap(True)
        content_label.setStyleSheet(f"font-size: 12px; color: {COLORS['dark_gray']}; background: transparent; padding-top: 2px;")
        card_layout.addWidget(content_label)

        layout.addWidget(card, stretch=1)
