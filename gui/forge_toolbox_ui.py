from pathlib import Path

from PySide6.QtCore import QEasingCurve, Property, QPropertyAnimation, Qt, Signal
from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QCheckBox, QComboBox, QSpinBox, QFrame, QHBoxLayout, QLabel, QListWidget, QPushButton, QSizePolicy, QVBoxLayout, QWidget

from core.forge_settings_logic import SettingsLogic
from core.forge_theme_selector_logic import ThemeSelectorLogic
from core.forge_toolbox_logic import ForgeToolboxLogic
from gui.forge_mode_selector_ui import ForgeModeSelector


IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.bmp', '.webp', '.tiff', '.gif', '.avif', '.heic', '.heif', '.svg', '.ico'}
TOP_PANEL_HEIGHT = 100
MIDDLE_PANEL_HEIGHT = 250
BOTTOM_PANEL_HEIGHT = 174


class AnimatedHorizontalSwitch(QWidget):
    toggled = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._copy_mode = True
        self._position = 0.0
        self._hovered = False
        self._animation = QPropertyAnimation(self, b'position', self)
        self._animation.setDuration(260)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(58, 28)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.set_copy_mode(not self._copy_mode)
            event.accept()
            return
        super().mousePressEvent(event)

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, _event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        # Rotate the original glass switch; reverse travel so copy is on the left.
        painter.translate(self.width(), 0)
        painter.rotate(90)

        outer_rect = QRectF(3.0, 2.0, self.height() - 6.0, self.width() - 4.0)
        track_rect = QRectF(5.0, 4.0, self.height() - 10.0, self.width() - 8.0)
        knob_size = 16.0
        travel = max(0.0, track_rect.height() - knob_size - 4.0)
        knob_x = track_rect.x() + (track_rect.width() - knob_size) / 2.0
        knob_y = track_rect.y() + 2.0 + (travel * (1.0 - self._position))

        neon = QColor('#04E38A')
        glow_strength = 1.0 if self._copy_mode else (0.35 if self._hovered else 0.0)
        if glow_strength > 0.0:
            for extra, alpha in ((7, int(42 * glow_strength)), (4, int(78 * glow_strength))):
                glow = QColor(neon)
                glow.setAlpha(alpha)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(glow)
                painter.drawRoundedRect(
                    outer_rect.adjusted(-extra / 2, -extra, extra / 2, extra),
                    20.0 + extra / 2,
                    20.0 + extra / 2,
                )

        shell_grad = QLinearGradient(track_rect.topLeft(), track_rect.bottomLeft())
        if self._copy_mode:
            shell_grad.setColorAt(0.0, QColor(16, 54, 42))
            shell_grad.setColorAt(0.45, QColor(7, 112, 73))
            shell_grad.setColorAt(1.0, QColor(3, 170, 103))
            border = QColor(151, 255, 212, 170 if self._hovered else 130)
        else:
            shell_grad.setColorAt(0.0, QColor(68, 76, 86))
            shell_grad.setColorAt(0.5, QColor(54, 61, 70))
            shell_grad.setColorAt(1.0, QColor(34, 40, 47))
            border = QColor(210, 220, 228, 90 if self._hovered else 55)

        painter.setPen(QPen(border, 1.2))
        painter.setBrush(shell_grad)
        painter.drawRoundedRect(track_rect, 15.0, 15.0)

        highlight_rect = track_rect.adjusted(2, 2, -2, -(track_rect.height() - 13))
        highlight_grad = QLinearGradient(highlight_rect.topLeft(), highlight_rect.bottomLeft())
        highlight_grad.setColorAt(0.0, QColor(255, 255, 255, 80 if self._copy_mode else 45))
        highlight_grad.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(highlight_grad)
        painter.drawRoundedRect(highlight_rect, 8.0, 8.0)

        knob_rect = QRectF(knob_x, knob_y, knob_size, knob_size)
        painter.setBrush(QColor(0, 0, 0, 55))
        painter.drawEllipse(knob_rect.adjusted(1.5, 2.5, 1.5, 2.5))

        knob_grad = QLinearGradient(knob_rect.topLeft(), knob_rect.bottomLeft())
        knob_grad.setColorAt(0.0, QColor('#FFFFFF'))
        knob_grad.setColorAt(0.55, QColor('#F4F8FC'))
        knob_grad.setColorAt(1.0, QColor('#DCE6F1'))
        painter.setPen(QPen(QColor(255, 255, 255, 210), 1.0))
        painter.setBrush(knob_grad)
        painter.drawEllipse(knob_rect)

        inner_gloss = knob_rect.adjusted(3, 2, -3, -(knob_rect.height() - 9))
        gloss_grad = QLinearGradient(inner_gloss.topLeft(), inner_gloss.bottomLeft())
        gloss_grad.setColorAt(0.0, QColor(255, 255, 255, 190))
        gloss_grad.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(gloss_grad)
        painter.drawRoundedRect(inner_gloss, 5.0, 5.0)

    def is_copy_mode(self) -> bool:
        return self._copy_mode

    def set_copy_mode(self, value: bool):
        if self._copy_mode == value:
            return
        self._copy_mode = value
        self._animation.stop()
        self._animation.setStartValue(self._position)
        self._animation.setEndValue(0.0 if value else 1.0)
        self._animation.start()
        self.toggled.emit(value)

    def get_position(self) -> float:
        return self._position

    def set_position(self, value: float):
        self._position = value
        self.update()

    position = Property(float, get_position, set_position)


