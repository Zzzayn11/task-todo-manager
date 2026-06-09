"""全局 QSS 样式表 - 莫兰迪色系 + 轻拟物治愈风"""

# ── 颜色变量 ────────────────────────────────────────────
COLORS = {
    # 主色
    "primary_blue": "#A8D8EA",
    "primary_mint": "#B5EAD7",
    # 强调色
    "accent_orange": "#FFD3B6",
    "accent_pink": "#FFB7B2",
    "accent_yellow": "#FFE5B4",
    # 中性色
    "white": "#FFFFFF",
    "light_gray": "#F0F0F0",
    "mid_gray": "#C8C8C8",
    "dark_gray": "#4A4A4A",
    "text_secondary": "#8A8A8A",
    # 背景
    "bg_warm": "#FBF8F4",
    "bg_card": "#FFFFFF",
    "bg_card_hover": "#F5F0EB",
    # 优先级
    "priority_high": "#FFB7B2",
    "priority_medium": "#FFE5B4",
    "priority_low": "#B5EAD7",
    # 日志类型
    "log_progress": "#A8D8EA",
    "log_problem": "#FFD3B6",
    "log_solution": "#B5EAD7",
    "log_note": "#E0E0E0",
    # 分类
    "cat_work": "#A8D8EA",
    "cat_life": "#FFD3B6",
    # 状态
    "completed_bg": "#F0F0F0",
    "completed_text": "#B0B0B0",
}

# ── 全局样式 ────────────────────────────────────────────
GLOBAL_STYLE = f"""
/* === 全局 === */
QWidget {{
    font-family: "Microsoft YaHei", "PingFang SC", sans-serif;
    font-size: 13px;
    color: {COLORS["dark_gray"]};
}}

/* === 主窗口背景 === */
QMainWindow {{
    background-color: {COLORS["bg_warm"]};
}}

/* === 滚动条 === */
QScrollArea {{
    border: none;
    background: transparent;
}}
QScrollBar:vertical {{
    width: 6px;
    background: transparent;
    border: none;
}}
QScrollBar::handle:vertical {{
    background: {COLORS["mid_gray"]};
    border-radius: 3px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{
    background: {COLORS["text_secondary"]};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: transparent;
}}

/* === 按钮 === */
QPushButton {{
    background-color: {COLORS["primary_blue"]};
    color: {COLORS["dark_gray"]};
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: bold;
}}
QPushButton:hover {{
    background-color: #95CCDE;
}}
QPushButton:pressed {{
    background-color: #82C0D4;
}}

/* === 次要按钮 === */
QPushButton[cssClass="secondary"] {{
    background-color: {COLORS["light_gray"]};
    color: {COLORS["dark_gray"]};
}}
QPushButton[cssClass="secondary"]:hover {{
    background-color: #E4E4E4;
}}

/* === 危险按钮 === */
QPushButton[cssClass="danger"] {{
    background-color: {COLORS["accent_pink"]};
    color: {COLORS["white"]};
}}
QPushButton[cssClass="danger"]:hover {{
    background-color: #F0A09A;
}}

/* === 成功按钮 === */
QPushButton[cssClass="success"] {{
    background-color: {COLORS["primary_mint"]};
    color: {COLORS["dark_gray"]};
}}
QPushButton[cssClass="success"]:hover {{
    background-color: #A0D8C2;
}}

/* === 输入框 === */
QLineEdit, QTextEdit, QPlainTextEdit {{
    background-color: {COLORS["white"]};
    border: 1.5px solid {COLORS["mid_gray"]};
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px;
    color: {COLORS["dark_gray"]};
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
    border-color: {COLORS["primary_blue"]};
}}

/* === 下拉框 === */
QComboBox {{
    background-color: {COLORS["white"]};
    border: 1.5px solid {COLORS["mid_gray"]};
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 13px;
    min-width: 80px;
}}
QComboBox:hover {{
    border-color: {COLORS["primary_blue"]};
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background-color: {COLORS["white"]};
    border: 1px solid {COLORS["mid_gray"]};
    border-radius: 6px;
    selection-background-color: {COLORS["primary_blue"]};
    padding: 4px;
}}

/* === 复选框 === */
QCheckBox {{
    spacing: 8px;
    font-size: 13px;
    color: {COLORS["dark_gray"]};
}}
QCheckBox::indicator {{
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid {COLORS["mid_gray"]};
    background-color: {COLORS["white"]};
}}
QCheckBox::indicator:checked {{
    background-color: {COLORS["primary_mint"]};
    border-color: {COLORS["primary_mint"]};
}}

/* === 日期编辑 === */
QDateEdit, QDateTimeEdit {{
    background-color: {COLORS["white"]};
    border: 1.5px solid {COLORS["mid_gray"]};
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 13px;
}}
QDateEdit:focus, QDateTimeEdit:focus {{
    border-color: {COLORS["primary_blue"]};
}}

/* === 标签 === */
QLabel {{
    color: {COLORS["dark_gray"]};
    background: transparent;
}}

/* === 分组框 === */
QGroupBox {{
    font-weight: bold;
    border: 1px solid {COLORS["light_gray"]};
    border-radius: 10px;
    margin-top: 8px;
    padding-top: 16px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: {COLORS["dark_gray"]};
}}

/* === 提示框 === */
QToolTip {{
    background-color: {COLORS["dark_gray"]};
    color: {COLORS["white"]};
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
}}
"""
