# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
# Adapted from AyoMONITOR 1.9.0 shared interface controls.
import json

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QApplication, QDialog, QGridLayout, QLabel, QVBoxLayout, QWidget

from core.forge_settings_logic import SettingsLogic, PROJECT_ROOT
from core.forge_theme_selector_logic import ThemeSelectorLogic
from gui.forge_cabochon_ui import CabochonOptionUI
from gui.forge_dialog_title_ui import FileDialogTitleBar, _color
from gui.forge_silver_orbit_ui import install_silver_orbit

ENGLISH_LANGUAGE_NAMES = {
    "pl": "Polish",
    "en": "English",
    "uk": "Ukrainian",
    "tr": "Turkish",
    "sw": "Swahili",
    "sv": "Swedish",
    "sr": "Serbian",
    "sq": "Albanian",
    "sl": "Slovenian",
    "sk": "Slovak",
    "ro": "Romanian",
    "pt": "Portuguese",
    "nb": "Norwegian",
    "nl": "Dutch",
    "mt": "Maltese",
    "mk": "Macedonian",
    "lv": "Latvian",
    "lt": "Lithuanian",
    "it": "Italian",
    "lb": "Luxembourgish",
    "kk": "Kazakh",
    "ka": "Georgian",
    "ja": "Japanese",
    "is": "Icelandic",
    "hy": "Armenian",
    "hu": "Hungarian",
    "hr": "Croatian",
    "gl": "Galician",
    "ga": "Irish",
    "fr": "French",
    "fi": "Finnish",
    "eu": "Basque",
    "et": "Estonian",
    "es": "Spanish",
    "el": "Greek",
    "de": "German",
    "da": "Danish",
    "cs": "Czech",
    "co": "Corsican",
    "ca": "Catalan",
    "bs": "Bosnian",
    "bg": "Bulgarian",
    "az": "Azerbaijani",
    "uz": "Uzbek",
    "tg": "Tajik",
    "mo": "Moldovan",
    "hi": "Hindi",
    "cg": "Montenegrin",
    "isv": "Interslavic",
}

POLISH_LANGUAGE_NAMES = {
    "pl": "polski",
    "en": "angielski",
    "uk": "ukraiński",
    "tr": "turecki",
    "sw": "suahili",
    "sv": "szwedzki",
    "sr": "serbski",
    "sq": "albański",
    "sl": "słoweński",
    "sk": "słowacki",
    "ro": "rumuński",
    "pt": "portugalski",
    "nb": "norweski",
    "nl": "niderlandzki",
    "mt": "maltański",
    "mk": "macedoński",
    "lv": "łotewski",
    "lt": "litewski",
    "it": "włoski",
    "lb": "luksemburski",
    "kk": "kazachski",
    "ka": "gruziński",
    "ja": "japoński",
    "is": "islandzki",
    "hy": "ormiański",
    "hu": "węgierski",
    "hr": "chorwacki",
    "gl": "galisyjski",
    "ga": "irlandzki",
    "fr": "francuski",
    "fi": "fiński",
    "eu": "baskijski",
    "et": "estoński",
    "es": "hiszpański",
    "el": "grecki",
    "de": "niemiecki",
    "da": "duński",
    "cs": "czeski",
    "co": "korsykański",
    "ca": "kataloński",
    "bs": "bośniacki",
    "bg": "bułgarski",
    "az": "azerski",
    "uz": "uzbecki",
    "tg": "tadżycki",
    "mo": "mołdawski",
    "hi": "hindi",
    "cg": "czarnogórski",
    "isv": "międzysłowiański",
}

SAFE_NATIVE_LABELS = {
    "hi": "हिन्दी",
}


def _load_flag_svgs():
    """Load bundled vector art, never a system font or a network resource."""
    directory = PROJECT_ROOT / "assets" / "icons"
    flags = {}
    for path in sorted(directory.glob("language_flags_[0-9]*.json")):
        try:
            flags.update(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError) as exc:
            print(f"[AyoFORGE] Cannot load flags {path.name}: {exc}")
    return flags


def _flag_country(symbol):
    # Preserve the existing country assignments without rendering emoji.
    return "".join(chr(ord(c) - 0x1F1E6 + ord("a"))
                   for c in symbol if 0x1F1E6 <= ord(c) <= 0x1F1FF)