class ForgeToolboxUI(QFrame):
    select_directory_requested = Signal()
    source_directory_changed = Signal(str)
    action_selected = Signal(str)
    sort_mode_selected = Signal(str)
    rename_mode_selected = Signal(str)
    include_subdirectories_changed = Signal(bool)
    operation_mode_changed = Signal(bool)
    merge_directories_changed = Signal(list)
    duplicate_analysis_requested = Signal(str, int)
    integrity_requested = Signal(bool, bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('leftPanel')
        self.setFixedWidth(200)
        self._directory_selected = False
        self._selected_directory = ''
        self._active_action = None
        self._sort_mode = 'extension'
        self._rename_mode = 'single'
        self._include_subdirectories = False
        self._merge_directories = set()
        self.top_panel = None
        self.middle_panel = None
        self.bottom_panel = None
        self.top_label = None
        self.middle_label = None
        self.bottom_label = None
        self.btn_select_directory = None
        self.mode_label_copy = None
        self.mode_switch = None
        self.mode_label_move = None
        self.btn_duplicates = None
        self.btn_scan = None
        self.btn_sort = None
        self.btn_merge_catalogs = None
        self.btn_rename = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 15, 10, 10)
        layout.setSpacing(8)

        self.top_panel = self._create_section()
        self.top_panel.setObjectName('modeSection')
        self.middle_panel = self._create_section()
        self.middle_panel.setObjectName('analysisSection')
        self.middle_panel.layout().setContentsMargins(8, 8, 8, 8)
        self.middle_panel.layout().setSpacing(6)
        self.bottom_panel = self._create_section()
        self.bottom_panel.setObjectName('operationsSection')

        self.top_label = self._create_section_label()
        self.middle_label = self._create_section_label()
        self.bottom_label = self._create_section_label()
        for label in (self.top_label, self.middle_label, self.bottom_label):
            label.setMinimumHeight(18)

        self.btn_select_directory = QPushButton()
        self.btn_select_directory.setObjectName('runButton')
        self.btn_select_directory.setMinimumHeight(42)
        self.btn_select_directory.setMaximumHeight(42)
        self.btn_select_directory.clicked.connect(self.select_directory_requested.emit)
        self.top_panel.layout().addWidget(self.btn_select_directory)
        self.mode_label_copy = QLabel()
        self.mode_label_copy.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.mode_switch = AnimatedHorizontalSwitch(self.top_panel)
        self.mode_switch.toggled.connect(self._update_mode_labels)
        self.mode_switch.toggled.connect(self.operation_mode_changed.emit)
        self.mode_label_move = QLabel()
        self.mode_label_move.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.top_panel.layout().setContentsMargins(8, 8, 8, 8)
        self.top_panel.layout().setSpacing(6)
        mode_row = QHBoxLayout()
        mode_row.setContentsMargins(0, 0, 0, 0)
        mode_row.setSpacing(3)
        for label in (self.mode_label_copy, self.mode_label_move):
            label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            font = label.font()
            font.setPixelSize(11)
            label.setFont(font)
        mode_row.addWidget(self.mode_label_copy, 1)
        mode_row.addWidget(self.mode_switch, 0, Qt.AlignmentFlag.AlignCenter)
        mode_row.addWidget(self.mode_label_move, 1)
        self.top_panel.layout().addLayout(mode_row)

        self.btn_scan = self._create_action_button(choice_button=True)
        self.btn_duplicates = self._create_action_button(choice_button=True)
        self.btn_integrity = self._create_action_button(choice_button=True)
        self.btn_integrity.clicked.connect(lambda: self._set_active_action('integrity'))
        self.btn_sort = self._create_action_button(choice_button=True)
        self.btn_merge_catalogs = self._create_action_button(choice_button=True)
        self.btn_rename = self._create_action_button(choice_button=True)

        self.btn_scan.clicked.connect(lambda: self._set_active_action('scan'))
        self.btn_duplicates.clicked.connect(lambda: self._set_active_action('duplicates'))
        self.btn_sort.clicked.connect(lambda: self._set_active_action('sort'))
        self.btn_merge_catalogs.clicked.connect(lambda: self._set_active_action('merge'))
        self.btn_rename.clicked.connect(lambda: self._set_active_action('rename'))

        self.middle_panel.layout().addWidget(self.btn_scan)
        self.middle_panel.layout().addWidget(self.btn_duplicates)
        self.middle_panel.layout().addWidget(self.btn_integrity)
        self.middle_panel.layout().addWidget(self.btn_sort)
        self.middle_panel.layout().addWidget(self.btn_merge_catalogs)
        self.middle_panel.layout().addWidget(self.btn_rename)

        layout.addWidget(self.top_label)
        layout.addWidget(self.top_panel)
        layout.addWidget(self.middle_label)
        layout.addWidget(self.middle_panel)
        layout.addWidget(self.bottom_label)
        layout.addWidget(self.bottom_panel, 1)

        self._apply_fixed_section_sizes()
        self._update_action_buttons_state()
        self.retranslate_ui()

    def _create_section(self) -> QFrame:
        panel = QFrame(self)
        panel.setObjectName('toolboxSection')
        panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        return panel

    def _create_section_label(self) -> QLabel:
        label = QLabel(self)
        label.setObjectName('sectionLabel')
        return label

    def _apply_fixed_section_sizes(self):
        self.top_panel.setFixedHeight(TOP_PANEL_HEIGHT)
        self.middle_panel.setFixedHeight(MIDDLE_PANEL_HEIGHT)
        self.bottom_panel.setMinimumHeight(100)
        self.bottom_panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def _create_action_button(self, choice_button: bool = False) -> QPushButton:
        button = QPushButton()
        button.setObjectName('runButton')
        button.setCheckable(True)
        if choice_button:
            button.setProperty('choiceButton', True)
        button.setStyleSheet('padding: 2px 3px;')
        button.setMinimumHeight(29)
        button.setMaximumHeight(29)
        return button

    def _update_mode_labels(self, copy_mode: bool):
        active_color = '#04E38A'
        inactive_color = '#C0392B'
        self.mode_label_copy.setStyleSheet(f'color: {active_color if copy_mode else inactive_color};')
        self.mode_label_move.setStyleSheet(f'color: {inactive_color if copy_mode else active_color};')

    def _update_action_buttons_state(self):
        enabled = self._directory_selected
        for button in (
            self.btn_scan,
            self.btn_duplicates,
            self.btn_integrity,
            self.btn_sort,
            self.btn_merge_catalogs,
            self.btn_rename,
        ):
            button.setEnabled(enabled)

    def _set_active_action(self, action: str):
        if not self._directory_selected:
            return
        self._active_action = action
        self._sync_action_buttons()
        self._refresh_bottom_panel()
        self.action_selected.emit(action)
        self.sort_mode_selected.emit(self._sort_mode if action == 'sort' else '')

    def _sync_action_buttons(self):
        mapping = {
            'scan': self.btn_scan,
            'duplicates': self.btn_duplicates,
            'integrity': self.btn_integrity,
            'sort': self.btn_sort,
            'merge': self.btn_merge_catalogs,
            'rename': self.btn_rename,
        }
        for action, button in mapping.items():
            button.setChecked(action == self._active_action)

    def _clear_bottom_panel(self):
        layout = self.bottom_panel.layout()
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child_layout = item.layout()
            if widget is not None:
                widget.deleteLater()
            elif child_layout is not None:
                self._delete_layout(child_layout)

    def _delete_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child_layout = item.layout()
            if widget is not None:
                widget.deleteLater()
            elif child_layout is not None:
                self._delete_layout(child_layout)

    def _refresh_bottom_panel(self):
        self._clear_bottom_panel()
        if not self._directory_selected or not self._active_action:
            return
        if self._active_action == 'scan':
            self._build_scan_view()
        elif self._active_action == 'duplicates':
            self._build_duplicates_view()
        elif self._active_action == 'integrity':
            self._build_integrity_view()
        elif self._active_action == 'sort':
            self._build_sort_view()
        elif self._active_action == 'merge':
            self._build_merge_view()
        elif self._active_action == 'rename':
            self._build_rename_view()

    def _build_scan_view(self):
        directories = self._find_image_directories()
        if not directories:
            self.bottom_panel.layout().addWidget(self._create_info_label(SettingsLogic.tr('bottom_no_image_dirs')))
            self.bottom_panel.layout().addStretch()
            return
        title = self._create_info_label(SettingsLogic.tr('bottom_scan_title'))
        title.setObjectName('startupStatus')
        self.bottom_panel.layout().addWidget(title)
        listing = QListWidget(self.bottom_panel)
        listing.setObjectName('toolboxList')
        listing.addItems(directories)
        self.bottom_panel.layout().addWidget(listing)

    def _build_sort_view(self):
        options = (
            ('extension', 'bottom_sort_by_extension'),
            ('resolution', 'bottom_sort_by_resolution'),
            ('orientation', 'bottom_sort_by_orientation'),
        )
        for mode, key in options:
            button = self._create_action_button()
            button.setCheckable(False)
            button.setText(SettingsLogic.tr(key))
            button.clicked.connect(lambda _checked=False, value=mode: self._set_sort_mode(value))
            self.bottom_panel.layout().addWidget(button)
        self.bottom_panel.layout().addStretch()

    def _build_duplicates_view(self):
        layout = self.bottom_panel.layout()
        mode = ForgeModeSelector(self.bottom_panel)
        mode.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        mode.setMinimumContentsLength(8)
        for key, label in [('exact', 'Exact files'), ('pixels', 'Identical pixels'),
                           ('visual', 'Visual duplicates'), ('similar', 'Similar images')]:
            mode.addItem(SettingsLogic.tr('analysis_' + key, label), key)
        threshold = QSpinBox(self.bottom_panel)
        threshold.setRange(50, 100)
        threshold.setSuffix('%')
        threshold.setValue(95)
        threshold.setEnabled(False)
        def changed():
            code = mode.currentData()
            threshold.setEnabled(code in ('visual', 'similar'))
            threshold.setValue(95 if code == 'visual' else 85)
        mode.currentIndexChanged.connect(changed)
        run = QPushButton(SettingsLogic.tr('analysis_run', 'Analyze'))
        run.clicked.connect(lambda: self.duplicate_analysis_requested.emit(mode.currentData(), threshold.value()))
        layout.addWidget(mode)
        layout.addWidget(threshold)
        layout.addWidget(run)
        layout.addStretch()

    def _build_integrity_view(self):
        layout = self.bottom_panel.layout()
        full = QCheckBox(SettingsLogic.tr('analysis_decode', 'Decode image'))
        full.setChecked(True)
        ext = QCheckBox(SettingsLogic.tr('analysis_extension', 'Check extension'))
        ext.setChecked(True)
        run = QPushButton(SettingsLogic.tr('analysis_run', 'Analyze'))
        run.clicked.connect(lambda: self.integrity_requested.emit(full.isChecked(), ext.isChecked()))
        layout.addWidget(full)
        layout.addWidget(ext)
        layout.addWidget(run)
        layout.addStretch()


    def _build_merge_view(self):
        directories = self._find_image_directories(include_source=False)
        if not directories:
            self.bottom_panel.layout().addWidget(self._create_info_label(SettingsLogic.tr('bottom_no_image_dirs')))
            self.bottom_panel.layout().addStretch()
            return
        title = self._create_info_label(SettingsLogic.tr('bottom_merge_title'))
        title.setObjectName('startupStatus')
        self.bottom_panel.layout().addWidget(title)
        for directory in directories:
            checkbox = QCheckBox(directory, self.bottom_panel)
            checkbox.setChecked(directory in self._merge_directories)
            checkbox.toggled.connect(lambda checked, value=directory: self._toggle_merge_directory(value, checked))
            self.bottom_panel.layout().addWidget(checkbox)
        self.bottom_panel.layout().addStretch()

    def _build_rename_view(self):
        options = (
            ('single', 'bottom_rename_single'),
            ('multi', 'bottom_rename_multi'),
        )
        for mode, key in options:
            button = self._create_action_button()
            button.setCheckable(False)
            button.setText(SettingsLogic.tr(key))
            button.clicked.connect(lambda _checked=False, value=mode: self._set_rename_mode(value))
            self.bottom_panel.layout().addWidget(button)
        self.bottom_panel.layout().addStretch()

    def _create_info_label(self, text: str) -> QLabel:
        label = QLabel(text, self.bottom_panel)
        label.setWordWrap(True)
        label.setProperty('secondary', True)
        return label

    def _find_image_directories(self, include_source: bool = True) -> list[str]:
        return ForgeToolboxLogic.find_image_directories(self._selected_directory, IMAGE_EXTENSIONS, include_source)

    def _is_internal_forge_directory(self, directory: Path, source: Path) -> bool:
        return ForgeToolboxLogic.is_internal_forge_directory(directory, source)

    def _set_sort_mode(self, mode: str):
        self._sort_mode = mode
        self.sort_mode_selected.emit(mode)

    def _set_rename_mode(self, mode: str):
        self._rename_mode = mode
        self.rename_mode_selected.emit(mode)

    def _set_include_subdirectories(self, enabled: bool):
        if self._include_subdirectories == enabled:
            return
        self._include_subdirectories = enabled
        self.include_subdirectories_changed.emit(enabled)

    def _toggle_merge_directory(self, directory: str, checked: bool):
        if checked:
            self._merge_directories.add(directory)
        else:
            self._merge_directories.discard(directory)
        self.merge_directories_changed.emit(sorted(self._merge_directories))

    def set_directory_selected(self, selected: bool):
        self._directory_selected = selected
        self._update_action_buttons_state()
        if not selected:
            self._active_action = None
            self._merge_directories.clear()
            self._sync_action_buttons()
        self._refresh_bottom_panel()

    def set_selected_directory(self, path: str):
        if self._selected_directory == path and self._directory_selected == bool(path):
            return
        self._selected_directory = path
        self._merge_directories.clear()
        self.set_directory_selected(bool(path))
        self.btn_select_directory.setToolTip(path)
        self.source_directory_changed.emit(path)
        self.merge_directories_changed.emit([])
        if path and not self._active_action:
            self._set_active_action('scan')

    def retranslate_ui(self):
        self.top_label.setText(SettingsLogic.tr('toolbox_section_mode', 'TRYB'))
        self.middle_label.setText(SettingsLogic.tr('toolbox_section_analysis', 'ANALIZA'))
        self.bottom_label.setText(SettingsLogic.tr('toolbox_section_operations', 'OPERACJE'))
        self.btn_select_directory.setText(SettingsLogic.tr('toolbox_select_directory', 'Wskaż katalog'))
        self.mode_label_copy.setText(SettingsLogic.tr('toolbox_mode_copy', 'Kopiuj'))
        self.mode_label_move.setText(SettingsLogic.tr('toolbox_mode_move', 'Przenieś'))
        self._update_mode_labels(self.mode_switch.is_copy_mode())
        self.btn_scan.setText(SettingsLogic.tr('toolbox_scan_action', 'Przeszukaj'))
        self.btn_duplicates.setText(SettingsLogic.tr('toolbox_duplicates_action', 'Wskaż duplikaty'))
        integrity_label = SettingsLogic.tr('toolbox_integrity_action', 'Integrity check')
        if integrity_label in ('Sprawdź integralność', 'Spr. Integralność'):
            integrity_label = 'Spr. Integralność'
        self.btn_integrity.setText(integrity_label)
        self.btn_integrity.setToolTip(integrity_label)
        self.btn_sort.setText(SettingsLogic.tr('toolbox_sort_action', 'Posortuj'))
        self.btn_merge_catalogs.setText(SettingsLogic.tr('toolbox_merge_catalogs_action', 'Scal katalogi'))
        self.btn_rename.setText(SettingsLogic.tr('toolbox_rename_action', 'Zmień nazwę'))
        self._refresh_bottom_panel()
