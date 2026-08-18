# Путь: editor_backup_logic.py
import os
import json
import shutil
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QMessageBox, QButtonGroup, QWidget, QComboBox)

class EditorBackupLogic:
    def trigger_restore_from_backup(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(base_dir, "data")
        phrases_bak = os.path.join(data_dir, "phrases.json.bak")
        settings_bak = os.path.join(data_dir, "settings.json.bak")

        has_phrases = os.path.exists(phrases_bak)
        has_settings = os.path.exists(settings_bak)

        # Если нет вообще никаких бэкапов - предлагаем создать
        if not has_phrases and not has_settings:
            reply = QMessageBox.question(
                self, "Резервные копии отсутствуют",
                "Файлы .bak еще не созданы.\nХотите принудительно создать резервную копию текущего состояния?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.storage._create_backup_if_needed(self.storage.filename)
                self.storage._create_backup_if_needed(os.path.join(data_dir, "settings.json"))

                if os.path.exists(phrases_bak) or os.path.exists(settings_bak):
                    QMessageBox.information(self, "Успех", "Резервные копии созданы!\nНажмите кнопку восстановления еще раз.")
                else:
                    QMessageBox.critical(self, "Ошибка", "Не удалось создать файлы .bak.")
            return

        # ==========================================
        # СОЗДАЕМ УМНОЕ ОКНО ВОССТАНОВЛЕНИЯ
        # ==========================================
        dlg = QDialog(self)
        dlg.setWindowTitle("Мастер восстановления")
        dlg.setFixedSize(400, 230)
        dlg.setStyleSheet("""
            QDialog { background-color: #1E1E2E; color: #E2E8F0; }
            QLabel { color: #A78BFA; font-size: 12px; background: transparent; border: none; }
            QComboBox {
                background-color: #242424; color: #E2E8F0; border: 1px solid #3E3E3E;
                border-radius: 4px; padding: 5px; font-size: 13px;
            }
            QComboBox::drop-down { border: none; }
            QComboBox QAbstractItemView { background-color: #242424; selection-background-color: #7C3AED; color: white; }
            QPushButton {
                background-color: #242424; color: #E2E8F0; border: 1px solid #3E3E3E;
                border-radius: 4px; padding: 5px; font-weight: bold; font-size: 13px;
            }
            QPushButton:hover { border: 1px solid #7C3AED; }
            QPushButton:checked { background-color: #7C3AED; color: white; border: 1px solid #7C3AED; }
            QPushButton:disabled { color: #555555; border: 1px solid #2D2D2D; }
        """)

        layout = QVBoxLayout(dlg)
        layout.setSpacing(15)

        # 1. ВЫБОР ЧТО ВОССТАНАВЛИВАТЬ (Комбобокс)
        layout.addWidget(QLabel("Что восстанавливаем:"))
        combo = QComboBox()

        if has_settings and has_phrases:
            combo.addItems(["Настройки и словари", "Только словари", "Только настройки"])
        elif has_phrases:
            combo.addItems(["Только словари"])
        elif has_settings:
            combo.addItems(["Только настройки"])

        layout.addWidget(combo)

        # 2. ВЫБОР КОНКРЕТНЫХ СЛОВАРЕЙ (1-9) + КНОПКА "ВСЕ"
        dict_container = QWidget()
        dict_container.setStyleSheet("background: transparent;")
        dict_layout = QHBoxLayout(dict_container)
        dict_layout.setContentsMargins(0, 0, 0, 0)
        dict_layout.setSpacing(5)

        layout.addWidget(QLabel("Словари (отметьте нужные):"))
        layout.addWidget(dict_container)

        btn_group = QButtonGroup(dlg)
        btn_group.setExclusive(False)

        # --- КНОПКА "ВСЕ" ---
        btn_select_all = QPushButton("Все")
        btn_select_all.setFixedHeight(30)
        dict_layout.addWidget(btn_select_all)
        # ---------------------

        for i in range(1, 10):
            btn = QPushButton(str(i))
            btn.setCheckable(True)
            btn.setChecked(False)
            btn.setFixedHeight(30)
            btn_group.addButton(btn, i)
            dict_layout.addWidget(btn)

        # --- ЛОГИКА КНОПКИ "ВСЕ" ---
        def toggle_select_all():
            # Проверяем текущее состояние
            all_checked = all(b.isChecked() for b in btn_group.buttons())
            new_state = not all_checked

            # Временно блокируем сигналы у кнопок словарей,
            # чтобы QButtonGroup не сбила логические состояния
            for b in btn_group.buttons():
                b.blockSignals(True)
                b.setChecked(new_state)
                b.blockSignals(False)

        btn_select_all.clicked.connect(toggle_select_all)
        # --------------------------------

        # --- БЛОКИРОВКА ПРИ ВЫБОРЕ "ТОЛЬКО НАСТРОЙКИ" ---
        def update_dict_ui(text):
            is_dict_mode = "словари" in text.lower()
            for b in btn_group.buttons():
                b.setEnabled(is_dict_mode)
            btn_select_all.setEnabled(is_dict_mode) # Блокируем кнопку "Все" вместе с цифрами

        combo.currentTextChanged.connect(update_dict_ui)
        update_dict_ui(combo.currentText())
        # ------------------------------------------------

        # 3. КНОПКИ ДЕЙСТВИЙ
        action_layout = QHBoxLayout()
        btn_restore = QPushButton("Восстановить")
        btn_restore.setStyleSheet("""
            QPushButton { background-color: #7C3AED; color: white; border: none; border-radius: 4px; padding: 8px; font-weight: bold; }
            QPushButton:hover { background-color: #9D6AFF; }
        """)
        btn_cancel = QPushButton("Отмена")
        action_layout.addStretch()
        action_layout.addWidget(btn_restore)
        action_layout.addWidget(btn_cancel)
        layout.addLayout(action_layout)

        btn_cancel.clicked.connect(dlg.reject)
        btn_restore.clicked.connect(dlg.accept)
        # ==========================================

        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        choice = combo.currentText()
        restored_parts = []

        try:
            # --- ВОССТАНОВЛЕНИЕ НАСТРОЕК ---
            if "настройки" in choice.lower():
                if not has_settings:
                    raise Exception("Файл settings.json.bak внезапно исчез!")
                shutil.copy2(settings_bak, os.path.join(data_dir, "settings.json"))
                self.storage._settings_cache_loaded = False
                self.storage.invalidate_settings_cache()
                restored_parts.append("Настройки")

            # --- ВОССТАНОВЛЕНИЕ СЛОВАРЕЙ ---
            if "словари" in choice.lower():
                if not has_phrases:
                    raise Exception("Файл phrases.json.bak внезапно исчез!")

                # Используем встроенный метод checkedButtons() - он гарантированно возвращает только реально нажатые кнопки
                selected_ids = {btn_group.id(b) for b in btn_group.buttons() if b.isChecked()}
                if not selected_ids:
                    QMessageBox.warning(self, "Ничего не выбрано", "Вы выбрали восстановление словарей, но не отметили ни одного номера (1-9).")
                    return

                with open(phrases_bak, 'r', encoding='utf-8') as f:
                    bak_data = json.load(f)

                current_words = self.storage.load_phrases()
                filtered_current = [w for w in current_words if int(w.get("dict_id", 1)) not in selected_ids]
                words_to_restore = [w for w in bak_data if int(w.get("dict_id", 1)) in selected_ids]

                final_words = filtered_current + words_to_restore
                self.storage.save_phrases(final_words)
                self.storage._all_phrases_cache = None
                restored_parts.append(f"Словари ({', '.join(map(str, sorted(selected_ids)))})")

            if restored_parts:
                QMessageBox.information(self, "Успех", f"Успешно восстановлено: {', '.join(restored_parts)}.\nИнтерфейс будет перезагружен.")
                self.load_initial_ui_state()
                self.refresh_list()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка восстановления", f"Произошла ошибка:\n{e}")
