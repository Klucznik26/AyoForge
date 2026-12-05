import random
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QFrame, QLabel, QSizePolicy, QVBoxLayout, QWidget

from core.forge_settings_logic import SettingsLogic


IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.bmp', '.webp', '.tiff', '.gif', '.avif', '.heic', '.heif', '.svg', '.ico'}


class PreviewFanWidget(QWidget):
    MAX_CACHE_ITEMS = 32

    def __init__(self, parent=None):
        super().__init__(parent)
        self.paths = []
        self._scaled_pixmaps = []
        self._source_cache = {}
        self.compact = True
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

    def set_images(self, file_paths):
        images = [path for path in file_paths if Path(path).suffix.lower() in IMAGE_EXTENSIONS]
        self.paths = random.sample(images, 5) if len(images) > 5 else images
        active = set(self.paths)
        self._source_cache = {path: pixmap for path, pixmap in self._source_cache.items() if path in active}
        self._rebuild_scaled_pixmaps()
        self.setVisible(bool(images))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.paths:
            self._rebuild_scaled_pixmaps()

    def _rebuild_scaled_pixmaps(self):
        self._scaled_pixmaps = []
        count = min(len(self.paths), 5)
        if not count:
            self.update()
            return
        if self.compact:
            dx, dy, margin = 10, 6, 3
        else:
            dx, dy, margin = 15, 10, 12
        image_width = self.width() - (count - 1) * dx - (margin * 2)
        image_height = self.height() - (count - 1) * dy - (margin * 2)
        if image_width <= 0 or image_height <= 0:
            self.update()
            return
        for path in self.paths[:count]:
            pixmap = self._source_cache.get(path)
            if pixmap is None:
                pixmap = QPixmap(path)
                self._source_cache[path] = pixmap
                if len(self._source_cache) > self.MAX_CACHE_ITEMS:
                    self._source_cache.pop(next(iter(self._source_cache)))
            if pixmap.isNull():
                self._scaled_pixmaps.append(QPixmap())
                continue
            self._scaled_pixmaps.append(
                pixmap.scaled(int(image_width), int(image_height), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            )
        self.update()

    def paintEvent(self, _event):
        if not self.paths:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        count = min(len(self._scaled_pixmaps), 5)
        if self.compact:
            dx, dy, margin = 10, 6, 3
        else:
            dx, dy, margin = 15, 10, 12
        image_width = self.width() - (count - 1) * dx - (margin * 2)
        image_height = self.height() - (count - 1) * dy - (margin * 2)
        if image_width <= 0 or image_height <= 0:
            return
        total_width = image_width + (count - 1) * dx
        total_height = image_height + (count - 1) * dy
        start_x = (self.width() - total_width) / 2
        start_y = (self.height() - total_height) / 2 + (count - 1) * dy
        for index, pixmap in enumerate(self._scaled_pixmaps[:count]):
            if pixmap.isNull():
                continue
            slot_x = start_x + index * dx
            slot_y = start_y - index * dy
            img_x = slot_x + (image_width - pixmap.width()) / 2
            img_y = slot_y + (image_height - pixmap.height()) / 2
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(255, 255, 255))
            painter.drawRoundedRect(int(img_x) - 4, int(img_y) - 4, pixmap.width() + 8, pixmap.height() + 8, 3, 3)
            painter.drawPixmap(int(img_x), int(img_y), pixmap)


