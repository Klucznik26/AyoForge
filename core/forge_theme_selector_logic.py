from core.forge_settings_logic import SettingsLogic
from core.forge_theme_selector_theme_emerald import THEME as EMERALD_THEME


_THEME_MAP = {
    'emerald': {**EMERALD_THEME, 'danger_text': EMERALD_THEME['danger']},
    'dark': {
        'bg_main': '#0F1412',
        'panel_bg': '#161D1A',
        'panel_border': '#1F2A25',
        'field_bg': '#121917',
        'field_alt_bg': '#121917',
        'text': '#CFE8DC',
        'text_muted': '#7FAF9D',
        'accent': '#04E38A',
        'accent_hover': '#05F595',
        'selection_bg': '#04E38A',
        'selection_text': '#0F1412',
        'button_bg': '#1C2622',
        'button_text': '#1AA178',
        'button_hover': '#1F3A30',
        'button_hover_text': '#E6FFF6',
        'button_pressed': '#04E38A',
        'button_pressed_text': '#0F1412',
        'hover': 'rgba(4, 227, 138, 0.15)',
        'danger_hover': '#8B2E3C',
        'danger_text': '#FFFFFF',
        'title': '#04E38A',
    },
    'light': {
        'bg_main': '#F4EFE6',
        'panel_bg': '#FFFFFF',
        'panel_border': '#D6C8B4',
        'field_bg': '#F0E8DC',
        'field_alt_bg': '#FFFFFF',
        'text': '#2F2620',
        'text_muted': '#7A6B5C',
        'accent': '#C96A3A',
        'accent_hover': '#D97A4A',
        'selection_bg': '#C96A3A',
        'selection_text': '#FFFFFF',
        'button_bg': '#F0E8DC',
        'button_text': '#0B6B52',
        'button_hover': '#E6DED4',
        'button_hover_text': '#2F2620',
        'button_pressed': '#DCD4CA',
        'button_pressed_text': '#2F2620',
        'hover': '#E6DED4',
        'danger_hover': 'rgba(231, 76, 60, 0.15)',
        'danger_text': '#C0392B',
        'title': '#C96A3A',
    },
    'creative': {
        'bg_main': '#2A1418',
        'panel_bg': '#2A1418',
        'panel_border': 'rgba(255, 243, 232, 0.10)',
        'field_bg': '#2A1418',
        'field_alt_bg': '#2A1418',
        'text': '#FFF3E8',
        'text_muted': 'rgba(255, 243, 232, 0.60)',
        'accent': '#FF8A3D',
        'accent_hover': '#FFAB73',
        'selection_bg': '#FF8A3D',
        'selection_text': '#2A1418',
        'button_bg': '#E6C7A1',
        'button_text': '#0B6B52',
        'button_hover': '#FF8A3D',
        'button_hover_text': '#084A39',
        'button_pressed': '#D66A20',
        'button_pressed_text': '#FFF3E8',
        'hover': '#4A2A30',
        'danger_hover': 'rgba(179, 51, 75, 0.35)',
        'danger_text': '#FFFFFF',
        'title': '#FF8A3D',
    },
    'relax': {
        'bg_main': '#C0D3AC',
        'panel_bg': '#E7E3D8',
        'panel_border': '#88B283',
        'field_bg': '#F0EDE5',
        'field_alt_bg': '#F0EDE5',
        'text': '#2F3E36',
        'text_muted': '#6B7F72',
        'accent': '#73AE74',
        'accent_hover': '#98C998',
        'selection_bg': '#73AE74',
        'selection_text': '#FFFFFF',
        'button_bg': '#E7E3D8',
        'button_text': '#0B6B52',
        'button_hover': '#F2EFE7',
        'button_hover_text': '#0B6B52',
        'button_pressed': '#D7D3C8',
        'button_pressed_text': '#0B6B52',
        'hover': '#E7E3D8',
        'danger_hover': 'rgba(217, 4, 41, 0.15)',
        'danger_text': '#A8552F',
        'title': '#73AE74',
    },
    'arctic': {
        'bg_main': '#0A1423',
        'panel_bg': '#101D33',
        'panel_border': 'rgba(255, 255, 255, 0.05)',
        'field_bg': '#12213A',
        'field_alt_bg': '#101D33',
        'text': '#D6F0FF',
        'text_muted': '#8FA9B5',
        'accent': '#04E38A',
        'accent_hover': '#3A639E',
        'selection_bg': '#035C3E',
        'selection_text': '#D6F0FF',
        'button_bg': '#12213A',
        'button_text': '#1AA178',
        'button_hover': '#3A639E',
        'button_hover_text': '#FFFFFF',
        'button_pressed': '#04E38A',
        'button_pressed_text': '#0A1423',
        'hover': 'rgba(4, 227, 138, 0.15)',
        'danger_hover': '#8B2E3C',
        'danger_text': '#FFFFFF',
        'title': '#04E38A',
    },
    'system': {
        'bg_main': 'palette(window)',
        'panel_bg': 'palette(base)',
        'panel_border': 'palette(mid)',
        'field_bg': 'palette(base)',
        'field_alt_bg': 'palette(base)',
        'text': 'palette(text)',
        'text_muted': 'palette(mid)',
        'accent': '#035C3E',
        'accent_hover': '#04E38A',
        'selection_bg': '#035C3E',
        'selection_text': '#FFFFFF',
        'button_bg': 'palette(button)',
        'button_text': '#0B6B52',
        'button_hover': 'palette(midlight)',
        'button_hover_text': 'palette(text)',
        'button_pressed': 'palette(dark)',
        'button_pressed_text': 'palette(button-text)',
        'hover': 'rgba(4, 227, 138, 0.12)',
        'danger_hover': 'rgba(209, 26, 42, 0.14)',
        'danger_text': '#D11A2A',
        'title': 'palette(text)',
    },
}


