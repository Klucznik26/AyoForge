import shutil
from pathlib import Path

from core.forge_settings_logic import PROJECT_ROOT


class ForgeDumpsterLogic:
    @staticmethod
    def unique_destination_path(path: Path) -> Path:
        if not path.exists():
            return path
        counter = 2
        while True:
            candidate = path.with_name(f'{path.stem}_{counter}{path.suffix}')
            if not candidate.exists():
                return candidate
            counter += 1

    @staticmethod
    def dumpster_dir() -> Path:
        return PROJECT_ROOT / 'Dumpster'

    @staticmethod
    def dumpster_entries() -> list[Path]:
        dumpster = ForgeDumpsterLogic.dumpster_dir()
        if not dumpster.exists() or not dumpster.is_dir():
            return []
        return sorted(list(dumpster.iterdir()), key=lambda item: item.name.lower())

    @staticmethod
    def dumpster_counts() -> tuple[int, int]:
        files = 0
        directories = 0
        for entry in ForgeDumpsterLogic.dumpster_entries():
            if entry.is_dir():
                directories += 1
            else:
                files += 1
        return files, directories

    @staticmethod
    def move_to_dumpster(targets: list[Path]) -> tuple[Path, int]:
        dumpster_dir = ForgeDumpsterLogic.dumpster_dir()
        dumpster_dir.mkdir(parents=True, exist_ok=True)
        moved = 0
        for path in targets:
            if not path.exists():
                continue
            target = ForgeDumpsterLogic.unique_destination_path(dumpster_dir / path.name)
            shutil.move(str(path), str(target))
            moved += 1
        return dumpster_dir, moved

    @staticmethod
    def restore_to(destination: Path) -> int:
        restored = 0
        for entry in ForgeDumpsterLogic.dumpster_entries():
            target = ForgeDumpsterLogic.unique_destination_path(destination / entry.name)
            shutil.move(str(entry), str(target))
            restored += 1
        return restored

    @staticmethod
    def permanently_delete_dumpster() -> int:
        deleted = 0
        for entry in ForgeDumpsterLogic.dumpster_entries():
            if entry.is_dir():
                shutil.rmtree(entry)
            else:
                entry.unlink()
            deleted += 1
        return deleted
