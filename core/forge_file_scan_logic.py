import hashlib
from datetime import datetime
from math import gcd
from pathlib import Path

from PySide6.QtGui import QImageReader

from core.forge_settings_logic import SettingsLogic


IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.bmp', '.webp', '.tiff', '.gif', '.avif', '.heic', '.heif', '.svg', '.ico'}
LOW_RESOLUTION_MAX = 921600
MEDIUM_RESOLUTION_MAX = 2073600
HIGH_RESOLUTION_MAX = 8294400


class ForgeFileScanLogic:
    @staticmethod
    def image_size(path: Path) -> tuple[int, int]:
        reader = QImageReader(str(path))
        size = reader.size()
        width = max(1, size.width())
        height = max(1, size.height())
        return width, height

    @staticmethod
    def is_image_readable(path: Path) -> bool:
        reader = QImageReader(str(path))
        return reader.canRead()

    @staticmethod
    def orientation_bucket(path: Path) -> str:
        width, height = ForgeFileScanLogic.image_size(path)
        if width == height:
            return SettingsLogic.tr('stage_bucket_square')
        if height > width:
            return SettingsLogic.tr('stage_bucket_portrait')
        return SettingsLogic.tr('stage_bucket_landscape')

    @staticmethod
    def resolution_bucket(path: Path) -> str:
        width, height = ForgeFileScanLogic.image_size(path)
        pixels = width * height
        if pixels <= LOW_RESOLUTION_MAX:
            return SettingsLogic.tr('stage_bucket_low')
        if pixels <= MEDIUM_RESOLUTION_MAX:
            return SettingsLogic.tr('stage_bucket_medium')
        if pixels <= HIGH_RESOLUTION_MAX:
            return SettingsLogic.tr('stage_bucket_high')
        return SettingsLogic.tr('stage_bucket_ultra')

    @staticmethod
    def sort_bucket(path: Path, sort_mode: str, sort_damaged_separately: bool, sort_damaged_folder_name: str) -> str:
        if sort_damaged_separately and not ForgeFileScanLogic.is_image_readable(path):
            return sort_damaged_folder_name.strip() or SettingsLogic.tr('stage_sort_damaged_bucket')
        if sort_mode == 'extension':
            return path.suffix.lower().lstrip('.').upper()
        if sort_mode == 'orientation':
            return ForgeFileScanLogic.orientation_bucket(path)
        return ForgeFileScanLogic.resolution_bucket(path)

    @staticmethod
    def is_internal_result_path(path: Path, source: Path) -> bool:
        try:
            relative = path.relative_to(source)
        except ValueError:
            return False
        return any(part.startswith('_AyoFORGE_') for part in relative.parts)

    @staticmethod
    def sort_files_for_view(files: list[Path], view_sort_mode: str) -> list[Path]:
        if view_sort_mode == 'name_desc':
            return sorted(files, key=lambda item: item.name.lower(), reverse=True)
        if view_sort_mode == 'size_asc':
            return sorted(files, key=lambda item: (item.stat().st_size, item.name.lower()))
        if view_sort_mode == 'size_desc':
            return sorted(files, key=lambda item: (item.stat().st_size, item.name.lower()), reverse=True)
        if view_sort_mode == 'date_newest':
            return sorted(files, key=lambda item: (item.stat().st_mtime, item.name.lower()), reverse=True)
        if view_sort_mode == 'date_oldest':
            return sorted(files, key=lambda item: (item.stat().st_mtime, item.name.lower()))
        if view_sort_mode == 'resolution_high':
            return sorted(files, key=lambda item: ForgeFileScanLogic.image_size(item)[0] * ForgeFileScanLogic.image_size(item)[1], reverse=True)
        if view_sort_mode == 'resolution_low':
            return sorted(files, key=lambda item: ForgeFileScanLogic.image_size(item)[0] * ForgeFileScanLogic.image_size(item)[1])
        return sorted(files, key=lambda item: item.name.lower())

    @staticmethod
    def find_image_files(source_directory: str, include_subdirectories: bool, name_filter: str, view_sort_mode: str) -> list[Path]:
        source = Path(source_directory)
        if not source.exists() or not source.is_dir():
            return []
        candidates = source.rglob('*') if include_subdirectories else source.iterdir()
        files = [
            path for path in candidates
            if path.is_file()
            and path.suffix.lower() in IMAGE_EXTENSIONS
            and not ForgeFileScanLogic.is_internal_result_path(path, source)
        ]
        if name_filter:
            needle = name_filter.lower()
            files = [path for path in files if needle in path.name.lower()]
        return ForgeFileScanLogic.sort_files_for_view(files, view_sort_mode)

    @staticmethod
    def build_sort_categories(
        source_directory: str,
        include_subdirectories: bool,
        name_filter: str,
        view_sort_mode: str,
        sort_mode: str,
        sort_damaged_separately: bool,
        sort_damaged_folder_name: str,
    ) -> dict[str, list[Path]]:
        categories: dict[str, list[Path]] = {}
        files = ForgeFileScanLogic.find_image_files(source_directory, include_subdirectories, name_filter, view_sort_mode)
        for path in files:
            key = ForgeFileScanLogic.sort_bucket(path, sort_mode, sort_damaged_separately, sort_damaged_folder_name)
            categories.setdefault(key, []).append(path)
        return dict(sorted(categories.items(), key=lambda item: item[0]))

    @staticmethod
    def file_hash(path: Path) -> str:
        digest = hashlib.sha1()
        with path.open('rb') as handle:
            while chunk := handle.read(65536):
                digest.update(chunk)
        return digest.hexdigest()

    @staticmethod
    def find_duplicate_groups(source_directory: str, include_subdirectories: bool, name_filter: str, view_sort_mode: str) -> list[list[Path]]:
        files = ForgeFileScanLogic.find_image_files(source_directory, include_subdirectories, name_filter, view_sort_mode)
        grouped: dict[str, list[Path]] = {}
        for path in files:
            try:
                digest = ForgeFileScanLogic.file_hash(path)
            except Exception:
                continue
            grouped.setdefault(digest, []).append(path)
        duplicates = [paths for paths in grouped.values() if len(paths) > 1]
        return sorted(duplicates, key=lambda group: (-len(group), str(group[0]).lower()))

    @staticmethod
    def aspect_ratio_text(width: int, height: int) -> str:
        if width <= 0 or height <= 0:
            return '-'
        divisor = gcd(width, height)
        return f'{width // divisor}:{height // divisor}'

    @staticmethod
    def human_size(size: int) -> str:
        units = ['B', 'KB', 'MB', 'GB', 'TB']
        value = float(size)
        for unit in units:
            if value < 1024 or unit == units[-1]:
                return f'{value:.1f} {unit}' if unit != 'B' else f'{int(value)} {unit}'
            value /= 1024
        return f'{size} B'

    @staticmethod
    def format_timestamp(timestamp: float | None) -> str:
        if not timestamp:
            return '-'
        return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')

    @staticmethod
    def collect_file_metadata(path: Path) -> list[tuple[str, str]]:
        reader = QImageReader(str(path))
        image = reader.read()
        file_format = bytes(reader.format()).decode('ascii', errors='ignore').upper() if reader.format() else path.suffix.lstrip('.').upper()
        width, height = ForgeFileScanLogic.image_size(path)
        stat = path.stat()
        created = ForgeFileScanLogic.format_timestamp(getattr(stat, 'st_ctime', None))
        modified = ForgeFileScanLogic.format_timestamp(getattr(stat, 'st_mtime', None))
        accessed = ForgeFileScanLogic.format_timestamp(getattr(stat, 'st_atime', None))
        orientation = ForgeFileScanLogic.orientation_bucket(path)
        pixel_count = width * height
        aspect_ratio = ForgeFileScanLogic.aspect_ratio_text(width, height)
        checksum = ForgeFileScanLogic.file_hash(path)
        has_alpha = SettingsLogic.tr('stage_metadata_yes') if not image.isNull() and image.hasAlphaChannel() else SettingsLogic.tr('stage_metadata_no')
        is_animated = SettingsLogic.tr('stage_metadata_yes') if reader.imageCount() not in (-1, 1) else SettingsLogic.tr('stage_metadata_no')
        subtype_raw = bytes(reader.subType()) if reader.subType() else b''
        file_type = subtype_raw.decode('ascii', errors='ignore')

        return [
            (SettingsLogic.tr('stage_metadata_name'), path.name),
            (SettingsLogic.tr('stage_metadata_extension'), path.suffix.lower() or '-'),
            (SettingsLogic.tr('stage_metadata_format'), file_format or '-'),
            (SettingsLogic.tr('stage_metadata_subtype'), file_type or '-'),
            (SettingsLogic.tr('stage_metadata_resolution'), f'{width} x {height}'),
            (SettingsLogic.tr('stage_metadata_pixels'), f'{pixel_count:,}'.replace(',', ' ')),
            (SettingsLogic.tr('stage_metadata_orientation'), orientation),
            (SettingsLogic.tr('stage_metadata_ratio'), aspect_ratio),
            (SettingsLogic.tr('stage_metadata_depth'), str(image.depth()) if not image.isNull() else '-'),
            (SettingsLogic.tr('stage_metadata_alpha'), has_alpha),
            (SettingsLogic.tr('stage_metadata_animated'), is_animated),
            (SettingsLogic.tr('stage_metadata_size'), ForgeFileScanLogic.human_size(stat.st_size)),
            (SettingsLogic.tr('stage_metadata_bytes'), str(stat.st_size)),
            (SettingsLogic.tr('stage_metadata_path'), str(path)),
            (SettingsLogic.tr('stage_metadata_created'), created),
            (SettingsLogic.tr('stage_metadata_modified'), modified),
            (SettingsLogic.tr('stage_metadata_accessed'), accessed),
            (SettingsLogic.tr('stage_metadata_sha1'), checksum),
        ]
