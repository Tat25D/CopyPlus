from PyQt6.QtCore import Qt


class BackendActionsLogic:
    def clear_form_for_new(self):
        """Кнопка 'Добавить' очищает поля падежей и активирует их для ввода"""
        self.force_direct_save_to_json()
        self.list_widget.clearSelection()
        self.list_widget.setCurrentRow(-1)
        # Явно синхронизируем, т.к. currentRow мог уже быть -1
        if hasattr(self, 'chk_custom_color'):
            self.sync_custom_color_ui_state(self.list_widget.currentRow())
        self._awaiting_new_word = True

        for inp in self.inputs.values():
            inp.clear()

        if hasattr(self, 'inp_alias'):
            self.inp_alias.clear()
        if hasattr(self, 'inp_menu_width'):
            self.inp_menu_width.setText("350")

        widgets_to_block = [self.chk_space, self.chk_caps, self.chk_short, self.rad_word]
        for widget in widgets_to_block:
            widget.blockSignals(True)

        self.chk_caps.setChecked(False)
        self.chk_short.setChecked(False)
        self.rad_word.setChecked(True)

        for widget in widgets_to_block:
            widget.blockSignals(False)

        self.current_editing_base_name = ""
        self.update_fields_availability()
        self.inputs["nominative"].setFocus()

    def delete_word(self):
        current_row = self.list_widget.currentRow()
        item = self.list_widget.currentItem()
        if not item:
            return
        target_dict = self.get_current_dict_id()
        target_text = (item.data(Qt.ItemDataRole.UserRole) or item.text()).strip()
        words = [
            w for w in self.storage.load_phrases()
            if not (int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "") == target_text)
        ]
        self.storage.save_phrases(words)
        self._awaiting_new_word = False
        self.refresh_list()
        total_items = self.list_widget.count()
        if total_items > 0:
            target_row = total_items - 1 if current_row >= total_items else current_row
            self.list_widget.setCurrentRow(target_row)
            new_item = self.list_widget.item(target_row)
            if new_item:
                self.load_selected_word(new_item)
        else:
            for inp in self.inputs.values():
                inp.clear()
            self.current_editing_base_name = ""

            self.save_global_settings()

    def reset_entire_database(self):
        target_dict = self.get_current_dict_id()
        words = [w for w in self.storage.load_phrases() if int(w.get("dict_id", 1)) != target_dict]
        self.storage.save_phrases(words)
        self._awaiting_new_word = False
        self.refresh_list()
        for inp in self.inputs.values():
            inp.clear()
        self.current_editing_base_name = ""
        self.save_global_settings()

    def _get_selected_word_index_data(self):
        """Вспомогательный метод: находит глобальный индекс выбранной фразы в общем массиве"""
        item = self.list_widget.currentItem()
        if not item: return None, None, None

        target_dict = self.get_current_dict_id()
        target_text = (item.data(Qt.ItemDataRole.UserRole) or item.text()).strip()
        words = self.storage.load_phrases()

        target_idx = next((i for i, w in enumerate(words)
                           if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip().lower() == target_text.lower()), -1)

        if target_idx == -1: return None, None, None
        return words, target_idx, target_dict

    def _get_dict_indices(self, words, target_dict):
        """Возвращает список глобальных индексов, принадлежащих текущему словарю"""
        return [i for i, w in enumerate(words) if int(w.get("dict_id", 1)) == target_dict]

    def _restore_selection(self, target_nominative):
        for r in range(self.list_widget.count()):
            item_nom = self.list_widget.item(r).data(Qt.ItemDataRole.UserRole) or self.list_widget.item(r).text()
            if item_nom.strip().lower() == target_nominative.lower():
                self.list_widget.blockSignals(True)
                self.list_widget.setCurrentRow(r)
                self.list_widget.blockSignals(False)
                return r
        return -1

    def move_word_top(self):
        words, target_idx, target_dict = self._get_selected_word_index_data()
        if not words or target_idx is None: return
        target_nominative = self.list_widget.currentItem().data(Qt.ItemDataRole.UserRole) or self.list_widget.currentItem().text().strip()
        dict_indices = self._get_dict_indices(words, target_dict)
        if not dict_indices: return

        top_global_idx = dict_indices[0]
        if target_idx == top_global_idx: return

        word_data = words.pop(target_idx)
        if target_idx < top_global_idx:
            top_global_idx -= 1

        words.insert(top_global_idx, word_data)
        self._normalize_orders(words, target_dict)
        self.storage.save_phrases(words)
        self.refresh_list()
        self._restore_selection(target_nominative)
        if hasattr(self, 'on_save_callback') and self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass

    def move_word_up(self):
        words, target_idx, target_dict = self._get_selected_word_index_data()
        if not words or target_idx is None: return
        target_nominative = self.list_widget.currentItem().data(Qt.ItemDataRole.UserRole) or self.list_widget.currentItem().text().strip()
        dict_indices = self._get_dict_indices(words, target_dict)
        if len(dict_indices) < 2: return

        current_pos_in_dict = dict_indices.index(target_idx)
        if current_pos_in_dict == 0: return

        prev_global_idx = dict_indices[current_pos_in_dict - 1]

        words[target_idx], words[prev_global_idx] = words[prev_global_idx], words[target_idx]
        self._normalize_orders(words, target_dict)
        self.storage.save_phrases(words)
        self.refresh_list()
        self._restore_selection(target_nominative)
        if hasattr(self, 'on_save_callback') and self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass

    def move_word_down(self):
        words, target_idx, target_dict = self._get_selected_word_index_data()
        if not words or target_idx is None: return
        target_nominative = self.list_widget.currentItem().data(Qt.ItemDataRole.UserRole) or self.list_widget.currentItem().text().strip()
        dict_indices = self._get_dict_indices(words, target_dict)
        if len(dict_indices) < 2: return

        current_pos_in_dict = dict_indices.index(target_idx)
        if current_pos_in_dict == len(dict_indices) - 1: return

        next_global_idx = dict_indices[current_pos_in_dict + 1]

        words[target_idx], words[next_global_idx] = words[next_global_idx], words[target_idx]
        self._normalize_orders(words, target_dict)
        self.storage.save_phrases(words)
        self.refresh_list()
        self._restore_selection(target_nominative)
        if hasattr(self, 'on_save_callback') and self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass

    def move_word_bottom(self):
        words, target_idx, target_dict = self._get_selected_word_index_data()
        if not words or target_idx is None: return
        target_nominative = self.list_widget.currentItem().data(Qt.ItemDataRole.UserRole) or self.list_widget.currentItem().text().strip()
        dict_indices = self._get_dict_indices(words, target_dict)
        if not dict_indices: return

        bottom_global_idx = dict_indices[-1]
        if target_idx == bottom_global_idx: return

        word_data = words.pop(target_idx)
        if target_idx < bottom_global_idx:
            bottom_global_idx -= 1

        words.insert(bottom_global_idx + 1, word_data)
        self._normalize_orders(words, target_dict)
        self.storage.save_phrases(words)
        self.refresh_list()
        self._restore_selection(target_nominative)
        if hasattr(self, 'on_save_callback') and self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass
