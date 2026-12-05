from pathlib import Path

from PySide6.QtCore import QTimer, QSize, Qt, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QFrame, QPushButton, QVBoxLayout

from core.forge_icon_crop_logic import crop_alpha_pixmap
from core.forge_settings_logic import SettingsLogic
from gui.forge_settings_info_ui import SettingsInfoUI


class SettingsUI(QFrame):
    close_requested = Signal()
    language_changed = Signal(str)
    theme_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('narrowPanel')
        self.setFixedWidth(60)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 10)
        layout.setSpacing(20)

        self.btn_logo = self._create_button()
        self.btn_logo.clicked.connect(self._open_info)
        self.btn_lang = self._create_button()
        self.btn_lang.clicked.connect(self._open_language_selector)
        self.btn_theme = self._create_button()
        self.btn_theme.clicked.connect(self._open_theme_selector)
        self.btn_close = self._create_button()
        self.btn_close.setProperty('danger', True)
        self.btn_close.clicked.connect(self.close_requested.emit)

        layout.addWidget(self.btn_logo, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addStretch()
        layout.addWidget(self.btn_lang, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.btn_theme, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.btn_close, 0, Qt.AlignmentFlag.AlignHCenter)

        self.retranslate_ui()
        QTimer.singleShot(0, self._load_icons)

    def _create_button(self) -> QPushButton:
        button = QPushButton()
        button.setObjectName('iconButton')
        button.setFixedSize(55, 55)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    def _load_icons(self):
        self._set_logo_icon(self.btn_logo)
        self._set_icon(self.btn_lang, 'languages.png')
        self._set_icon(self.btn_theme, 'settings.png')
        self._set_icon(self.btn_close, 'exit.png')

    def _set_icon(self, button: QPushButton, filename: str):
        path = Path(__file__).resolve().parent.parent / 'assets' / 'icons' / filename
        if not path.exists():
            return
        cropped = crop_alpha_pixmap(QPixmap(str(path)))
        if not cropped.isNull():
            button.setIcon(QIcon(cropped))
            button.setIconSize(QSize(48, 48))

    def _set_logo_icon(self, button: QPushButton):
        path = Path(__file__).resolve().parent.parent / 'assets' / 'ayoforge.png'
        if path.exists():
            pixmap = QPixmap(str(path))
            if not pixmap.isNull():
                button.setIcon(QIcon(pixmap))
                button.setIconSize(QSize(48, 48))
                return
        button.setText('A')

    def _open_info(self):
        dialog = SettingsInfoUI(self)
        dialog.setStyleSheet(self.window().styleSheet())
        dialog.exec()

    def _open_language_selector(self):
        from gui.forge_settings_language_ui import SettingsLanguageUI

        dialog = SettingsLanguageUI(self)
        dialog.setStyleSheet(self.window().styleSheet())
        dialog.language_selected.connect(self._apply_language)
        dialog.exec()

    def _open_theme_selector(self):
        from gui.forge_theme_selector_ui import ThemeSelectorUI

        dialog = ThemeSelectorUI(self)
        dialog.setStyleSheet(self.window().styleSheet())
        dialog.theme_selected.connect(self._apply_theme)
        dialog.exec()

    def _apply_language(self, code: str):
        SettingsLogic.set_language(code)
        self.language_changed.emit(code)

    def _apply_theme(self, code: str):
        SettingsLogic.set_theme(code)
        self.theme_changed.emit(code)

    def retranslate_ui(self):
        self.btn_logo.setToolTip(SettingsLogic.tr('app_info', 'Info'))
        self.btn_lang.setToolTip(SettingsLogic.tr('settings_language', 'Language'))
        self.btn_theme.setToolTip(SettingsLogic.tr('theme', 'Theme'))
        self.btn_close.setToolTip(SettingsLogic.tr('exit', 'Close'))
