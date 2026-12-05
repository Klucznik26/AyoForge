from pathlib import Path

from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtWidgets import QAbstractItemView, QApplication, QDialog, QFrame, QHBoxLayout, QLabel, QMenu, QPushButton, QScrollArea, QSizePolicy, QSlider, QVBoxLayout, QWidget

from core.forge_settings_logic import SettingsLogic
from gui.forge_signature_ui import SignatureUI
from gui.forge_quick_preview_ui import PreviewFanWidget
from gui.forge_file_cards_ui import FileCardList


IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.bmp', '.webp', '.tiff', '.gif', '.avif', '.heic', '.heif', '.svg', '.ico'}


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
    file_selected = Signal(str)
    selection_changed = Signal(list)
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('rightPanel')
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumWidth(260)
        self.paths = []
        self._selected_path = ''
        self._selected_pixmap = QPixmap()
        self._image_window = FramelessImageWindow()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        self.top_glass = self._create_glass(layout, 0)
        self.top_glass.setObjectName('previewTopPanel')
        self.top_glass.setMinimumHeight(155)
        self.top_glass.setMaximumHeight(205)
        self.mid_glass = self._create_glass(layout, 1)
        self.mid_glass.setObjectName('previewMidPanel')
        self.bottom_glass = SignatureUI(self)
        layout.addWidget(self.bottom_glass, 0)

        self.fan_widget = PreviewFanWidget(self.top_glass)

        self.selected_preview = SelectedPreviewWidget()
        self.selected_preview.setObjectName('selectedPreviewSurface')
        self.selected_preview.clicked.connect(self._open_frameless_preview)

        self.top_glass.layout().addWidget(self.fan_widget)
        self.selected_preview.hide()
        self.file_list = FileCardList(self.mid_glass)
        self.file_list.setObjectName('fileList')
        self.mid_glass.layout().addWidget(self.file_list)
        self.file_list.currentRowChanged.connect(self._select_row)
        self.file_list.itemSelectionChanged.connect(self._emit_selection)
        self.file_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.file_list.customContextMenuRequested.connect(self._context_menu)
        self.file_list.itemDoubleClicked.connect(lambda _item: self._open_frameless_preview())
        self.fan_widget.step_requested.connect(self._step)
        self.fan_widget.sort_requested.connect(self._open_frameless_preview)
        self.retranslate_ui()

    def _create_glass(self, parent_layout, stretch: int) -> QFrame:
        frame = QFrame(self)
        frame.setObjectName('glassPanel')
        frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(8, 8, 8, 8)
        parent_layout.addWidget(frame, stretch)
        return frame

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.selected_preview.update()

    def update_context_files(self, paths: list[str]):
        self.paths = [str(path) for path in paths if Path(path).suffix.lower() in IMAGE_EXTENSIONS]
        row = self.paths.index(self._selected_path) if self._selected_path in self.paths else (0 if self.paths else -1)
        with QSignalBlocker(self.file_list):
            self.file_list.set_paths(self.paths)
            self.file_list.setCurrentRow(row)
        self.fan_widget.set_images(self.paths, max(0, row))
        self.select_file(self.paths[row] if row >= 0 else '')

    def set_scan_mode(self, action):
        self.file_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection if action == 'scan' else QAbstractItemView.SelectionMode.SingleSelection)

    def _context_menu(self, pos):
        paths = [self.paths[self.file_list.row(item)] for item in self.file_list.selectedItems()
                 if 0 <= self.file_list.row(item) < len(self.paths)]
        if len(paths) != 2:
            return
        menu = QMenu(self.file_list)
        compare = menu.addAction(SettingsLogic.tr('analysis_compare', 'Compare images'))
        if menu.exec(self.file_list.viewport().mapToGlobal(pos)) == compare:
            self._compare_images(paths)

    def _compare_images(self, paths):
        dialog = QDialog(self)
        dialog.setWindowTitle(SettingsLogic.tr('analysis_compare', 'Compare images'))
        dialog.resize(1000, 650)
        layout = QVBoxLayout(dialog)
        panes = QHBoxLayout()
        layout.addLayout(panes, 1)
        images = []
        for path in paths:
            column = QVBoxLayout()
            image = QPixmap(path)
            name = QLabel(f"{Path(path).name} — {image.width()} × {image.height()}")
            name.setWordWrap(True)
            column.addWidget(name)
            scroll = QScrollArea(dialog)
            scroll.setWidgetResizable(False)
            scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label = QLabel()
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            scroll.setWidget(label)
            column.addWidget(scroll, 1)
            panes.addLayout(column, 1)
            images.append((image, label, scroll))
        zoom = QSlider(Qt.Orientation.Horizontal)
        zoom.setRange(10, 300)
        zoom.setValue(100)
        percent = QLabel()
        controls = QHBoxLayout()
        controls.addWidget(percent)
        controls.addWidget(zoom, 1)
        close = QPushButton(SettingsLogic.tr('exit', 'Close'))
        close.clicked.connect(dialog.accept)
        controls.addWidget(close)
        layout.addLayout(controls)

        def update(value):
            percent.setText(f"{value}%")
            for image, label, scroll in images:
                if image.isNull():
                    label.setText(SettingsLogic.tr('analysis_unreadable', 'Unreadable'))
                    label.adjustSize()
                    continue
                pixmap = image.scaled(max(1, image.width() * value // 100),
                                      max(1, image.height() * value // 100),
                                      Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation)
                label.setPixmap(pixmap)
                label.resize(pixmap.size())
        zoom.valueChanged.connect(update)
        initial = min(100, max(10, min(44000 // max(1, image.width())
                                       for image, _, _ in images)))
        zoom.setValue(initial)
        update(initial)
        dialog.exec()

    def _emit_selection(self):
        self.selection_changed.emit([self.paths[self.file_list.row(item)] for item in self.file_list.selectedItems() if 0 <= self.file_list.row(item) < len(self.paths)])

    def select_all(self):
        self.file_list.selectAll()
        self._emit_selection()

    def _select_row(self, row):
        if 0 <= row < len(self.paths):
            self.select_file(self.paths[row], sync_list=False)
            self.file_selected.emit(self.paths[row])

    def _step(self, delta):
        if self.paths:
            self.file_list.setCurrentRow(max(0, min(len(self.paths)-1, self.file_list.currentRow()+delta)))

    def select_file(self, path: str, sync_list=True):
        path = str(path) if path else ''
        self._selected_path = path
        row = self.paths.index(path) if path in self.paths else -1
        if sync_list and self.file_list.currentRow() != row:
            with QSignalBlocker(self.file_list):
                self.file_list.setCurrentRow(row)
        if row >= 0:
            self.fan_widget.set_current(row)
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
