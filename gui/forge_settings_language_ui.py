from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QMouseEvent, QPainter, QPen
from PySide6.QtWidgets import QDialog, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from core.forge_settings_language_preview_logic import DEFAULT_ROOT_STYLE
from core.forge_settings_logic import SettingsLogic


SAFE_NATIVE_LABELS = {'hi': 'Hindi'}


def _contains_devanagari(text: str) -> bool:
    return any(0x0900 <= ord(char) <= 0x097F for char in text)


class SettingsLanguageOptionUI(QPushButton):
    hovered = Signal(str, str, str)
    left = Signal()

    def __init__(self, flag: str, native_name: str, code: str, parent=None):
        super().__init__('', parent)
        self.flag = flag
        self.native_name = native_name
        self.code = code
        self._hovered = False
        self.setFixedSize(72, 72)
        self.setFlat(True)
        self.setStyleSheet('background: transparent; border: none;')
        self.setCursor(Qt.PointingHandCursor)

    def enterEvent(self, event):
        self._hovered = True
        self.raise_()
        self.update()
        self.hovered.emit(self.flag, self.native_name, self.code)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        self.left.emit()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setBrush(self.palette().base().color().lighter(160))
        painter.setPen(QPen(self.palette().light().color(), 1))
        painter.drawRoundedRect(self.rect().adjusted(8, 8, -8, -8), 12, 12)
        font = self.font()
        font.setPixelSize(60 if self._hovered else 46)
        painter.setFont(font)
        painter.setPen(self.palette().color(self.foregroundRole()))
        painter.drawText(self.rect(), Qt.AlignCenter, self.flag)


class SettingsLanguageUI(QDialog):
    language_selected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)
        self.setMinimumSize(670, 620)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.main_container = QWidget(self)
        self.main_container.setObjectName('languageSelectorRoot')
        self.main_container.setStyleSheet(DEFAULT_ROOT_STYLE)
        layout.addWidget(self.main_container)
        container_layout = QVBoxLayout(self.main_container)
        container_layout.setContentsMargins(20, 20, 20, 20)
        top_bar = QHBoxLayout()
        top_bar.addStretch()
        self.btn_close = QPushButton('✕')
        self.btn_close.setFixedSize(30, 30)
        self.btn_close.clicked.connect(self.reject)
        self.btn_close.setStyleSheet("QPushButton { color: white; background: transparent; border: none; border-radius: 10px; font-size: 16px; } QPushButton:hover { background: rgba(4, 227, 138, 0.14); }")
        top_bar.addWidget(self.btn_close)
        container_layout.addLayout(top_bar)
        self.info_label = QLabel(' ')
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setStyleSheet("font-size: 18px; color: palette(text); padding: 10px 14px; background-color: rgba(255, 255, 255, 0.32); border: 1px solid rgba(255, 255, 255, 0.58); border-radius: 12px;")
        container_layout.addWidget(self.info_label)
        grid_widget = QWidget()
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(8)
        for index, (native_name, code, flag) in enumerate(SettingsLogic.get_languages()):
            btn = SettingsLanguageOptionUI(flag, native_name, code)
            btn.clicked.connect(lambda _checked=False, value=code: (self.language_selected.emit(value), self.accept()))
            btn.hovered.connect(self.on_hover)
            btn.left.connect(self.on_leave)
            grid_layout.addWidget(btn, index // 7, index % 7)
        container_layout.addWidget(grid_widget)

    def on_hover(self, _flag, native_name, code):
        safe_native_name = SAFE_NATIVE_LABELS.get(code, native_name)
        localized_name = safe_native_name
        if _contains_devanagari(localized_name):
            localized_name = safe_native_name
        if localized_name == safe_native_name:
            self.info_label.setText(safe_native_name)
            return
        self.info_label.setText(f'{safe_native_name} - {localized_name}')

    def on_leave(self):
        self.info_label.setText(' ')

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.LeftButton and hasattr(self, '_drag_pos'):
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
