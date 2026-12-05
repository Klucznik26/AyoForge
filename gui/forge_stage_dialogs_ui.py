from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QPushButton,
    QVBoxLayout,
)

from core.forge_settings_logic import SettingsLogic


class RenameRuleDialog(QDialog):
    PRESET_VALUES = (
        ('stage_rule_preset_number', 'plik_{n}'),
        ('stage_rule_preset_date_number', '{date}_{n}'),
        ('stage_rule_preset_date_time_number', '{date}_{time}_{n}'),
        ('stage_rule_preset_name_number', '{name}_{n}'),
    )

    def __init__(self, parent, stylesheet: str, current_rule: str):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setModal(True)
        self.setStyleSheet(stylesheet)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        self.info_label = QLabel(self)
        self.info_label.setWordWrap(True)
        self.rule_edit = QLineEdit(self)
        self.rule_edit.setText(current_rule)
        self.preset_label = QLabel(self)
        self.preset_label.setProperty('secondary', True)
        self.preset_combo = QComboBox(self)
        self.legend_label = QLabel(self)
        self.legend_label.setWordWrap(True)
        self.legend_label.setProperty('secondary', True)

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 0, 0, 0)
        buttons.setSpacing(8)
        self.cancel_button = QPushButton(self)
        self.accept_button = QPushButton(self)
        self.accept_button.setObjectName('runButton')
        buttons.addStretch()
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.accept_button)

        layout.addWidget(self.info_label)
        layout.addWidget(self.rule_edit)
        layout.addWidget(self.preset_label)
        layout.addWidget(self.preset_combo)
        layout.addWidget(self.legend_label)
        layout.addLayout(buttons)

        self._retranslate_ui()
        self.preset_combo.currentIndexChanged.connect(self._apply_preset)
        self.accept_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)

    def rule_value(self) -> str:
        return self.rule_edit.text().strip()

    def _apply_preset(self, index: int):
        if index < 0 or index >= len(self.PRESET_VALUES):
            return
        _label_key, template = self.PRESET_VALUES[index]
        self.rule_edit.setText(template)
        self.rule_edit.setFocus()
        self.rule_edit.selectAll()

    def _retranslate_ui(self):
        self.info_label.setText(SettingsLogic.tr('stage_rule_prompt'))
        self.preset_label.setText(SettingsLogic.tr('stage_rule_preset_label', 'Gotowe reguły'))
        self.legend_label.setText(SettingsLogic.tr('stage_rule_legend', 'Legenda'))
        self.cancel_button.setText(SettingsLogic.tr('dialog_cancel', 'Anuluj'))
        self.accept_button.setText(SettingsLogic.tr('stage_rule_accept', 'Zastosuj'))
        self.preset_combo.blockSignals(True)
        self.preset_combo.clear()
        for label_key, _template in self.PRESET_VALUES:
            self.preset_combo.addItem(SettingsLogic.tr(label_key))
        self.preset_combo.blockSignals(False)


