from __future__ import annotations

from typing import Callable

from PyQt6.QtCore import QEasingCurve, QPoint, QPropertyAnimation
from PyQt6.QtGui import QEnterEvent
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget


class AnimatedButton(QPushButton):
    def __init__(self, label: str, parent: QWidget | None = None) -> None:
        super().__init__(label, parent)
        self._pos_animation = QPropertyAnimation(self, b"pos", self)
        self._pos_animation.setDuration(140)
        self._pos_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._base_pos = QPoint()
        self._hovered = False

    def enterEvent(self, event: QEnterEvent) -> None:
        super().enterEvent(event)
        self._hovered = True
        self._animate_to_offset(-1)

    def leaveEvent(self, event) -> None:
        super().leaveEvent(event)
        self._hovered = False
        self._animate_to_offset(0)

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._base_pos = self.pos()

    def _animate_to_offset(self, y_offset: int) -> None:
        if self._base_pos.isNull() and self.pos().x() == 0 and self.pos().y() == 0:
            self._base_pos = self.pos()
        target = QPoint(self._base_pos.x(), self._base_pos.y() + y_offset)
        self._pos_animation.stop()
        self._pos_animation.setStartValue(self.pos())
        self._pos_animation.setEndValue(target)
        self._pos_animation.start()


class SearchPanel(QWidget):
    def __init__(
        self,
        on_find_next: Callable[[str], None],
        on_replace_one: Callable[[str, str], None],
        on_replace_all: Callable[[str, str], None],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("PanelCard")

        title = QLabel("Search and Replace")
        self.find_input = QLineEdit()
        self.find_input.setPlaceholderText("Find text")
        self.replace_input = QLineEdit()
        self.replace_input.setPlaceholderText("Replace with")

        find_btn = AnimatedButton("Find Next")
        replace_btn = AnimatedButton("Replace")
        replace_all_btn = AnimatedButton("Replace All")

        find_btn.clicked.connect(lambda: on_find_next(self.find_input.text()))
        replace_btn.clicked.connect(
            lambda: on_replace_one(self.find_input.text(), self.replace_input.text())
        )
        replace_all_btn.clicked.connect(
            lambda: on_replace_all(self.find_input.text(), self.replace_input.text())
        )

        row = QHBoxLayout()
        row.setSpacing(10)
        row.addWidget(self.find_input)
        row.addWidget(self.replace_input)
        row.addWidget(find_btn)
        row.addWidget(replace_btn)
        row.addWidget(replace_all_btn)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(8)
        layout.addWidget(title)
        layout.addLayout(row)
