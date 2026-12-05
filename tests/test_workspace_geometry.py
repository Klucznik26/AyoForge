"""Regression test for the common Ayo Tools workspace contract."""
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("AYOFORGE_DISABLE_QTQUICK", "1")

from PySide6.QtWidgets import QApplication
from gui.forge_workspace_ui import ForgeWorkspaceUI


class WorkspaceGeometryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_default_workspace_geometry(self):
        with patch("core.forge_settings_logic.SettingsLogic.load", return_value={"language": "en", "theme": "dark", "source_directory": ""}):
            workspace = ForgeWorkspaceUI()
            try:
                workspace.resize(1050, 700)
                workspace.show()
                self.app.processEvents()
                panels = (workspace.settings_ui, workspace.toolbox_ui,
                          workspace.stage_ui, workspace.preview_ui)
                expected = ((10, 10, 60, 680), (80, 10, 200, 680),
                            (290, 10, 470, 680), (770, 10, 270, 680))
                self.assertEqual(tuple(p.geometry().getRect() for p in panels), expected)
                self.assertEqual(workspace.preview_ui.bottom_glass.height(), 68)
                for button in (workspace.settings_ui.btn_logo, workspace.settings_ui.btn_lang,
                               workspace.settings_ui.btn_theme, workspace.settings_ui.btn_close):
                    self.assertEqual((button.width(), button.height()), (44, 44))
            finally:
                workspace.close()
                workspace.deleteLater()
                self.app.processEvents()


if __name__ == "__main__":
    unittest.main()
