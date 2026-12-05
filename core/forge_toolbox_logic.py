from pathlib import Path


class ForgeToolboxLogic:
    @staticmethod
    def is_internal_forge_directory(directory: Path, source: Path) -> bool:
        try:
            relative = directory.relative_to(source)
        except ValueError:
            return False
        return any(part.startswith('_AyoFORGE_') or part == 'Dumpster' for part in relative.parts)

    @staticmethod
    def find_image_directories(selected_directory: str, image_extensions: set[str], include_source: bool = True) -> list[str]:
        source = Path(selected_directory)
        if not source.exists() or not source.is_dir():
            return []

        results = []
        directories = sorted((path for path in source.rglob('*') if path.is_dir()), key=lambda item: str(item).lower())
        if include_source:
            directories = [source, *directories]
        for directory in directories:
            if ForgeToolboxLogic.is_internal_forge_directory(directory, source):
                continue
            try:
                has_image = any(child.is_file() and child.suffix.lower() in image_extensions for child in directory.iterdir())
            except Exception:
                continue
            if not has_image:
                continue
            if directory == source:
                results.append(source.name or str(source))
            else:
                results.append(str(directory.relative_to(source)))
        return results
