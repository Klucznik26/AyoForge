# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Marek Zubrzycki (Klucznik MZ)
# Adapted from AyoMONITOR 1.9.0 shared interface controls.
"""Shared glass cabochon control for AyoFORGE selectors."""
from PySide6.QtCore import QByteArray, QEasingCurve, QPointF, QRectF, Qt, Signal, QVariantAnimation
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QPushButton


class CabochonOptionUI(QPushButton):
    """Reusable polished glass cabochon with SVG artwork beneath the dome."""
    hovered = Signal(str, str, str)
    left = Signal()

    def __init__(self, flag, native_name, code, parent=None, flag_svg=None,
                 accent=None, selected=False, size=72, art_aspect=1.0):
        super().__init__("", parent)
        self.flag = flag
        self.native_name = native_name
        self.code = code
        self._flag_renderer = QSvgRenderer(QByteArray((flag_svg or '').encode('utf-8')), self)
        self._accent = QColor(accent or "#04D9A0")
        self._selected = selected
        self._art_aspect = art_aspect
        self._scale = size / 72.0
        self._hovered = False
        self._progress = 0.0
        self._light = QPointF(-0.38, -0.50)
        self.setAccessibleName(native_name)
        self.setFixedSize(size, size)
        self.setFlat(True)
        self.setStyleSheet("background: transparent; border: none;")
        self.setCursor(Qt.PointingHandCursor)
        self.setMouseTracking(True)
        self._animation = QVariantAnimation(self)
        self._animation.setDuration(150)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animation.valueChanged.connect(self._animate)

    def set_selected(self, selected):
        self._selected = bool(selected)
        self.update()

    def _animate(self, value):
        self._progress = float(value)
        self.update()

    def _animate_to(self, end):
        self._animation.stop()
        self._animation.setStartValue(self._progress)
        self._animation.setEndValue(float(end))
        self._animation.start()

    def enterEvent(self, event):
        self._hovered = True
        self._animate_to(1.0)
        self.hovered.emit(self.flag, self.native_name, self.code)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self._light = QPointF(-0.38, -0.50)
        self._animate_to(0.0)
        self.left.emit()
        super().leaveEvent(event)

    def mouseMoveEvent(self, event):
        p = event.position()
        self._light = QPointF(
            max(-0.75, min(0.75, (p.x() - self.width()/2) / (30 * self._scale))),
            max(-0.75, min(0.75, (p.y() - self.height()/2) / (30 * self._scale))),
        )
        self.update()
        super().mouseMoveEvent(event)

    def orbit_outline(self):
        scale = self._scale
        t = self._progress
        r = (28.1 + 5.0*t - (1.0 if self.isDown() else 0.0))*scale
        x = self.width()/2
        y = self.height()/2 - t*1.7*scale
        return QRectF(x-r, y-r, 2*r, 2*r)

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            t = self._progress
            painter.scale(self._scale, self._scale)
            r = 26.0 + 5.0*t - (1.0 if self.isDown() else 0.0)
            center = QPointF(self.width()/(2*self._scale), self.height()/(2*self._scale) - t*1.7)
            x, y = center.x(), center.y()
            dome = QRectF(x-r, y-r, 2*r, 2*r)

            # Dark seat and a restrained illuminated rim, outside the glass.
            shadow = QRadialGradient(QPointF(x, y+2), r+5)
            shadow.setColorAt(0.0, QColor(0,0,0,0))
            shadow.setColorAt(0.78, QColor(0,0,0,125))
            shadow.setColorAt(1.0, QColor(0,0,0,0))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(shadow)
            painter.drawEllipse(QPointF(x,y+2), r+5, r+5)

            rim = QLinearGradient(x-r,y-r,x+r,y+r)
            rim.setColorAt(0.0, QColor("#c1cbd0"))
            rim.setColorAt(0.4, QColor("#576262"))
            rim.setColorAt(0.73, QColor("#26302f"))
            rim.setColorAt(1.0, QColor("#84908d"))
            painter.setBrush(rim)
            painter.drawEllipse(center, r+2.0, r+2.0)

            # Clip artwork to the circular face. SVG is drawn directly at display
            # resolution; no emoji, scaling of raster flags, or GPU context.
            painter.save()
            clip = QPainterPath()
            clip.addEllipse(dome)
            painter.setClipPath(clip)
            painter.fillRect(dome, QColor("#182423"))
            if self._flag_renderer.isValid():
                aspect = self._art_aspect
                width = 2*r*aspect
                self._flag_renderer.render(painter, QRectF(x-width/2, y-r, width, 2*r))
            else:
                font = QFont(self.font())
                font.setPixelSize(18)
                font.setBold(True)
                painter.setFont(font)
                painter.setPen(QColor("#F2F4F3"))
                painter.drawText(dome, Qt.AlignmentFlag.AlignCenter, self.code.upper())

            # Transparent curved lens: graduated shading on the perimeter,
            # a broad moving reflection and a narrow soft upper highlight.
            edge = QRadialGradient(center, r)
            edge.setColorAt(0.0, QColor(0,0,0,0))
            edge.setColorAt(0.57, QColor(0,0,0,0))
            edge.setColorAt(0.84, QColor(0,0,0,38))
            edge.setColorAt(1.0, QColor(0,0,0,158))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(edge)
            painter.drawEllipse(dome)

            shade = QLinearGradient(x,y-r,x,y+r)
            shade.setColorAt(0.0, QColor(255,255,255,43))
            shade.setColorAt(0.38, QColor(255,255,255,8))
            shade.setColorAt(0.62, QColor(0,0,0,0))
            shade.setColorAt(1.0, QColor(0,0,0,92))
            painter.setBrush(shade)
            painter.drawEllipse(dome)

            light = QPointF(x + self._light.x()*r, y + self._light.y()*r)
            reflect = QRadialGradient(light, r*0.9)
            reflect.setColorAt(0.0, QColor(255,255,255,int(90+38*t)))
            reflect.setColorAt(0.34, QColor(255,255,255,38))
            reflect.setColorAt(1.0, QColor(255,255,255,0))
            painter.setBrush(reflect)
            painter.drawEllipse(dome)

            painter.save()
            painter.translate(light)
            painter.rotate(-23)
            glint_rect = QRectF(-r*0.38, -r*0.13, r*0.76, r*0.26)
            glint = QLinearGradient(0, glint_rect.top(), 0, glint_rect.bottom())
            glint.setColorAt(0.0, QColor(255,255,255,120))
            glint.setColorAt(1.0, QColor(255,255,255,0))
            painter.setBrush(glint)
            painter.drawEllipse(glint_rect)
            painter.restore()
            painter.restore()

            painter.setBrush(Qt.BrushStyle.NoBrush)
            ring = QColor(self._accent)
            if self._selected or self.hasFocus() or t > 0.01:
                ring.setAlpha(int(205 if self._selected or self.hasFocus() else 200*t))
                painter.setPen(QPen(ring, 1.9))
            else:
                painter.setPen(QPen(QColor(210,225,222,70), 0.8))
            painter.drawEllipse(center, r+2.1, r+2.1)
        finally:
            painter.end()
