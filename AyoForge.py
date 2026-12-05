#!/usr/bin/env python3
"""AyoFORGE - launcher i roboczy szkielet nowego projektu."""

import logging
import os
import sys

from PySide6.QtCore import QTimer, qInstallMessageHandler
from PySide6.QtWidgets import QApplication

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def _qt_message_filter(_msg_type, _context, message):
    if "QString::arg: 2 argument(s) missing in" in message:
        return
    if 'OpenType support missing for "' in message:
        return
    print(message)


def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    qInstallMessageHandler(_qt_message_filter)

    from core.forge_settings_logic import APP_VERSION, SettingsLogic
    from core.forge_theme_selector_logic import ThemeSelectorLogic
    from gui.forge_main_ui import MainUI
    from gui.forge_silver_orbit_ui import install_silver_orbit

    app = QApplication(sys.argv)
    app.setApplicationName('AyoFORGE')
    app.setApplicationVersion(APP_VERSION)
    install_silver_orbit(app)

    font = app.font()
    font.setFamilies(['DejaVu Sans', 'Noto Sans', 'Liberation Sans', font.family()])
    app.setFont(font)

    ThemeSelectorLogic.apply(app, persist=False)
    SettingsLogic.setup_qt_translations(app)

    window = MainUI()
    window.show()
    QTimer.singleShot(0, SettingsLogic.ensure_translation_files)
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