class SortOptionsDialog(QDialog):
    def __init__(self, parent, stylesheet: str, selected_only: bool, damaged_separately: bool, damaged_folder_name: str):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setModal(True)
        self.setStyleSheet(stylesheet)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        self.info_label = QLabel(self)
        self.info_label.setWordWrap(True)
        self.selected_only_checkbox = QCheckBox(self)
        self.selected_only_checkbox.setChecked(selected_only)
        self.damaged_checkbox = QCheckBox(self)
        self.damaged_checkbox.setChecked(damaged_separately)
        self.damaged_name_label = QLabel(self)
        self.damaged_name_label.setProperty('secondary', True)
        self.damaged_name_edit = QLineEdit(self)
        self.damaged_name_edit.setText(damaged_folder_name)
        self.legend_label = QLabel(self)
        self.legend_label.setWordWrap(True)
        self.legend_label.setProperty('secondary', True)

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 0, 0, 0)
        buttons.setSpacing(8)
        self.cancel_button = QPushButton(self)
        self.accept_button = QPushButton(self)
        self.accept_button.setObjectName('runButton')
        buttons.addStretch()
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.accept_button)

        layout.addWidget(self.info_label)
        layout.addWidget(self.selected_only_checkbox)
        layout.addWidget(self.damaged_checkbox)
        layout.addWidget(self.damaged_name_label)
        layout.addWidget(self.damaged_name_edit)
        layout.addWidget(self.legend_label)
        layout.addLayout(buttons)

        self.damaged_checkbox.toggled.connect(self.damaged_name_edit.setEnabled)
        self.accept_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        self._retranslate_ui()
        self.damaged_name_edit.setEnabled(damaged_separately)

    def selected_only(self) -> bool:
        return self.selected_only_checkbox.isChecked()

    def damaged_separately(self) -> bool:
        return self.damaged_checkbox.isChecked()

    def damaged_folder_name(self) -> str:
        value = self.damaged_name_edit.text().strip()
        return value or SettingsLogic.tr('stage_sort_damaged_bucket')

    def _retranslate_ui(self):
        self.info_label.setText(SettingsLogic.tr('stage_sort_options_prompt'))
        self.selected_only_checkbox.setText(SettingsLogic.tr('stage_sort_selected_only'))
        self.damaged_checkbox.setText(SettingsLogic.tr('stage_sort_damaged_separately'))
        self.damaged_name_label.setText(SettingsLogic.tr('stage_sort_damaged_folder_label'))
        self.legend_label.setText(SettingsLogic.tr('stage_sort_options_legend'))
        self.cancel_button.setText(SettingsLogic.tr('dialog_cancel', 'Anuluj'))
        self.accept_button.setText(SettingsLogic.tr('stage_sort_options_accept'))


class MergeOptionsDialog(QDialog):
    def __init__(self, parent, stylesheet: str, target_directory_name: str, conflict_mode: str):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setModal(True)
        self.setStyleSheet(stylesheet)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        self.info_label = QLabel(self)
        self.info_label.setWordWrap(True)
        self.target_name_label = QLabel(self)
        self.target_name_label.setProperty('secondary', True)
        self.target_name_edit = QLineEdit(self)
        self.target_name_edit.setText(target_directory_name)
        self.conflict_label = QLabel(self)
        self.conflict_label.setProperty('secondary', True)
        self.conflict_combo = QComboBox(self)
        self.legend_label = QLabel(self)
        self.legend_label.setWordWrap(True)
        self.legend_label.setProperty('secondary', True)

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 0, 0, 0)
        buttons.setSpacing(8)
        self.cancel_button = QPushButton(self)
        self.accept_button = QPushButton(self)
        self.accept_button.setObjectName('runButton')
        buttons.addStretch()
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.accept_button)

        layout.addWidget(self.info_label)
        layout.addWidget(self.target_name_label)
        layout.addWidget(self.target_name_edit)
        layout.addWidget(self.conflict_label)
        layout.addWidget(self.conflict_combo)
        layout.addWidget(self.legend_label)
        layout.addLayout(buttons)

        self.accept_button.clicked.connect(self.accept)
        self.cancel_button.clicked.connect(self.reject)
        self._retranslate_ui()
        index = max(0, self.conflict_combo.findData(conflict_mode))
        self.conflict_combo.setCurrentIndex(index)

    def target_directory_name(self) -> str:
        return self.target_name_edit.text().strip() or 'Scalone_katalogi'

    def conflict_mode(self) -> str:
        return self.conflict_combo.currentData() or 'suffix'

    def _retranslate_ui(self):
        self.info_label.setText(SettingsLogic.tr('stage_merge_options_prompt'))
        self.target_name_label.setText(SettingsLogic.tr('stage_merge_target_folder_label'))
        self.conflict_label.setText(SettingsLogic.tr('stage_merge_conflict_label'))
        self.legend_label.setText(SettingsLogic.tr('stage_merge_options_legend'))
        self.cancel_button.setText(SettingsLogic.tr('dialog_cancel', 'Anuluj'))
        self.accept_button.setText(SettingsLogic.tr('stage_merge_options_accept'))
        current = self.conflict_combo.currentData()
        self.conflict_combo.blockSignals(True)
        self.conflict_combo.clear()
        self.conflict_combo.addItem(SettingsLogic.tr('stage_merge_conflict_suffix'), 'suffix')
        self.conflict_combo.addItem(SettingsLogic.tr('stage_merge_conflict_skip'), 'skip')
        if current is not None:
            index = max(0, self.conflict_combo.findData(current))
            self.conflict_combo.setCurrentIndex(index)
        self.conflict_combo.blockSignals(False)


