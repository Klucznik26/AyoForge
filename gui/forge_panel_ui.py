from pathlib import Path

from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QWidget

from core.forge_settings_logic import SettingsLogic
from core.forge_theme_selector_logic import ThemeSelectorLogic
from gui.forge_preview_ui import ForgePreviewUI
from gui.forge_stage_ui import ForgeStageUI
from gui.forge_toolbox_ui import ForgeToolboxUI


class ForgePanelUI(QWidget):
    def __init__(self, translator=None, parent=None):
        super().__init__(parent)
        self._translator = translator
        self.setObjectName('main_widget')

        self.toolbox_ui = ForgeToolboxUI(self)
        self.stage_ui = ForgeStageUI(self)
        self.preview_ui = ForgePreviewUI(self)
        self.preview_ui.hide()

        self._hub_top_widget = self.preview_ui.top_glass
        self._hub_bottom_widget = self.preview_ui.mid_glass
        self._hub_retranslate = self.retranslate_ui
        self._hub_apply_theme = self.apply_theme
        self._hub_refresh = self.refresh_view

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        layout.addWidget(self.toolbox_ui)
        layout.addWidget(self.stage_ui, 1)

        self.toolbox_ui.select_directory_requested.connect(self._select_directory)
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

        source_directory = SettingsLogic.get_source_directory()
        self.toolbox_ui.set_selected_directory(source_directory)

    def apply_theme(self, theme_name: str | None = None):
        ThemeSelectorLogic.apply(self, theme_name, persist=False)
        self.preview_ui.setStyleSheet(self.styleSheet())

    def refresh_view(self):
        refresh = getattr(self.stage_ui, '_refresh_content', None)
        if callable(refresh):
            refresh()

    def shutdown(self):
        return None

    def retranslate_ui(self):
        self.toolbox_ui.retranslate_ui()
        self.stage_ui.retranslate_ui()
        self.preview_ui.retranslate_ui()

    def _set_busy_state(self, busy: bool):
        self.toolbox_ui.setEnabled(not busy)
        self._hub_top_widget.setEnabled(not busy)
        self._hub_bottom_widget.setEnabled(not busy)

    def _select_directory(self):
        start_dir = SettingsLogic.get_source_directory() or str(Path.home())
        dialog = self._directory_dialog(
            SettingsLogic.tr('toolbox_select_directory', 'Wskaż katalog'),
            start_dir,
        )
        if not dialog.exec() or not dialog.selectedFiles():
            return
        path = dialog.selectedFiles()[0]
        SettingsLogic.set_source_directory(path)
        self.toolbox_ui.set_selected_directory(path)

    def _directory_dialog(self, title: str, start_dir: str) -> QFileDialog:
        dialog = QFileDialog(self, title, start_dir)
        dialog.setFileMode(QFileDialog.FileMode.Directory)
        dialog.setOption(QFileDialog.Option.ShowDirsOnly, True)
        dialog.setOption(QFileDialog.Option.DontUseNativeDialog, True)
        dialog.setOption(QFileDialog.Option.DontResolveSymlinks, True)
        dialog.setLabelText(QFileDialog.DialogLabel.Accept, SettingsLogic.tr('dialog_open', 'Otwórz'))
        dialog.setLabelText(QFileDialog.DialogLabel.Reject, SettingsLogic.tr('dialog_cancel', 'Anuluj'))
        dialog.setLabelText(QFileDialog.DialogLabel.FileName, SettingsLogic.tr('dialog_directory_name', 'Nazwa'))
        dialog.setLabelText(QFileDialog.DialogLabel.LookIn, SettingsLogic.tr('dialog_look_in', 'Szukaj w'))
        dialog.setStyleSheet(self.styleSheet())
        return dialog
