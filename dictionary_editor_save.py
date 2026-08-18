import json
from PyQt6.QtCore import Qt

class DictionaryEditorSaveLogic:
    def local_save_word(self):
        """
        Сохранение слова/фразы со всеми падежами и параметрами в JSON-базу.
        Используется при ручном сохранении или фиксации изменений.
        """
        nom_text = self.inputs["nominative"].text().strip()
        if not nom_text:
            self._is_setting_custom_color = False # <--- ДОБАВИТЬ ЭТУ СТРОКУ!
            return

        target_dict = self.get_current_dict_id()
        words = self.storage.load_phrases()

        # Ищем существующее слово по имени и текущему ID словаря
        target_name = getattr(self, 'current_editing_base_name', "").strip()
        idx = -1
        if target_name:
            idx = next((i for i, w in enumerate(words) if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip().lower() == target_name.lower()), -1)

        word_data = {}
        if idx != -1:
            word_data = words[idx]
        else:
            word_data = {"dict_id": target_dict, "is_active": True, "order": self._get_max_order(words, target_dict) + 1}

        # Заполняем текстовые поля падежей
        for key in self.inputs:
            word_data[key] = self.inputs[key].text().strip()

        # Сохраняем основные параметры и цвета
        word_data["nominative"] = nom_text

        # ВСЕГДА записываем актуальное состояние галочки
        word_data["is_custom_color"] = getattr(self, '_is_setting_custom_color', False)
        if word_data["is_custom_color"]:
            word_data["color"] = self.selected_color
        word_data["is_caps"] = self.chk_caps.isChecked()

        # ИСПРАВЛЕНО:
        word_data["is_first_capital"] = self.chk_first_capital.isChecked() if hasattr(self, 'chk_first_capital') else False
        word_data["is_lowercase"] = self.chk_lowercase.isChecked() if hasattr(self, 'chk_lowercase') else False

        # НОВЫЕ ПАРАМЕТРЫ ИЗ UI
        word_data["is_phrase"] = self.rad_phrase.isChecked()

        # НОВЫЕ ПАРАМЕТРЫ ALIAS И ШИРИНЫ МЕНЮ
        word_data["alias"] = self.inp_alias.text().strip()

        if idx != -1:
            words[idx] = word_data
        else:
            words.append(word_data)

        self.storage.save_phrases(words)
        self.current_editing_base_name = nom_text
        self._awaiting_new_word = False

        # Обновляем визуальный список в UI
        self.list_widget.blockSignals(True)
        self.refresh_list()
        for r in range(self.list_widget.count()):
            item_text = self.list_widget.item(r).data(Qt.ItemDataRole.UserRole) or self.list_widget.item(r).text()
            if item_text.strip().lower() == nom_text.lower():
                self.list_widget.setCurrentRow(r)
                break
        self.list_widget.blockSignals(False)
        self.update_fields_availability()

        # Уведомляем оверлей о необходимости живого обновления
        if hasattr(self, 'on_save_callback') and self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass  # Было: print(Null)
