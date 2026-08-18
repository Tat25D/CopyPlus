import win32gui
import win32clipboard
import win32api
import win32con
import time

class OverlayWin32Helper:
    def paste_text_caps_safe(self, text, word_data, skip_trailing_space=False):
        self.hide_overlay()
        # final_text = self.formatter.apply(text)
        final_text = text  # Форматирование УЖЕ применено в overlay_context_menu_manager.py
        cfg = self.storage.load_default_settings() or {}

        space_before_state = cfg.get("is_space", False)
        space_after_state = cfg.get("is_space_after", True)

        # Отпускаем ВСЕ модификаторы
        modifier_scan_codes = [0x10, 0x11, 0x12]
        for vk in modifier_scan_codes:
            win32api.keybd_event(vk, 0, win32con.KEYEVENTF_KEYUP, 0)

        # Копируем в буфер обмена ЧИСТЫЙ текст (без пробелов)
        for _ in range(5):
            try:
                win32clipboard.OpenClipboard()
                win32clipboard.EmptyClipboard()
                win32clipboard.SetClipboardText(final_text, win32clipboard.CF_UNICODETEXT)
                win32clipboard.CloseClipboard()
                break
            except:
                time.sleep(0.01)

        time.sleep(0.15)

        # 1. Пробел "ПЕРЕД": физическое нажатие до вставки
        if space_before_state:
            win32api.keybd_event(0x20, 0, 0, 0)                  # Space down
            win32api.keybd_event(0x20, 0, win32con.KEYEVENTF_KEYUP, 0) # Space up
            time.sleep(0.05)

        # 2. Вставка текста (Ctrl+V)
        win32api.keybd_event(0x11, 0, 0, 0) # Ctrl down
        win32api.keybd_event(0x56, 0, 0, 0) # V down
        win32api.keybd_event(0x56, 0, win32con.KEYEVENTF_KEYUP, 0) # V up
        win32api.keybd_event(0x11, 0, win32con.KEYEVENTF_KEYUP, 0) # Ctrl up

        # 3. Пробел "ПОСЛЕ": физическое нажатие после вставки
        if space_after_state and not skip_trailing_space:
            time.sleep(0.05)
            win32api.keybd_event(0x20, 0, 0, 0)                  # Space down
            win32api.keybd_event(0x20, 0, win32con.KEYEVENTF_KEYUP, 0) # Space up
