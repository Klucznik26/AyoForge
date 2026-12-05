# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""Compact, thumbnail-free file cards for the AyoFORGE processing queue."""
import os
from collections import OrderedDict

from PySide6.QtCore import QElapsedTimer, QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QFontMetrics, QImageReader, QPainter, QPainterPath, QPalette, QPen
from PySide6.QtWidgets import QAbstractItemView, QListWidget, QListWidgetItem, QStyle, QStyledItemDelegate

from core.forge_theme_selector_logic import ThemeSelectorLogic
from gui.forge_silver_orbit_ui import paint_silver_orbit


PATH_ROLE = int(Qt.ItemDataRole.UserRole)
STATUS_ROLE = PATH_ROLE + 1


def _mix(a, b, amount):
    return QColor.fromRgbF(
        a.redF()*(1-amount)+b.redF()*amount,
        a.greenF()*(1-amount)+b.greenF()*amount,
        a.blueF()*(1-amount)+b.blueF()*amount,
    )


def _color(theme, key, palette, role):
    value = QColor(theme.get(key, ''))
    return value if value.isValid() else palette.color(role)


def _file_size(size):
    if size is None:
        return "—"
    value = float(size)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if value < 1024 or unit == "TiB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1024


class FileCardDelegate(QStyledItemDelegate):
    def __init__(self, view):
        super().__init__(view)
        self.view = view
        self.metadata = OrderedDict()
        self._text_error_reported = False

    def sizeHint(self, option, index):
        return QSize(100, 54)

    def details(self, path):
        if not path:
            return "—", "—"
        if path in self.metadata:
            self.metadata.move_to_end(path)
            return self.metadata[path]
        try:
            size = os.stat(path).st_size
            resolution = QImageReader(path).size()
            dims = f"{resolution.width()} × {resolution.height()}" if resolution.isValid() else "—"
        except OSError:
            size, dims = None, "—"
        result = dims, _file_size(size)
        self.metadata[path] = result
        if len(self.metadata) > 2048:
            self.metadata.popitem(last=False)
        return result

    def paint(self, painter, option, index):
        path = index.data(PATH_ROLE) or ""
        filename = os.path.basename(path) if path else str(index.data() or "")
        stem, extension = os.path.splitext(filename)
        fmt = extension.lstrip(".").upper()
        if fmt == "JPG":
            fmt = "JPEG"
        if not fmt:
            fmt = "—"
        resolution, size = self.details(path)
        status = index.data(STATUS_ROLE)
        theme = self.view.theme_provider()
        pal = option.palette
        surface = _color(theme, "field_alt_bg", pal, QPalette.ColorRole.Base)
        text = _color(theme, "text", pal, QPalette.ColorRole.Text)
        muted = _color(theme, "text_muted", pal, QPalette.ColorRole.Text)
        accent = _color(theme, "accent", pal, QPalette.ColorRole.Highlight)
        border = _color(theme, "border", pal, QPalette.ColorRole.Mid)
        is_light = surface.lightnessF() > .55
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hovered = self.view.hover_row == index.row() and self.view.isEnabled()
        fill = _mix(surface, accent, .18 if selected else .09 if hovered else .025)
        outline = accent if selected else _mix(border, accent, .45) if hovered else border
        formats_dark = {"JPEG": "#E2B77E", "PNG": "#83D7BA", "WEBP": "#9BC5EE"}
        formats_light = {"JPEG": "#87521C", "PNG": "#216B4C", "WEBP": "#315F91"}
        # QPen and QPainter require QColor, not a hexadecimal string.
        ink = QColor((formats_light if is_light else formats_dark).get(fmt, text))
        rect = QRectF(option.rect).adjusted(3, 3, -3, -3)
        if rect.width() < 65:
            return
        painter.save()
        try:
            painter.setClipRect(option.rect)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            # A brief slide-in on shuffle; the list keeps its real selection.
            progress = self.view.reorder_progress()
            if progress < 1:
                painter.setOpacity(.40 + .60*progress)
                painter.translate((1-progress)*8, 0)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(0,0,0,26 if is_light else 75))
            painter.drawRoundedRect(rect.translated(0,1.5), 7, 7)
            painter.setBrush(fill)
            painter.setPen(QPen(outline, 1.4 if selected else 1))
            painter.drawRoundedRect(rect, 7, 7)

            try:
                self._paint_text(painter, rect, stem or filename, fmt, resolution,
                                 size, status, text, muted, ink, surface, accent, theme)
            except Exception as exc:  # noqa: BLE001 - preserve visible card on paint failure
                # A renderer/binding failure must never leave the queue blank.
                if not self._text_error_reported:
                    print(f"[AyoFORGE] File card text rendering: {type(exc).__name__}: {exc}")
                    self._text_error_reported = True
                painter.setFont(self.view.font())
                painter.setPen(text)
                metrics = QFontMetrics(self.view.font())
                tag_width = max(37, metrics.horizontalAdvance(fmt)+12)
                tag = QRectF(rect.right()-8-tag_width, rect.top()+6, tag_width, 18)
                painter.setPen(QPen(ink))
                painter.setBrush(_mix(surface, ink, .08))
                painter.drawRoundedRect(tag, 4, 4)
                painter.drawText(QPointF(tag.center().x()-metrics.horizontalAdvance(fmt)/2,
                                         tag.center().y()+(metrics.ascent()-metrics.descent())/2), fmt)
                painter.setPen(text)
                fallback = metrics.elidedText(stem or filename, Qt.TextElideMode.ElideMiddle,
                                              max(0, int(tag.left()-rect.left()-16)))
                painter.drawText(QPointF(rect.left()+9, rect.top()+17), fallback)
                painter.drawText(QPointF(rect.left()+9, rect.top()+34),
                                 resolution + "  " + size)

            if hovered and self.view.orbit_painter is not False and self.view.hover_clock.isValid():
                track = QPainterPath()
                inner = rect.adjusted(2,2,-2,-2)
                track.arcMoveTo(QRectF(inner.right()-10, inner.top(),10,10), 90)
                track.arcTo(QRectF(inner.right()-10, inner.top(),10,10),90,-90)
                track.arcTo(QRectF(inner.right()-10,inner.bottom()-10,10,10),0,-90)
                track.arcTo(QRectF(inner.left(),inner.bottom()-10,10,10),-90,-90)
                track.arcTo(QRectF(inner.left(),inner.top(),10,10),180,-90)
                track.closeSubpath()
                self.view.orbit_painter(painter, track, self.view.hover_clock.elapsed())
        finally:
            painter.restore()


    def _paint_text(self, painter, rect, name, fmt, resolution, size,
                    status, text, muted, ink, surface, accent, theme):
        # Use the view font rather than the transient style-option font.
        # Explicit baselines avoid Qt's overloaded rectangle/alignment API.
        title_font = QFont(self.view.font())
        title_font.setPixelSize(12)
        title_font.setBold(True)
        small_font = QFont(self.view.font())
        small_font.setPixelSize(11)
        small_font.setBold(False)
        tag_font = QFont(small_font)
        tag_font.setBold(True)
        tm = QFontMetrics(tag_font)
        nm = QFontMetrics(title_font)
        sm = QFontMetrics(small_font)

        tag_w = max(37, tm.horizontalAdvance(fmt)+12)
        tag = QRectF(rect.right()-8-tag_w, rect.top()+6, tag_w, 18)
        pen = QPen(ink)
        pen.setWidthF(0.8)
        painter.setPen(pen)
        painter.setBrush(_mix(surface, ink, .08))
        painter.drawRoundedRect(tag, 4, 4)
        painter.setFont(tag_font)
        painter.setPen(ink)
        painter.drawText(QPointF(tag.center().x()-tm.horizontalAdvance(fmt)/2,
                                 tag.center().y()+(tm.ascent()-tm.descent())/2), fmt)

        left = rect.left()+9
        title_width = max(0, int(tag.left()-left-7))
        title = nm.elidedText(name, Qt.TextElideMode.ElideMiddle, title_width)
        painter.setFont(title_font)
        painter.setPen(text)
        painter.drawText(QPointF(left, rect.top()+19), title)

        painter.setFont(small_font)
        painter.setPen(muted)
        right = rect.right()-9
        baseline = rect.top()+36
        if status:
            mark = "✓" if status == "done" else "!"
            mark_w = sm.horizontalAdvance(mark)
            painter.setPen(accent if status == "done" else _color(theme, "danger", self.view.palette(), QPalette.ColorRole.Text))
            painter.drawText(QPointF(right-mark_w, baseline), mark)
            right -= mark_w+6
            painter.setPen(muted)
        size_width = sm.horizontalAdvance(size)
        painter.drawText(QPointF(right-size_width, baseline), size)
        available = max(0, int(right-size_width-left-6))
        dims = sm.elidedText(resolution, Qt.TextElideMode.ElideRight, available)
        painter.drawText(QPointF(left, baseline), dims)


