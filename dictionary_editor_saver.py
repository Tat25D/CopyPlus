import time
from PyQt6.QtCore import Qt
from color_utils import resolve_button_color

class EditorSaverLogic:
    def force_direct_save_to_json(self):
        """
        Дублирующий метод автоматического сохранения для миксинов редактора.
        Вызывается при уходе фокуса с полей ввода или кликах по чекбоксам/радиокнопкам.
        """
        # ОТЛАДКА: Время вызова и состояние флага
        print(f"[{time.time():.3f}] [SAVER] >>> Вызов autosave. Flag _is_setting_custom_color = {getattr(self, '_is_setting_custom_color', False)}", flush=True)

        if getattr(self, '_is_initializing', False) or getattr(self, '_is_saving', False):
            return
        nom_text = self.inputs["nominative"].text().strip()
        if not nom_text:
            self._is_setting_custom_color = False
            print(f"[{time.time():.3f}] [SAVER] <<< ОТМЕНА (Пустое имя). Флаг сброшен.", flush=True)
            return

        target_name = getattr(self, 'current_editing_base_name', "").strip()
        target_dict = self.get_current_dict_id()
        words = self.storage.load_phrases()
        self._is_saving = True
        try:
            # Обработка добавления абсолютно нового слова
            if getattr(self, '_awaiting_new_word', False) and not target_name:
                # --- ЗАЩИТА ОТ ПЕРЕПОЛНЕНИЯ СЛОВАРЯ ---
                MAX_WORDS_PER_DICT = 150
                current_dict_words_count = sum(1 for w in words if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip())
                if current_dict_words_count >= MAX_WORDS_PER_DICT:
                    from PyQt6.QtWidgets import QMessageBox
                    QMessageBox.warning(self, "Лимит превышен",
                        f"Достигнут максимум в {MAX_WORDS_PER_DICT} слов для одного словаря.\nУдалите ненужные слова перед добавлением новых.")
                    return
                # --------------------------------------

                if any(w.get("nominative", "").strip().lower() == nom_text.lower() and int(w.get("dict_id", 1)) == target_dict for w in words):
                    return

                new_word_data = {
                    "nominative": nom_text,
                    "is_caps": self.chk_caps.isChecked(),
                    "is_first_capital": self.chk_first_capital.isChecked() if hasattr(self, 'chk_first_capital') else False,
                    "is_lowercase": self.chk_lowercase.isChecked() if hasattr(self, 'chk_lowercase') else False,
                    "is_phrase": self.rad_phrase.isChecked(),
                    "is_custom_color": getattr(self, '_is_setting_custom_color', False),
                    "is_active": True,
                    "dict_id": target_dict,
                    "alias": self.inp_alias.text().strip(),
                    "color": "#2C3E50",
                    "order": self._get_max_order(words, target_dict) + 1,
                }
                for key in self.inputs:
                    if key != "nominative":
                        new_word_data[key] = self.inputs[key].text().strip()
                words.append(new_word_data)

                # Присваиваем цвет системной темы
                cfg = self.storage.load_default_settings() or {}
                theme_palette = cfg.get("current_theme_palette", None)
                dict_words = [w for w in words if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip() and w.get("is_active", True)]
                total_active = len(dict_words)
                if total_active > 0:
                    new_word_data["color"] = resolve_button_color(words[-1], total_active - 1, total_active, theme_palette)

                self.storage.save_phrases(words)

                print(f"[{time.time():.3f}] [SAVER] [NEW WORD] Сохранено is_custom_color={new_word_data['is_custom_color']} для '{nom_text}'", flush=True)

                self.current_editing_base_name = nom_text
                self._awaiting_new_word = False
                self.list_widget.blockSignals(True)
                self.refresh_list()
                for r in range(self.list_widget.count()):
                    item_text = self.list_widget.item(r).data(Qt.ItemDataRole.UserRole) or self.list_widget.item(r).text()
                    if item_text.strip().lower() == nom_text.lower():
                        self.list_widget.setCurrentRow(r)
                        break
                self.list_widget.blockSignals(False)
                self.update_fields_availability()

                # Загружаем слово в поля, чтобы пикер получил правильный цвет темы
                item = self.list_widget.currentItem()
                if item:
                    self.load_selected_word(item)

                return

            if not target_name:
                return

            idx = next((i for i, w in enumerate(words) if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip().lower() == target_name.lower()), -1)
            if idx == -1:
                return

            # Обновление параметров существующего слова
            word_data = words[idx]
            for key in self.inputs:
                word_data[key] = self.inputs[key].text().strip()
            word_data["nominative"] = nom_text

            word_data["is_caps"] = self.chk_caps.isChecked()
            word_data["is_first_capital"] = self.chk_first_capital.isChecked() if hasattr(self, 'chk_first_capital') else False
            word_data["is_lowercase"] = self.chk_lowercase.isChecked() if hasattr(self, 'chk_lowercase') else False
            word_data["is_phrase"] = self.rad_phrase.isChecked()
            word_data["alias"] = self.inp_alias.text().strip()

            words[idx] = word_data
            self.storage.save_phrases(words)

            # ОТЛАДКА: Что реально ушло в JSON для существующего слова
            print(f"[{time.time():.3f}] [SAVER] [EXISTING] Сохранено is_custom_color={word_data.get('is_custom_color', 'NO_KEY')} для '{nom_text}'", flush=True)

            self.current_editing_base_name = nom_text

            # ═══════ ПЕРЕРИСОВКА СПИСКА ДЛЯ ОБНОВЛЕНИЯ ТЕКСТА И ЦВЕТА ═══════
            self.list_widget.blockSignals(True)
            self.refresh_list()
            for r in range(self.list_widget.count()):
                item_text = self.list_widget.item(r).data(Qt.ItemDataRole.UserRole) or self.list_widget.item(r).text()
                if item_text.strip().lower() == nom_text.lower():
                    self.list_widget.setCurrentRow(r)
                    break
            self.list_widget.blockSignals(False)

        finally:
            self._is_saving = False
            # КРИТИЧЕСКИ ВАЖНО: Сбрасываем флаг ручного цвета
            self._is_setting_custom_color = False
            print(f"[{time.time():.3f}] [SAVER] <<< КОНЕЦ autosave. Флаг сброшен в False.", flush=True)

            if hasattr(self, 'on_save_callback') and self.on_save_callback:
                try:
                    self.on_save_callback()
                except Exception:
                    pass
