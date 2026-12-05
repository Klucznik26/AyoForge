import json
from pathlib import Path


APP_VERSION = '1.0.1'
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / 'config' / 'config.json'
LEGACY_CONFIG_PATH = PROJECT_ROOT / 'config.json'
I18N_DIR = PROJECT_ROOT / 'i18n'
DEFAULT_SETTINGS = {'language': 'pl', 'theme': 'dark', 'source_directory': ''}
LANGUAGES = [
    ('Polski', 'pl', '🇵🇱'), ('English', 'en', '🇬🇧'), ('Українська', 'uk', '🇺🇦'), ('Oʻzbekcha', 'uz', '🇺🇿'),
    ('Türkçe', 'tr', '🇹🇷'), ('Тоҷикӣ', 'tg', '🇹🇯'), ('Kiswahili', 'sw', '🇰🇪'), ('Svenska', 'sv', '🇸🇪'),
    ('Српски', 'sr', '🇷🇸'), ('Shqip', 'sq', '🇦🇱'), ('Slovenščina', 'sl', '🇸🇮'), ('Slovenčina', 'sk', '🇸🇰'),
    ('Română', 'ro', '🇷🇴'), ('Português', 'pt', '🇵🇹'), ('Norsk', 'nb', '🇳🇴'), ('Nederlands', 'nl', '🇳🇱'),
    ('Malti', 'mt', '🇲🇹'), ('Moldovenească', 'mo', '🇲🇩'), ('Македонски', 'mk', '🇲🇰'), ('Latviešu', 'lv', '🇱🇻'),
    ('Lietuvių', 'lt', '🇱🇹'), ('Italiano', 'it', '🇮🇹'), ('Lëtzebuergesch', 'lb', '🇱🇺'), ('Қазақ тілі', 'kk', '🇰🇿'),
    ('ქართული', 'ka', '🇬🇪'), ('日本語', 'ja', '🇯🇵'), ('Íslenska', 'is', '🇮🇸'), ('Հայերեն', 'hy', '🇦🇲'),
    ('Magyar', 'hu', '🇭🇺'), ('Hrvatski', 'hr', '🇭🇷'), ('Hindi', 'hi', '🇮🇳'), ('Galego', 'gl', '🇪🇸'),
    ('Gaeilge', 'ga', '🇮🇪'), ('Français', 'fr', '🇫🇷'), ('Suomi', 'fi', '🇫🇮'), ('Euskara', 'eu', '🇪🇸'),
    ('Eesti', 'et', '🇪🇪'), ('Español', 'es', '🇪🇸'), ('Ελληνικά', 'el', '🇬🇷'), ('Deutsch', 'de', '🇩🇪'),
    ('Dansk', 'da', '🇩🇰'), ('Čeština', 'cs', '🇨🇿'), ('Corsu', 'co', '🇫🇷'), ('Crnogorski', 'cg', '🇲🇪'),
    ('Català', 'ca', '🇦🇩'), ('Bosanski', 'bs', '🇧🇦'), ('Български', 'bg', '🇧🇬'), ('Azərbaycan', 'az', '🇦🇿'),
    ('Medžuslovjansky', 'isv', '🌍'),
]
LANG_NAME_TO_CODE = {name: code for name, code, _flag in LANGUAGES}
THEME_CODES = ['dark', 'light', 'creative', 'relax', 'arctic', 'system', 'emerald']
_TRANSLATION_CACHE = {}
_TRANSLATION_PROVIDER = None
_SETTINGS_CACHE = None
_SETTINGS_CACHE_SOURCE = None
_SETTINGS_CACHE_MTIME_NS = None


