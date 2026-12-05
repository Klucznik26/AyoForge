# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
# Adapted from AyoMONITOR 1.9.0 shared interface controls.
"""Shared themed client-side dialog title bar, adapted from AyoUP."""
from PySide6.QtCore import QByteArray, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QGuiApplication, QIcon, QPainter, QPalette, QPixmap
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QHBoxLayout, QLabel, QSizePolicy, QToolButton, QWidget

def _color(value, palette, role):
    if value.startswith("palette("):
        roles = {"window": QPalette.Window, "base": QPalette.Base,
                 "text": QPalette.Text, "mid": QPalette.Mid,
                 "button": QPalette.Button}
        return palette.color(roles.get(value[8:-1], role))
    color = QColor(value)
    return color if color.isValid() else palette.color(role)


def _navigation_icon(shape, normal, active, selected, disabled):
    icon = QIcon()
    for mode, state, color in (
        (QIcon.Mode.Normal, QIcon.State.Off, normal),
        (QIcon.Mode.Active, QIcon.State.Off, active),
        (QIcon.Mode.Selected, QIcon.State.Off, active),
        (QIcon.Mode.Normal, QIcon.State.On, selected),
        (QIcon.Mode.Active, QIcon.State.On, selected),
        (QIcon.Mode.Selected, QIcon.State.On, selected),
        (QIcon.Mode.Disabled, QIcon.State.Off, disabled),
        (QIcon.Mode.Disabled, QIcon.State.On, disabled),
    ):
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
            'viewBox="0 0 24 24" fill="none" stroke="' + color.name()
            + '" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
            + shape + '</svg>'
        )
        renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
        for dpr in (1, 2, 3):
            pixmap = QPixmap(20 * dpr, 20 * dpr)
            pixmap.fill(Qt.GlobalColor.transparent)
            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            renderer.render(painter, QRectF(0, 0, 20 * dpr, 20 * dpr))
            painter.end()
            pixmap.setDevicePixelRatio(dpr)
            icon.addPixmap(pixmap, mode, state)
    return icon


class FileDialogTitleBar(QWidget):
    """Client-side title bar; compositor handles movement where supported."""

    def __init__(self, dialog, theme, normal, active, selected, disabled,
                 emblem_shape='<path d="M3 7V5h6l2 2h10v13H3z"/>', *, translate=None):
        super().__init__(dialog)
        self._dialog = dialog
        self._drag_offset = None
        self.setObjectName("ayoFileTitleBar")
        self.setFixedHeight(42)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            f"QWidget#ayoFileTitleBar {{ background: {theme['bg_main']};"
            f" border: none; border-bottom: 1px solid {theme['border']}; }}"
        )
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 4, 8, 4)
        layout.setSpacing(8)
        emblem = QLabel(self)
        emblem.setFixedSize(30, 30)
        emblem.setAlignment(Qt.AlignmentFlag.AlignCenter)
        emblem.setPixmap(_navigation_icon(
            emblem_shape, normal, active, selected, disabled,
        ).pixmap(QSize(20, 20)))
        emblem.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout.addWidget(emblem)
        self.title = QLabel(dialog.windowTitle(), self)
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setStyleSheet(
            f"color: {theme['title']}; font-size: 13px; font-weight: 600;"
            " background: transparent; border: none;"
        )
        self.title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        dialog.windowTitleChanged.connect(self.title.setText)
        layout.addWidget(self.title, 1)
        close = QToolButton(self)
        close.setFixedSize(30, 30)
        close.setIconSize(QSize(20, 20))
        close.setIcon(_navigation_icon(
            '<path d="m6 6 12 12M18 6 6 18"/>',
            normal, active, selected, disabled,
        ))
        tr = translate or (lambda key: 'Cancel' if key == 'qt_cancel' else key)
        close.setToolTip(tr('qt_cancel'))
        close.setAccessibleName(tr('qt_cancel'))
        close.setCursor(Qt.CursorShape.PointingHandCursor)
        close.setStyleSheet(
            "QToolButton { background: transparent; border: 1px solid transparent;"
            " border-radius: 6px; padding: 3px; }"
            f"QToolButton:hover {{ background: {theme['danger_hover']};"
            f" border: 1px solid {theme['danger']}; }}"
        )
        close.clicked.connect(dialog.reject)
        layout.addWidget(close)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            handle = self._dialog.windowHandle()
            if handle is not None and handle.startSystemMove():
                event.accept()
                return
            # Wayland does not allow positioning top-level windows manually.
            # Only use a manual fallback on platforms where QWidget.move works.
            if not QGuiApplication.platformName().lower().startswith("wayland"):
                self._drag_offset = (
                    event.globalPosition().toPoint()
                    - self._dialog.frameGeometry().topLeft()
                )
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self._dialog.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_offset = None
        super().mouseReleaseEvent(event)
