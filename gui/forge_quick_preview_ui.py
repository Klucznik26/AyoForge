# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""Interactive photo fan, with a Qt Quick scene and a QWidget fallback."""
import os
from collections import OrderedDict
from pathlib import Path

from PySide6.QtCore import QEvent, QRectF, QSize, Qt, QUrl, Signal
from PySide6.QtGui import QColor, QImageReader, QPainter, QPalette, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget

from core.forge_settings_logic import PROJECT_ROOT
from core.forge_theme_selector_logic import ThemeSelectorLogic


class PreviewFanWidget(QWidget):
    sort_requested = Signal()
    step_requested = Signal(int)

    def __init__(self, parent=None, *, theme_provider=None):
        super().__init__(parent)
        self.theme_provider = theme_provider or ThemeSelectorLogic.get_theme
        self.paths = []
        self._current = 0
        self._serial = 0
        self._cache = OrderedDict()
        self.hub_compact = False
        self._quick = None
        self._root = None
        self.setMinimumHeight(72)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        if os.environ.get("AYOFORGE_DISABLE_QTQUICK") == "1":
            return
        try:
            from PySide6.QtQuickWidgets import QQuickWidget
            view = QQuickWidget(self)
            self._quick = view
            view.setResizeMode(QQuickWidget.ResizeMode.SizeRootObjectToView)
            view.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            view.setSource(QUrl.fromLocalFile(str(PROJECT_ROOT / "gui" / "qml" / "PreviewFan.qml")))
            if view.status() != QQuickWidget.Status.Ready or view.rootObject() is None:
                raise RuntimeError("; ".join(e.toString() for e in view.errors()))
            self._root = view.rootObject()
            self._root.sortRequested.connect(self.sort_requested.emit)
            self._root.stepRequested.connect(self.step_requested.emit)
            layout = QVBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.addWidget(view)
            view.sceneGraphError.connect(self._fallback)
            self._sync_colors()
        except Exception as exc:  # noqa: BLE001 - optional renderer boundary
            self._fallback(str(exc))

    @property
    def uses_quick(self):
        return self._root is not None

    def _fallback(self, *details):
        print("[AyoFORGE] Photo fan: QWidget fallback:", *details)
        view = self._quick
        self._quick = None
        self._root = None
        if view is not None:
            view.hide()
            view.deleteLater()
        self.update()

    def _sync_colors(self):
        if self._quick is None or self._root is None:
            return
        theme = self.theme_provider()
        # panel_bg can be a QSS gradient, which QColor cannot parse.
        # Use the theme's solid panel color before the native palette.
        bg = QColor(theme.get("panel_bg", ""))
        if not bg.isValid():
            bg = QColor(theme.get("bg_panel", ""))
        if not bg.isValid():
            bg = QApplication.palette().color(QPalette.ColorRole.Base)
        accent = QColor(theme.get('accent', ''))
        if not accent.isValid():
            accent = self.palette().color(QPalette.ColorRole.Highlight)
        self._quick.setClearColor(bg)
        self._root.setProperty("accent", accent)

    def _fallback_accent(self):
        color = QColor(self.theme_provider().get('accent', ''))
        return color if color.isValid() else self.palette().color(QPalette.ColorRole.Highlight)

    def refresh_style(self):
        self._sync_colors()
        self.update()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.Type.StyleChange, QEvent.Type.PaletteChange):
            self._sync_colors()

    def set_images(self, paths, current=0, shuffle=False):
        self.paths = list(paths)
        self._current = max(0, min(current, len(self.paths)-1))
        self._sync_cards(shuffle)

    def set_current(self, index):
        if 0 <= index < len(self.paths) and index != self._current:
            self._current = index
            self._sync_cards(False)

    def _entries(self):
        n = len(self.paths)
        if not n:
            return []
        start = max(0, min(self._current-2, n-5))
        end = min(n, start+5)
        middle = (start+end-1)/2
        return [
            {"url": QUrl.fromLocalFile(str(Path(self.paths[i]).absolute())).toString(),
             "offset": i-middle, "selected": i == self._current,
             "path": self.paths[i]}
            for i in range(start, end)
        ]

    def _sync_cards(self, shuffle):
        if self._root is not None:
            self._serial += 1
            self._root.setProperty("incomingCards", self._entries())
            self._root.setProperty("animateRequest", bool(shuffle))
            self._root.setProperty("requestSerial", self._serial)
        self.update()

    def _thumbnail(self, path):
        if path in self._cache:
            self._cache.move_to_end(path)
            return self._cache[path]
        reader = QImageReader(path)
        reader.setAutoTransform(True)
        size = reader.size()
        if size.isValid():
            reader.setScaledSize(size.scaled(QSize(180, 240), Qt.AspectRatioMode.KeepAspectRatio))
        pixmap = QPixmap.fromImage(reader.read())
        self._cache[path] = pixmap
        if len(self._cache) > 24:
            self._cache.popitem(last=False)
        return pixmap

    def paintEvent(self, event):
        if self.uses_quick:
            return
        entries = self._entries()
        if not entries:
            return
        h = max(12, min(self.height()*0.72, self.width()*0.36, 112))
        w = h*0.74
        spread = max(0, min(w*0.48, (self.width()-w-14)/5))
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            for entry in sorted(entries, key=lambda e: (e['selected'], -abs(e['offset']))):
                offset = entry['offset']
                painter.save()
                painter.translate(self.width()/2+offset*spread,
                                  self.height()/2+h*0.10+abs(offset)*h*0.035-(h*0.24 if entry['selected'] else 0))
                painter.rotate(offset*13)
                rect = QRectF(-w/2,-h/2,w,h)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(0,0,0,110))
                painter.drawRoundedRect(rect.translated(2,3),4,4)
                painter.setBrush(QColor("#B7BEC4"))
                painter.setPen(QPen(self._fallback_accent() if entry['selected'] else QColor("#D0D5DA"), 2 if entry['selected'] else 1))
                painter.drawRoundedRect(rect,4,4)
                inner = rect.adjusted(4,4,-4,-4)
                painter.fillRect(inner,QColor("#182423"))
                pixmap = self._thumbnail(entry['path'])
                if not pixmap.isNull():
                    scaled = QSize(pixmap.width(),pixmap.height()).scaled(inner.size().toSize(),Qt.AspectRatioMode.KeepAspectRatio)
                    target = QRectF(-scaled.width()/2,-scaled.height()/2,scaled.width(),scaled.height())
                    painter.drawPixmap(target,pixmap,QRectF(pixmap.rect()))
                painter.restore()
        finally:
            painter.end()

    def mouseReleaseEvent(self, event):
        if not self.uses_quick and event.button() == Qt.MouseButton.LeftButton:
            self.sort_requested.emit()
            event.accept()
        else:
            super().mouseReleaseEvent(event)

    def wheelEvent(self, event):
        if not self.uses_quick and event.angleDelta().y():
            self.step_requested.emit(-1 if event.angleDelta().y()>0 else 1)
            event.accept()
        else:
            super().wheelEvent(event)
