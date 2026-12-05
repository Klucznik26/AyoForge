# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""Theme picker using the shared glass cabochon and dialog title bar."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from core.forge_settings_logic import SettingsLogic, PROJECT_ROOT
from core.forge_theme_selector_logic import ThemeSelectorLogic
from gui.forge_cabochon_ui import CabochonOptionUI
from gui.forge_dialog_title_ui import FileDialogTitleBar, _color


# Original theme identities, now drawn as circular glass inserts instead of
# hexagonal PNG badges. The backdrop hints at the actual theme palette.
_ART = {
    'dark': ('#101319', '#42546D', '#DCEAFF',
             '<path d="M37 18a17 17 0 1 0 15 26A16 16 0 0 1 37 18Z" fill="currentColor" stroke="none"/>'
             '<path d="M53 17v8m-4-4h8M23 17v5m-2.5-2.5h5"/>'),
    'light': ('#896337', '#D4AD78', '#FFF8E9',
              '<circle cx="36" cy="36" r="11" fill="currentColor" stroke="none"/>'
              '<path d="M36 13v8m0 30v8M13 36h8m30 0h8M20 20l6 6m20 20 6 6M52 20l-6 6M26 46l-6 6"/>'),
    'creative': ('#211522', '#A95880', '#FFD1AF',
                 '<path d="M36 19c-17 0-22 20-9 29 10 7 25 0 25-11 0-9-9-14-16-9-5 4-2 11 4 11" stroke-width="4"/>'
                 '<circle cx="53" cy="20" r="2" fill="currentColor" stroke="none"/>'),
    'relax': ('#34483A', '#9DBA92', '#ECF5DD',
              '<path d="M17 51C17 31 34 19 55 18c0 23-10 38-28 37M17 55 44 29M30 43v-9M30 43h10" stroke-width="3"/>'),
    'arctic': ('#0D1928', '#4B98C9', '#E2F2FF',
               '<path d="M36 13v46M16 24l40 24M16 48l40-24M30 19l6 6 6-6m-12 34 6-6 6 6M18 31l9-2-2-9m22 32-2-9 9-2M18 41l9 2-2 9m22-32-2 9 9 2"/>'),
    'system': ('#303840', '#7C8996', '#F0F3F7',
               '<path d="M31 17h10l2 7 6 3 6-2 5 9-5 5v4l5 5-5 9-7-2-5 2-2 7H31l-2-7-5-2-7 2-5-9 5-5v-4l-5-5 5-9 6 2 6-3z" transform="translate(5 4) scale(.86)"/>'
               '<circle cx="36" cy="36" r="8"/>'),
    'emerald': ('#0B1211', '#269B7C', '#B2FFE3',
                '<path d="M26 16h20l12 14-22 27-22-27zM14 30h44M26 16l-6 14 16 27 16-27-6-14M36 16l-10 14 10 27 10-27z"/>'),
}


def _artwork(code):
    base, glow, ink, glyph = _ART[code]
    # Explicit stroke/fill instead of relying on currentColor inheritance in QtSvg.
    glyph = glyph.replace("currentColor", ink)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 72">'
        '<defs><radialGradient id="bg" cx="38%" cy="28%" r="80%">'
        f'<stop offset="0" stop-color="{glow}"/><stop offset="1" stop-color="{base}"/>'
        '</radialGradient></defs><rect width="72" height="72" fill="url(#bg)"/>'
        f'<g fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">'
        + glyph + '</g></svg>'
    )


