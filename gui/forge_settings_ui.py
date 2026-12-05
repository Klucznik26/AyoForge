from pathlib import Path
from random import Random

from PySide6.QtCore import QTimer, QSize, Qt, Signal, QRectF
from PySide6.QtGui import QIcon, QPixmap, QColor, QPainter, QPainterPath, QLinearGradient, QImage, QPen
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
        self._tungsten_cache = QPixmap()
        self._tungsten_size = None
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 20)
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

    def paintEvent(self, event):
        # Cached procedural rough tungsten; no external texture or GPU dependency.
        size = self.size()
        if size.isEmpty():
            return
        if self._tungsten_size != size:
            w, h = size.width(), size.height()
            image = QImage(w, h, QImage.Format.Format_RGB32)
            rng = Random(2601)
            # Multi-scale height field: broad dents, smaller pits and fine grain.
            from math import floor
            def noise_grid(step):
                cols = w // step + 3
                rows = h // step + 3
                grid = [[rng.uniform(-1, 1) for _ in range(cols)] for _ in range(rows)]
                def sample(x, y):
                    gx, gy = x / step + 1, y / step + 1
                    ix, iy = floor(gx), floor(gy)
                    fx, fy = gx - ix, gy - iy
                    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
                    a = grid[iy][ix] * (1 - fx) + grid[iy][ix + 1] * fx
                    b = grid[iy + 1][ix] * (1 - fx) + grid[iy + 1][ix + 1] * fx
                    return a * (1 - fy) + b * fy
                return sample

            coarse = noise_grid(13)
            medium = noise_grid(5)
            fine = noise_grid(2)
            def relief(x, y):
                return 2.8 * coarse(x, y) + 1.5 * medium(x, y) + .55 * fine(x, y)

            for y in range(h):
                for x in range(w):
                    u = x / max(1, w - 1)
                    base = 41 + 17 * (1 - abs(u - .34) / .66)
                    height = relief(x, y)
                    # Directional illumination makes ridges and cavities visible.
                    slope = relief(x - 1, y - 1) - relief(x + 1, y + 1)
                    rough = 12 * slope + 4 * height + rng.gauss(0, 3.2)
                    v = max(12, min(108, round(base + rough)))
                    image.setPixelColor(x, y, QColor(v, v + 2, v + 4))
            self._tungsten_cache = QPixmap.fromImage(image)
            self._tungsten_size = QSize(size)
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            bounds = QRectF(self.rect()).adjusted(.5, .5, -.5, -.5)
            outline = QPainterPath()
            outline.addRoundedRect(bounds, 16, 16)
            painter.setClipPath(outline)
            painter.drawPixmap(0, 0, self._tungsten_cache)
            shading = QLinearGradient(bounds.topLeft(), bounds.topRight())
            shading.setColorAt(0, QColor(0, 0, 0, 95))
            shading.setColorAt(.16, QColor(180, 190, 200, 19))
            shading.setColorAt(.48, QColor(255, 255, 255, 8))
            shading.setColorAt(1, QColor(0, 0, 0, 115))
            painter.fillPath(outline, shading)
            painter.setClipping(False)
            painter.setPen(QPen(QColor("#53595E"), 1))
            painter.drawPath(outline)
        finally:
            painter.end()

    def _create_button(self) -> QPushButton:
        button = QPushButton()
        button.setObjectName('iconButton')
        button.setFixedSize(44, 44)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button

    def _load_icons(self):
        self._set_logo_icon(self.btn_logo)
        self._set_icon(self.btn_lang, 'languages_outline.svg', '🌐')
        self._set_icon(self.btn_theme, 'settings_outline.svg', '⚙')
        self._set_icon(self.btn_close, 'exit_outline.svg', '⏻')

    def _set_icon(self, button: QPushButton, filename: str, fallback: str):
        path = Path(__file__).resolve().parent.parent / 'assets' / 'icons' / filename
        icon = QIcon(str(path))
        if path.is_file() and not icon.pixmap(QSize(32, 32)).isNull():
            button.setIcon(icon)
            button.setIconSize(QSize(32, 32))
        else:
            button.setText(fallback)

    def _set_logo_icon(self, button: QPushButton):
        path = Path(__file__).resolve().parent.parent / 'assets' / 'ayoforge.png'
        if path.exists():
            pixmap = QPixmap(str(path))
            if not pixmap.isNull():
                button.setIcon(QIcon(pixmap))
                button.setIconSize(QSize(40, 40))
                return
        button.setText('A')

    def _open_info(self):
        dialog = SettingsInfoUI(self)
        dialog.setStyleSheet(self.window().styleSheet())
        dialog.exec()

    def _open_language_selector(self):
        from gui.forge_settings_language_ui import SettingsLanguageUI

        dialog = SettingsLanguageUI(self)
        dialog.language_selected.connect(self._apply_language)
        dialog.exec()

    def _open_theme_selector(self):
        from gui.forge_theme_selector_ui import ThemeSelectorUI

        dialog = ThemeSelectorUI(self)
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
