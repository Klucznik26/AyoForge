# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
"""AyoFORGE signature: fixed black background, vector silver lettering and emerald pulse."""
from random import randint

from PySide6.QtCore import QElapsedTimer, QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QRadialGradient, QTransform
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QSizePolicy, QWidget

from core.forge_settings_logic import PROJECT_ROOT


class SignatureUI(QWidget):
    """AMBO-inspired intermittent travelling light; independent of app theme."""

    FLIGHT_MS = 1850
    TAIL_LENGTH = .42  # three times the original .14 of the path
    TAIL_PARTICLES = 120

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ayoSignature")
        self.setFixedHeight(68)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._renderer = QSvgRenderer(
            str(PROJECT_ROOT / "assets" / "ayoforge_signature.svg"),
            self,
        )
        # Exact centreline from AMBO's amber-signature.svg, with the same
        # transform as the visible filled outline in ayosort_signature.svg.
        track = QPainterPath(QPointF(18, 135))
        track.cubicTo(-5, 209, 99, 168, 165, 146)
        track.cubicTo(235, 122, 296, 128, 344, 142)
        transform = QTransform()
        transform.translate(32, -12)
        transform.scale(.71, .51)
        self._underline = transform.map(track)
        self._length = self._underline.length()
        self._clock = QElapsedTimer()
        self._idle = QTimer(self)
        self._idle.setSingleShot(True)
        self._idle.timeout.connect(self._start_pulse)
        self._frames = QTimer(self)
        self._frames.setInterval(16)
        self._frames.timeout.connect(self._tick)

    def showEvent(self, event):
        super().showEvent(event)
        if not self._idle.isActive() and not self._frames.isActive():
            self._idle.start(900)

    def hideEvent(self, event):
        self._idle.stop()
        self._frames.stop()
        self._clock.invalidate()
        super().hideEvent(event)

    def _start_pulse(self):
        if not self.isVisible():
            return
        self._clock.start()
        self._frames.start()
        self.update()

    def _tick(self):
        if not self.isVisible():
            self._frames.stop()
            self._clock.invalidate()
            return
        if self._clock.elapsed() >= self.FLIGHT_MS * (1 + self.TAIL_LENGTH):
            self._frames.stop()
            self._clock.invalidate()
            self._idle.start(randint(4000, 12000))  # noqa: S311 - decorative timing only
        self.update()

    def _point(self, phase):
        return self._underline.pointAtPercent(
            self._underline.percentAtLength(phase * self._length)
        )

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            # Deliberately ignore the selected theme, including the system palette.
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            # Rounded black plate; only the tiny outer corners show the parent.
            plate = QPainterPath()
            plate.addRoundedRect(QRectF(self.rect()), 8, 8)
            painter.fillPath(plate, QColor("#000000"))
            painter.setClipPath(plate)
            scale = min(max(0, self.width()-8)/320, self.height()/88)
            if scale <= 0:
                return
            painter.translate((self.width()-320*scale)/2,
                              (self.height()-88*scale)/2)
            painter.scale(scale, scale)
            if self._renderer.isValid():
                self._renderer.render(painter, QRectF(0, 0, 320, 88))
            else:
                font = QFont(self.font())
                font.setItalic(True)
                font.setPixelSize(29)
                painter.setFont(font)
                painter.setPen(QColor("#F6F8FB"))
                painter.drawText(QRectF(0, 0, 320, 55),
                                 int(Qt.AlignmentFlag.AlignCenter), "AyoFORGE")
            # The variable-width flourish is part of the SVG artwork.
            # Do not draw a second thin stroke over it.

            if not self._clock.isValid():
                return
            phase = self._clock.elapsed()/self.FLIGHT_MS
            painter.setPen(Qt.PenStyle.NoPen)
            for i in range(self.TAIL_PARTICLES):
                strength = (i+1)/self.TAIL_PARTICLES
                p = phase - self.TAIL_LENGTH*(1-i/self.TAIL_PARTICLES)
                if 0 <= p <= 1:
                    # Dark green tail, bright mint near the head.
                    alpha = round(240*strength*(.32+.68*strength))
                    tint = QColor(round(8+130*strength),
                                  round(100+155*strength),
                                  round(65+125*strength), alpha)
                    painter.setBrush(tint)
                    radius = .75+1.27*strength
                    painter.drawEllipse(self._point(p), radius, radius)
            if 0 <= phase <= 1:
                pos = self._point(phase)
                # Two additive halos give the light a luminous core rather
                # than the appearance of an opaque colored bead.
                painter.save()
                painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Plus)
                outer = QRadialGradient(pos, 14.0)
                outer.setColorAt(0, QColor(90, 255, 180, 125))
                outer.setColorAt(.30, QColor(35, 230, 135, 100))
                outer.setColorAt(.65, QColor(12, 190, 105, 32))
                outer.setColorAt(1, QColor(12, 190, 105, 0))
                painter.setBrush(outer)
                painter.drawEllipse(pos, 14.0, 14.0)
                inner = QRadialGradient(pos, 6.5)
                inner.setColorAt(0, QColor(235, 255, 245, 255))
                inner.setColorAt(.25, QColor(180, 255, 215, 235))
                inner.setColorAt(.55, QColor(80, 255, 160, 145))
                inner.setColorAt(1, QColor(80, 255, 160, 0))
                painter.setBrush(inner)
                painter.drawEllipse(pos, 6.5, 6.5)
                painter.restore()
                core = QRadialGradient(pos, 2.8)
                core.setColorAt(0, QColor("#FFFFFF"))
                core.setColorAt(.50, QColor("#F2FFF8"))
                core.setColorAt(1, QColor(160, 255, 210, 0))
                painter.setBrush(core)
                painter.drawEllipse(pos, 2.8, 2.8)
        finally:
            painter.end()
