import shutil
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from core.forge_image_analysis_logic import duplicate_groups, inspect_image
from core.forge_dumpster_logic import ForgeDumpsterLogic
from core.forge_file_scan_logic import ForgeFileScanLogic, IMAGE_EXTENSIONS
from core.forge_history_logic import ForgeHistoryLogic
from core.forge_operations_logic import ForgeOperationsLogic, OperationResult
from core.forge_settings_logic import SettingsLogic
from gui.forge_preview_ui import SelectedPreviewWidget
from gui.forge_stage_dialogs_ui import (
    ConfirmDialog,
    DestinationDialog,
    MergeOptionsDialog,
    OperationHistoryDialog,
    RenameRuleDialog,
    SortOptionsDialog,
    WarningConfirmDialog,
)


STAGE_TOP_PANEL_HEIGHT = 298
STAGE_MIDDLE_PANEL_HEIGHT = 152
STAGE_BOTTOM_PANEL_HEIGHT = 152


class ForgeStageUI(QFrame):
    preview_files_changed = Signal(list)
    preview_file_selected = Signal(str)
    busy_changed = Signal(bool)
    files_dropped = Signal(list)
    scan_select_all = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('stageColumn')
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._source_directory = ''
        self._dropped_files = None
        self._scan_targets = []
        self._scan_preview = None
        self.setAcceptDrops(True)
        self._active_action = ''
        self._sort_mode = 'extension'
        self._rename_mode = 'single'
        self._include_subdirectories = False
        self._copy_mode = True
        self._merge_directories = []
        self._selected_sort_category = None
        self._folder_icon = None
        self._rename_rule = 'plik_{n}'
        self._last_operation_message = ''
        self._current_selected_path = ''
        self._name_filter = ''
        self._view_sort_mode = 'name_asc'
        self._duplicate_group_index = 0
        self._analysis_groups = None
        self._integrity_results = None
        self._selected_duplicate_paths: set[str] = set()
        self._sort_selected_only = False
        self._sort_damaged_separately = True
        self._sort_damaged_folder_name = 'Uszkodzone'
        self._merge_target_directory_name = 'Scalone_katalogi'
        self._merge_conflict_mode = 'suffix'
        self._operation_history: list[dict[str, str]] = []
        self._busy = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        self.header_panel = self._create_glass_panel()
        self.header_panel.setObjectName('workspaceHeroPanel')
        self.header_content = QWidget(self.header_panel)
        self.header_content_layout = QVBoxLayout(self.header_content)
        self.header_content_layout.setContentsMargins(0, 0, 0, 0)
        self.header_content_layout.setSpacing(10)
        self.header_panel.layout().addWidget(self.header_content, 1)

        self.pipeline_panel = self._create_glass_panel()
        self.pipeline_panel.setObjectName('actionPanel')
        self.pipeline_panel.layout().setContentsMargins(5, 5, 5, 5)
        self.pipeline_actions = QWidget(self.pipeline_panel)
        self.pipeline_actions_layout = QGridLayout(self.pipeline_actions)
        self.pipeline_actions_layout.setContentsMargins(0, 0, 0, 0)
        self.pipeline_actions_layout.setHorizontalSpacing(10)
        self.pipeline_actions_layout.setVerticalSpacing(4)
        self.delete_button = QPushButton()
        self.delete_button.setObjectName('runButton')
        self.delete_button.setMinimumHeight(31)
        self.delete_button.setMaximumHeight(31)
        self.delete_button.setStyleSheet('font-size: 12px;')
        self.delete_button.clicked.connect(self._delete_selected_file)
        self.move_button = QPushButton()
        self.move_button.setMinimumHeight(31)
        self.move_button.setMaximumHeight(31)
        self.move_button.setStyleSheet('font-size: 12px;')
        self.move_button.clicked.connect(self._move_selected_targets)
        self.copy_button = QPushButton()
        self.copy_button.setMinimumHeight(31)
        self.copy_button.setMaximumHeight(31)
        self.copy_button.setStyleSheet('font-size: 12px;')
        self.copy_button.clicked.connect(self._copy_selected_targets)
        self.filter_button = QPushButton()
        self.filter_button.setMinimumHeight(31)
        self.filter_button.setMaximumHeight(31)
        self.filter_button.setStyleSheet('font-size: 12px;')
        self.filter_button.clicked.connect(self._set_filter)
        self.sort_by_button = QPushButton()
        self.sort_by_button.setMinimumHeight(31)
        self.sort_by_button.setMaximumHeight(31)
        self.sort_by_button.setStyleSheet('font-size: 12px;')
        self.sort_by_button.clicked.connect(self._set_view_sort_mode)
        self.select_all_button = QPushButton()
        self.select_all_button.setMinimumHeight(31)
        self.select_all_button.setMaximumHeight(31)
        self.select_all_button.setStyleSheet('font-size: 12px;')
        self.select_all_button.clicked.connect(self._select_all_targets)
        self.restore_deleted_button = QPushButton()
        self.restore_deleted_button.setMinimumHeight(31)
        self.restore_deleted_button.setMaximumHeight(31)
        self.restore_deleted_button.setStyleSheet('font-size: 12px;')
        self.restore_deleted_button.clicked.connect(self._restore_deleted_targets)
        self.permanent_delete_button = QPushButton()
        self.permanent_delete_button.setProperty('dangerAction', True)
        self.permanent_delete_button.setMinimumHeight(31)
        self.permanent_delete_button.setMaximumHeight(31)
        self.permanent_delete_button.setStyleSheet('font-size: 12px;')
        self.permanent_delete_button.clicked.connect(self._permanently_delete_dumpster)
        self.history_button = QPushButton()
        self.history_button.setMinimumHeight(31)
        self.history_button.setMaximumHeight(31)
        self.history_button.setStyleSheet('font-size: 12px;')
        self.history_button.clicked.connect(self._open_operation_history)
        self.create_folder_button = QPushButton()
        self.create_folder_button.setMinimumHeight(31)
        self.create_folder_button.setMaximumHeight(31)
        self.create_folder_button.setStyleSheet('font-size: 12px;')
        self.create_folder_button.clicked.connect(self._create_folder)
        for column in range(3):
            self.pipeline_actions_layout.setColumnStretch(column, 1)
            self.pipeline_actions_layout.setColumnMinimumWidth(column, 0)
        action_buttons = [
            self.delete_button,
            self.move_button,
            self.copy_button,
            self.create_folder_button,
            self.filter_button,
            self.sort_by_button,
            self.select_all_button,
            self.restore_deleted_button,
            self.permanent_delete_button,
            self.history_button,
        ]
        for index, button in enumerate(action_buttons):
            button.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            self.pipeline_actions_layout.addWidget(button, index // 3, index % 3)
        self.include_subdirectories_checkbox = QCheckBox(self.pipeline_panel)
        self.include_subdirectories_checkbox.toggled.connect(self.set_include_subdirectories)
        self.pipeline_actions_layout.addWidget(self.include_subdirectories_checkbox, 3, 1, 1, 2)
        self.pipeline_label = QLabel()
        self.pipeline_label.setWordWrap(True)
        self.pipeline_label.setProperty('secondary', True)
        self.pipeline_label.setVisible(False)
        self.pipeline_panel.layout().addWidget(self.pipeline_actions)
        self.pipeline_panel.layout().addWidget(self.pipeline_label)

        self.output_panel = self._create_glass_panel()
        self.output_panel.setObjectName('metadataPanel')
        self.output_content = QWidget(self.output_panel)
        self.output_content_layout = QVBoxLayout(self.output_content)
        self.output_content_layout.setContentsMargins(0, 0, 0, 0)
        self.output_content_layout.setSpacing(8)
        self.output_panel.layout().addWidget(self.output_content, 1)

        self.header_panel.setMinimumHeight(STAGE_TOP_PANEL_HEIGHT)
        self.pipeline_panel.setFixedHeight(STAGE_MIDDLE_PANEL_HEIGHT)
        self.output_panel.setFixedHeight(STAGE_BOTTOM_PANEL_HEIGHT)

        layout.addWidget(self.header_panel, 1)
        layout.addWidget(self.pipeline_panel)
        layout.addWidget(self.output_panel)
        self._load_folder_icon()
        self.retranslate_ui()

    def resizeEvent(self, event):
        super().resizeEvent(event)

    def _create_glass_panel(self) -> QFrame:
        panel = QFrame(self)
        panel.setObjectName('glassPanel')
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(8, 8, 8, 8)
        panel_layout.setSpacing(10)
        return panel

    def _clear_content(self):
        self._scan_preview = None
        self._scan_targets = []
        layout = self.header_content_layout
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

    def _clear_output_content(self):
        layout = self.output_content_layout
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child_layout = item.layout()
            if widget is not None:
                widget.deleteLater()
            elif child_layout is not None:
                self._delete_layout(child_layout)

    def _load_folder_icon(self):
        path = Path(__file__).resolve().parent.parent / 'assets' / 'ayofolder.png'
        if path.exists():
            pixmap = QPixmap(str(path))
            if not pixmap.isNull():
                self._folder_icon = QIcon(pixmap)

    def set_source_directory(self, path: str):
        if self._source_directory == path:
            return
        self._source_directory = path
        self._analysis_groups = None
        self._integrity_results = None
        self._dropped_files = None
        self._selected_sort_category = None
        self._duplicate_group_index = 0
        self._selected_duplicate_paths.clear()
        self._refresh_content()

    def set_active_action(self, action: str):
        self._active_action = action
        self._analysis_groups = None
        self._integrity_results = None
        if action != 'sort':
            self._selected_sort_category = None
        if action != 'duplicates':
            self._duplicate_group_index = 0
            self._selected_duplicate_paths.clear()
        self._refresh_content()

    def set_sort_mode(self, mode: str):
        if not mode:
            return
        self._sort_mode = mode
        self._selected_sort_category = None
        if self._active_action == 'sort':
            self._refresh_content()

    def set_rename_mode(self, mode: str):
        if not mode:
            return
        self._rename_mode = mode
        if self._active_action == 'rename':
            self._refresh_content()

    def set_include_subdirectories(self, enabled: bool):
        self._include_subdirectories = enabled
        self._analysis_groups = None
        self._integrity_results = None
        if self.include_subdirectories_checkbox.isChecked() != enabled:
            self.include_subdirectories_checkbox.blockSignals(True)
            self.include_subdirectories_checkbox.setChecked(enabled)
            self.include_subdirectories_checkbox.blockSignals(False)
        self.include_subdirectories_checkbox.setVisible(self._active_action in {'scan', 'duplicates', 'sort', 'rename'})
        if self._active_action in {'scan', 'duplicates', 'sort', 'rename'}:
            self._selected_sort_category = None
            self._duplicate_group_index = 0
            self._selected_duplicate_paths.clear()
            self._refresh_content()

    def set_copy_mode(self, enabled: bool):
        self._copy_mode = enabled
        self._update_status_labels()

    def set_merge_directories(self, directories: list[str]):
        self._merge_directories = list(directories)
        if self._active_action == 'merge':
            self._refresh_content()

    def _refresh_content(self):
        self._clear_content()
        if not self._source_directory:
            self._set_selected_file('')
            self.preview_files_changed.emit([])
            self.header_content_layout.addWidget(self._create_info_label(SettingsLogic.tr('stage_select_source')))
            self.header_content_layout.addStretch()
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
        else:
            self._build_placeholder(SettingsLogic.tr('stage_idle_placeholder'))
        self._update_status_labels()

    def _build_placeholder(self, text: str):
        self.preview_files_changed.emit([])
        self._set_selected_file('')
        self.header_content_layout.addWidget(self._create_info_label(text))
        self.header_content_layout.addStretch()

    def _build_scan_view(self):
        files = self._find_image_files()
        if not files:
            self._build_placeholder(SettingsLogic.tr('stage_no_images'))
            return
        self._scan_preview = SelectedPreviewWidget(self.header_content)
        self.header_content_layout.addWidget(self._scan_preview, 1)
        self.preview_files_changed.emit([str(path) for path in files])
        selected = self._current_selected_path
        self._set_selected_file(selected if selected in {str(p) for p in files} else str(files[0]))

    def set_preview_selection(self, path: str):
        if self._active_action == 'scan' and not self._busy:
            self._set_selected_file(path)
            self._update_status_labels()

    def set_scan_targets(self, paths: list):
        self._scan_targets = list(paths) if self._active_action == 'scan' else []

    def set_dropped_files(self, paths):
        self._dropped_files = list(paths) if paths is not None else None
        self._name_filter = ''
        self._current_selected_path = ''
        self._refresh_content()

    def dragEnterEvent(self, event):
        if not self._busy and event.mimeData().hasUrls() and all(u.isLocalFile() for u in event.mimeData().urls()):
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        if not self._busy and event.mimeData().hasUrls():
            self.files_dropped.emit([u.toLocalFile() for u in event.mimeData().urls() if u.isLocalFile()])
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
        else:
            event.ignore()

    def _build_duplicates_view(self):
        groups = self._find_duplicate_groups()
        if self._analysis_groups is None:
            self._build_placeholder(SettingsLogic.tr('analysis_start_hint', 'Choose analysis options and start.'))
            return
        if not groups:
            self._build_placeholder(SettingsLogic.tr('stage_no_duplicates'))
            return

        group = self._current_duplicate_group(groups)
        self._selected_duplicate_paths = {path for path in self._selected_duplicate_paths if path in {str(item) for item in group}}

        controls = QHBoxLayout()
        previous_button = QPushButton(SettingsLogic.tr('stage_back', 'Wstecz'))
        previous_button.setEnabled(self._duplicate_group_index > 0)
        previous_button.clicked.connect(self._show_previous_duplicate_group)
        next_button = QPushButton(SettingsLogic.tr('stage_next', 'Dalej'))
        next_button.setEnabled(self._duplicate_group_index < len(groups) - 1)
        next_button.clicked.connect(lambda: self._show_next_duplicate_group(len(groups)))
        group_label = QLabel(
            SettingsLogic.tr('stage_duplicates_group_info', 'Grupa duplikatów {current}/{total}').format(
                current=self._duplicate_group_index + 1,
                total=len(groups),
            ),
            self.header_panel,
        )
        group_label.setProperty('secondary', True)
        controls.addWidget(previous_button)
        controls.addWidget(group_label)
        controls.addStretch()
        controls.addWidget(next_button)
        self.header_content_layout.addLayout(controls)

        grid_host = QWidget(self.header_panel)
        grid = QGridLayout(grid_host)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(10)
        for index, path in enumerate(group):
            grid.addWidget(self._create_duplicate_card(path), index // 2, index % 2)
        self.header_content_layout.addWidget(grid_host)
        self._update_duplicate_card_states(group)
        self.header_content_layout.addStretch()
        self.preview_files_changed.emit([str(path) for path in group])
        if group:
            selected = next((path for path in group if str(path) in self._selected_duplicate_paths), group[0])
            self._set_selected_file(str(selected))
        else:
            self._set_selected_file('')

    def _current_duplicate_group(self, groups: list[list[Path]] | None = None) -> list[Path]:
        resolved_groups = groups if groups is not None else self._find_duplicate_groups()
        if not resolved_groups:
            return []
        self._duplicate_group_index = max(0, min(self._duplicate_group_index, len(resolved_groups) - 1))
        return resolved_groups[self._duplicate_group_index][:4]

    def _create_duplicate_card(self, path: Path) -> QToolButton:
        card = QToolButton(self.header_panel)
        card.setObjectName('folderTile')
        card.setProperty('duplicateCard', True)
        card.setProperty('duplicatePath', str(path))
        card.setCheckable(True)
        card.setChecked(str(path) in self._selected_duplicate_paths)
        card.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        pixmap = QPixmap(str(path))
        if not pixmap.isNull():
            card.setIcon(QIcon(pixmap.scaled(190, 150, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)))
            card.setIconSize(pixmap.scaled(190, 150, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation).size())
        card.setText(path.name)
        card.clicked.connect(lambda checked=False, value=str(path): self._toggle_duplicate_selection(value, checked))
        return card

    def _update_duplicate_card_states(self, current_group: list[Path]):
        group_paths = {str(path) for path in current_group}
        selected_paths = self._selected_duplicate_paths & group_paths
        can_select_more = len(selected_paths) < max(0, len(group_paths) - 1)
        for card in self.header_content.findChildren(QToolButton):
            if not card.property('duplicateCard'):
                continue
            card_path = card.property('duplicatePath')
            if card_path not in group_paths:
                continue
            card.setEnabled(card.isChecked() or can_select_more)

    def _toggle_duplicate_selection(self, path: str, checked: bool):
        current_group = self._current_duplicate_group()
        current_group_paths = {str(item) for item in current_group}
        selected_in_group = self._selected_duplicate_paths & current_group_paths

        if checked and len(current_group_paths) > 1 and len(selected_in_group) >= len(current_group_paths) - 1:
            button = self.sender()
            if button is not None and hasattr(button, 'setChecked'):
                button.blockSignals(True)
                button.setChecked(False)
                button.blockSignals(False)
            self._last_operation_message = SettingsLogic.tr(
                'stage_duplicates_keep_one',
                'W grupie duplikatów musi pozostać co najmniej jeden obraz.',
            )
            self._rebuild_output_metadata()
            return
        if checked:
            self._selected_duplicate_paths.add(path)
        else:
            self._selected_duplicate_paths.discard(path)
        self._update_duplicate_card_states(current_group)
        self._set_selected_file(path)
        self._update_status_labels()

    def _show_previous_duplicate_group(self):
        if self._duplicate_group_index <= 0:
            return
        self._duplicate_group_index -= 1
        self._selected_duplicate_paths.clear()
        self._refresh_content()

    def _show_next_duplicate_group(self, total_groups: int):
        if self._duplicate_group_index >= total_groups - 1:
            return
        self._duplicate_group_index += 1
        self._selected_duplicate_paths.clear()
        self._refresh_content()

    def _build_sort_view(self):
        categories = self._build_sort_categories()
        if not categories:
            self._build_placeholder(SettingsLogic.tr('stage_no_images'))
            return

        controls = QHBoxLayout()
        options_button = QPushButton(SettingsLogic.tr('stage_sort_options_button'))
        options_button.clicked.connect(self._open_sort_options)
        execute_button = QPushButton(SettingsLogic.tr('stage_sort_execute'))
        execute_button.setObjectName('runButton')
        execute_button.clicked.connect(self._execute_sort)
        controls.addWidget(options_button)
        controls.addStretch()
        controls.addWidget(execute_button)
        self.header_content_layout.addLayout(controls)

        options_label = QLabel(self._sort_options_summary(), self.header_panel)
        options_label.setProperty('secondary', True)
        self.header_content_layout.addWidget(options_label)

        if self._selected_sort_category is None:
            grid_host = QWidget(self.header_panel)
            grid = QGridLayout(grid_host)
            grid.setContentsMargins(0, 0, 0, 0)
            grid.setSpacing(12)
            for index, (name, files) in enumerate(categories.items()):
                grid.addWidget(self._create_folder_tile(name, len(files)), index // 2, index % 2)
            self.header_content_layout.addWidget(grid_host)
            self.header_content_layout.addStretch()
            self.preview_files_changed.emit([str(path) for path in self._find_image_files()])
            self._set_selected_file('')
            return

        files = categories.get(self._selected_sort_category, [])
        header = QHBoxLayout()
        back_button = QPushButton(SettingsLogic.tr('stage_back'))
        back_button.clicked.connect(self._reset_sort_category)
        name_label = QLabel(self._selected_sort_category, self.header_panel)
        name_label.setProperty('secondary', True)
        header.addWidget(back_button)
        header.addWidget(name_label)
        header.addStretch()
        self.header_content_layout.addLayout(header)

        file_list = QListWidget(self.header_panel)
        file_list.setObjectName('toolboxList')
        file_list.setProperty('selectionContext', 'sort_files')
        file_list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        for path in files:
            item = QListWidgetItem(str(path.relative_to(Path(self._source_directory))))
            item.setData(Qt.ItemDataRole.UserRole, str(path))
            file_list.addItem(item)
        file_list.currentItemChanged.connect(self._handle_generic_list_selection)
        self.header_content_layout.addWidget(file_list)
        self.preview_files_changed.emit([str(path) for path in files])
        self._set_selected_file(str(files[0]) if files else '')

    def _create_folder_tile(self, name: str, count: int) -> QToolButton:
        button = QToolButton(self.header_panel)
        button.setObjectName('folderTile')
        button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
        if self._folder_icon is not None:
            button.setIcon(self._folder_icon)
            button.setIconSize(button.iconSize().expandedTo(QPixmap(64, 64).size()))
        button.setText(f'{name}\n{count}')
        button.clicked.connect(lambda checked=False, value=name: self._select_sort_category(value))
        return button

    def _build_merge_view(self):
        info_key = 'stage_merge_selected' if self._merge_directories else 'stage_merge_none_selected'
        info = self._create_info_label(SettingsLogic.tr(info_key))
        self.header_content_layout.addWidget(info)

        options_row = QHBoxLayout()
        options_button = QPushButton(SettingsLogic.tr('stage_merge_options_button'))
        options_button.clicked.connect(self._open_merge_options)
        options_row.addWidget(options_button)
        options_row.addStretch()
        self.header_content_layout.addLayout(options_row)

        options_label = QLabel(self._merge_options_summary(), self.header_panel)
        options_label.setProperty('secondary', True)
        self.header_content_layout.addWidget(options_label)

        if self._merge_directories:
            listing = QListWidget(self.header_panel)
            listing.setObjectName('toolboxList')
            listing.setProperty('selectionContext', 'merge_dirs')
            listing.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
            listing.addItems(self._merge_directories)
            self.header_content_layout.addWidget(listing)

        execute_button = QPushButton(SettingsLogic.tr('stage_merge_execute'))
        execute_button.setObjectName('runButton')
        execute_button.setEnabled(bool(self._merge_directories))
        execute_button.clicked.connect(self._execute_merge)
        self.header_content_layout.addWidget(execute_button)
        self.header_content_layout.addStretch()
        self.preview_files_changed.emit([])
        self._set_selected_file('')

    def _build_rename_view(self):
        if self._rename_mode == 'multi':
            self._build_rename_multi_view()
        else:
            self._build_rename_single_view()

    def _build_rename_single_view(self):
        files = self._find_image_files()
        if not files:
            self._build_placeholder(SettingsLogic.tr('stage_no_images'))
            return
        info = self._create_info_label(SettingsLogic.tr('stage_rename_single_info'))
        self.header_content_layout.addWidget(info)
        listing = QListWidget(self.header_panel)
        listing.setObjectName('toolboxList')
        listing.setProperty('selectionContext', 'rename_single')
        listing.setSelectionMode(QListWidget.SelectionMode.SingleSelection)
        listing.setEditTriggers(QListWidget.EditTrigger.DoubleClicked | QListWidget.EditTrigger.EditKeyPressed)
        for path in files:
            item = QListWidgetItem(path.name)
            item.setData(Qt.ItemDataRole.UserRole, str(path))
            item.setData(Qt.ItemDataRole.UserRole + 1, path.name)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsEditable)
            listing.addItem(item)
        listing.itemChanged.connect(self._rename_single_item)
        listing.currentItemChanged.connect(self._handle_single_rename_selection)
        self.header_content_layout.addWidget(listing)
        self.preview_files_changed.emit([str(path) for path in files])
        self._set_selected_file(str(files[0]) if files else '')

    def _rename_single_item(self, item: QListWidgetItem):
        original_path = Path(item.data(Qt.ItemDataRole.UserRole))
        previous_name = item.data(Qt.ItemDataRole.UserRole + 1) or original_path.name
        new_name = item.text().strip()
        if not new_name or new_name == previous_name:
            item.setText(previous_name)
            return
        try:
            result = self._run_while_busy(
                lambda: ForgeOperationsLogic.rename_files(
                    self._source_directory,
                    [original_path],
                    {str(original_path): new_name},
                    self._copy_mode,
                    self._include_subdirectories,
                )
            )
        except Exception as exc:
            QMessageBox.warning(self, SettingsLogic.tr('info_title'), str(exc))
            item.setText(previous_name)
            return
        self._display_result(result)
        self._refresh_content()

    def _build_rename_multi_view(self):
        files = self._find_image_files()
        if not files:
            self._build_placeholder(SettingsLogic.tr('stage_no_images'))
            return
        controls = QHBoxLayout()
        rule_button = QPushButton(SettingsLogic.tr('stage_rule_button'))
        rule_button.clicked.connect(self._prompt_rename_rule)
        apply_button = QPushButton(SettingsLogic.tr('stage_apply_rule'))
        apply_button.clicked.connect(lambda: self._apply_rename_rule(listing))
        controls.addWidget(rule_button)
        controls.addWidget(apply_button)
        controls.addStretch()
        self.header_content_layout.addLayout(controls)

        rule_label = QLabel(
            SettingsLogic.tr('stage_rule_current').format(rule=self._rename_rule),
            self.header_panel,
        )
        rule_label.setProperty('secondary', True)
        self.header_content_layout.addWidget(rule_label)

        listing = QListWidget(self.header_panel)
        listing.setObjectName('toolboxList')
        listing.setProperty('selectionContext', 'rename_multi')
        listing.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        for path in files:
            item = QListWidgetItem(path.name)
            item.setData(Qt.ItemDataRole.UserRole, str(path))
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
            item.setCheckState(Qt.CheckState.Unchecked)
            listing.addItem(item)
        listing.itemClicked.connect(self._handle_multi_rename_item_click)
        listing.currentItemChanged.connect(self._handle_multi_rename_selection)
        self.header_content_layout.addWidget(listing)
        self.preview_files_changed.emit([str(path) for path in files])
        self._set_selected_file(str(files[0]) if files else '')

    def _handle_file_list_selection(self, index: int, items: list[Path]):
        if 0 <= index < len(items):
            self._set_selected_file(str(items[index]))

    def _handle_generic_list_selection(self, current: QListWidgetItem, _previous: QListWidgetItem):
        if current is None:
            return
        path = current.data(Qt.ItemDataRole.UserRole)
        if path:
            self._set_selected_file(path)

    def _handle_single_rename_selection(self, current: QListWidgetItem, _previous: QListWidgetItem):
        if current is None:
            return
        path = current.data(Qt.ItemDataRole.UserRole)
        if path:
            self._set_selected_file(path)

    def _handle_multi_rename_selection(self, current: QListWidgetItem, _previous: QListWidgetItem):
        if current is None:
            return
        path = current.data(Qt.ItemDataRole.UserRole)
        if path:
            self._set_selected_file(path)

    def _handle_multi_rename_item_click(self, item: QListWidgetItem):
        if item is None:
            return
        path = item.data(Qt.ItemDataRole.UserRole)
        if path:
            self._set_selected_file(path)

    def _prompt_rename_rule(self):
        dialog = RenameRuleDialog(self, self.styleSheet(), self._rename_rule)
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.rule_value().strip():
            self._rename_rule = dialog.rule_value().strip()
            self._refresh_content()

    def _apply_rename_rule(self, listing: QListWidget):
        checked_items = []
        for index in range(listing.count()):
            item = listing.item(index)
            if item is not None and item.checkState() == Qt.CheckState.Checked:
                checked_items.append(item)
        if not checked_items:
            return
        rule = self._rename_rule
        name_map = {}
        stamp = datetime.now()
        date_value = stamp.strftime('%Y-%m-%d')
        time_value = stamp.strftime('%H-%M-%S')
        for index, item in enumerate(checked_items, start=1):
            original_path = Path(item.data(Qt.ItemDataRole.UserRole))
            stem = (
                rule.replace('{n}', str(index))
                .replace('{date}', date_value)
                .replace('{time}', time_value)
                .replace('{name}', original_path.stem)
            )
            if '{ext}' in stem:
                new_name = stem.replace('{ext}', original_path.suffix.lstrip('.'))
            else:
                new_name = f'{stem}{original_path.suffix}'
            if new_name.strip():
                name_map[str(original_path)] = new_name
        if not name_map:
            return
        try:
            result = self._run_while_busy(
                lambda: ForgeOperationsLogic.rename_files(
                    self._source_directory,
                    [Path(path) for path in name_map],
                    name_map,
                    self._copy_mode,
                    self._include_subdirectories,
                )
            )
        except Exception as exc:
            QMessageBox.warning(self, SettingsLogic.tr('info_title'), str(exc))
            return
        self._display_result(result)
        self._refresh_content()

    def _select_sort_category(self, category: str):
        self._selected_sort_category = category
        self._refresh_content()

    def _reset_sort_category(self):
        self._selected_sort_category = None
        self._refresh_content()

    def _build_sort_categories(self) -> dict[str, list[Path]]:
        if self._dropped_files is not None:
            categories = {}
            for path in self._find_image_files():
                categories.setdefault(self._sort_bucket(path), []).append(path)
            return dict(sorted(categories.items()))
        return ForgeFileScanLogic.build_sort_categories(
            self._source_directory,
            self._include_subdirectories,
            self._name_filter,
            self._view_sort_mode,
            self._sort_mode,
            self._sort_damaged_separately,
            self._sort_damaged_folder_name,
        )

    def _sort_bucket(self, path: Path) -> str:
        return ForgeFileScanLogic.sort_bucket(path, self._sort_mode, self._sort_damaged_separately, self._sort_damaged_folder_name)

    def _orientation_bucket(self, path: Path) -> str:
        return ForgeFileScanLogic.orientation_bucket(path)

    def _resolution_bucket(self, path: Path) -> str:
        return ForgeFileScanLogic.resolution_bucket(path)

    def _image_size(self, path: Path) -> tuple[int, int]:
        return ForgeFileScanLogic.image_size(path)

    def _is_image_readable(self, path: Path) -> bool:
        return ForgeFileScanLogic.is_image_readable(path)

    def _find_image_files(self) -> list[Path]:
        if self._dropped_files is not None:
            files = [Path(p) for p in self._dropped_files if Path(p).is_file() and self._name_filter.lower() in Path(p).name.lower()]
            return ForgeFileScanLogic.sort_files_for_view(files, self._view_sort_mode)
        return ForgeFileScanLogic.find_image_files(
            self._source_directory,
            self._include_subdirectories,
            self._name_filter,
            self._view_sort_mode,
        )

    def _is_internal_result_path(self, path: Path, source: Path) -> bool:
        return ForgeFileScanLogic.is_internal_result_path(path, source)

    def _sort_files_for_view(self, files: list[Path]) -> list[Path]:
        return ForgeFileScanLogic.sort_files_for_view(files, self._view_sort_mode)

    def _build_sort_category_map(self) -> dict[str, str]:
        categories = {}
        for path in self._find_image_files():
            categories[str(path)] = self._sort_bucket(path)
        return categories

    def _build_sort_category_map_for_files(self, files: list[Path]) -> dict[str, str]:
        return {str(path): self._sort_bucket(path) for path in files}

    def _find_duplicate_groups(self) -> list[list[Path]]:
        return self._analysis_groups or []

    def run_duplicate_analysis(self, mode, threshold):
        if self._active_action != 'duplicates' or self._busy:
            return
        self._analysis_groups = self._run_while_busy(lambda: duplicate_groups(self._find_image_files(), mode, threshold))
        self._duplicate_group_index = 0
        self._selected_duplicate_paths.clear()
        self._refresh_content()

    def run_integrity_analysis(self, full, extension):
        if self._active_action != 'integrity' or self._busy:
            return
        self._integrity_results = self._run_while_busy(lambda: [(p, *inspect_image(p, full, extension)) for p in self._find_image_files()])
        self._refresh_content()

    def _build_integrity_view(self):
        if self._integrity_results is None:
            self._build_placeholder(SettingsLogic.tr('analysis_start_hint', 'Choose analysis options and start.'))
            return
        rows = self._integrity_results
        table = QTableWidget(len(rows), 2, self.header_content)
        table.setObjectName('stageFileTable')
        table.setHorizontalHeaderLabels([SettingsLogic.tr('stage_metadata_name', 'Name'), SettingsLogic.tr('analysis_status', 'Status')])
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.horizontalHeader().setStretchLastSection(True)
        for row, (path, status, detail) in enumerate(rows):
            table.setItem(row, 0, QTableWidgetItem(path.name))
            item = QTableWidgetItem(SettingsLogic.tr('analysis_' + status, status))
            item.setToolTip(detail)
            table.setItem(row, 1, item)
        table.cellClicked.connect(lambda row, col: self._set_selected_file(str(rows[row][0])))
        self.header_content_layout.addWidget(table)
        self.preview_files_changed.emit([str(p) for p, _, _ in rows])
        self._set_selected_file(str(rows[0][0]) if rows else '')

    def _file_hash(self, path: Path) -> str:
        return ForgeFileScanLogic.file_hash(path)

    def _create_info_label(self, text: str) -> QLabel:
        label = QLabel(text, self.header_panel)
        label.setWordWrap(True)
        label.setProperty('secondary', True)
        return label

    def _execute_sort(self):
        files = self._resolve_sort_execution_files()
        if not files:
            return
        try:
            result = self._run_while_busy(
                lambda: ForgeOperationsLogic.run_sort(
                    self._source_directory,
                    files,
                    self._build_sort_category_map_for_files(files),
                    self._copy_mode,
                    self._include_subdirectories,
                )
            )
        except Exception as exc:
            QMessageBox.warning(self, SettingsLogic.tr('info_title'), str(exc))
            return
        self._display_result(result)
        self._selected_sort_category = None
        self._refresh_content()

    def _resolve_sort_execution_files(self) -> list[Path]:
        files = self._find_image_files()
        if not self._sort_selected_only:
            return files
        for listing in self.header_content.findChildren(QListWidget):
            if listing.property('selectionContext') != 'sort_files':
                continue
            selected_items = listing.selectedItems()
            selected_paths = [Path(item.data(Qt.ItemDataRole.UserRole)) for item in selected_items if item is not None]
            if selected_paths:
                return selected_paths
            QMessageBox.information(
                self,
                SettingsLogic.tr('stage_sort_options_button'),
                SettingsLogic.tr('stage_sort_selected_only_missing'),
            )
            return []
        QMessageBox.information(
            self,
            SettingsLogic.tr('stage_sort_options_button'),
            SettingsLogic.tr('stage_sort_selected_only_missing'),
        )
        return []

    def _sort_options_summary(self) -> str:
        selection_mode = SettingsLogic.tr('stage_sort_scope_selected') if self._sort_selected_only else SettingsLogic.tr('stage_sort_scope_all')
        damaged_mode = (
            SettingsLogic.tr('stage_sort_damaged_summary').format(folder=self._sort_damaged_folder_name.strip() or SettingsLogic.tr('stage_sort_damaged_bucket'))
            if self._sort_damaged_separately
            else SettingsLogic.tr('stage_sort_damaged_disabled')
        )
        return SettingsLogic.tr('stage_sort_options_summary').format(selection=selection_mode, damaged=damaged_mode)

    def _open_sort_options(self):
        dialog = SortOptionsDialog(
            self,
            self.styleSheet(),
            self._sort_selected_only,
            self._sort_damaged_separately,
            self._sort_damaged_folder_name,
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        self._sort_selected_only = dialog.selected_only()
        self._sort_damaged_separately = dialog.damaged_separately()
        self._sort_damaged_folder_name = dialog.damaged_folder_name()
        self._selected_sort_category = None
        self._refresh_content()

    def _execute_merge(self):
        if not self._merge_directories:
            return
        try:
            result = self._run_while_busy(
                lambda: ForgeOperationsLogic.merge_directories(
                    self._source_directory,
                    self._merge_directories,
                    self._copy_mode,
                    self._include_subdirectories,
                    IMAGE_EXTENSIONS,
                    self._merge_target_directory_name,
                    self._merge_conflict_mode,
                )
            )
        except Exception as exc:
            QMessageBox.warning(self, SettingsLogic.tr('info_title'), str(exc))
            return
        self._display_result(result)
        self._refresh_content()

    def _merge_options_summary(self) -> str:
        conflict_label = (
            SettingsLogic.tr('stage_merge_conflict_suffix')
            if self._merge_conflict_mode == 'suffix'
            else SettingsLogic.tr('stage_merge_conflict_skip')
        )
        return SettingsLogic.tr('stage_merge_options_summary').format(
            folder=self._merge_target_directory_name,
            conflict=conflict_label,
        )

    def _open_merge_options(self):
        dialog = MergeOptionsDialog(
            self,
            self.styleSheet(),
            self._merge_target_directory_name,
            self._merge_conflict_mode,
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        self._merge_target_directory_name = dialog.target_directory_name()
        self._merge_conflict_mode = dialog.conflict_mode()
        self._refresh_content()

    def _display_result(self, result: OperationResult):
        self._last_operation_message = SettingsLogic.tr(
            f'stage_result_{result.operation}'
        ).format(
            changed=result.changed_count,
            skipped=result.skipped_count,
            target=result.target_root,
        )
        self._append_history_entry(
            result.operation,
            self._last_operation_message,
            result.target_root,
        )
        self._update_status_labels()

    def _append_history_entry(self, operation: str, message: str, target: str):
        self._operation_history = ForgeHistoryLogic.append_entry(self._operation_history, operation, message, target)

    def _open_operation_history(self):
        dialog = OperationHistoryDialog(self, self.styleSheet(), self._operation_history)
        dialog.exec()

    def _set_busy(self, busy: bool):
        if self._busy == busy:
            return
        self._busy = busy
        if busy:
            QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        else:
            QApplication.restoreOverrideCursor()
        self.busy_changed.emit(busy)
        self._update_status_labels()
        QApplication.processEvents()

    def _run_while_busy(self, callback):
        self._set_busy(True)
        try:
            return callback()
        finally:
            self._set_busy(False)

    def _update_status_labels(self):
        mode_key = 'stage_mode_copy' if self._copy_mode else 'stage_mode_move'
        scope_key = 'stage_scope_subdirs' if self._include_subdirectories else 'stage_scope_root'
        has_targets = bool(self._current_selected_path or self._merge_directories) and self._active_action != 'integrity'
        if self._active_action == 'duplicates':
            has_targets = bool(self._selected_duplicate_paths)
        dumpster_has_items = self._dumpster_counts()[0] > 0 or self._dumpster_counts()[1] > 0
        interactive = not self._busy
        self.delete_button.setEnabled(interactive and has_targets)
        self.move_button.setEnabled(interactive and has_targets)
        self.copy_button.setEnabled(interactive and has_targets)
        self.create_folder_button.setEnabled(interactive and bool(self._source_directory))
        self.filter_button.setEnabled(interactive)
        self.sort_by_button.setEnabled(interactive)
        self.history_button.setEnabled(interactive)
        self.select_all_button.setEnabled(interactive and bool(self._active_action in {'scan', 'sort', 'rename', 'merge'}))
        self.restore_deleted_button.setEnabled(interactive and bool(self._source_directory) and dumpster_has_items)
        self.permanent_delete_button.setEnabled(interactive and dumpster_has_items)
        self.include_subdirectories_checkbox.setEnabled(interactive and self._active_action in {'scan', 'duplicates', 'sort', 'rename'})
        self.include_subdirectories_checkbox.setVisible(self._active_action in {'scan', 'duplicates', 'sort', 'rename'})
        self.header_content.setEnabled(interactive)
        self.pipeline_label.clear()
        if self._busy:
            self.pipeline_label.setText(SettingsLogic.tr('stage_busy_status'))
            self.pipeline_label.setVisible(True)
        else:
            self.pipeline_label.setVisible(False)
        self._rebuild_output_metadata()

    def _set_selected_file(self, path: str):
        self._current_selected_path = path or ''
        if self._scan_preview is not None:
            self._scan_preview.set_pixmap(QPixmap(path) if path else QPixmap())
        self.preview_file_selected.emit(self._current_selected_path)
        self._rebuild_output_metadata()

    def _rebuild_output_metadata(self):
        self._clear_output_content()

        if self._last_operation_message:
            status_label = self._create_output_label(self._last_operation_message)
            self.output_content_layout.addWidget(status_label)

        if not self._current_selected_path:
            empty_label = self._create_output_label(SettingsLogic.tr('stage_metadata_empty'))
            self.output_content_layout.addWidget(empty_label)
            self.output_content_layout.addStretch()
            return

        path = Path(self._current_selected_path)
        if not path.exists() or not path.is_file():
            empty_label = self._create_output_label(SettingsLogic.tr('stage_metadata_missing'))
            self.output_content_layout.addWidget(empty_label)
            self.output_content_layout.addStretch()
            return

        metadata = self._collect_file_metadata(path)
        table = QTableWidget(len(metadata), 2, self.output_panel)
        table.setObjectName('stageMetadataTable')
        table.verticalHeader().hide()
        table.horizontalHeader().hide()
        table.setShowGrid(False)
        table.setAlternatingRowColors(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        table.setWordWrap(True)

        for row, (label, value) in enumerate(metadata):
            key_item = QTableWidgetItem(label)
            value_item = QTableWidgetItem(value)
            key_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
            value_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
            table.setItem(row, 0, key_item)
            table.setItem(row, 1, value_item)

        table.resizeColumnToContents(0)
        table.horizontalHeader().setStretchLastSection(True)
        self.output_content_layout.addWidget(table, 1)

    def _create_output_label(self, text: str) -> QLabel:
        label = QLabel(text, self.output_panel)
        label.setWordWrap(True)
        label.setProperty('secondary', True)
        return label

    def _collect_file_metadata(self, path: Path) -> list[tuple[str, str]]:
        return ForgeFileScanLogic.collect_file_metadata(path)

    def _aspect_ratio_text(self, width: int, height: int) -> str:
        return ForgeFileScanLogic.aspect_ratio_text(width, height)

    def _human_size(self, size: int) -> str:
        return ForgeFileScanLogic.human_size(size)

    def _format_timestamp(self, timestamp: float | None) -> str:
        return ForgeFileScanLogic.format_timestamp(timestamp)

    def _unique_dumpster_path(self, path: Path) -> Path:
        return ForgeDumpsterLogic.unique_destination_path(path)

    def _unique_destination_path(self, path: Path) -> Path:
        return ForgeDumpsterLogic.unique_destination_path(path)

    def _dumpster_dir(self) -> Path:
        return ForgeDumpsterLogic.dumpster_dir()

    def _dumpster_entries(self) -> list[Path]:
        return ForgeDumpsterLogic.dumpster_entries()

    def _dumpster_counts(self) -> tuple[int, int]:
        return ForgeDumpsterLogic.dumpster_counts()

    def _collect_action_targets(self) -> list[Path]:
        source = Path(self._source_directory) if self._source_directory else None
        targets: list[Path] = []

        if self._active_action == 'scan':
            targets.extend(Path(path) for path in self._scan_targets if Path(path).is_file())
        if self._active_action == 'duplicates':
            for path in sorted(self._selected_duplicate_paths):
                targets.append(Path(path))

        for listing in self.header_content.findChildren(QListWidget):
            context = listing.property('selectionContext')
            if context == 'rename_multi':
                for index in range(listing.count()):
                    item = listing.item(index)
                    if item is not None and item.checkState() == Qt.CheckState.Checked:
                        targets.append(Path(item.data(Qt.ItemDataRole.UserRole)))
            elif context == 'rename_single':
                item = listing.currentItem()
                if item is not None:
                    targets.append(Path(item.data(Qt.ItemDataRole.UserRole)))
            elif context == 'sort_files':
                selected_items = listing.selectedItems() or ([listing.currentItem()] if listing.currentItem() is not None else [])
                for item in selected_items:
                    path = item.data(Qt.ItemDataRole.UserRole)
                    if path:
                        targets.append(Path(path))
            elif context == 'merge_dirs' and source is not None:
                selected_items = listing.selectedItems() or ([listing.currentItem()] if listing.currentItem() is not None else [])
                selected_names = [item.text() for item in selected_items] if selected_items else self._merge_directories
                for relative_name in selected_names:
                    targets.append(source / relative_name)

        if not targets and self._current_selected_path and self._active_action not in {'duplicates', 'integrity'}:
            targets.append(Path(self._current_selected_path))

        unique_targets: list[Path] = []
        seen = set()
        for target in targets:
            key = str(target)
            if key not in seen:
                unique_targets.append(target)
                seen.add(key)
        return unique_targets

    def _delete_selected_file(self):
        targets = self._collect_action_targets()
        if not targets:
            return
        non_empty_dirs = [path for path in targets if path.exists() and path.is_dir() and any(path.iterdir())]
        if len(targets) > 1:
            confirm_key = 'stage_delete_confirm_many_dirs_not_empty' if non_empty_dirs else 'stage_delete_confirm_many'
        else:
            path = targets[0]
            if not path.exists():
                self._set_selected_file('')
                return
            if path.is_dir():
                confirm_key = 'stage_delete_confirm_dir_not_empty' if any(path.iterdir()) else 'stage_delete_confirm_dir'
            else:
                confirm_key = 'stage_delete_confirm'
        answer = ConfirmDialog.ask(
            self,
            self.styleSheet(),
            SettingsLogic.tr('stage_delete_button'),
            SettingsLogic.tr(confirm_key).format(name=targets[0].name, count=len(targets)),
        )
        if not answer:
            return
        def do_delete():
            return ForgeDumpsterLogic.move_to_dumpster(targets)

        dumpster_dir, moved = self._run_while_busy(do_delete)
        self._last_operation_message = SettingsLogic.tr('stage_result_delete').format(count=moved, path=str(dumpster_dir))
        self._append_history_entry('delete', self._last_operation_message, str(dumpster_dir))
        self._set_selected_file('')
        self._refresh_content()

    def _move_selected_targets(self):
        targets = self._collect_action_targets()
        if not targets:
            return
        dialog = DestinationDialog(
            self,
            self.styleSheet(),
            str(Path(self._source_directory or Path.home())),
            SettingsLogic.tr('stage_move_dialog_title'),
            SettingsLogic.tr('stage_move_dialog_info'),
            SettingsLogic.tr('stage_move_dialog_browse'),
            SettingsLogic.tr('stage_move_dialog_accept'),
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        destination = Path(dialog.selected_directory())
        if not destination.exists() or not destination.is_dir():
            return
        def do_move():
            moved = 0
            for path in targets:
                if not path.exists():
                    continue
                target = self._unique_destination_path(destination / path.name)
                try:
                    shutil.move(str(path), str(target))
                except Exception as exc:
                    QMessageBox.warning(self, SettingsLogic.tr('info_title'), str(exc))
                    continue
                moved += 1
            return moved

        moved = self._run_while_busy(do_move)
        self._last_operation_message = SettingsLogic.tr('stage_result_move').format(count=moved, path=str(destination))
        self._append_history_entry('move', self._last_operation_message, str(destination))
        self._set_selected_file('')
        self._refresh_content()

    def _copy_selected_targets(self):
        targets = self._collect_action_targets()
        if not targets:
            return
        dialog = DestinationDialog(
            self,
            self.styleSheet(),
            str(Path(self._source_directory or Path.home())),
            SettingsLogic.tr('stage_copy_dialog_title'),
            SettingsLogic.tr('stage_copy_dialog_info'),
            SettingsLogic.tr('stage_copy_dialog_browse'),
            SettingsLogic.tr('stage_copy_dialog_accept'),
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        destination = Path(dialog.selected_directory())
        if not destination.exists() or not destination.is_dir():
            return
        def do_copy():
            copied = 0
            for path in targets:
                if not path.exists():
                    continue
                target = self._unique_destination_path(destination / path.name)
                try:
                    if path.is_dir():
                        shutil.copytree(path, target)
                    else:
                        shutil.copy2(path, target)
                except Exception as exc:
                    QMessageBox.warning(self, SettingsLogic.tr('info_title'), str(exc))
                    continue
                copied += 1
            return copied

        copied = self._run_while_busy(do_copy)
        self._last_operation_message = SettingsLogic.tr('stage_result_copy').format(count=copied, path=str(destination))
        self._append_history_entry('copy', self._last_operation_message, str(destination))
        self._rebuild_output_metadata()

    def _set_filter(self):
        value, accepted = self._themed_text_input(
            SettingsLogic.tr('stage_filter_button'),
            SettingsLogic.tr('stage_filter_prompt'),
            self._name_filter,
        )
        if not accepted:
            return
        self._name_filter = value.strip()
        self._analysis_groups = None
        self._integrity_results = None
        self._refresh_content()

    def _set_view_sort_mode(self):
        options = [
            (SettingsLogic.tr('stage_sort_name_asc'), 'name_asc'),
            (SettingsLogic.tr('stage_sort_name_desc'), 'name_desc'),
            (SettingsLogic.tr('stage_sort_size_asc'), 'size_asc'),
            (SettingsLogic.tr('stage_sort_size_desc'), 'size_desc'),
            (SettingsLogic.tr('stage_sort_date_newest'), 'date_newest'),
            (SettingsLogic.tr('stage_sort_date_oldest'), 'date_oldest'),
            (SettingsLogic.tr('stage_sort_resolution_high'), 'resolution_high'),
            (SettingsLogic.tr('stage_sort_resolution_low'), 'resolution_low'),
        ]
        labels = [label for label, _code in options]
        current_label = next((label for label, code in options if code == self._view_sort_mode), labels[0])
        value, accepted = self._themed_item_input(
            SettingsLogic.tr('stage_sort_by_button'),
            SettingsLogic.tr('stage_sort_by_prompt'),
            labels,
            labels.index(current_label),
        )
        if not accepted:
            return
        for label, code in options:
            if label == value:
                self._view_sort_mode = code
                break
        self._refresh_content()

    def _select_all_targets(self):
        if self._active_action == 'duplicates':
            current_group = self._current_duplicate_group()
            if not current_group:
                return
            keeper = next(
                (path for path in current_group if str(path) not in self._selected_duplicate_paths),
                current_group[0],
            )
            self._selected_duplicate_paths = {str(path) for path in current_group if path != keeper}
            self._set_selected_file(str(keeper))
            self._refresh_content()
            return
        if self._active_action == 'scan':
            self.scan_select_all.emit()
            return
        for listing in self.header_content.findChildren(QListWidget):
            if listing.property('selectionContext') == 'rename_multi':
                for index in range(listing.count()):
                    item = listing.item(index)
                    if item is not None:
                        item.setCheckState(Qt.CheckState.Checked)
                continue
            mode = listing.selectionMode()
            if mode in (QListWidget.SelectionMode.MultiSelection, QListWidget.SelectionMode.ExtendedSelection):
                listing.selectAll()

    def _restore_deleted_targets(self):
        if not self._source_directory:
            return
        destination = Path(self._source_directory)
        entries = self._dumpster_entries()
        if not entries:
            return
        def do_restore():
            return ForgeDumpsterLogic.restore_to(destination)

        restored = self._run_while_busy(do_restore)
        self._last_operation_message = SettingsLogic.tr('stage_result_restore_deleted').format(count=restored, path=str(destination))
        self._append_history_entry('restore_deleted', self._last_operation_message, str(destination))
        self._refresh_content()

    def _permanently_delete_dumpster(self):
        dumpster = self._dumpster_dir()
        files, directories = self._dumpster_counts()
        if files == 0 and directories == 0:
            return
        answer = WarningConfirmDialog.ask(
            self,
            SettingsLogic.tr('stage_permanent_delete_button'),
            SettingsLogic.tr('stage_permanent_delete_confirm').format(files=files, directories=directories, path=str(dumpster)),
        )
        if not answer:
            return
        def do_permanent_delete():
            return ForgeDumpsterLogic.permanently_delete_dumpster()

        deleted = self._run_while_busy(do_permanent_delete)
        self._last_operation_message = SettingsLogic.tr('stage_result_permanent_delete').format(count=deleted, path=str(dumpster))
        self._append_history_entry('permanent_delete', self._last_operation_message, str(dumpster))
        self._refresh_content()

    def _create_folder(self):
        if not self._source_directory:
            return
        folder_name, accepted = self._themed_text_input(
            SettingsLogic.tr('stage_create_folder_button'),
            SettingsLogic.tr('stage_create_folder_prompt'),
        )
        if not accepted or not folder_name.strip():
            return
        source = Path(self._source_directory)
        target = source / folder_name.strip()
        try:
            self._run_while_busy(lambda: target.mkdir(parents=True, exist_ok=False))
        except FileExistsError:
            QMessageBox.warning(self, SettingsLogic.tr('info_title'), SettingsLogic.tr('stage_create_folder_exists'))
            return
        except Exception as exc:
            QMessageBox.warning(self, SettingsLogic.tr('info_title'), str(exc))
            return
        self._last_operation_message = SettingsLogic.tr('stage_result_create_folder').format(path=str(target))
        self._append_history_entry('create_folder', self._last_operation_message, str(target))
        self._rebuild_output_metadata()

    def _themed_text_input(self, title: str, label: str, value: str = '') -> tuple[str, bool]:
        dialog = QInputDialog(self)
        dialog.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        dialog.setWindowTitle(title)
        dialog.setLabelText(label)
        dialog.setInputMode(QInputDialog.InputMode.TextInput)
        dialog.setTextEchoMode(QLineEdit.EchoMode.Normal)
        dialog.setTextValue(value)
        dialog.setStyleSheet(self.styleSheet())
        dialog.resize(420, dialog.sizeHint().height())
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        return dialog.textValue(), accepted

    def _themed_item_input(self, title: str, label: str, items: list[str], current: int = 0) -> tuple[str, bool]:
        dialog = QInputDialog(self)
        dialog.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        dialog.setWindowTitle(title)
        dialog.setLabelText(label)
        dialog.setInputMode(QInputDialog.InputMode.TextInput)
        dialog.setComboBoxItems(items)
        dialog.setComboBoxEditable(False)
        dialog.setTextValue(items[current] if items and 0 <= current < len(items) else '')
        dialog.setStyleSheet(self.styleSheet())
        dialog.resize(420, dialog.sizeHint().height())
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        return dialog.textValue(), accepted

    def retranslate_ui(self):
        self.delete_button.setText(SettingsLogic.tr('stage_delete_button'))
        self.move_button.setText(SettingsLogic.tr('stage_move_button'))
        self.copy_button.setText(SettingsLogic.tr('stage_copy_button'))
        self.create_folder_button.setText(SettingsLogic.tr('stage_create_folder_button'))
        self.filter_button.setText(SettingsLogic.tr('stage_filter_button'))
        self.sort_by_button.setText(SettingsLogic.tr('stage_sort_by_button'))
        self.select_all_button.setText(SettingsLogic.tr('stage_select_all_button'))
        self.restore_deleted_button.setText(SettingsLogic.tr('stage_restore_deleted_button'))
        self.permanent_delete_button.setText(SettingsLogic.tr('stage_permanent_delete_button'))
        self.history_button.setText(SettingsLogic.tr('stage_history_button'))
        self.include_subdirectories_checkbox.setText(SettingsLogic.tr('bottom_include_subdirectories'))
        self._update_status_labels()
        self._refresh_content()
