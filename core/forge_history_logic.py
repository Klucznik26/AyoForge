from datetime import datetime

from core.forge_settings_logic import SettingsLogic


class ForgeHistoryLogic:
    @staticmethod
    def append_entry(entries: list[dict[str, str]], operation: str, message: str, target: str, limit: int = 50) -> list[dict[str, str]]:
        entry = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'operation': SettingsLogic.tr(f'stage_history_op_{operation}', operation),
            'message': message,
            'target': target,
        }
        updated = [entry, *entries]
        return updated[:limit]
