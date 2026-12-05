from pathlib import Path

from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QMainWindow, QWidget

from core.forge_settings_logic import APP_VERSION, SettingsLogic
from core.forge_theme_selector_logic import ThemeSelectorLogic
from gui.forge_workspace_ui import ForgeWorkspaceUI


class MainUI(QMainWindow):
    VERSION = APP_VERSION

    def __init__(self):
        super().__init__()
        self.workspace_ui = None
        self.setMinimumSize(1050, 700)
        self.resize(1050, 700)
        self._central = QWidget()
        self._central.setObjectName('main_widget')
        self.setCentralWidget(self._central)
        self._layout = QHBoxLayout(self._central)
        self._layout.setContentsMargins(10, 10, 10, 10)
        self._layout.setSpacing(10)
        ThemeSelectorLogic.apply(self, SettingsLogic.get_theme(), persist=False)
        self._build_ui()
        self.setWindowTitle(f"{SettingsLogic.tr('app_name')} {self.VERSION}")

    def _build_ui(self):
        if self.workspace_ui is not None:
            return
        self.workspace_ui = ForgeWorkspaceUI(self)
        self.workspace_ui.settings_ui.close_requested.connect(self.close)
        self.workspace_ui.settings_ui.language_changed.connect(self.retranslate_ui)
        self.workspace_ui.settings_ui.theme_changed.connect(self._apply_theme)
        self.workspace_ui.toolbox_ui.select_directory_requested.connect(self._select_directory)
        source_directory = SettingsLogic.get_source_directory()
        self.workspace_ui.toolbox_ui.set_selected_directory(source_directory)
        self._layout.addWidget(self.workspace_ui)

    def retranslate_ui(self):
        self.setWindowTitle(f"{SettingsLogic.tr('app_name')} {self.VERSION}")
        if self.workspace_ui is not None:
            self.workspace_ui.retranslate_ui()

    def _apply_theme(self, _code: str):
        ThemeSelectorLogic.apply(self.window(), _code, persist=False)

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
        if self.workspace_ui is not None:
            self.workspace_ui.toolbox_ui.set_selected_directory(path)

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