class OperationHistoryDialog(QDialog):
    def __init__(self, parent, stylesheet: str, entries: list[dict[str, str]]):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setModal(True)
        self.setStyleSheet(stylesheet)
        self._entries = entries

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        self.info_label = QLabel(self)
        self.info_label.setWordWrap(True)
        self.history_list = QListWidget(self)
        self.history_list.setObjectName('toolboxList')

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 0, 0, 0)
        buttons.setSpacing(8)
        self.close_button = QPushButton(self)
        self.close_button.setObjectName('runButton')
        buttons.addStretch()
        buttons.addWidget(self.close_button)

        layout.addWidget(self.info_label)
        layout.addWidget(self.history_list)
        layout.addLayout(buttons)

        self.close_button.clicked.connect(self.accept)
        self._retranslate_ui()

    def _retranslate_ui(self):
        self.info_label.setText(SettingsLogic.tr('stage_history_title'))
        self.close_button.setText(SettingsLogic.tr('dialog_close', 'Zamknij'))
        self.history_list.clear()
        if not self._entries:
            self.history_list.addItem(SettingsLogic.tr('stage_history_empty'))
            return
        for entry in self._entries:
            text = SettingsLogic.tr('stage_history_entry').format(
                timestamp=entry.get('timestamp', ''),
                operation=entry.get('operation', ''),
                message=entry.get('message', ''),
                target=entry.get('target', ''),
            )
            self.history_list.addItem(text)


class DestinationDialog(QDialog):
    def __init__(self, parent, stylesheet: str, start_dir: str, title: str, info_text: str, browse_text: str, accept_text: str):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setModal(True)
        self.setStyleSheet(stylesheet)
        self._selected_directory = start_dir
        self._title = title
        self._info_text = info_text
        self._browse_text = browse_text
        self._accept_text = accept_text

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        self.info_label = QLabel(self)
        self.info_label.setWordWrap(True)
        self.path_edit = QLineEdit(self)
        self.path_edit.setText(start_dir)
        self.browse_button = QPushButton(self)
        self.accept_button = QPushButton(self)
        self.accept_button.setObjectName('runButton')
        self.cancel_button = QPushButton(self)

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 0, 0, 0)
        buttons.setSpacing(8)
        buttons.addWidget(self.browse_button)
        buttons.addStretch()
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.accept_button)

        layout.addWidget(self.info_label)
        layout.addWidget(self.path_edit)
        layout.addLayout(buttons)

        self.browse_button.clicked.connect(self._browse)
        self.accept_button.clicked.connect(self._accept)
        self.cancel_button.clicked.connect(self.reject)
        self.retranslate_ui()

    def selected_directory(self) -> str:
        return self._selected_directory

    def _browse(self):
        start_dir = self.path_edit.text().strip() or self._selected_directory
        dialog = QFileDialog(self, self._title, start_dir)
        dialog.setFileMode(QFileDialog.FileMode.Directory)
        dialog.setOption(QFileDialog.Option.ShowDirsOnly, True)
        dialog.setOption(QFileDialog.Option.DontUseNativeDialog, True)
        dialog.setWindowFlags(dialog.windowFlags() | Qt.WindowType.FramelessWindowHint)
        dialog.setLabelText(QFileDialog.DialogLabel.Accept, SettingsLogic.tr('dialog_open', 'Otwórz'))
        dialog.setLabelText(QFileDialog.DialogLabel.Reject, SettingsLogic.tr('dialog_cancel', 'Anuluj'))
        dialog.setStyleSheet(self.styleSheet())
        if dialog.exec() and dialog.selectedFiles():
            self.path_edit.setText(dialog.selectedFiles()[0])

    def _accept(self):
        path = self.path_edit.text().strip()
        if not path:
            return
        self._selected_directory = path
        self.accept()

    def retranslate_ui(self):
        self.info_label.setText(self._info_text)
        self.browse_button.setText(self._browse_text)
        self.accept_button.setText(self._accept_text)
        self.cancel_button.setText(SettingsLogic.tr('dialog_cancel', 'Anuluj'))


