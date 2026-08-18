# Путь: editor_right_case_logic.py
from PyQt6.QtCore import Qt

class EditorRightCaseLogic:
    def _is_any_case_checked(self):
        return self.chk_lowercase.isChecked() or self.chk_first_capital.isChecked() or self.chk_caps.isChecked()

    def _restore_original_text(self):
        item = self.list_widget.currentItem()
        if not item: return
        target_text = item.text().strip()
        target_dict = self.get_current_dict_id()
        words = self.storage.load_phrases()
        for w in words:
            if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip().lower() == target_text.lower():
                w["is_caps"] = False; w["is_first_capital"] = False; w["is_lowercase"] = False
                self.storage.save_phrases(words); break
        self.load_selected_word(item)
        if hasattr(self, 'on_save_callback') and self.on_save_callback:
            try: self.on_save_callback()
            except Exception: pass

    def _save_case_flag(self, flag_name, checked):
        target_dict = self.get_current_dict_id()
        target_name = getattr(self, 'current_editing_base_name', "").strip()
        if target_name:
            words = self.storage.load_phrases()
            for w in words:
                if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip().lower() == target_name.lower():
                    w[flag_name] = checked; break
            self.storage.save_phrases(words)
            if hasattr(self, 'on_save_callback') and self.on_save_callback:
                try: self.on_save_callback()
                except Exception: pass

    def _manage_first_capital(self):
        if self.chk_first_capital.isChecked():
            self.chk_lowercase.blockSignals(True); self.chk_lowercase.setChecked(False); self.chk_lowercase.blockSignals(False)
            self.chk_caps.blockSignals(True); self.chk_caps.setChecked(False); self.chk_caps.blockSignals(False)
            if hasattr(self, 'handle_caps_toggle_live'): self.handle_caps_toggle_live()
            self._apply_first_capital_toggle()
            self._save_case_flag("is_first_capital", True)
        if not self._is_any_case_checked(): self._restore_original_text()

    def _manage_all_caps(self):
        if self.chk_caps.isChecked():
            self.chk_lowercase.blockSignals(True); self.chk_lowercase.setChecked(False); self.chk_lowercase.blockSignals(False)
            self.chk_first_capital.blockSignals(True); self.chk_first_capital.setChecked(False); self.chk_first_capital.blockSignals(False)
            if hasattr(self, 'handle_caps_toggle_live'): self.handle_caps_toggle_live()
        if not self._is_any_case_checked(): self._restore_original_text()

    def _manage_lowercase(self):
        if self.chk_lowercase.isChecked():
            self.chk_first_capital.blockSignals(True); self.chk_first_capital.setChecked(False); self.chk_first_capital.blockSignals(False)
            self.chk_caps.blockSignals(True); self.chk_caps.setChecked(False); self.chk_caps.blockSignals(False)
            self._apply_lowercase_toggle()
            self._save_case_flag("is_lowercase", True)
        if not self._is_any_case_checked(): self._restore_original_text()

    def _apply_lowercase_toggle(self):
        if getattr(self, '_is_loading_fields', False): return
        for inp in self.inputs.values(): inp.blockSignals(True)
        for key, inp in self.inputs.items():
            text = inp.text().strip()
            if text: inp.setText(text[0].lower() + text[1:])
        for inp in self.inputs.values(): inp.blockSignals(False)

    def _apply_first_capital_toggle(self):
        if getattr(self, '_is_loading_fields', False): return
        for inp in self.inputs.values(): inp.blockSignals(True)
        for key, inp in self.inputs.items():
            text = inp.text().strip()
            if text: inp.setText(text[0].upper() + text[1:])
        for inp in self.inputs.values(): inp.blockSignals(False)