class SettingsLogic:
    @staticmethod
    def set_translation_provider(provider) -> None:
        global _TRANSLATION_PROVIDER
        _TRANSLATION_PROVIDER = provider

    @staticmethod
    def ensure_translation_files() -> None:
        I18N_DIR.mkdir(parents=True, exist_ok=True)
        template = I18N_DIR / 'forge_en.json'
        if not template.exists():
            return
        state_path = CONFIG_PATH.parent / '.i18n_state.json'
        expected_codes = sorted(code for _name, code, _flag in LANGUAGES)
        template_mtime_ns = template.stat().st_mtime_ns
        if state_path.exists():
            try:
                state = json.loads(state_path.read_text(encoding='utf-8'))
                if (
                    state.get('template_mtime_ns') == template_mtime_ns
                    and state.get('languages') == expected_codes
                ):
                    missing = [code for code in expected_codes if not (I18N_DIR / f'forge_{code}.json').exists()]
                    if not missing:
                        return
            except Exception:
                pass
        try:
            base = json.loads(template.read_text(encoding='utf-8'))
        except Exception:
            return
        for _name, code, _flag in LANGUAGES:
            path = I18N_DIR / f'forge_{code}.json'
            current = {}
            if path.exists():
                try:
                    current = json.loads(path.read_text(encoding='utf-8'))
                except Exception:
                    current = {}
            merged = dict(base)
            merged.update(current)
            if (not path.exists()) or merged != current:
                path.write_text(json.dumps(merged, indent=4, ensure_ascii=False), encoding='utf-8')
        try:
            state_path.parent.mkdir(parents=True, exist_ok=True)
            state_path.write_text(
                json.dumps(
                    {
                        'template_mtime_ns': template_mtime_ns,
                        'languages': expected_codes,
                    },
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding='utf-8',
            )
        except Exception:
            pass

    @staticmethod
    def _settings_source() -> Path:
        return CONFIG_PATH if CONFIG_PATH.exists() else LEGACY_CONFIG_PATH

    @staticmethod
    def _invalidate_settings_cache() -> None:
        global _SETTINGS_CACHE, _SETTINGS_CACHE_SOURCE, _SETTINGS_CACHE_MTIME_NS
        _SETTINGS_CACHE = None
        _SETTINGS_CACHE_SOURCE = None
        _SETTINGS_CACHE_MTIME_NS = None

    @staticmethod
    def load() -> dict:
        global _SETTINGS_CACHE, _SETTINGS_CACHE_SOURCE, _SETTINGS_CACHE_MTIME_NS
        source = SettingsLogic._settings_source()
        if _SETTINGS_CACHE is not None and _SETTINGS_CACHE_SOURCE == source:
            try:
                source_mtime_ns = source.stat().st_mtime_ns if source.exists() else None
            except Exception:
                source_mtime_ns = None
            if source_mtime_ns == _SETTINGS_CACHE_MTIME_NS:
                return dict(_SETTINGS_CACHE)
        data = dict(DEFAULT_SETTINGS)
        loaded = {}
        if source.exists():
            try:
                loaded = json.loads(source.read_text(encoding='utf-8'))
                data.update(loaded)
            except Exception:
                pass
        if source != CONFIG_PATH or any(key not in loaded for key in DEFAULT_SETTINGS):
            SettingsLogic.save(data)
            return SettingsLogic.load()
        try:
            _SETTINGS_CACHE_MTIME_NS = source.stat().st_mtime_ns if source.exists() else None
        except Exception:
            _SETTINGS_CACHE_MTIME_NS = None
        _SETTINGS_CACHE_SOURCE = source
        _SETTINGS_CACHE = dict(data)
        return dict(data)

    @staticmethod
    def save(settings: dict) -> None:
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        data = dict(DEFAULT_SETTINGS)
        data.update(settings)
        CONFIG_PATH.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding='utf-8')
        global _SETTINGS_CACHE, _SETTINGS_CACHE_SOURCE, _SETTINGS_CACHE_MTIME_NS
        _SETTINGS_CACHE = dict(data)
        _SETTINGS_CACHE_SOURCE = CONFIG_PATH
        try:
            _SETTINGS_CACHE_MTIME_NS = CONFIG_PATH.stat().st_mtime_ns
        except Exception:
            _SETTINGS_CACHE_MTIME_NS = None

    @staticmethod
    def get_language_code() -> str:
        value = SettingsLogic.load().get('language', 'pl')
        if value in LANG_NAME_TO_CODE:
            return LANG_NAME_TO_CODE[value]
        valid_codes = {code for _name, code, _flag in LANGUAGES}
        return value if value in valid_codes else 'pl'

    @staticmethod
    def set_language_code(code: str) -> None:
        settings = SettingsLogic.load()
        settings['language'] = code if code in {value for _name, value, _flag in LANGUAGES} else 'pl'
        SettingsLogic.save(settings)
        _TRANSLATION_CACHE.clear()

    @staticmethod
    def set_language(code: str) -> None:
        SettingsLogic.set_language_code(code)

    @staticmethod
    def get_theme() -> str:
        theme = SettingsLogic.load().get('theme', 'dark')
        return theme if theme in THEME_CODES else 'dark'

    @staticmethod
    def set_theme(code: str) -> None:
        settings = SettingsLogic.load()
        settings['theme'] = code if code in THEME_CODES else 'dark'
        SettingsLogic.save(settings)

    @staticmethod
    def get_languages() -> list[tuple[str, str, str]]:
        return LANGUAGES

    @staticmethod
    def get_theme_codes() -> list[str]:
        return list(THEME_CODES)

    @staticmethod
    def get_source_directory() -> str:
        return SettingsLogic.load().get('source_directory', '')

    @staticmethod
    def set_source_directory(path: str) -> None:
        settings = SettingsLogic.load()
        settings['source_directory'] = path
        SettingsLogic.save(settings)

    @staticmethod
    def get_translations(lang_code: str | None = None) -> dict:
        iso_map = {'cz': 'cs', 'si': 'sl', 'ge': 'ka', 'ua': 'uk', 'ee': 'et', 'gr': 'el', 'no': 'nb'}
        requested = lang_code or SettingsLogic.get_language_code()
        code = iso_map.get(requested, requested)
        if code in _TRANSLATION_CACHE:
            return _TRANSLATION_CACHE[code]

        fallback = {}
        for fallback_name in ('forge_en.json', 'forge_pl.json'):
            try:
                fallback = json.loads((I18N_DIR / fallback_name).read_text(encoding='utf-8'))
                break
            except Exception:
                continue

        path = I18N_DIR / f'forge_{code}.json'
        data = dict(fallback)
        if path.exists():
            try:
                data.update(json.loads(path.read_text(encoding='utf-8')))
            except Exception:
                pass
        _TRANSLATION_CACHE[code] = data
        return data

    @staticmethod
    def tr(key: str, default: str | None = None) -> str:
        if callable(_TRANSLATION_PROVIDER):
            translated = _TRANSLATION_PROVIDER(key, default if default is not None else key)
            if translated not in (None, key):
                return translated
        return SettingsLogic.get_translations().get(key, default if default is not None else key)

    @staticmethod
    def setup_qt_translations(_app) -> None:
        return None
