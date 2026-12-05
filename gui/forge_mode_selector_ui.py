# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""Theme-aware combo popup with the shared silver hover orbit."""
from PySide6.QtCore import QElapsedTimer, QEvent, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFontMetrics, QPainter, QPainterPath, QPalette, QPen
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QComboBox,
    QFrame,
    QListView,
    QStyle,
    QStyledItemDelegate,
)

from core.forge_theme_selector_logic import ThemeSelectorLogic
from gui.forge_silver_orbit_ui import paint_silver_orbit


def _color(theme, key, role):
    color = QColor(theme.get(key, ""))
    return color if color.isValid() else QApplication.palette().color(role)


def _mix(a, b, weight):
    return QColor.fromRgbF(
        a.redF() * (1 - weight) + b.redF() * weight,
        a.greenF() * (1 - weight) + b.greenF() * weight,
        a.blueF() * (1 - weight) + b.blueF() * weight,
    )


class ModeItemDelegate(QStyledItemDelegate):
    def __init__(self, view):
        super().__init__(view)
        self.view = view

    def sizeHint(self, option, index):
        metrics = QFontMetrics(option.font)
        return QSize(metrics.horizontalAdvance(str(index.data() or "")) + 30,
                     max(34, metrics.height() + 16))

    def paint(self, painter, option, index):
        theme = self.view.theme_provider()
        role = QPalette.ColorRole
        surface = _color(theme, "field_alt_bg", role.Base)
        text = _color(theme, "text", role.Text)
        accent = _color(theme, "accent", role.Highlight)
        border = _color(theme, "border", role.Mid)
        hovered = self.view.hover_row == index.row() and self.view.isEnabled()
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        rect = QRectF(option.rect).adjusted(3, 2, -3, -2)
        painter.save()
        try:
            painter.setClipRect(option.rect)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.fillRect(option.rect, surface)
            if selected or hovered:
                painter.setBrush(_mix(surface, accent, .18 if selected else .10))
                painter.setPen(QPen(_mix(border, accent, .45), 1))
                painter.drawRoundedRect(rect, 7, 7)
            painter.setFont(option.font)
            painter.setPen(text)
            label = str(index.data() or "")
            text_rect = rect.adjusted(10, 0, -10, 0)
            label = QFontMetrics(option.font).elidedText(
                label, Qt.TextElideMode.ElideRight, max(0, int(text_rect.width()))
            )
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, label)
            if hovered and self.view.hover_clock.isValid():
                track = QPainterPath()
                track.addRoundedRect(rect.adjusted(3, 3, -3, -3), 5, 5)
                paint_silver_orbit(painter, track, self.view.hover_clock.elapsed())
        finally:
            painter.restore()


class ModePopupView(QListView):
    def __init__(self, parent=None, *, theme_provider=None):
        super().__init__(parent)
        self.theme_provider = theme_provider or ThemeSelectorLogic.get_theme
        self.setObjectName("forgeModePopupView")
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)
        self.setUniformItemSizes(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.hover_row = -1
        self.hover_clock = QElapsedTimer()
        self._hover_timer = QTimer(self)
        self._hover_timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._hover_timer.setInterval(16)
        self._hover_timer.timeout.connect(self._tick)
        self.setItemDelegate(ModeItemDelegate(self))
        self.verticalScrollBar().valueChanged.connect(self._clear_hover)

    def _set_hover(self, row):
        if row == self.hover_row:
            return
        self.hover_row = row
        if row >= 0 and self.isVisible() and self.isEnabled():
            self.hover_clock.start()
            self._hover_timer.start()
        else:
            self._hover_timer.stop()
            self.hover_clock.invalidate()
        self.viewport().update()

    def _clear_hover(self, *_):
        self._set_hover(-1)

    def _tick(self):
        if not self.isVisible() or not self.isEnabled() or self.hover_row < 0:
            self._clear_hover()
            self._hover_timer.stop()
            return
        index = self.model().index(self.hover_row, self.modelColumn(), self.rootIndex())
        self.viewport().update(self.visualRect(index))

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        self._set_hover(self.indexAt(event.position().toPoint()).row())

    def viewportEvent(self, event):
        if event.type() in (QEvent.Type.Leave, QEvent.Type.Hide):
            self._clear_hover()
        return super().viewportEvent(event)

    def hideEvent(self, event):
        self._clear_hover()
        super().hideEvent(event)


class ForgeModeSelector(QComboBox):
    def __init__(self, parent=None, *, theme_provider=None):
        super().__init__(parent)
        self.setObjectName("forgeModeSelector")
        self.popup_view = ModePopupView(self, theme_provider=theme_provider)
        self.setView(self.popup_view)
        self.setMaxVisibleItems(6)

    def _style_popup(self):
        popup = self.popup_view.window()
        if popup is self.window() or popup is self.popup_view:
            return
        theme = self.popup_view.theme_provider()
        role = QPalette.ColorRole
        surface = _color(theme, "field_alt_bg", role.Base)
        border = _color(theme, "border", role.Mid)
        palette = popup.palette()
        for key in (role.Window, role.Base, role.Button, role.AlternateBase):
            palette.setColor(key, surface)
        popup.setPalette(palette)
        popup.setAutoFillBackground(True)
        popup.setObjectName("forgeModePopup")
        if isinstance(popup, QFrame):
            popup.setFrameShape(QFrame.Shape.NoFrame)
        popup.setStyleSheet(
            f"QWidget#forgeModePopup {{ background: {surface.name()}; border: 1px solid {border.name()}; }}"
            f"QListView#forgeModePopupView {{ background: {surface.name()}; border: none; outline: none; padding: 0; }}"
        )
        self.popup_view.setPalette(palette)
        self.popup_view.viewport().setPalette(palette)
        self.popup_view.viewport().setAutoFillBackground(True)

    def showPopup(self):
        self._style_popup()
        super().showPopup()
        self._style_popup()

    def hidePopup(self):
        self.popup_view._clear_hover()
        super().hidePopup()