class ConfirmDialog(QDialog):
    def __init__(self, parent, stylesheet: str, title: str, message: str):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setModal(True)
        self.setStyleSheet(stylesheet)
        self._confirmed = False
        self._title = title
        self._message = message

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        self.title_label = QLabel(self)
        self.title_label.setProperty('secondary', True)
        self.message_label = QLabel(self)
        self.message_label.setWordWrap(True)

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 0, 0, 0)
        buttons.setSpacing(8)
        self.cancel_button = QPushButton(self)
        self.confirm_button = QPushButton(self)
        self.confirm_button.setObjectName('runButton')
        buttons.addStretch()
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.confirm_button)

        layout.addWidget(self.title_label)
        layout.addWidget(self.message_label)
        layout.addLayout(buttons)

        self.cancel_button.clicked.connect(self.reject)
        self.confirm_button.clicked.connect(self._confirm)
        self.retranslate_ui()

    def _confirm(self):
        self._confirmed = True
        self.accept()

    def retranslate_ui(self):
        self.title_label.setText(self._title)
        self.message_label.setText(self._message)
        self.cancel_button.setText(SettingsLogic.tr('dialog_cancel', 'Anuluj'))
        self.confirm_button.setText(SettingsLogic.tr('dialog_yes', 'Tak'))

    @classmethod
    def ask(cls, parent, stylesheet: str, title: str, message: str) -> bool:
        dialog = cls(parent, stylesheet, title, message)
        dialog.exec()
        return dialog._confirmed


class WarningConfirmDialog(QDialog):
    WARNING_STYLESHEET = """
        QDialog {
            background: #1f1414;
            border: 1px solid #b9472f;
            border-radius: 16px;
        }
        QLabel {
            color: #f3ddd5;
            background: transparent;
        }
        QLabel#warningTitle {
            color: #ffb08f;
            font-size: 15px;
            font-weight: 700;
        }
        QLabel#warningBadge {
            color: #1f1414;
            background: #ff7a45;
            border-radius: 10px;
            padding: 4px 10px;
            font-weight: 700;
        }
        QPushButton {
            min-height: 34px;
            padding: 0 14px;
            border-radius: 10px;
            border: 1px solid #7c3a2b;
            background: #311d1d;
            color: #f3ddd5;
        }
        QPushButton:hover {
            background: #3c2323;
            border: 1px solid #b9472f;
        }
        QPushButton#dangerConfirmButton {
            background: #c0392b;
            border: 1px solid #ff8f70;
            color: #fff3ef;
            font-weight: 700;
        }
        QPushButton#dangerConfirmButton:hover {
            background: #d84b38;
        }
    """

    def __init__(self, parent, title: str, message: str):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setModal(True)
        self.setStyleSheet(self.WARNING_STYLESHEET)
        self._confirmed = False

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(10)
        self.badge_label = QLabel(self)
        self.badge_label.setObjectName('warningBadge')
        self.title_label = QLabel(title, self)
        self.title_label.setObjectName('warningTitle')
        header.addWidget(self.badge_label, 0, Qt.AlignmentFlag.AlignVCenter)
        header.addWidget(self.title_label, 1)

        self.message_label = QLabel(message, self)
        self.message_label.setWordWrap(True)

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 0, 0, 0)
        buttons.setSpacing(8)
        self.cancel_button = QPushButton(self)
        self.confirm_button = QPushButton(self)
        self.confirm_button.setObjectName('dangerConfirmButton')
        buttons.addStretch()
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.confirm_button)

        layout.addLayout(header)
        layout.addWidget(self.message_label)
        layout.addLayout(buttons)

        self.cancel_button.clicked.connect(self.reject)
        self.confirm_button.clicked.connect(self._confirm)
        self.retranslate_ui()

    def _confirm(self):
        self._confirmed = True
        self.accept()

    def retranslate_ui(self):
        self.badge_label.setText(SettingsLogic.tr('warning_label', 'OSTRZEŻENIE'))
        self.cancel_button.setText(SettingsLogic.tr('dialog_cancel', 'Anuluj'))
        self.confirm_button.setText(SettingsLogic.tr('stage_permanent_delete_button'))

    @classmethod
    def ask(cls, parent, title: str, message: str) -> bool:
        dialog = cls(parent, title, message)
        dialog.exec()
        return dialog._confirmed
