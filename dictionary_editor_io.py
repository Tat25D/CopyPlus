import os
import json
from PyQt6.QtWidgets import QFileDialog, QMessageBox

class EditorIOLogic:

    MAX_STR_LEN = 1500
    MAX_WORDS_PER_DICT = 150

    def trigger_forced_defaults_load_by_id(self, source_dict_id):
        target_user_dict = self.get_current_dict_id()
        all_phrases = self.storage.load_phrases()
        current_user_words = [w for w in all_phrases if int(w.get("dict_id", 1)) == target_user_dict]
        if len(current_user_words) > 0:
            QMessageBox.warning(
                self,
                "Словарь не пуст",
                f"Для загрузки шаблона №{source_dict_id} сначала очистите словарь №{target_user_dict}.\n\n"
                "Нажмите кнопку 'Очистить' и повторите попытку."
            )
            return
        self.ensure_default_words_by_id(source_dict_id)
        self.refresh_list()
        if self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass

    def trigger_json_export(self):
        """Сохранить: сохраняет текущий словарь в ./data/dictXX.json без диалога"""
        target_dict = self.get_current_dict_id()
        file_name = f"dict{str(target_dict).zfill(2)}.json"

        # ИСПРАВЛЕНО: Берем папку из хранилища, а не из __file__
        base_dir = self.storage.base_dir
        dict_path = os.path.join(base_dir, "data", os.path.basename(file_name))

        self._write_dict_to_json(dict_path, target_dict)

    def trigger_save_as_dialog(self):
        """Сохранить как...: диалог выбора пути, сохраняет словарь в JSON с подписью"""
        target_dict = self.get_current_dict_id()
        default_name = f"dict{str(target_dict).zfill(2)}.json"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить словарь как...", default_name,
            "JSON файлы (*.json);;Все файлы (*)"
        )
        if file_path:
            self._write_dict_to_json(file_path, target_dict)

    def _write_dict_to_json(self, path, dict_id):
        """Экспортирует все слова указанного словаря в JSON-файл (С ХЭШЕМ)"""
        words = self.storage.load_phrases()
        dict_words = [w for w in words if int(w.get("dict_id", 1)) == dict_id]
        try:
            self.storage.save_json_with_hash(path, dict_words)
            print(f"[EXPORT_SUCCESS] Dictionary & Hash saved to: {path}", flush=True)
        except Exception as e:
            print(f"[EXPORT_ERROR] Failed to save JSON: {e}", flush=True)

    def trigger_load_from_json(self):
        """Загрузить из...: диалог выбора JSON-файла, загружает словарь (С ПРОВЕРКОЙ БЕЗОПАСНОСТИ)"""
        target_dict = self.get_current_dict_id()
        all_phrases = self.storage.load_phrases()
        current_user_words = [w for w in all_phrases if int(w.get("dict_id", 1)) == target_dict]

        if len(current_user_words) > 0:
            QMessageBox.warning(self, "Словарь не пуст",
                f"Для загрузки нового словаря сначала очистите словарь №{target_dict}.\n\n"
                "Нажмите кнопку 'Очистить' и повторите попытку.")
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self, "Загрузить словарь из JSON", "",
            "JSON файлы (*.json);;Все файлы (*)"
        )
        if not file_path:
            return

        # 1. ПРОВЕРКА РАЗМЕРА ФАЙЛА
        max_file_size = 10 * 1024 * 1024
        try:
            file_stat = os.path.getsize(file_path)
            if file_stat > max_file_size:
                QMessageBox.critical(self, "Файл слишком большой",
                    f"Размер файла ({file_stat / 1024 / 1024:.1f} МБ) превышает лимит 10 МБ.")
                return
        except OSError as e:
            QMessageBox.critical(self, "Ошибка доступа", f"Не удалось прочитать файл:\n{e}")
            return

        # 2. КРИПТОГРАФИЧЕСКАЯ ПРОВЕРКА ЦЕЛОСТНОСТИ (SHA-256)
        is_valid, result = self.storage.verify_json_file(file_path)
        if not is_valid:
            QMessageBox.critical(self, "Ошибка безопасности", str(result))
            return

        imported_words = result

        # 3. СТРОГАЯ ВАЛИДАЦИЯ СТРУКТУРЫ И ЛИМИТОВ ДЛИНЫ
        if not isinstance(imported_words, list) or not imported_words:
            QMessageBox.warning(self, "Ошибка структуры", "Файл не содержит списка слов.")
            return

        expected_keys = {"nominative", "genitive", "dative", "accusative", "instrumental", "prepositional"}

        for i, w in enumerate(imported_words):
            if not isinstance(w, dict):
                QMessageBox.warning(self, "Ошибка структуры", f"Элемент {i+1} не является словарем.")
                return

            if not w.get("nominative", "").strip():
                QMessageBox.warning(self, "Ошибка структуры", f"Элемент {i+1} не содержит 'nominative'.")
                return

            # Защита от переполнения памяти: обрезка строк
            for key in w:
                if isinstance(w[key], str) and len(w[key]) > self.MAX_STR_LEN:
                    w[key] = w[key][:self.MAX_STR_LEN]

            # Приведение типов для падежей
            for case_key in expected_keys:
                if case_key in w and not isinstance(w[case_key], str):
                    w[case_key] = str(w[case_key])

            w["dict_id"] = target_dict
            if "order" not in w:
                w["order"] = 0

        # 4. ПРОВЕРКА ЛИМИТА СЛОВАРЯ ПЕРЕД ИМПОРТОМ
        current_dict_words_count = sum(1 for w in all_phrases if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip())
        if current_dict_words_count + len(imported_words) > self.MAX_WORDS_PER_DICT:
            QMessageBox.critical(self, "Лимит превышен",
                f"В словаре осталось {self.MAX_WORDS_PER_DICT - current_dict_words_count} свободных мест.\n"
                f"Вы пытаетесь импортировать {len(imported_words)} слов. Операция отменена.")
            return

        # 5. СОХРАНЕНИЕ В БАЗУ
        all_phrases.extend(imported_words)
        self.storage.save_phrases(all_phrases)
        self.refresh_list()
        print(f"[LOAD_SUCCESS] Loaded {len(imported_words)} verified words from: {os.path.basename(file_path)}", flush=True)

        if self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass
