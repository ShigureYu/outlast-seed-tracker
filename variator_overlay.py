"""竖向 Variator 列表悬浮窗。"""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (
    QApplication,
    QGraphicsDropShadowEffect,
    QLabel,
    QVBoxLayout,
    QWidget,
)


class VariatorOverlay(QWidget):
    """完全透明、点击穿透、只显示当前局 Variator 的竖向窗口。"""

    MARGIN_X = 16
    MARGIN_Y = 80

    def __init__(self) -> None:
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowTransparentForInput
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setWindowTitle("OPP Variators")
        self.setStyleSheet("background: transparent;")

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(2)
        self._labels: list[QLabel] = []
        self.hide()

    def set_variators(self, names: list[str]) -> None:
        while self._layout.count():
            item = self._layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self._labels = []

        for name in names:
            label = QLabel(name)
            label.setStyleSheet(
                "color: #ffffff; background: transparent;"
                "font-family: 'Microsoft YaHei', 'Segoe UI';"
                "font-size: 18px; font-weight: 600;"
            )
            label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.DemiBold))
            shadow = QGraphicsDropShadowEffect(label)
            shadow.setBlurRadius(6)
            shadow.setColor(QColor(0, 0, 0, 190))
            shadow.setOffset(1, 1)
            label.setGraphicsEffect(shadow)
            self._layout.addWidget(label)
            self._labels.append(label)

        if not names:
            self.hide()
            return

        self.adjustSize()
        screen = self.screen() or QApplication.primaryScreen()
        if screen is not None:
            area = screen.availableGeometry()
            self.move(area.left() + self.MARGIN_X, area.top() + self.MARGIN_Y)
        self.show()
        self.raise_()

    def closeEvent(self, event) -> None:
        super().closeEvent(event)


__all__ = ["VariatorOverlay"]