class ThemeSelectorUI(QDialog):
    theme_selected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        tr = SettingsLogic.tr
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setWindowTitle(tr('theme_selector_title', 'Theme').rstrip(':'))
        self.setModal(True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setMinimumSize(470, 365)
        self.setObjectName("ayoThemeDialog")
        self.current_theme = SettingsLogic.get_theme()
        self.preview_theme = self.current_theme if self.current_theme in _ART else 'system'
        self.names = {code: tr('theme_' + code) for code in _ART}

        theme = ThemeSelectorLogic.get_theme()
        palette = self.palette()
        normal = _color(theme['icon_color'], palette, QPalette.ColorRole.WindowText)
        if theme['name'] == 'emerald':
            normal = QColor("#B7BEC4")
        active = _color(theme['title'], palette, QPalette.ColorRole.WindowText)
        selected = _color(theme['selection_text'], palette, QPalette.ColorRole.HighlightedText)
        disabled = _color(theme['text_muted'], palette, QPalette.ColorRole.Mid)
        accent = _color(theme['accent'], palette, QPalette.ColorRole.Highlight)
        self.setStyleSheet(
            f"QDialog#ayoThemeDialog {{ background: {theme['bg_main']};"
            f" border: 1px solid {theme['border']}; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, 1)
        layout.setSpacing(0)
        layout.addWidget(FileDialogTitleBar(
            self, theme, normal, active, selected, disabled,
            translate=lambda key: tr("dialog_cancel", "Cancel") if key == "qt_cancel" else tr(key, "Close"),
            emblem_shape='<path d="M12 3a9 9 0 1 0 0 18h2a2 2 0 0 0 1-3.7 2 2 0 0 1 1-3.7h2a3 3 0 0 0 3-3C21 6 17 3 12 3Z"/><circle cx="8" cy="9" r="0.8"/><circle cx="12" cy="7" r="0.8"/><circle cx="16" cy="9" r="0.8"/>',
        ))
        self.main_container = QWidget(self)
        self.main_container.setObjectName("themeSelectorRoot")
        self.main_container.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        layout.addWidget(self.main_container, 1)
        body = QVBoxLayout(self.main_container)
        body.setContentsMargins(16, 12, 16, 16)
        body.setSpacing(8)
        self.info_label = QLabel()
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setMinimumHeight(44)
        body.addWidget(self.info_label)
        self.options = {}
        # 4 + 3 keeps all seven themes equal, including the experimental one.
        for codes in (('dark', 'light', 'creative', 'relax'), ('arctic', 'system', 'emerald')):
            row = QHBoxLayout()
            row.setSpacing(10)
            row.addStretch()
            for code in codes:
                option = CabochonOptionUI(
                    code, self.names[code], code, flag_svg=_artwork(code),
                    accent=accent, selected=(code == self.preview_theme), size=94,
                )
                option.clicked.connect(lambda _checked=False, c=code: self.on_theme_clicked(c))
                option.hovered.connect(self.on_hover)
                option.left.connect(self.on_leave)
                row.addWidget(option)
                self.options[code] = option
            row.addStretch()
            body.addLayout(row)
        body.addStretch(1)
        self.btn_confirm = QPushButton(tr('theme_apply', 'Apply'))
        self.btn_confirm.setMinimumSize(126, 38)
        self.btn_confirm.clicked.connect(self.confirm_theme)
        bottom = QHBoxLayout()
        bottom.addStretch()
        bottom.addWidget(self.btn_confirm)
        bottom.addStretch()
        body.addLayout(bottom)
        self.apply_preview_theme()

    def on_theme_clicked(self, theme_code):
        self.preview_theme = theme_code
        for code, button in self.options.items():
            button.set_selected(code == theme_code)
        self.apply_preview_theme()

    def confirm_theme(self):
        self.theme_selected.emit(self.preview_theme)
        self.accept()

    def apply_preview_theme(self, code=None):
        code = code or self.preview_theme
        theme = ThemeSelectorLogic.get_theme(code)
        self.info_label.setText(self.names[code])
        self.main_container.setStyleSheet(
            f"QWidget#themeSelectorRoot {{ background: {theme['bg_main']}; border: none; }}"
        )
        self.info_label.setStyleSheet(
            f"font-size: 16px; font-weight: 500; color: {theme['text']}; "
            f"background: {theme['field_alt_bg']}; border: 1px solid {theme['border']}; "
            "border-radius: 9px; padding: 6px 12px;"
        )
        self.btn_confirm.setStyleSheet(
            f"QPushButton {{ background: {theme['run_btn_bg']}; color: {theme['run_btn_color']};"
            f" border: {theme['run_btn_border']}; border-radius: 8px; padding: 8px 18px; }}"
            f"QPushButton:hover {{ background: {theme['run_btn_hover_bg']}; color: {theme['run_btn_hover_color']};"
            f" border: {theme['run_btn_hover_border']}; }}"
        )

    def on_hover(self, _symbol, _name, code):
        self.apply_preview_theme(code)

    def on_leave(self):
        self.apply_preview_theme()
