import shutil
from dataclasses import dataclass
from pathlib import Path


@dataclass
class OperationResult:
    operation: str
    changed_count: int
    skipped_count: int
    target_root: str


class ForgeOperationsLogic:
    @staticmethod
    def run_sort(
        source_directory: str,
        files: list[Path],
        category_map: dict[str, str],
        copy_mode: bool,
        include_subdirectories: bool,
    ) -> OperationResult:
        source = Path(source_directory)
        target_root = ForgeOperationsLogic._build_output_root(source, 'sorted') if copy_mode else source
        changed_count = 0
        skipped_count = 0

        for path in files:
            bucket = category_map.get(str(path))
            if not bucket:
                skipped_count += 1
                continue
            target_dir = target_root / ForgeOperationsLogic._safe_segment(bucket)
            target_dir.mkdir(parents=True, exist_ok=True)
            if not copy_mode and ForgeOperationsLogic._is_within(path, target_dir):
                skipped_count += 1
                continue
            target_path = ForgeOperationsLogic._unique_path(target_dir / path.name)
            ForgeOperationsLogic._transfer(path, target_path, copy_mode)
            changed_count += 1

        if not copy_mode and include_subdirectories:
            ForgeOperationsLogic._cleanup_empty_directories(source)
        return OperationResult('sort', changed_count, skipped_count, str(target_root))

    @staticmethod
    def rename_files(
        source_directory: str,
        files: list[Path],
        name_map: dict[str, str],
        copy_mode: bool,
        include_subdirectories: bool,
    ) -> OperationResult:
        source = Path(source_directory)
        target_root = ForgeOperationsLogic._build_output_root(source, 'renamed') if copy_mode else source
        changed_count = 0
        skipped_count = 0

        for path in files:
            target_name = name_map.get(str(path), '').strip()
            if not target_name:
                skipped_count += 1
                continue

            if copy_mode:
                target_dir = ForgeOperationsLogic._relative_target_dir(source, target_root, path, include_subdirectories)
                target_path = ForgeOperationsLogic._unique_path(target_dir / target_name)
                ForgeOperationsLogic._transfer(path, target_path, True)
                changed_count += 1
                continue

            target_path = path.with_name(target_name)
            if target_path == path:
                skipped_count += 1
                continue
            target_path = ForgeOperationsLogic._unique_path(target_path)
            target_path.parent.mkdir(parents=True, exist_ok=True)
            path.rename(target_path)
            changed_count += 1

        if not copy_mode and include_subdirectories:
            ForgeOperationsLogic._cleanup_empty_directories(source)
        return OperationResult('rename', changed_count, skipped_count, str(target_root))

    @staticmethod
    def merge_directories(
        source_directory: str,
        selected_directories: list[str],
        copy_mode: bool,
        include_subdirectories: bool,
        image_extensions: set[str],
        target_directory_name: str,
        conflict_mode: str,
    ) -> OperationResult:
        source = Path(source_directory)
        resolved_directories = []
        for relative_name in selected_directories:
            candidate = source / relative_name
            if candidate.exists() and candidate.is_dir():
                resolved_directories.append(candidate)

        target_name = ForgeOperationsLogic._safe_segment(target_directory_name or 'Scalone_katalogi')
        target_root = (
            ForgeOperationsLogic._build_named_output_root(source, target_name)
            if copy_mode
            else source / target_name
        )
        target_root.mkdir(parents=True, exist_ok=True)
        changed_count = 0
        skipped_count = 0

        for directory in resolved_directories:
            iterator = directory.rglob('*') if include_subdirectories else directory.iterdir()
            for path in iterator:
                if not path.is_file() or path.suffix.lower() not in image_extensions:
                    continue
                if not copy_mode and ForgeOperationsLogic._is_within(path, target_root):
                    skipped_count += 1
                    continue
                target_path = target_root / path.name
                if target_path.exists():
                    if conflict_mode == 'skip':
                        skipped_count += 1
                        continue
                    target_path = ForgeOperationsLogic._unique_path(target_path)
                ForgeOperationsLogic._transfer(path, target_path, copy_mode)
                changed_count += 1

        if not copy_mode:
            for directory in sorted(resolved_directories, key=lambda item: len(item.parts), reverse=True):
                ForgeOperationsLogic._cleanup_empty_directories(directory)
            ForgeOperationsLogic._cleanup_empty_directories(source)
        return OperationResult('merge', changed_count, skipped_count, str(target_root))

    @staticmethod
    def _build_output_root(source: Path, suffix: str) -> Path:
        base = source / f'_AyoFORGE_{suffix}'
        if not base.exists():
            base.mkdir(parents=True, exist_ok=True)
            return base
        counter = 2
        while True:
            candidate = source / f'_AyoFORGE_{suffix}_{counter}'
            if not candidate.exists():
                candidate.mkdir(parents=True, exist_ok=True)
                return candidate
            counter += 1

    @staticmethod
    def _build_named_output_root(source: Path, directory_name: str) -> Path:
        base = source / directory_name
        if not base.exists():
            base.mkdir(parents=True, exist_ok=True)
            return base
        counter = 2
        while True:
            candidate = source / f'{directory_name}_{counter}'
            if not candidate.exists():
                candidate.mkdir(parents=True, exist_ok=True)
                return candidate
            counter += 1

    @staticmethod
    def _relative_target_dir(source: Path, target_root: Path, path: Path, include_subdirectories: bool) -> Path:
        if include_subdirectories and path.parent != source:
            try:
                relative_parent = path.parent.relative_to(source)
            except ValueError:
                relative_parent = Path()
            target_dir = target_root / relative_parent
        else:
            target_dir = target_root
        target_dir.mkdir(parents=True, exist_ok=True)
        return target_dir

    @staticmethod
    def _transfer(source: Path, target: Path, copy_mode: bool) -> None:
        target.parent.mkdir(parents=True, exist_ok=True)
        if copy_mode:
            shutil.copy2(source, target)
        else:
            shutil.move(str(source), str(target))

    @staticmethod
    def _unique_path(path: Path) -> Path:
        if not path.exists():
            return path
        counter = 2
        while True:
            candidate = path.with_name(f'{path.stem}_{counter}{path.suffix}')
            if not candidate.exists():
                return candidate
            counter += 1

    @staticmethod
    def _cleanup_empty_directories(root: Path) -> None:
        if not root.exists() or not root.is_dir():
            return
        directories = sorted((path for path in root.rglob('*') if path.is_dir()), key=lambda item: len(item.parts), reverse=True)
        for directory in directories:
            try:
                directory.rmdir()
            except OSError:
                continue

    @staticmethod
    def _safe_segment(value: str) -> str:
        sanitized = value.replace('/', '_').replace('\\', '_').strip()
        return sanitized or 'inne'

    @staticmethod
    def _is_within(path: Path, directory: Path) -> bool:
        try:
            path.relative_to(directory)
            return True
        except ValueError:
            return False
