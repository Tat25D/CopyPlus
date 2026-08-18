from PyQt6.QtCore import Qt

class DictionaryBackendLogic:
    def get_current_dict_id(self):
        """Возвращает ID словаря, открытого в данный момент в редакторе"""
        try:
            cfg = self.storage.load_default_settings() or {}
            return int(cfg.get("current_dict_id", 1))
        except Exception:
            return 1

    # ── Утилиты для поля order ──

    def _get_dict_words(self, words, target_dict):
        return [(i, w) for i, w in enumerate(words)
                if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip()]

    def _ensure_order_all(self, words):
        """Присваивает order по индексу словам, у которых его нет (миграция старых данных)"""
        for i, w in enumerate(words):
            if "order" not in w:
                w["order"] = i

    def _normalize_orders(self, words, target_dict):
        """Перенумеровывает order для всех слов словаря: 1, 2, 3... по их текущей позиции в массиве"""
        order = 1
        for i, w in enumerate(words):
            if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip():
                w["order"] = order
                order += 1

    def _get_max_order(self, words, target_dict):
        max_o = 0
        for w in words:
            if int(w.get("dict_id", 1)) == target_dict and w.get("nominative", "").strip():
                max_o = max(max_o, int(w.get("order", 0)))
        return max_o

    # ───────────────────────────

    def update_dict_selector_styles(self):
        """Подсвечивает закрепленный словарь тёмно-фиолетовым цветом"""
        if not hasattr(self, 'selector_btn_group') or not self.selector_btn_group:
            return
        cfg = self.storage.load_default_settings() or {}
        is_pinned = cfg.get("is_dict_pinned", False)
        pinned_id = int(cfg.get("pinned_dict_id", 1))
        base_style = (
            "QPushButton { padding:0px; font-size:12px; border-radius:4px;"
            " background-color:#242424; color:#E2E8F0; border:1px solid #3E3E3E; }"
            "QPushButton:checked { background-color:#7C3AED; color:white; border:1px solid #7C3AED; }"
            "QPushButton:hover { border:1px solid #7C3AED; }"
        )
        pinned_style = (
            "QPushButton { padding:0px; font-size:12px; border-radius:4px;"
            " background-color:#4C1D95; color:#E2E8F0; border:1px solid #7C3AED; }"
            "QPushButton:checked { background-color:#7C3AED; color:white; border:1px solid #7C3AED; }"
            "QPushButton:hover { background-color:#5B21B6; }"
        )
        for btn in self.selector_btn_group.buttons():
            btn_id = self.selector_btn_group.id(btn)
            btn.setStyleSheet(pinned_style if (is_pinned and btn_id == pinned_id) else base_style)

    def load_selected_word(self, item):
        """Загружает данные выбранной фразы из JSON в поля ввода формы"""
        if not item or getattr(self, '_is_loading_fields', False):
            return

        target_text = (item.data(Qt.ItemDataRole.UserRole) or item.text()).strip()
        target_dict = self.get_current_dict_id()
        words = self.storage.load_phrases()
        widgets_to_block = [self.chk_space, self.chk_caps, self.chk_short,
                            self.inp_from_start, self.inp_from_end, self.rad_word,
                            self.inp_alias]

        self._is_loading_fields = True
        try:
            for w in words:
                if (int(w.get("dict_id", 1)) == target_dict
                    and w.get("nominative", "").strip().lower() == target_text.lower()):

                    # Блокируем ВСЕ сигналы
                    for inp in self.inputs.values():
                        inp.blockSignals(True)
                    self.chk_lowercase.blockSignals(True)
                    self.chk_caps.blockSignals(True)
                    self.chk_space.blockSignals(True)

                    # ДОЛЖНО БЫТЬ (вариант 1 — просто убрать условие):
                    for widget in (self.chk_short, self.inp_from_start,
                                self.inp_from_end, self.rad_word, self.rad_phrase):
                        if widget:
                            widget.blockSignals(True)

                    # ИЛИ (вариант 2 — корректная проверка по имени атрибута):
                    # widget_names = ['chk_short', 'inp_from_start', 'inp_from_end', 'rad_word', 'rad_phrase']
                    # for name in widget_names:
                    #     widget = getattr(self, name, None)
                    #     if widget:
                    #         widget.blockSignals(True)

                    # Загружаем данные
                    is_caps = w.get("is_caps", False)
                    self.chk_caps.setChecked(is_caps)
                    if hasattr(self, 'chk_lowercase'):
                        self.chk_lowercase.setChecked(w.get("is_lowercase", False))
                    if hasattr(self, 'chk_first_capital'):
                        self.chk_first_capital.setChecked(w.get("is_first_capital", False))
                    self.inputs["nominative"].setText(w.get("nominative", ""))
                    for key in self.inputs:
                        if key != "nominative":
                            self.inputs[key].setText(w.get(key, ""))

                    caps_style = ("QLineEdit{ text-transform: uppercase;}" if is_caps
                                  else "QLineEdit{ text-transform: none;}")
                    for key in self.inputs:
                        self.inputs[key].setStyleSheet(caps_style)

                    # ЗАГРУЗКА ALIAS И ШИРИНЫ МЕНЮ
                    if hasattr(self, 'inp_alias'):
                        self.inp_alias.setText(w.get("alias", ""))
                    if hasattr(self, 'inp_menu_width'):
                        self.inp_menu_width.setText(str(w.get("menu_width", "350")))
                    is_phrase = w.get("is_phrase", False)
                    if hasattr(self, 'rad_phrase'):
                        self.rad_phrase.setChecked(is_phrase)
                    if hasattr(self, 'rad_word'):
                        self.rad_word.setChecked(not is_phrase)

                    # Применяем фильтр first_capital / lowercase к загруженным текстам
                    if hasattr(self, 'chk_first_capital') and self.chk_first_capital.isChecked():
                        for inp in self.inputs.values():
                            t = inp.text().strip()
                            if t:
                                inp.setText(t[0].upper() + t[1:])
                    elif hasattr(self, 'chk_lowercase') and self.chk_lowercase.isChecked():
                        for inp in self.inputs.values():
                            t = inp.text().strip()
                            if t:
                                inp.setText(t[0].lower() + t[1:])

                    self.current_editing_base_name = w.get("nominative", "")

                    # ========================================================
                    # ЛОГИКА КОЛОР-ПИКЕРА "КНОПКА"
                    # ========================================================
                    is_custom = w.get("is_custom_color", False)
                    self._is_setting_custom_color = is_custom
                    raw_color_from_json = w.get("color", "#2C3E50")

                    if hasattr(self, 'chk_custom_color'):
                        self.chk_custom_color.blockSignals(True)
                        self.chk_custom_color.setChecked(is_custom)
                        self.chk_custom_color.setEnabled(True)
                        self.chk_custom_color.blockSignals(False)

                    if hasattr(self, 'btn_phrase_color_picker'):
                        self.btn_phrase_color_picker.setEnabled(True)
                        if is_custom:
                            # Берём цвет строго из JSON, а не из self.selected_color
                            c_hex = raw_color_from_json.rstrip()
                            self.btn_phrase_color_picker.setToolTip(f"Ручной цвет: {c_hex}")
                            self.btn_phrase_color_picker.setStyleSheet(f"""
                                QPushButton {{ background-color: {c_hex}; border: 2px solid #FFFFFF; border-radius: 4px; }}
                                QPushButton:hover {{ border: 2px solid #E0E0E0; }}
                            """)
                        else:
                            theme_color = self._get_theme_color_for_word(w.get("nominative", ""))
                            if theme_color:
                                self.btn_phrase_color_picker.setStyleSheet(f"""
                                    QPushButton {{ background-color: {theme_color}; border: 2px solid #000000; border-radius: 4px; }}
                                """)
                                self.btn_phrase_color_picker.setToolTip("Автоматический цвет темы")
                            else:
                                self.btn_phrase_color_picker.setStyleSheet(
                                    "background-color:#000000; border: 2px solid #000000; border-radius: 4px;"
                                )
                                self.btn_phrase_color_picker.setToolTip("Включите галочку для выбора цвета")
                    # ========================================================

                    # Сбрасываем флаг, чтобы force_direct_save_to_json не перезаписал color
                    self._is_setting_custom_color = False

                    # Разблокируем ВСЕ сигналы
                    for inp in self.inputs.values():
                        inp.blockSignals(False)
                    self.chk_lowercase.blockSignals(False)
                    self.chk_caps.blockSignals(False)
                    self.chk_space.blockSignals(False)

                    # ДОЛЖНО БЫТЬ:
                    for widget in (self.chk_short, self.inp_from_start,
                                self.inp_from_end, self.rad_word, self.rad_phrase):
                        if widget:
                            widget.blockSignals(False)

                    break
        finally:
            self._is_loading_fields = False
            self._awaiting_new_word = False
            if hasattr(self, 'update_fields_availability'):
                self.update_fields_availability()
