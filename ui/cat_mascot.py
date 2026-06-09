"""小猫IP装饰组件 - QPainter 绘制数码小猫"""
from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QRectF, QTimer
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath, QFont


class CatMascot(QWidget):
    """数码小猫卡通装饰"""

    def __init__(self, parent=None, size: int = 80):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self._size = size
        self._blink_timer = QTimer(self)
        self._blink_timer.timeout.connect(self._toggle_blink)
        self._blink_timer.start(3000)  # 每3秒眨眼
        self._eyes_open = True
        self._wink = False

    def _toggle_blink(self):
        self._eyes_open = not self._eyes_open
        if self._eyes_open:
            self._blink_timer.setInterval(3000)
        else:
            self._blink_timer.setInterval(150)  # 快速眨眼恢复
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        scale = self._size / 80.0
        painter.scale(scale, scale)

        # ── 身体（圆角矩形） ──
        body_color = QColor("#F5E6D3")  # 奶白色
        painter.setBrush(QBrush(body_color))
        painter.setPen(QPen(QColor("#D4C5B2"), 2))
        body_rect = QRectF(10, 20, 60, 50)
        painter.drawRoundedRect(body_rect, 20, 20)

        # ── 耳朵（两个三角形） ──
        ear_color = QColor("#E8D5C0")
        painter.setBrush(QBrush(ear_color))
        # 左耳
        left_ear = QPainterPath()
        left_ear.moveTo(14, 28)
        left_ear.lineTo(26, 8)
        left_ear.lineTo(34, 26)
        left_ear.closeSubpath()
        painter.drawPath(left_ear)
        # 右耳
        right_ear = QPainterPath()
        right_ear.moveTo(46, 26)
        right_ear.lineTo(54, 8)
        right_ear.lineTo(66, 28)
        right_ear.closeSubpath()
        painter.drawPath(right_ear)

        # 内耳粉色
        inner_ear = QColor("#FFD3D3")
        painter.setBrush(QBrush(inner_ear))
        painter.setPen(Qt.PenStyle.NoPen)
        inner_left = QPainterPath()
        inner_left.moveTo(18, 28)
        inner_left.lineTo(26, 12)
        inner_left.lineTo(32, 27)
        inner_left.closeSubpath()
        painter.drawPath(inner_left)
        inner_right = QPainterPath()
        inner_right.moveTo(48, 27)
        inner_right.lineTo(54, 12)
        inner_right.lineTo(62, 28)
        inner_right.closeSubpath()
        painter.drawPath(inner_right)

        # ── 脸部 ──
        face_color = QColor("#FFF8F0")
        painter.setBrush(QBrush(face_color))
        painter.setPen(QPen(QColor("#D4C5B2"), 1.5))
        face_rect = QRectF(18, 24, 44, 34)
        painter.drawRoundedRect(face_rect, 16, 16)

        # ── 眼睛 ──
        eye_white = QColor("#FFFFFF")
        eye_pupil = QColor("#4A4A4A")

        painter.setPen(QPen(QColor("#C0B0A0"), 1))
        if self._eyes_open:
            # 睁眼
            painter.setBrush(QBrush(eye_white))
            painter.drawEllipse(QRectF(27, 34, 10, 12))
            painter.drawEllipse(QRectF(43, 34, 10, 12))
            # 瞳孔
            painter.setBrush(QBrush(eye_pupil))
            painter.drawEllipse(QRectF(30, 37, 6, 8))
            painter.drawEllipse(QRectF(46, 37, 6, 8))
            # 高光
            painter.setBrush(QBrush(QColor("#FFFFFF")))
            painter.drawEllipse(QRectF(31, 36, 3, 3))
            painter.drawEllipse(QRectF(47, 36, 3, 3))
        else:
            # 闭眼（眯眼线）
            painter.setPen(QPen(eye_pupil, 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawLine(26, 40, 38, 40)
            painter.drawLine(42, 40, 54, 40)

        # ── 鼻子 ──
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor("#FFB7B2")))  # 柔粉鼻子
        nose_path = QPainterPath()
        nose_path.moveTo(40, 46)
        nose_path.lineTo(36, 50)
        nose_path.lineTo(44, 50)
        nose_path.closeSubpath()
        painter.drawPath(nose_path)

        # ── 嘴巴 ──
        painter.setPen(QPen(QColor("#C0B0A0"), 1.2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        mouth_path = QPainterPath()
        mouth_path.moveTo(40, 50)
        mouth_path.cubicTo(38, 54, 34, 53, 32, 52)
        painter.drawPath(mouth_path)
        mouth_path2 = QPainterPath()
        mouth_path2.moveTo(40, 50)
        mouth_path2.cubicTo(42, 54, 46, 53, 48, 52)
        painter.drawPath(mouth_path2)

        # ── 胡须 ──
        painter.setPen(QPen(QColor("#D4C5B2"), 1))
        # 左胡须
        painter.drawLine(18, 44, 26, 46)
        painter.drawLine(18, 48, 26, 48)
        # 右胡须
        painter.drawLine(54, 46, 62, 44)
        painter.drawLine(54, 48, 62, 48)

        # ── 腮红 ──
        painter.setPen(Qt.PenStyle.NoPen)
        blush = QColor(255, 183, 178, 80)
        painter.setBrush(QBrush(blush))
        painter.drawEllipse(QRectF(22, 46, 10, 6))
        painter.drawEllipse(QRectF(48, 46, 10, 6))

        # ── 尾巴（从身体右侧伸出） ──
        tail_path = QPainterPath()
        tail_path.moveTo(68, 50)
        tail_path.cubicTo(78, 40, 78, 60, 72, 65)
        painter.setPen(QPen(QColor("#D4C5B2"), 2))
        painter.setBrush(QBrush(body_color))
        painter.drawPath(tail_path)

        painter.end()