class SelectedPreviewWidget(QWidget):
    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pixmap = QPixmap()
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_pixmap(self, pixmap: QPixmap):
        self._pixmap = pixmap
        self.update()

    def clear_pixmap(self):
        self._pixmap = QPixmap()
        self.update()

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        if self._pixmap.isNull():
            return
        bounds = self.rect().adjusted(18, 12, -18, -12)
        if bounds.width() <= 0 or bounds.height() <= 0:
            return
        scaled = self._pixmap.scaled(
            bounds.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        x = bounds.x() + (bounds.width() - scaled.width()) / 2
        y = bounds.y() + (bounds.height() - scaled.height()) / 2
        painter.drawPixmap(int(x), int(y), scaled)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and not self._pixmap.isNull():
            self.clicked.emit()
            event.accept()
            return
        super().mousePressEvent(event)


class FramelessImageWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.setObjectName('framelessImageWindow')
        self._pixmap = QPixmap()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(0)

        self.preview = SelectedPreviewWidget(self)
        self.preview.setCursor(Qt.CursorShape.ArrowCursor)
        layout.addWidget(self.preview)

    def show_image(self, pixmap: QPixmap):
        if pixmap.isNull():
            return
        self._pixmap = pixmap
        self.preview.set_pixmap(pixmap)

        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        available = screen.availableGeometry()
        max_width = max(200, available.width() - 80)
        max_height = max(200, available.height() - 80)
        target_size = pixmap.size().scaled(max_width, max_height, Qt.AspectRatioMode.KeepAspectRatio)
        window_width = target_size.width() + 36
        window_height = target_size.height() + 36
        self.resize(window_width, window_height)
        self.move(
            available.x() + (available.width() - window_width) // 2,
            available.y() + (available.height() - window_height) // 2,
        )
        self.show()
        self.raise_()
        self.activateWindow()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.close()
            event.accept()
            return
        super().mousePressEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
            event.accept()
            return
        super().keyPressEvent(event)


class ForgePreviewUI(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('rightPanel')
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumWidth(260)
        self._selected_path = ''
        self._selected_pixmap = QPixmap()
        self._image_window = FramelessImageWindow()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        self.top_glass = self._create_glass(layout, 1)
        self.top_glass.setObjectName('previewTopPanel')
        self.mid_glass = self._create_glass(layout, 2)
        self.mid_glass.setObjectName('previewMidPanel')
        self.bottom_glass = self._create_glass(layout, 1)
        self.bottom_glass.setObjectName('previewBottomPanel')

        self.fan_widget = PreviewFanWidget(self.top_glass)

        self.selected_preview = SelectedPreviewWidget()
        self.selected_preview.setObjectName('selectedPreviewSurface')
        self.selected_preview.clicked.connect(self._open_frameless_preview)

        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.top_glass.layout().addWidget(self.fan_widget)
        self.mid_glass.layout().addWidget(self.selected_preview, 1)
        self.bottom_glass.layout().addWidget(self.logo_label, 0, Qt.AlignmentFlag.AlignCenter)

        self._load_logo()
        self.retranslate_ui()

    def _create_glass(self, parent_layout, stretch: int) -> QFrame:
        frame = QFrame(self)
        frame.setObjectName('glassPanel')
        frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(14, 14, 14, 14)
        parent_layout.addWidget(frame, stretch)
        return frame

    def _load_logo(self):
        path = Path(__file__).resolve().parent.parent / 'assets' / 'AyoFORGE.png'
        if path.exists():
            pixmap = QPixmap(str(path))
            if not pixmap.isNull():
                self.logo_label.setPixmap(pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.selected_preview.update()

    def update_context_files(self, paths: list[str]):
        self.fan_widget.set_images(paths)

    def select_file(self, path: str):
        self._selected_path = path
        if not path:
            self._selected_pixmap = QPixmap()
            self.selected_preview.clear_pixmap()
            return
        pixmap = QPixmap(path)
        if pixmap.isNull():
            self._selected_pixmap = QPixmap()
            self.selected_preview.clear_pixmap()
            return
        self._selected_pixmap = pixmap
        self.selected_preview.set_pixmap(self._selected_pixmap)

    def retranslate_ui(self):
        return None

    def _open_frameless_preview(self):
        if self._selected_pixmap.isNull():
            return
        self._image_window.setStyleSheet(self.styleSheet())
        self._image_window.show_image(self._selected_pixmap)
