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

# 这些 Variator 只作为内部机制，不在竖向悬浮窗展示。
HIDDEN_VARIATORS = frozenset(
    {
        "Escalation",
        "RebirthVariator",
        "Ultimate3",
        "RebirthMysteryVariator",
        "Invasion_Global",
        "DualRandomSecondaryObjective",
    }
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
        self._layout.setSpacing(0)

        self._label = QLabel()
        self._label.setTextFormat(Qt.TextFormat.PlainText)
        self._label.setStyleSheet(
            "color: #ffffff; background: transparent;"
            "font-family: 'Microsoft YaHei', 'Segoe UI';"
            "font-size: 32px; font-weight: 600;"
        )
        self._label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._label.setFont(QFont("Microsoft YaHei", 21, QFont.Weight.DemiBold))
        shadow = QGraphicsDropShadowEffect(self._label)
        shadow.setBlurRadius(6)
        shadow.setColor(QColor(0, 0, 0, 190))
        shadow.setOffset(1, 1)
        self._label.setGraphicsEffect(shadow)
        self._layout.addWidget(self._label)
        self._names: list[str] = []
        self.hide()

    def set_variators(self, names: list[str]) -> None:
        names = [name for name in names if name not in HIDDEN_VARIATORS]
        if names == self._names:
            return
        self._names = names

        if not names:
            self._label.clear()
            self.hide()
            return

        self._label.setText("\n".join(names))
        self._label.adjustSize()
        self.adjustSize()
        if not self.isVisible():
            screen = self.screen() or QApplication.primaryScreen()
            if screen is not None:
                area = screen.availableGeometry()
                self.move(
                    area.left() + self.MARGIN_X,
                    area.top() + self.MARGIN_Y,
                )
            self.show()
            self.raise_()
        else:
            self.update()

    def closeEvent(self, event) -> None:
        super().closeEvent(event)


__all__ = ["HIDDEN_VARIATORS", "VariatorOverlay"]
