from PySide6.QtCore import QRect
from PySide6.QtGui import QBitmap, QPixmap, QRegion


def crop_alpha_pixmap(pixmap: QPixmap) -> QPixmap:
    if pixmap.isNull():
        return pixmap

    image = pixmap.toImage()
    mask = image.createAlphaMask()
    bitmap = QBitmap.fromImage(mask)
    rect = QRegion(bitmap).boundingRect()

    if rect.isEmpty() or not rect.isValid():
        return pixmap
    return pixmap.copy(rect)
