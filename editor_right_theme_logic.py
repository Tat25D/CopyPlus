# Путь: editor_right_theme_logic.py
import os
import json
from PyQt6.QtWidgets import QFileDialog, QColorDialog
from PyQt6.QtGui import QColor

class EditorRightThemeLogic:
    def trigger_theme_update(self):
        theme = self.combo_theme.currentText()
        if hasattr(self, 'rebuild_palette_by_theme_name'):
            self.rebuild_palette_by_theme_name(theme, is_refresh_action=True)
        if hasattr(self, 'on_save_callback') and self.on_save_callback:
            try: self.on_save_callback()
            except Exception: pass

    def trigger_gradient_random_toggle(self):
        if hasattr(self, 'settings'):
            self.settings["gradient_random"] = self.chk_gradient_random.isChecked()
            if hasattr(self, 'storage'): self.storage.save_default_settings(self.settings)
            if self.combo_theme.currentText() == "Оттенки":
                if hasattr(self, 'rebuild_palette_by_theme_name'): self.rebuild_palette_by_theme_name("Оттенки")
            if hasattr(self, 'on_save_callback') and self.on_save_callback:
                try: self.on_save_callback()
                except Exception: pass

    def unified_save_action(self):
        self.trigger_json_export()

    def unified_open_action(self):
        from PyQt6.QtWidgets import QMessageBox
        file_path, _ = QFileDialog.getOpenFileName(self, "Открыть палитру", "", "JSON Files (*.json)")
        if file_path:
            # Криптографическая проверка
            is_valid, result = self.storage.verify_json_file(file_path)
            if not is_valid:
                QMessageBox.critical(self, "Ошибка безопасности палитры", str(result))
                return
            colors = result
            if not isinstance(colors, list) or len(colors) == 0:
                QMessageBox.warning(self, "Ошибка формата", "Файл не содержит списка цветов."); return
            import re
            hex_pattern = re.compile(r"^#?([0-9a-fA-F]{6})$")
            for i, c in enumerate(colors):
                if not isinstance(c, str): QMessageBox.warning(self, "Ошибка формата", f"Цвет {i+1} не текст."); return
                c = c[:1500]
                if not hex_pattern.match(c.strip()): QMessageBox.warning(self, "Ошибка формата", f"Цвет {i+1} не #RRGGBB."); return
                colors[i] = c.strip()
            while len(colors) < 48: colors.append(colors[-1] if colors else "#2C3E50")
            self.dark_palette = colors[:48]
            self.settings["current_theme_palette"] = self.dark_palette
            self.storage.save_default_settings(self.settings)
            if hasattr(self, 'generate_palette_ui_buttons'): self.generate_palette_ui_buttons(self.picker_grid)
            if hasattr(self, 'on_save_callback') and self.on_save_callback:
                try: self.on_save_callback()
                except Exception: pass

    def toggle_gradient_ui(self, theme_name):
        self.gradient_widget.hide(); self.random_widget.hide(); self.theme_settings_container.hide()
        if theme_name == "Оттенки":
            self.gradient_widget.show(); self.theme_settings_container.show()
            if hasattr(self, 'trigger_apply_gradient_click'): self.trigger_apply_gradient_click()
        elif theme_name == "Случайная":
            self.random_widget.show(); self.theme_settings_container.show()
        if hasattr(self, 'settings'): self.settings["current_theme"] = theme_name
        if hasattr(self, 'storage'): self.storage.save_default_settings(self.settings)
        if hasattr(self, 'rebuild_palette_by_theme_name'): self.rebuild_palette_by_theme_name(theme_name, is_refresh_action=False)
        self.update()
        if hasattr(self, 'on_save_callback') and self.on_save_callback:
            try: self.on_save_callback()
            except Exception: pass

    def pick_grayscale(self, target):
        from PyQt6.QtWidgets import QColorDialog
        from PyQt6.QtGui import QColor
        settings = self.storage.load_default_settings() or {}
        initial = settings.get(f"random_{target}_bound", "#808080")
        color = QColorDialog.getColor(QColor(initial), self)
        if color.isValid():
            gray = (color.red() + color.green() + color.blue()) // 3
            hex_c = f"#{gray:02X}{gray:02X}{gray:02X}"
            settings[f"random_{target}_bound"] = hex_c
            self.storage.save_default_settings(settings)
            btn = self.btn_random_dark if target == "dark" else self.btn_random_light
            btn.setStyleSheet(f"background-color: {hex_c}; border: 1px solid #FFF; border-radius: 4px;")