_GLOBE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
<circle cx="24" cy="24" r="20" fill="#2879a5" stroke="#d2ecec" stroke-width="2"/>
<path d="M5 24h38M9 14h30M9 34h30" fill="none" stroke="#d2ecec" stroke-width="1.5"/>
<ellipse cx="24" cy="24" rx="9" ry="20" fill="none" stroke="#d2ecec" stroke-width="1.5"/>
</svg>"""


class SettingsLanguageOptionUI(CabochonOptionUI):
    def __init__(self, flag, native_name, code, parent=None, flag_svg=None,
                 accent=None, selected=False):
        super().__init__(flag, native_name, code, parent, flag_svg, accent, selected,
                         art_aspect=1.0 if code == "isv" else 4.0/3.0)


class SettingsLanguageUI(QDialog):
    language_selected = Signal(str)

    def __init__(self, parent=None, *, current_theme=None, current_language=None):
        super().__init__(parent)
        self.parent_strings = SettingsLogic.get_translations()
        self.selected_language = None
        options = [(code, '🇬🇧' if code == 'en' else flag, name)
                   for name, code, flag in SettingsLogic.get_languages()]
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setWindowTitle(SettingsLogic.tr('label_language', 'Language').rstrip(':'))
        self.setModal(True)
        self.setMinimumSize(645, 650)
        self.setObjectName("ayoLanguageDialog")

        theme = ThemeSelectorLogic.get_theme(current_theme)
        palette = self.palette()
        normal = _color(theme.get('icon_color', theme['text']), palette, QPalette.ColorRole.WindowText)
        active = _color(theme['title'], palette, QPalette.ColorRole.WindowText)
        selected = _color(theme['selection_text'], palette, QPalette.ColorRole.HighlightedText)
        disabled = _color(theme['text_muted'], palette, QPalette.ColorRole.Mid)
        accent = _color(theme['accent'], palette, QPalette.ColorRole.Highlight)

        self.setStyleSheet(
            f"QDialog#ayoLanguageDialog {{ background: {theme['bg_main']};"
            f" border: 1px solid {theme['border']}; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, 1)
        layout.setSpacing(0)
        layout.addWidget(FileDialogTitleBar(
            self, theme, normal, active, selected, disabled,
            translate=lambda key: self.parent_strings.get(key, self.parent_strings.get('btn_close', 'Close')),
            emblem_shape='<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
        ))

        self.main_container = QWidget(self)
        self.main_container.setObjectName('languageSelectorRoot')
        self.main_container.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.main_container.setStyleSheet(
            f"QWidget#languageSelectorRoot {{ background: {theme['bg_main']}; border: none; }}"
        )
        layout.addWidget(self.main_container)
        container_layout = QVBoxLayout(self.main_container)
        container_layout.setContentsMargins(16, 12, 16, 16)
        container_layout.setSpacing(8)

        self.info_label = QLabel(" ")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setMinimumHeight(44)
        self.info_label.setStyleSheet(
            f"font-size: 16px; font-weight: 500; color: {theme['text']}; "
            f"background: {theme['field_alt_bg']}; border: 1px solid {theme['border']}; "
            "border-radius: 9px; padding: 6px 12px;"
        )
        container_layout.addWidget(self.info_label)
        self._current_code = current_language or SettingsLogic.get_language_code()
        self._current_label = next(
            ((flag, native_name, code) for code, flag, native_name in options
             if code == self._current_code), None
        )

        grid_widget = QWidget()
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(8)

        flag_svgs = _load_flag_svgs()
        columns = 7
        for i, (code, flag, native_name) in enumerate(options):
            row = i // columns
            col = i % columns
            svg = _GLOBE_SVG if code == 'isv' else flag_svgs.get(_flag_country(flag))
            btn = SettingsLanguageOptionUI(flag, native_name, code, flag_svg=svg,
                                           accent=accent, selected=(code == self._current_code))
            btn.setProperty('sortLanguageOrbit', True)
            btn.clicked.connect(lambda _checked=False, c=code: self.select_language(c))
            btn.hovered.connect(self.on_hover)
            btn.left.connect(self.on_leave)
            grid_layout.addWidget(btn, row, col)

        container_layout.addWidget(grid_widget)
        self.on_leave()
        install_silver_orbit(QApplication.instance())

    def select_language(self, code):
        self.selected_language = code
        self.language_selected.emit(code)
        self.accept()

    def on_hover(self, _flag, native_name, _code):
        code = _code
        key = f"lang_{code}"
        localized_name = self.parent_strings.get(key, key)
        safe_native_name = SAFE_NATIVE_LABELS.get(code, native_name)

        if localized_name == key:
            names = POLISH_LANGUAGE_NAMES if SettingsLogic.get_language_code() == 'pl' else ENGLISH_LANGUAGE_NAMES
            localized_name = names.get(code, safe_native_name)

        if localized_name == safe_native_name:
            self.info_label.setText(safe_native_name)
        else:
            self.info_label.setText(f"{safe_native_name} — {localized_name}")

    def on_leave(self):
        if self._current_label:
            self.on_hover(*self._current_label)
        else:
            self.info_label.setText(" ")
