# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
# Adapted from AyoMONITOR 1.9.0 shared interface controls.
"""Shared AyoFORGE silver orbit for AyoFORGE controls.

One timer for the hovered control; the overlay never handles input.
Distances are measured along the actual rounded or circular perimeter.
"""
from PySide6.QtCore import QElapsedTimer, QEvent, QObject, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QCursor, QPainter, QPainterPath, QRadialGradient
from PySide6.QtWidgets import QAbstractButton, QApplication, QPushButton, QToolButton, QWidget
from shiboken6 import isValid


def _can_animate(button):
    # The Run button opts into decorative hover even when execution is blocked.
    return button.isEnabled() or bool(button.property('orbitWhenDisabled'))


def paint_silver_orbit(painter, path, elapsed_ms):
    """Paint the shared AMBO-inspired orbit on any QPainter path."""
    length = path.length()
    if length <= 0:
        return
    phase = (elapsed_ms % 1800) / 1800.0
    painter.save()
    try:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setPen(Qt.PenStyle.NoPen)
        def point(distance):
            return path.pointAtPercent(path.percentAtLength(distance % length))
        for offset in (0.0, length/2.0):
            head = phase*length + offset
            # AMBO's 30 particles, spaced by 1.35 logical pixels.
            # On tiny controls shorten the tail to avoid overlapping heads.
            spacing = min(1.35, length/75.0)
            for i in range(30):
                strength = (i+1)/30.0
                alpha = round(220*strength*(0.25+0.75*strength))
                painter.setBrush(QColor(177, 200, 219, alpha))
                radius = (1.5 + i*0.09)/2
                painter.drawEllipse(point(head-(30-i)*spacing), radius, radius)
            pos = point(head)
            glow = QRadialGradient(pos, 6.0)
            glow.setColorAt(0, QColor(244, 250, 255, 170))
            glow.setColorAt(0.35, QColor(202, 221, 237, 100))
            glow.setColorAt(0.72, QColor(172, 199, 222, 42))
            glow.setColorAt(1, QColor(172, 199, 222, 0))
            painter.setBrush(glow)
            painter.drawEllipse(pos, 6.0, 6.0)
            painter.setBrush(QColor("#F3F8FC"))
            painter.drawEllipse(pos, 2.25, 2.25)
    finally:
        painter.restore()


class SilverOrbitOverlay(QWidget):
    def __init__(self, button, clock):
        super().__init__(button)
        self._button = button
        self._clock = clock
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground, True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setGeometry(button.rect())

    def _track(self):
        path = QPainterPath()
        # Glass cabochons expose their animated circular outline.
        outline = getattr(self._button, "orbit_outline", None)
        if callable(outline):
            rect = outline()
            path.arcMoveTo(rect, 90)
            path.arcTo(rect, 90, -360)
            path.closeSubpath()
            return path
        rect = QRectF(self.rect()).adjusted(3, 3, -3, -3)
        if rect.width() <= 0 or rect.height() <= 0:
            return path
        radius = min(5.0 if isinstance(self._button, QToolButton) else 8.0,
                     rect.width()/2, rect.height()/2)
        x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
        d = 2*radius
        path.moveTo(x+w/2, y)
        path.lineTo(x+w-radius, y)
        path.arcTo(QRectF(x+w-d,y,d,d), 90, -90)
        path.lineTo(x+w, y+h-radius)
        path.arcTo(QRectF(x+w-d,y+h-d,d,d), 0, -90)
        path.lineTo(x+radius, y+h)
        path.arcTo(QRectF(x,y+h-d,d,d), -90, -90)
        path.lineTo(x, y+radius)
        path.arcTo(QRectF(x,y,d,d), 180, -90)
        path.lineTo(x+w/2, y)
        path.closeSubpath()
        return path

    def paintEvent(self, event):
        if not isValid(self._button) or not _can_animate(self._button):
            return
        path = self._track()
        length = path.length()
        if length <= 0:
            return
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.setPen(Qt.PenStyle.NoPen)
            paint_silver_orbit(painter, path, self._clock.elapsed())
        finally:
            painter.end()


class SilverOrbitController(QObject):
    def __init__(self, app):
        super().__init__(app)
        self._target = None
        self._overlay = None
        self._clock = QElapsedTimer()
        self._timer = QTimer(self)
        self._timer.setTimerType(Qt.TimerType.PreciseTimer)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)
        app.installEventFilter(self)

    @staticmethod
    def _eligible(widget):
        return isinstance(widget, (QPushButton, QToolButton)) or (
            isinstance(widget, QAbstractButton)
            and bool(widget.property("sortCircularOrbit"))
        )

    def _stop(self):
        self._timer.stop()
        overlay = self._overlay
        self._overlay = None
        self._target = None
        if overlay is not None and isValid(overlay):
            overlay.hide()
            overlay.deleteLater()

    def _start(self, widget):
        if widget is self._target:
            return
        self._stop()
        if not _can_animate(widget) or not widget.isVisible():
            return
        self._target = widget
        self._clock.start()
        self._overlay = SilverOrbitOverlay(widget, self._clock)
        self._overlay.show()
        self._overlay.raise_()
        self._timer.start()

    @staticmethod
    def _cursor_over(target):
        if target.isEnabled():
            return target.underMouse()
        # Disabled controls may not receive the usual hover events.
        hit = QApplication.widgetAt(QCursor.pos())
        return hit is target or (hit is not None and target.isAncestorOf(hit))

    def _tick(self):
        target, overlay = self._target, self._overlay
        if (target is None or overlay is None or not isValid(target)
                or not isValid(overlay) or not target.isVisible()
                or not _can_animate(target)
                or not self._cursor_over(target)):
            self._stop()
            return
        if overlay.geometry() != target.rect():
            overlay.setGeometry(target.rect())
        overlay.update()

    def eventFilter(self, obj, event):
        kind = event.type()
        if kind == QEvent.Type.Enter and self._eligible(obj):
            self._start(obj)
        elif obj is self._target:
            if kind in (QEvent.Type.Leave, QEvent.Type.Hide, QEvent.Type.Close,
                        QEvent.Type.Destroy):
                self._stop()
            elif kind == QEvent.Type.EnabledChange and not _can_animate(obj):
                self._stop()
        elif kind == QEvent.Type.WindowDeactivate and self._target is not None:
            self._stop()
        # On some platforms a disabled button's mouse move is delivered to
        # its enabled parent instead. Detect the opted-in control under it.
        if kind in (QEvent.Type.MouseMove, QEvent.Type.HoverMove, QEvent.Type.Enter):
            if self._target is None:
                hit = QApplication.widgetAt(QCursor.pos())
                if (hit is not None and self._eligible(hit)
                        and hit.property('orbitWhenDisabled')):
                    self._start(hit)
        return False


def install_silver_orbit(app):
    if getattr(app, "_ayosort_silver_orbit", None) is None:
        app._ayosort_silver_orbit = SilverOrbitController(app)