class FileCardList(QListWidget):
    """Retains QListWidget's row API and paints only visible items."""
    def __init__(self, parent=None, *, theme_provider=None, orbit_painter=None):
        super().__init__(parent)
        self.theme_provider = theme_provider or ThemeSelectorLogic.get_theme
        self.orbit_painter = paint_silver_orbit if orbit_painter is None else orbit_painter
        self.hover_row = -1
        self.hover_clock = QElapsedTimer()
        self.reorder_clock = QElapsedTimer()
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)
        self.card_delegate = FileCardDelegate(self)
        self.setItemDelegate(self.card_delegate)
        self.setUniformItemSizes(True)
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.verticalScrollBar().valueChanged.connect(self._clear_hover)

    def set_paths(self, paths, shuffle=False):
        statuses = {self.item(i).data(PATH_ROLE): self.item(i).data(STATUS_ROLE)
                    for i in range(self.count())} if shuffle else {}
        self._clear_hover()
        self.clear()
        if not shuffle:
            self.card_delegate.metadata.clear()
        for path in paths:
            item = QListWidgetItem(os.path.basename(path))
            item.setData(PATH_ROLE, path)
            if statuses.get(path):
                item.setData(STATUS_ROLE, statuses[path])
            self.addItem(item)
        if shuffle:
            self.reorder_clock.start()
            self._timer.start()

    def set_result(self, path, success):
        for i in range(self.count()):
            item = self.item(i)
            if item.data(PATH_ROLE) == path:
                item.setData(STATUS_ROLE, "done" if success else "error")
                break

    def reorder_progress(self):
        if not self.reorder_clock.isValid():
            return 1.0
        t = min(1.0, self.reorder_clock.elapsed()/320.0)
        return 1.0-(1.0-t)**3

    def _clear_hover(self, *_):
        self.hover_row = -1
        self.hover_clock.invalidate()
        self.viewport().update()

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        row = self.indexAt(event.position().toPoint()).row()
        if row != self.hover_row:
            self.hover_row = row
            if row >= 0 and self.orbit_painter is not False:
                self.hover_clock.start()
                self._timer.start()
            else:
                self.hover_clock.invalidate()
            self.viewport().update()

    def leaveEvent(self, event):
        self._clear_hover()
        super().leaveEvent(event)

    def _tick(self):
        if not self.isVisible() or not self.isEnabled() or not self.viewport().underMouse():
            self.hover_row = -1
            self.hover_clock.invalidate()
        if self.reorder_progress() >= 1:
            self.reorder_clock.invalidate()
        self.viewport().update()
        if (self.hover_row < 0 or self.orbit_painter is False) and not self.reorder_clock.isValid():
            self._timer.stop()
