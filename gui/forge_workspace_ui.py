from pathlib import Path

from PySide6.QtWidgets import QApplication, QHBoxLayout, QMessageBox, QWidget
from core.forge_file_scan_logic import IMAGE_EXTENSIONS
from core.forge_settings_logic import SettingsLogic

from gui.forge_preview_ui import ForgePreviewUI
from gui.forge_silver_orbit_ui import install_silver_orbit
from gui.forge_settings_ui import SettingsUI
from gui.forge_stage_ui import ForgeStageUI
from gui.forge_toolbox_ui import ForgeToolboxUI


class ForgeWorkspaceUI(QWidget):
    def __init__(self, parent=None, *, preview_width=270):
        super().__init__(parent)
        install_silver_orbit(QApplication.instance())
        self.setObjectName('main_widget')
        self.settings_ui = SettingsUI(self)
        self.toolbox_ui = ForgeToolboxUI(self)
        self.stage_ui = ForgeStageUI(self)
        self.preview_ui = ForgePreviewUI(self)
        self.preview_ui.setFixedWidth(max(260, int(preview_width)))

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        layout.addWidget(self.settings_ui)
        layout.addWidget(self.toolbox_ui)
        layout.addWidget(self.stage_ui, 1)
        layout.addWidget(self.preview_ui, 0)

        self.toolbox_ui.source_directory_changed.connect(self.stage_ui.set_source_directory)
        self.toolbox_ui.action_selected.connect(self.preview_ui.set_scan_mode)
        self.toolbox_ui.action_selected.connect(self.stage_ui.set_active_action)
        self.toolbox_ui.duplicate_analysis_requested.connect(self.stage_ui.run_duplicate_analysis)
        self.toolbox_ui.integrity_requested.connect(self.stage_ui.run_integrity_analysis)
        self.toolbox_ui.sort_mode_selected.connect(self.stage_ui.set_sort_mode)
        self.toolbox_ui.rename_mode_selected.connect(self.stage_ui.set_rename_mode)
        self.toolbox_ui.include_subdirectories_changed.connect(self.stage_ui.set_include_subdirectories)
        self.toolbox_ui.operation_mode_changed.connect(self.stage_ui.set_copy_mode)
        self.toolbox_ui.merge_directories_changed.connect(self.stage_ui.set_merge_directories)
        self.stage_ui.preview_files_changed.connect(self.preview_ui.update_context_files)
        self.stage_ui.preview_file_selected.connect(self.preview_ui.select_file)
        self.stage_ui.busy_changed.connect(self._set_busy_state)
        self.preview_ui.file_selected.connect(self.stage_ui.set_preview_selection)
        self.preview_ui.selection_changed.connect(self.stage_ui.set_scan_targets)
        self.stage_ui.scan_select_all.connect(self.preview_ui.select_all)
        self.stage_ui.files_dropped.connect(self._load_drop)

    def _load_drop(self, paths):
        entries = list(dict.fromkeys(Path(p) for p in paths))
        if not entries:
            return
        if len(entries) == 1 and entries[0].is_dir():
            source, selected = entries[0], None
        elif all(p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS for p in entries) and len({p.parent for p in entries}) == 1:
            source, selected = entries[0].parent, [str(p) for p in entries]
        else:
            QMessageBox.information(self, SettingsLogic.tr('app_name'), SettingsLogic.tr('stage_drop_scope', 'Drop one folder or image files from one folder.'))
            return
        SettingsLogic.set_source_directory(str(source))
        self.toolbox_ui.set_selected_directory(str(source))
        self.stage_ui.set_dropped_files(selected)
        self.toolbox_ui._set_active_action('scan')

    def _set_busy_state(self, busy: bool):
        self.settings_ui.setEnabled(not busy)
        self.toolbox_ui.setEnabled(not busy)
        self.preview_ui.setEnabled(not busy)

    def retranslate_ui(self):
        self.settings_ui.retranslate_ui()
        self.toolbox_ui.retranslate_ui()
        self.stage_ui.retranslate_ui()
        self.preview_ui.retranslate_ui()
