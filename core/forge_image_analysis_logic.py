"""Read-only image analysis. Similarity scores are heuristics, not probabilities."""
import hashlib
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QImageReader
from core.forge_file_scan_logic import ForgeFileScanLogic


def read_image(path):
    reader = QImageReader(str(path))
    reader.setAutoTransform(True)
    return reader.read()


def pixel_digest(image):
    image = image.convertToFormat(QImage.Format.Format_RGBA8888)
    digest = hashlib.sha256()
    digest.update(f"{image.width()}x{image.height()}:".encode())
    digest.update(bytes(image.constBits()))
    return digest.digest()


def visual_hash(image):
    sample = image.scaled(9, 8, Qt.AspectRatioMode.IgnoreAspectRatio,
                          Qt.TransformationMode.SmoothTransformation)
    sample = sample.convertToFormat(QImage.Format.Format_Grayscale8)
    value = 0
    for y in range(8):
        for x in range(8):
            value = (value << 1) | int(sample.pixelColor(x, y).red() > sample.pixelColor(x + 1, y).red())
    return value


def duplicate_groups(paths, mode="exact", threshold=95):
    groups = {}
    representatives = []
    for path in paths:
        try:
            if mode == "exact":
                key = ForgeFileScanLogic.file_hash(path)
            else:
                image = read_image(path)
                if image.isNull():
                    continue
                if mode == "pixels":
                    key = pixel_digest(image)
                else:
                    value = visual_hash(image)
                    ratio = image.width() / max(1, image.height())
                    limit = (100 - threshold) * 64 / 100
                    # Representative-based clustering avoids transitive chaining.
                    key = None
                    for idx, (other, other_ratio) in enumerate(representatives):
                        if abs(ratio / other_ratio - 1) <= .08 and (value ^ other).bit_count() <= limit:
                            key = idx
                            break
                    if key is None:
                        key = len(representatives)
                        representatives.append((value, ratio))
            groups.setdefault(key, []).append(path)
        except (OSError, ValueError):
            continue
    return sorted((g for g in groups.values() if len(g) > 1),
                  key=lambda g: (-len(g), str(g[0]).lower()))


def inspect_image(path, full=True, extension=True):
    reader = QImageReader(str(path))
    reader.setDecideFormatFromContent(True)
    fmt = bytes(reader.format()).decode("ascii", "replace").lower()
    if not reader.canRead():
        return "unreadable", reader.errorString()
    if full:
        image = reader.read()
        if image.isNull():
            return "decode_error", reader.errorString()
    aliases = {"jpg": "jpeg", "tif": "tiff", "heif": "heic"}
    ext = path.suffix.lower().lstrip(".")
    if extension and aliases.get(ext, ext) != aliases.get(fmt, fmt):
        return "extension", fmt
    return "ok", fmt
