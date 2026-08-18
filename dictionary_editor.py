from PyQt6.QtCore import Qt, QPoint, QTimer
from PyQt6.QtGui import QColor, QPixmap, QIcon, QPainter, QPen
from color_utils import resolve_button_color
from dictionary_editor_ui import DictionaryEditorUI
from dictionary_part_backend import DictionaryBackendLogic
from dictionary_backend_actions import BackendActionsLogic
from dictionary_editor_settings import DictionaryEditorSettingsLogic
from dictionary_editor_morphology import DictionaryEditorMorphologyLogic
from dictionary_editor_mouse import EditorMouseLogic
from dictionary_editor_events import EditorEventsLogic
from dictionary_editor_io import EditorIOLogic
from dictionary_editor_color_styles import EditorColorStylesLogic
from dictionary_editor_init_loader import EditorInitLoaderLogic
from dictionary_editor_theme_engine import EditorThemeEngineLogic
from dictionary_editor_core_init import EditorCoreInitLogic
from dictionary_editor_saver import EditorSaverLogic
from dictionary_editor_save import DictionaryEditorSaveLogic
from phrase_mode_controller import PhraseModeController
from PyQt6.QtWidgets import QListWidgetItem
from dictionary_editor_rounded_logic import EditorRoundedLogic
from editor_help_logic import EditorHelpLogic
from editor_backup_logic import EditorBackupLogic

#
# ==========================================
# НОВЫЕ ИМПОРТЫ ВМЕСТО СТАРОГО ФАЙЛА
# ==========================================
from editor_right_layout import EditorRightLayoutLogic
from editor_right_case_logic import EditorRightCaseLogic
from editor_right_theme_logic import EditorRightThemeLogic
# ==========================================


class DictionaryEditorWindow(
    DictionaryEditorUI,
    DictionaryEditorMorphologyLogic,
    DictionaryBackendLogic,
    BackendActionsLogic,
    DictionaryEditorSettingsLogic,
    EditorMouseLogic,
    EditorIOLogic,
    EditorColorStylesLogic,
    EditorInitLoaderLogic,
    EditorThemeEngineLogic,
    EditorSaverLogic,
    DictionaryEditorSaveLogic,
    EditorEventsLogic,
    PhraseModeController,
    EditorRoundedLogic,
    EditorCoreInitLogic,
    EditorHelpLogic,
    EditorRightLayoutLogic,
    EditorRightCaseLogic,
    EditorRightThemeLogic,
    EditorBackupLogic  # <--- ДОБАВИТЬ СЮДА
):
    def __init__(self, storage_service, on_save_callback):
        super().__init__()

        self._is_initializing = True
        self.storage = storage_service
        self.on_save_callback = on_save_callback
        self.current_editing_base_name = ""
        self._awaiting_new_word = False
        self.dark_palette = ["#2C3E50"] * 48
        self.selected_color = "#2C3E50"

        self.init_morphology()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.drag_position = QPoint()

        self.setup_ui()
        self.load_initial_ui_state()
        self.initialize_base_editor_state()
        self.bind_phrase_mode_signals()
        self.bind_rounded_signal()

        QTimer.singleShot(0, self.refresh_list)
        QTimer.singleShot(0, self.center_editor_window_on_screen)

        # ДОБАВЛЕНО: Автозагрузка первого слова при старте для инициализации колор-пикера
        def load_first_word_on_start():
            if self.list_widget.count() > 0:
                first_item = self.list_widget.item(0)
                self.list_widget.setCurrentItem(first_item)
                self.load_selected_word(first_item)
        QTimer.singleShot(50, load_first_word_on_start)

    def refresh_list(self):
        """Обновление левого списка слов в соответствии с выбранным словарем"""
        self.list_widget.blockSignals(True)
        self.list_widget.clear()
        target_dict = self.get_current_dict_id()
        words = self.storage.load_phrases()
        # Миграция старых слов без поля order
        self._ensure_order_all(words)
        # Сортировка по полю order для всех словарей
        words.sort(key=lambda w: (int(w.get("dict_id", 1)), int(w.get("order", 0))))
        # Читаем глобальную тему (как в overlay_renderer.py)
        cfg = self.storage.load_default_settings() or {}
        theme_palette = cfg.get("current_theme_palette", None)
        # Считаем количество АКТИВНЫХ слов для расчета градиента (как в overlay)
        total_active = sum(1 for w in words if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip() and w.get("is_active", True))
        active_index = 0
        for w in words:
            if int(w.get("dict_id", 1)) == target_dict:
                nom_text = w.get("nominative", "")
                alias = w.get("alias", "").strip()
                display_text = f"<<{alias}>> {nom_text}" if alias else nom_text
                item = QListWidgetItem(display_text)
                item.setData(Qt.ItemDataRole.UserRole, nom_text)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(
                    Qt.CheckState.Checked if w.get("is_active", True) else Qt.CheckState.Unchecked
                )
                # Вычисляем цвет (С учетом галочки "Кнопка:")
                is_active = w.get("is_active", True)

                if is_active:
                    raw_color = resolve_button_color(w, active_index, total_active, theme_palette, "#2C3E50")
                    hex_color = raw_color.lstrip('#')[:6]
                    active_index += 1
                else:
                    # Неактивное слово — приглушённый серый
                    hex_color = "555555"
                # Рисуем квадратик
                if len(hex_color) == 6:
                    try:
                        r = int(hex_color[0:2], 16)
                        g = int(hex_color[2:4], 16)
                        b = int(hex_color[4:6], 16)
                        pixmap = QPixmap(14, 14)
                        pixmap.fill(QColor(r, g, b))
                        if w.get("is_custom_color", False):
                            painter = QPainter(pixmap)
                            painter.setPen(QPen(QColor(255, 255, 255), 2))
                            painter.drawRect(0, 0, 13, 13)
                            painter.end()
                        item.setIcon(QIcon(pixmap))
                    except Exception:
                        pass
                self.list_widget.addItem(item)
        self.list_widget.blockSignals(False)
        self.update_dict_selector_styles()

    def _get_theme_color_for_word(self, nominative):
        cfg = self.storage.load_default_settings() or {}
        theme_palette = cfg.get("current_theme_palette", None)
        target_dict = self.get_current_dict_id()
        words = self.storage.load_phrases()
        same_dict_words = [w for w in words if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip() and w.get("is_active", True)]
        total = len(same_dict_words)
        for i, w in enumerate(same_dict_words):
            if w.get("nominative", "").strip().lower() == nominative.strip().lower():
                return resolve_button_color(w, i, total, theme_palette)
        return None
