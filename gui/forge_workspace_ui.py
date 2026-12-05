from PySide6.QtWidgets import QHBoxLayout, QWidget

from gui.forge_preview_ui import ForgePreviewUI
from gui.forge_settings_ui import SettingsUI
from gui.forge_stage_ui import ForgeStageUI
from gui.forge_toolbox_ui import ForgeToolboxUI


class ForgeWorkspaceUI(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('main_widget')
        self.settings_ui = SettingsUI(self)
        self.toolbox_ui = ForgeToolboxUI(self)
        self.stage_ui = ForgeStageUI(self)
        self.preview_ui = ForgePreviewUI(self)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        layout.addWidget(self.settings_ui)
        layout.addWidget(self.toolbox_ui)
        layout.addWidget(self.stage_ui, 1)
        layout.addWidget(self.preview_ui)

        self.toolbox_ui.source_directory_changed.connect(self.stage_ui.set_source_directory)
        self.toolbox_ui.action_selected.connect(self.stage_ui.set_active_action)
        self.toolbox_ui.sort_mode_selected.connect(self.stage_ui.set_sort_mode)
        self.toolbox_ui.rename_mode_selected.connect(self.stage_ui.set_rename_mode)
        self.toolbox_ui.include_subdirectories_changed.connect(self.stage_ui.set_include_subdirectories)
        self.toolbox_ui.operation_mode_changed.connect(self.stage_ui.set_copy_mode)
        self.toolbox_ui.merge_directories_changed.connect(self.stage_ui.set_merge_directories)
        self.stage_ui.preview_files_changed.connect(self.preview_ui.update_context_files)
        self.stage_ui.preview_file_selected.connect(self.preview_ui.select_file)
        self.stage_ui.busy_changed.connect(self._set_busy_state)

    def _set_busy_state(self, busy: bool):
        self.settings_ui.setEnabled(not busy)
        self.toolbox_ui.setEnabled(not busy)
        self.preview_ui.setEnabled(not busy)

    def retranslate_ui(self):
        self.settings_ui.retranslate_ui()
        self.toolbox_ui.retranslate_ui()
        self.stage_ui.retranslate_ui()
        self.preview_ui.retranslate_ui()