class ThemeSelectorLogic:
    @staticmethod
    def get_theme(theme_name: str | None = None) -> dict:
        code = theme_name or SettingsLogic.get_theme()
        if code not in _THEME_MAP:
            code = 'dark'
        theme = dict(_THEME_MAP[code])
        theme.setdefault('name', code)
        theme.setdefault('border', theme['panel_border'])
        theme.setdefault('icon_color', theme['text_muted'])
        theme.setdefault('danger', theme['danger_text'])
        theme.setdefault('run_btn_bg', theme['accent'])
        theme.setdefault('run_btn_color', theme['button_pressed_text'])
        theme.setdefault('run_btn_border', '1px solid ' + theme['panel_border'])
        theme.setdefault('run_btn_hover_bg', theme['accent_hover'])
        theme.setdefault('run_btn_hover_color', theme['button_pressed_text'])
        theme.setdefault('run_btn_hover_border', '1px solid ' + theme['accent_hover'])
        return theme

    @staticmethod
    def get_stylesheet(theme_name: str | None = None) -> str:
        theme = ThemeSelectorLogic.get_theme(theme_name)
        field_bg = theme.get('field_bg', theme['panel_bg'])
        field_alt_bg = theme.get('field_alt_bg', theme['panel_bg'])
        selection_bg = theme.get('selection_bg', theme['accent'])
        selection_text = theme.get('selection_text', theme['button_pressed_text'])
        button_disabled_bg = theme.get('button_disabled_bg', theme['panel_bg'])
        button_disabled_text = theme.get('button_disabled_text', theme['text_muted'])
        icon_color = theme.get('icon_color', theme['text'])
        dialog_bg = theme.get('dialog_bg', theme['bg_main'])
        return f"""
        QWidget {{ color: {theme['text']}; }}
        QWidget#main_widget, QMainWindow {{ background-color: {theme['bg_main']}; }}
        QWidget#main_widget {{
            background-color: {theme['bg_main']};
        }}
        QFrame#narrowPanel,
        QFrame#leftPanel,
        QFrame#stageColumn,
        QFrame#rightPanel,
        QFrame#glassPanel,
        QFrame#toolboxSection,
        QFrame#startupPanel,
        QFrame#forgeInfoPanel {{
            background-color: {theme['panel_bg']};
            border-radius: 16px;
            border: 1px solid {theme['panel_border']};
        }}
        QFrame#workspaceHeroPanel {{
            background: qlineargradient(
                x1: 0, y1: 0,
                x2: 1, y2: 1,
                stop: 0 {theme['button_bg']},
                stop: 0.45 {theme['panel_bg']},
                stop: 1 {theme['hover']}
            );
            border-radius: 18px;
            border: 1px solid {theme['accent']};
        }}
        QFrame#actionPanel,
        QFrame#previewTopPanel,
        QFrame#previewMidPanel,
        QFrame#previewBottomPanel,
        QFrame#modeSection,
        QFrame#analysisSection,
        QFrame#operationsSection {{
            background-color: {theme['panel_bg']};
            border-radius: 16px;
            border: 1px solid {theme['panel_border']};
        }}
        QFrame#metadataPanel {{
            background: qlineargradient(
                x1: 0, y1: 0,
                x2: 1, y2: 1,
                stop: 0 {theme['button_bg']},
                stop: 0.45 {theme['panel_bg']},
                stop: 1 {theme['hover']}
            );
            border-radius: 16px;
            border: 1px solid {theme['panel_border']};
        }}
        QLabel {{ color: {theme['text']}; }}
        QLabel[secondary="true"] {{ color: {theme['text_muted']}; }}
        QLabel#sectionLabel {{
            color: {theme['text_muted']};
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1px;
            padding-left: 4px;
            padding-top: 2px;
            padding-bottom: 2px;
        }}
        QLabel#startupTitle {{ font-size: 34px; font-weight: 700; color: {theme['title']}; }}
        QLabel#startupStatus {{ color: {theme['text_muted']}; font-size: 14px; }}
        QPushButton {{
            background-color: {theme['button_bg']};
            color: {theme['button_text']};
            border: 1px solid {theme['panel_border']};
            border-radius: 8px;
            padding: 8px 12px;
        }}
        QPushButton:hover {{
            background-color: {theme['button_hover']};
            border: 1px solid {theme['accent']};
            color: {theme['button_hover_text']};
        }}
        QPushButton:pressed {{
            background-color: {theme['button_pressed']};
            color: {theme['button_pressed_text']};
        }}
        QPushButton:focus,
        QToolButton:focus {{
            border: 1px solid {theme['accent_hover']};
        }}
        QPushButton:disabled {{
            background-color: {button_disabled_bg};
            color: {button_disabled_text};
            border: 1px solid {theme['panel_border']};
        }}
        QPushButton#runButton {{
            background-color: {theme['accent']};
            border: 1px solid {theme['accent']};
            color: {theme['button_pressed_text']};
            font-weight: bold;
        }}
        QPushButton#runButton:hover {{
            background-color: {theme['accent_hover']};
            border: 1px solid {theme['accent_hover']};
        }}
        QPushButton#runButton:focus {{
            border: 1px solid {theme['accent_hover']};
        }}
        QPushButton#runButton:checked {{
            background-color: {theme['button_pressed']};
            border: 1px solid {theme['accent']};
            color: {theme['button_pressed_text']};
        }}
        QPushButton#runButton[choiceButton="true"] {{
            background-color: {theme['button_bg']};
            color: {theme['text']};
            border: 1px solid {theme['panel_border']};
            font-weight: 600;
        }}
        QPushButton#runButton[choiceButton="true"]:hover {{
            background-color: {theme['button_hover']};
            color: {theme['button_hover_text']};
            border: 1px solid {theme['accent']};
        }}
        QPushButton#runButton[choiceButton="true"]:checked {{
            background-color: {theme['accent']};
            color: {theme['button_pressed_text']};
            border: 1px solid {theme['accent_hover']};
        }}
        QPushButton[dangerAction="true"] {{
            background-color: #B3261E;
            color: #FFFFFF;
            border: 1px solid #D13A31;
            font-weight: 700;
        }}
        QPushButton[dangerAction="true"]:hover {{
            background-color: #D13A31;
            color: #FFFFFF;
            border: 1px solid #D13A31;
        }}
        QPushButton[dangerAction="true"]:pressed {{
            background-color: #8E1D17;
            color: #FFFFFF;
            border: 1px solid #8E1D17;
        }}
        QPushButton[dangerAction="true"]:disabled {{
            background-color: #6E6E6E;
            color: #E6E6E6;
            border: 1px solid #6E6E6E;
        }}
        QFrame#narrowPanel QPushButton#iconButton {{
            background-color: transparent;
            border: none;
            border-radius: 10px;
            font-size: 20px;
            color: {theme['text_muted']};
        }}
        QFrame#narrowPanel QPushButton#iconButton:hover {{
            background-color: {theme['hover']};
            color: {theme['title']};
        }}
        QFrame#narrowPanel QPushButton#iconButton[danger="true"]:hover {{
            background-color: {theme['danger_hover']};
            color: {theme['danger_text']};
        }}
        QDialog,
        QInputDialog,
        QFileDialog,
        QFileDialog QWidget {{
            background-color: {dialog_bg};
            color: {theme['text']};
        }}
        QInputDialog QWidget {{
            background-color: {dialog_bg};
            color: {theme['text']};
        }}
        QInputDialog QLabel {{
            color: {theme['text']};
            background: transparent;
        }}
        QFrame#operationsSection QComboBox,
        QFrame#operationsSection QSpinBox {{
            background-color: {field_bg};
            color: {theme['text']};
            border: 1px solid {theme['panel_border']};
            border-radius: 6px;
            padding: 4px 5px;
            min-height: 22px;
            selection-background-color: {selection_bg};
            selection-color: {selection_text};
        }}
        QFrame#operationsSection QComboBox:hover,
        QFrame#operationsSection QSpinBox:hover,
        QFrame#operationsSection QComboBox:focus,
        QFrame#operationsSection QSpinBox:focus {{
            border: 1px solid {theme['accent']};
        }}
        QFrame#operationsSection QSpinBox:disabled {{
            background-color: {button_disabled_bg};
            color: {button_disabled_text};
            border: 1px solid {theme['panel_border']};
        }}
        QFrame#operationsSection QComboBox QAbstractItemView {{
            background-color: {field_alt_bg};
            color: {theme['text']};
            border: 1px solid {theme['panel_border']};
            selection-background-color: {selection_bg};
            selection-color: {selection_text};
            outline: none;
        }}
        QFrame#operationsSection QComboBox QAbstractItemView::item:hover {{
            background-color: {theme['hover']};
            color: {theme['text']};
        }}
        QFrame#operationsSection QSpinBox QLineEdit {{
            background: transparent;
            color: {theme['text']};
            border: none;
        }}
        QFrame#operationsSection QSpinBox QLineEdit:disabled {{
            color: {button_disabled_text};
        }}
        QInputDialog QLineEdit,
        QInputDialog QComboBox,
        QInputDialog QListView {{
            background-color: {field_bg};
            color: {theme['text']};
            border: 1px solid {theme['panel_border']};
            border-radius: 6px;
            padding: 6px 8px;
            selection-background-color: {selection_bg};
            selection-color: {selection_text};
        }}
        QInputDialog QLineEdit:focus,
        QInputDialog QComboBox:focus,
        QInputDialog QListView:focus {{
            border: 1px solid {theme['accent']};
        }}
        QDialog QLineEdit,
        QDialog QComboBox {{
            background-color: {field_bg};
            color: {theme['text']};
            border: 1px solid {theme['panel_border']};
            border-radius: 6px;
            padding: 6px 8px;
            selection-background-color: {selection_bg};
            selection-color: {selection_text};
        }}
        QDialog QLineEdit:focus,
        QDialog QComboBox:focus {{
            border: 1px solid {theme['accent']};
        }}
        QFileDialog QFrame,
        QFileDialog QStackedWidget,
        QFileDialog QSplitter,
        QFileDialog QListView,
        QFileDialog QTreeView,
        QFileDialog QSidebar,
        QFileDialog QAbstractItemView {{
            background-color: {field_alt_bg};
            color: {theme['text']};
            border: 1px solid {theme['panel_border']};
            border-radius: 8px;
            outline: none;
        }}
        QFileDialog QListView::item,
        QFileDialog QTreeView::item {{
            padding: 4px 6px;
            border-radius: 6px;
        }}
        QFileDialog QListView::item:hover,
        QFileDialog QTreeView::item:hover {{
            background-color: {theme['button_hover']};
            color: {theme['button_hover_text']};
        }}
        QFileDialog QListView::item:selected,
        QFileDialog QTreeView::item:selected {{
            background-color: {selection_bg};
            color: {selection_text};
        }}
        QFileDialog QLineEdit,
        QFileDialog QComboBox {{
            background-color: {field_bg};
            color: {theme['text']};
            border: 1px solid {theme['panel_border']};
            border-radius: 6px;
            padding: 6px 8px;
        }}
        QFileDialog QLineEdit:focus,
        QFileDialog QComboBox:focus {{
            border: 1px solid {theme['accent']};
        }}
        QFileDialog QComboBox::drop-down {{
            border: none;
        }}
        QFileDialog QLabel {{
            color: {theme['text']};
            background: transparent;
        }}
        QFileDialog QToolButton {{
            background-color: {theme['button_bg']};
            color: {icon_color};
            border: 1px solid {theme['panel_border']};
            border-radius: 6px;
            padding: 6px;
        }}
        QFileDialog QToolButton:hover {{
            background-color: {theme['button_hover']};
            color: {theme['button_hover_text']};
            border: 1px solid {theme['accent']};
        }}
        QFileDialog QHeaderView::section {{
            background-color: {theme['button_bg']};
            color: {theme['text']};
            border: none;
            border-right: 1px solid {theme['panel_border']};
            border-bottom: 1px solid {theme['panel_border']};
            padding: 6px;
        }}
        QFileDialog QScrollBar:vertical,
        QFileDialog QScrollBar:horizontal {{
            background: {field_bg};
            border: 1px solid {theme['panel_border']};
            border-radius: 6px;
            margin: 2px;
        }}
        QFileDialog QScrollBar:vertical {{ width: 12px; }}
        QFileDialog QScrollBar:horizontal {{ height: 12px; }}
        QFileDialog QScrollBar::handle:vertical,
        QFileDialog QScrollBar::handle:horizontal {{
            background: {theme['accent']};
            border-radius: 6px;
            min-height: 24px;
            min-width: 24px;
        }}
        QFileDialog QScrollBar::handle:vertical:hover,
        QFileDialog QScrollBar::handle:horizontal:hover {{
            background: {theme['accent_hover']};
        }}
        QFileDialog QScrollBar::add-line,
        QFileDialog QScrollBar::sub-line,
        QFileDialog QScrollBar::add-page,
        QFileDialog QScrollBar::sub-page {{
            background: transparent;
            border: none;
        }}
        QListWidget#fileList {{
            background-color: {field_alt_bg};
            color: {theme['text']};
            border: none;
            border-radius: 6px;
            outline: none;
        }}
        QListWidget#fileList::item,
        QListWidget#fileList::item:selected,
        QListWidget#fileList::item:hover {{
            background: transparent;
            border: none;
        }}
        QTableWidget#stageFileTable QScrollBar:vertical,
        QTableWidget#stageMetadataTable QScrollBar:vertical,
        QListWidget#fileList QScrollBar:vertical {{
            background: {field_bg};
            width: 8px;
            border: none;
            border-radius: 4px;
        }}
        QTableWidget#stageFileTable QScrollBar::handle:vertical,
        QTableWidget#stageMetadataTable QScrollBar::handle:vertical,
        QListWidget#fileList QScrollBar::handle:vertical {{
            background: {theme['accent']};
            border-radius: 4px;
            min-height: 24px;
        }}
        QTableWidget#stageMetadataTable QScrollBar::add-line:vertical,
        QTableWidget#stageMetadataTable QScrollBar::sub-line:vertical,
        QTableWidget#stageFileTable QScrollBar::add-line:vertical,
        QTableWidget#stageFileTable QScrollBar::sub-line:vertical,
        QListWidget#fileList QScrollBar::add-line:vertical,
        QListWidget#fileList QScrollBar::sub-line:vertical {{
            height: 0px;
            border: none;
        }}
        QTableWidget#stageMetadataTable QScrollBar::add-page:vertical,
        QTableWidget#stageMetadataTable QScrollBar::sub-page:vertical,
        QTableWidget#stageFileTable QScrollBar::add-page:vertical,
        QTableWidget#stageFileTable QScrollBar::sub-page:vertical,
        QListWidget#fileList QScrollBar::add-page:vertical,
        QListWidget#fileList QScrollBar::sub-page:vertical {{
            background: transparent;
        }}
        QListWidget#toolboxList {{
            background-color: {field_alt_bg};
            color: {theme['text']};
            border: 1px solid {theme['panel_border']};
            border-radius: 8px;
            padding: 4px;
        }}
        QListWidget#toolboxList::item {{
            padding: 5px 8px;
            border-radius: 6px;
            border-bottom: 1px solid {theme['panel_border']};
            margin: 1px 0;
        }}
        QListWidget#toolboxList::item:hover {{
            background-color: {theme['hover']};
            color: {theme['button_hover_text']};
            border: 1px solid {theme['accent']};
        }}
        QListWidget#toolboxList::item:selected {{
            background-color: {selection_bg};
            color: {selection_text};
            border: 1px solid {theme['accent_hover']};
        }}
        QListWidget#toolboxList QLineEdit {{
            background-color: {field_bg};
            color: {theme['text']};
            selection-background-color: {selection_bg};
            selection-color: {selection_text};
            border: 1px solid {theme['accent']};
            border-radius: 6px;
            padding: 4px 6px;
        }}
        QListWidget#toolboxList QLineEdit:focus {{
            border: 1px solid {theme['accent_hover']};
        }}
        QTableWidget#stageFileTable {{
            background-color: {field_alt_bg};
            color: {theme['text']};
            border: 1px solid {theme['panel_border']};
            border-radius: 8px;
            gridline-color: {theme['panel_border']};
            selection-background-color: {selection_bg};
            selection-color: {selection_text};
        }}
        QTableWidget#stageMetadataTable {{
            background-color: {field_alt_bg};
            color: {theme['text']};
            border: 1px solid {theme['panel_border']};
            border-radius: 8px;
            gridline-color: transparent;
        }}
        QTableWidget#stageFileTable::item {{
            background-color: {field_alt_bg};
            color: {theme['text']};
            border-bottom: 1px solid {theme['panel_border']};
            border-right: 1px solid {theme['panel_border']};
            padding: 6px;
        }}
        QTableWidget#stageFileTable::item:hover {{
            background-color: {theme['hover']};
            color: {theme['button_hover_text']};
        }}
        QTableWidget#stageMetadataTable::item {{
            background-color: {field_alt_bg};
            color: {theme['text']};
            border-bottom: 1px solid {theme['panel_border']};
            border-right: 1px solid {theme['panel_border']};
            padding: 5px 6px;
        }}
        QTableWidget#stageFileTable::item:selected {{
            background-color: {selection_bg};
            color: {selection_text};
        }}
        QHeaderView::section {{
            background-color: {theme['button_bg']};
            color: {theme['text']};
            border: none;
            border-right: 1px solid {theme['panel_border']};
            border-bottom: 1px solid {theme['panel_border']};
            padding: 6px;
        }}
        QToolButton#folderTile {{
            background-color: {theme['button_bg']};
            color: {theme['text']};
            border: 1px solid {theme['panel_border']};
            border-radius: 14px;
            padding: 12px 8px;
        }}
        QToolButton#folderTile:hover {{
            background-color: {theme['button_hover']};
            color: {theme['button_hover_text']};
            border: 1px solid {theme['accent']};
        }}
        QToolButton#folderTile:checked {{
            background-color: {selection_bg};
            color: {selection_text};
            border: 1px solid {theme['accent']};
        }}
        QToolButton#folderTile:pressed {{
            background-color: {theme['button_pressed']};
            color: {theme['button_pressed_text']};
        }}
        QCheckBox {{
            color: {theme['text']};
            spacing: 8px;
        }}
        QCheckBox::indicator {{
            width: 16px;
            height: 16px;
            border: 1px solid {theme['panel_border']};
            border-radius: 4px;
            background-color: {field_bg};
        }}
        QCheckBox::indicator:checked {{
            background-color: {theme['accent']};
            border: 1px solid {theme['accent']};
        }}
        """

    @staticmethod
    def apply(widget, theme_name: str | None = None, persist: bool = True):
        theme = theme_name or SettingsLogic.get_theme()
        widget.setStyleSheet(ThemeSelectorLogic.get_stylesheet(theme))
        if persist:
            SettingsLogic.set_theme(theme)
