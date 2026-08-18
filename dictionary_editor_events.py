import time
from PyQt6.QtWidgets import QApplication, QColorDialog, QMessageBox
from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt, QEvent


class EditorEventsLogic:
    def bind_events(self):
        """Изолированная привязка всех сигналов интерфейса редактора"""
        # Хоткей
        self.chk_ctrl.checkStateChanged.connect(self.save_global_settings)
        self.chk_shift.checkStateChanged.connect(self.save_global_settings)
        self.chk_alt.checkStateChanged.connect(self.save_global_settings)
        self.inp_char.textChanged.connect(self.save_global_settings)
        self.combo_f_keys.currentTextChanged.connect(self.save_global_settings)

        # Кнопки действий
        self.add_btn.clicked.connect(self.clear_form_for_new)
        self.del_btn.clicked.connect(self.delete_word)
        self.decline_btn.clicked.connect(self.handle_decline_click)
        self.export_btn.clicked.connect(self.trigger_json_export)
        self.save_as_txt_btn.clicked.connect(self.trigger_save_as_dialog)
        self.load_from_btn.clicked.connect(self.trigger_load_from_json)

        # Кнопки словарей 1-8 (справа) и селектор слева
        self.selector_btn_group.idClicked.connect(self.handle_dict_tab_changed)

        # Галочка "Закрепить"
        self.chk_pin_dict.toggled.connect(self.handle_pin_checkbox_toggled)

        # Кнопка "Очистить" и выход
        self.reset_db_btn.clicked.connect(self.reset_entire_database)
        # ... (другие сигналы) ...
        self.hide_editor_btn.clicked.connect(lambda: self.hide())
        self.exit_app_btn.clicked.connect(lambda: QApplication.instance().quit())

        # Кнопка справки
        self.help_btn.clicked.connect(self.show_help_window)

        # Список слов
        self.list_widget.itemClicked.connect(self.load_selected_word)
        self.list_widget.itemChanged.connect(self.handle_word_check_changed)
        self.list_widget.currentRowChanged.connect(self.sync_custom_color_ui_state) # <--- ДОБАВИТЬ ЭТО

        # Кнопки сортировки списка ---
        self.btn_move_top.clicked.connect(self.move_word_top)
        self.btn_move_up.clicked.connect(self.move_word_up)
        self.btn_move_down.clicked.connect(self.move_word_down)
        self.btn_move_bottom.clicked.connect(self.move_word_bottom)
        # ----------------------------------------------

        # Пикеры цветов
        self.btn_text_color_picker.clicked.connect(self.trigger_text_color_picker_dialog)
        self.btn_bg_color_picker.clicked.connect(self.trigger_bg_color_picker_dialog)

        # Сигналы параметров текста
        self.chk_caps.toggled.connect(self.handle_caps_toggle_live)

        # ДОБАВИТЬ:
        if hasattr(self, 'chk_space_after'):
            print(f"[DBG_INIT] var=chk_space_after | exists=True | initial={self.chk_space_after.isChecked()}")
            self.chk_space_after.toggled.connect(self.save_global_settings)

        self.chk_space.toggled.connect(self.save_global_settings)
        print(f"[DBG_INIT] var=chk_space | exists=True | initial={self.chk_space.isChecked()}")

        self.chk_short.toggled.connect(self.save_global_settings)

        # Отложенный таймер:
        self.inp_from_start.textEdited.connect(self._trigger_delayed_save)
        self.inp_from_end.textEdited.connect(self._trigger_delayed_save)

        self.inputs["nominative"].editingFinished.connect(self.force_direct_save_to_json)

        # ДОБАВИТЬ:
        self.inp_alias.editingFinished.connect(self.force_direct_save_to_json)

        # ДОБАВИТЬ:
        self.slider_font_size.valueChanged.connect(self.handle_font_size_slider_change)

        # ДОБАВИТЬ:
        self.btn_toggle_bold.toggled.connect(self.handle_bold_toggle)

        # Слайдеры ширины и прозрачности
        self.slider_width.valueChanged.connect(self.handle_width_slider_change)
        self.slider_opacity.valueChanged.connect(self.handle_opacity_slider_change)

        # ДОБАВИТЬ:
        self.slider_menu_width.valueChanged.connect(self.handle_menu_width_slider_change)

        # Ручной колор-пикер фразы и сброс
        self.btn_phrase_color_picker.clicked.connect(self.trigger_phrase_color_picker)

        self.chk_custom_color.toggled.connect(self.handle_custom_color_toggle)

        # ДОБАВИТЬ:
        self.combo_font_family.currentTextChanged.connect(self.save_global_settings)

        # Подключение защиты от других пользователей
        if hasattr(self, 'chk_lock_file'):
            self.chk_lock_file.toggled.connect(self.toggle_file_security_lock)

        # Кнопка восстановления из бэкапа
        if hasattr(self, 'btn_restore_backup'):
            self.btn_restore_backup.clicked.connect(self.trigger_restore_from_backup)

        # Event filter на все поля падежей — ОДИН РАЗ
        for key, input_field in self.inputs.items():
            input_field.installEventFilter(self)

    def handle_decline_click(self):
        """Обработчик клика по кнопке 'Склонять'"""
        self.trigger_manual_decline()

    def handle_pin_checkbox_toggled(self, checked):
        """Закрепление текущего просматриваемого словаря"""
        if not hasattr(self, 'storage') or not self.storage:
            return
        current_cfg = self.storage.load_default_settings() or {}
        current_cfg["is_dict_pinned"] = checked
        current_view_id = int(current_cfg.get("current_dict_id", 1))
        if checked:
            current_cfg["pinned_dict_id"] = current_view_id
            current_cfg["current_dict_id"] = current_view_id
        else:
            current_cfg["pinned_dict_id"] = 1
        self.storage.save_default_settings(current_cfg)
        if hasattr(self, 'update_dict_selector_styles'):
            self.update_dict_selector_styles()
        if self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass

    def trigger_text_color_picker_dialog(self):
        current_cfg = self.storage.load_default_settings() or {}
        current_hex = current_cfg.get("default_btn_text_color", "#FFFFFF")
        color = QColorDialog.getColor(QColor(current_hex), self, "Выберите цвет текста кнопок")
        if color.isValid():
            hex_color = color.name().upper()
            current_cfg["default_btn_text_color"] = hex_color
            self.storage.save_default_settings(current_cfg)
            self.btn_text_color_picker.setStyleSheet(
                f"background-color:{hex_color}; border:1px solid #FFFFFF; border-radius:4px;"
            )
            if self.on_save_callback:
                try:
                    self.on_save_callback()
                except Exception:
                    pass

    def trigger_bg_color_picker_dialog(self):
        current_cfg = self.storage.load_default_settings() or {}
        current_hex = current_cfg.get("default_btn_bg_color", "#242424")
        color = QColorDialog.getColor(QColor(current_hex), self, "Выберите цвет фона кнопок")
        if color.isValid():
            hex_color = color.name().upper()
            current_cfg["default_btn_bg_color"] = hex_color
            self.storage.save_default_settings(current_cfg)
            self.btn_bg_color_picker.setStyleSheet(
                f"background-color:{hex_color}; border:1px solid #FFFFFF; border-radius:4px;"
            )
            if self.on_save_callback:
                try:
                    self.on_save_callback()
                except Exception:
                    pass

    # ── Event Filter для полей падежей ──

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.FocusOut:
            for key, input_field in self.inputs.items():
                if obj == input_field:
                    self.force_direct_save_to_json()
                    break
        return super().eventFilter(obj, event) if hasattr(super(), 'eventFilter') else False

    # ── Чекбокс в списке слов ──
    def handle_word_check_changed(self, item):
        if not item or getattr(self, '_is_loading_fields', False):
            return
        # Используем UserRole данные вместо видимого текста
        target_text = (item.data(Qt.ItemDataRole.UserRole) or item.text()).strip()
        target_dict = self.get_current_dict_id()
        is_checked = item.checkState() == Qt.CheckState.Checked
        words = self.storage.load_phrases()
        for w in words:
            if (int(w.get("dict_id", 1)) == target_dict
                and w.get("nominative", "").strip().lower() == target_text.lower()):

                w["is_active"] = is_checked
                self.storage.save_phrases(words)
                break
        if self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass

    # ── Переключение вкладок словарей 1-8 ──

    def handle_dict_tab_changed(self, dict_id):
        cfg = self.storage.load_default_settings() or {}
        cfg["current_dict_id"] = int(dict_id)
        self.storage.save_default_settings(cfg)
        for inp in self.inputs.values():
            inp.blockSignals(True)
            inp.clear()
            inp.blockSignals(False)
        self.current_editing_base_name = ""
        self._awaiting_new_word = False

        # # ═══════ КРИТИЧЕСКИ ВАЖНО: Сброс галочки "Кнопка:" при смене словаря ═══════
        # if hasattr(self, 'chk_custom_color'):
        #     self.chk_custom_color.blockSignals(True)
        #     self.chk_custom_color.setChecked(False)
        #     self.chk_custom_color.setEnabled(False) # Блокируем, так как слово еще не выбрано
        #     self.chk_custom_color.blockSignals(False)
        # if hasattr(self, 'btn_phrase_color_picker'):
        #     self.btn_phrase_color_picker.setStyleSheet(
        #         "background-color:#000000; border: 2px solid #000000; border-radius: 4px;"
        #     )
        #     self.btn_phrase_color_picker.setToolTip("Выберите слово в списке")
        # # ═══════════════════════════════════════════════════════════════════════

        if hasattr(self, 'chk_pin_dict'):
            is_pinned = cfg.get("is_dict_pinned", False)
            pinned_id = int(cfg.get("pinned_dict_id", 1))
            self.chk_pin_dict.blockSignals(True)
            self.chk_pin_dict.setChecked(is_pinned and int(dict_id) == pinned_id)
            self.chk_pin_dict.blockSignals(False)

        self.refresh_list()

        # Явно синхронизируем галочку и пикер, т.к. currentRow мог не измениться (=-1)
        if hasattr(self, 'chk_custom_color'):
            self.sync_custom_color_ui_state(self.list_widget.currentRow())

        if hasattr(self, 'update_fields_availability'):
            self.update_fields_availability()
        if self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass

    # ДОБАВИТЬ В КОНЕЦ КЛАССА:
    def handle_bold_toggle(self, checked):
        current_cfg = self.storage.load_default_settings() or {}
        current_cfg["is_bold"] = checked
        self.storage.save_default_settings(current_cfg)
        if self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass

    def trigger_phrase_color_picker(self):
        """Открывает диалог выбора цвета для конкретной фразы"""
        if not self.chk_custom_color.isChecked():
            return

        item = self.list_widget.currentItem()
        if not item or item.checkState() == Qt.CheckState.Unchecked:
            return

        current_hex = self.selected_color if self.selected_color else "#2C3E50"
        color = QColorDialog.getColor(QColor(current_hex), self, "Выберите ручной цвет фразы")

        if color.isValid():
            hex_color = color.name().upper()
            self.selected_color = hex_color
            self._is_setting_custom_color = True
            self.btn_phrase_color_picker.setToolTip(f"Ручной цвет: {hex_color}")
            self.btn_phrase_color_picker.setStyleSheet(f"background-color:{hex_color}; border: 2px solid #FFFFFF; border-radius: 4px;")

            # Прямая запись в JSON
            cur_item = self.list_widget.currentItem()
            target_text = (cur_item.data(Qt.ItemDataRole.UserRole) or cur_item.text()).strip() if cur_item else ""
            target_dict = self.get_current_dict_id()
            words = self.storage.load_phrases()
            for w in words:
                if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip().lower() == target_text.lower():
                    w["color"] = hex_color
                    w["is_custom_color"] = True
                    self.storage.save_phrases(words)
                    break

            # refresh_list с блокировкой сигналов, чтобы не сбросить currentRow
            self.list_widget.blockSignals(True)
            self.refresh_list()
            for r in range(self.list_widget.count()):
                item_text = self.list_widget.item(r).data(Qt.ItemDataRole.UserRole) or self.list_widget.item(r).text()
                if item_text.strip().lower() == target_text.lower():
                    self.list_widget.setCurrentRow(r)
                    break
            self.list_widget.blockSignals(False)

            self._is_setting_custom_color = False

            if hasattr(self, 'on_save_callback') and self.on_save_callback:
                try:
                    self.on_save_callback()
                except Exception:
                    pass


    def handle_custom_color_toggle(self, is_checked):
        """Обработчик галочки ручного цвета фразы"""
        if getattr(self, '_is_loading_fields', False) or not self.list_widget.currentItem():
            return

        self._is_setting_custom_color = is_checked
        cur_item = self.list_widget.currentItem()
        target_text = (cur_item.data(Qt.ItemDataRole.UserRole) or cur_item.text()).strip()

        # ═══════ Сначала сохраняем флаг в JSON, чтобы UI-функции читали актуальное состояние ═══════
        target_dict = self.get_current_dict_id()
        words = self.storage.load_phrases()
        for w in words:
            if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip().lower() == target_text.lower():
                w["is_custom_color"] = is_checked
                if is_checked:
                    w["color"] = self.selected_color
                self.storage.save_phrases(words)
                break
        # ════════════════════════════════════════════════════════════════════════════════

        # Теперь обновляем UI (пикер уже видит актуальное is_custom_color в JSON)
        if is_checked:
            if not self.selected_color or self.selected_color == "#000000":
                self.selected_color = "#2C3E50"
            self.btn_phrase_color_picker.setStyleSheet(
                f"background-color:{self.selected_color}; border: 2px solid #FFFFFF; border-radius: 4px;"
            )
            self.btn_phrase_color_picker.setToolTip("Выберите ручной цвет")
        else:
            theme_color = self._get_theme_color_for_word(target_text)
            if theme_color:
                self.btn_phrase_color_picker.setStyleSheet(
                    f"background-color:{theme_color}; border: 2px solid #000000; border-radius: 4px;"
                )
                self.btn_phrase_color_picker.setToolTip("Автоматический цвет темы")
            else:
                self.btn_phrase_color_picker.setStyleSheet(
                    "background-color:#000000; border: 2px solid #000000; border-radius: 4px;"
                )
                self.btn_phrase_color_picker.setToolTip("Включите галочку для выбора цвета")

        # Принудительно перерисовываем квадратик в списке
        self.refresh_list()

        # Восстанавливаем выделение, чтобы sync_custom_color_ui_state не сбросила пикер
        for r in range(self.list_widget.count()):
            item_text = self.list_widget.item(r).data(Qt.ItemDataRole.UserRole) or self.list_widget.item(r).text()
            if item_text.strip().lower() == target_text.lower():
                self.list_widget.blockSignals(True)
                self.list_widget.setCurrentRow(r)
                self.list_widget.blockSignals(False)
                break

        # Обновляем оверлей
        if hasattr(self, 'on_save_callback') and self.on_save_callback:
            try:
                self.on_save_callback()
            except Exception:
                pass

    def sync_custom_color_ui_state(self, row):
        """Железная логика: галочка и пикер доступны ТОЛЬКО если row != -1 (выбрано слово)"""
        if not hasattr(self, 'chk_custom_color'):
            return

        if row == -1:
            # Слово не выбрано -> Блокируем и сбрасываем цвет на чёрный
            self.chk_custom_color.blockSignals(True)
            self.chk_custom_color.setChecked(False)
            self.chk_custom_color.setEnabled(False)
            self.chk_custom_color.blockSignals(False)

            self.btn_phrase_color_picker.setEnabled(False)
            self.btn_phrase_color_picker.setStyleSheet(
                "background-color:#000000; border: 2px solid #000000; border-radius: 4px;"
            )
            self.btn_phrase_color_picker.setToolTip("Выберите слово в списке")
        else:
            # Слово выбрано -> Разблокируем. (Конкретное состояние вкл/выкл установит load_selected_word)
            self.chk_custom_color.setEnabled(True)
            self.btn_phrase_color_picker.setEnabled(True)
