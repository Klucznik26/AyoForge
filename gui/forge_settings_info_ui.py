from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from core.forge_settings_logic import APP_VERSION, SettingsLogic


class SettingsInfoUI(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(450, 680)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        root = QWidget(self)
        root.setObjectName("forgeInfoRoot")
        layout.addWidget(root)

        outer = QVBoxLayout(root)
        outer.setContentsMargins(16, 16, 16, 16)

        panel = QFrame(root)
        panel.setObjectName("forgeInfoPanel")
        outer.addWidget(panel)

        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(0, 0, 0, 20)
        panel_layout.setSpacing(0)

        top = QHBoxLayout()
        top.setContentsMargins(16, 16, 16, 0)
        top.addStretch()
        title_label = QLabel(SettingsLogic.tr("info_title", "About AyoFORGE"))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet(
            "color: #CFE8DC; background: transparent; border: none; font-size: 14px; font-weight: 700;"
        )
        btn_close = QPushButton("✕")
        btn_close.setFixedSize(30, 30)
        btn_close.clicked.connect(self.accept)
        btn_close.setStyleSheet(
            "QPushButton { color: white; background: transparent; border: none; border-radius: 10px; font-size: 16px; }"
            "QPushButton:hover { background: rgba(4, 227, 138, 0.14); }"
        )
        top.addStretch()
        top.addWidget(title_label)
        top.addStretch()
        top.addWidget(btn_close)
        panel_layout.addLayout(top)

        banner = QLabel()
        banner.setAlignment(Qt.AlignCenter)
        path = Path(__file__).resolve().parent.parent / "assets" / "Ayo2.png"
        pixmap = QPixmap(str(path))
        if not pixmap.isNull():
            banner.setPixmap(pixmap.scaled(390, 390, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        panel_layout.addWidget(banner)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(25, 10, 25, 10)

        title = QLabel("AyoFORGE")
        title.setObjectName("Section")
        title.setAlignment(Qt.AlignCenter)
        version = QLabel(f"v {APP_VERSION}")
        version.setObjectName("Text")
        version.setAlignment(Qt.AlignCenter)
        desc = QLabel(SettingsLogic.tr("info_desc_main"))
        desc.setObjectName("Text")
        desc.setWordWrap(True)
        content_layout.addWidget(title)
        content_layout.addWidget(version)
        content_layout.addWidget(desc)
        panel_layout.addWidget(content)
        panel_layout.addStretch()

        close_button = QPushButton(SettingsLogic.tr("exit", "Close"))
        close_button.setObjectName("runButton")
        close_button.clicked.connect(self.accept)
        button_layout = QVBoxLayout()
        button_layout.setContentsMargins(25, 0, 25, 0)
        button_layout.addWidget(close_button)
        panel_layout.addLayout(button_layout)

        self.setStyleSheet(
            "#forgeInfoRoot { background-color: rgba(10, 25, 20, 0.30); border-radius: 26px; }"
            "#forgeInfoPanel { background-color: rgba(19, 29, 37, 0.94); border-radius: 18px; border: 1px solid rgba(4, 227, 138, 0.20); }"
            "QLabel#Section { font-size: 15px; font-weight: bold; margin-top: 15px; color: #CFE8DC; }"
            "QLabel#Text { font-size: 12px; color: #CFE8DC; }"
            "QPushButton#runButton { padding: 10px; font-weight: bold; }"
        )

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent):
        if event.buttons() == Qt.LeftButton and hasattr(self, "_drag_pos"):
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()
