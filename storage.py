import json
import os
import random
import sys
import time
import shutil
import hashlib

class StorageService:
    BACKUP_COOLDOWN_SECONDS = 1800

    def __init__(self, filename="data/phrases.json"):
        # ОПРЕДЕЛЯЕМ КОРНЕВУЮ ПАПКУ (РЯДОМ С .EXE ИЛИ РЯДОМ С .PY СКРИПТОМ)
        if getattr(sys, 'frozen', False):
            self.base_dir = os.path.dirname(sys.executable)
        else:
            self.base_dir = os.path.dirname(os.path.abspath(__file__))

        # Формируем абсолютные пути
        self.filename = os.path.join(self.base_dir, filename)
        data_dir = os.path.join(self.base_dir, "data")

        # ГАРАНТИРУЕМ СОЗДАНИЕ ПАПКИ DATA ПРИ ПЕРВОМ ЗАПУСКЕ
        os.makedirs(data_dir, exist_ok=True)

        self.DEFAULT_LEGAL_WORDS = ["Пункт", "Часть", "Статья", "Заявление", "Копия", "Оригинал"]

        # Кэши
        self._settings_cache = None
        self._settings_cache_loaded = False
        self._random_theme_cache = None
        self._random_gray_theme_cache = None
        self._all_phrases_cache = None

        # САМОЛЕЧЕНИЕ ПРИ ПЕРВОМ ЗАПУСКЕ: Если файла фраз нет, создаем пустой
        if not os.path.exists(self.filename):
            self.save_phrases([])

        # САМОЛЕЧЕНИЕ ПРИ ПЕРВОМ ЗАПУСКЕ: Если файла настроек нет, создаем дефолтный
        settings_path = os.path.join(self.base_dir, "data", "settings.json")
        if not os.path.exists(settings_path):
            self.save_default_settings(self.load_default_settings())

        # ГАРАНТИРОВАННЫЙ БЭКАП ПРИ СТАРТЕ
        self._create_backup_if_needed(self.filename)

    # ──────────────────────────────────────────
    # SETTINGS
    # ──────────────────────────────────────────
    def load_default_settings(self):
        if self._settings_cache_loaded:
            return self._settings_cache

        settings_path = os.path.join(self.base_dir, "data", "settings.json")
        default_dict = {
            "load_defaults": True,
            "panel_width": 350,
            "opacity": 45,
            "current_theme": "Obsidian",
            "is_short": True,
            "from_start": "8",
            "from_end": "5",
            "is_phrase": True,
            "is_rounded": True,
            "is_space": False,
            "is_space_after": True,
        }
        if not os.path.exists(settings_path):
            self._settings_cache = default_dict
            self._settings_cache_loaded = True
            return self._settings_cache
        try:
            with open(settings_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            for key, val in default_dict.items():
                if key not in data:
                    data[key] = val
            self._settings_cache = data
        except (json.JSONDecodeError, OSError):
            self._settings_cache = default_dict
        self._settings_cache_loaded = True
        return self._settings_cache

    def save_default_settings(self, settings):
        self._settings_cache = settings
        self._settings_cache_loaded = True
        settings_path = os.path.join(self.base_dir, "data", "settings.json")
        try:
            with open(settings_path, 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=4)
        except OSError:
            pass

    def invalidate_settings_cache(self):
        self._settings_cache_loaded = False

    # ──────────────────────────────────────────
    # PHRASES
    # ──────────────────────────────────────────
    def load_phrases(self, only_active=False):
        if self._all_phrases_cache is not None:
            if only_active:
                return [w for w in self._all_phrases_cache if w.get("is_active", True)]
            return self._all_phrases_cache
        if not os.path.exists(self.filename):
            self._all_phrases_cache = []
            return []
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                self._all_phrases_cache = json.load(f)
        except (json.JSONDecodeError, OSError):
            self._all_phrases_cache = []
        if only_active:
            return [w for w in self._all_phrases_cache if w.get("is_active", True)]
        return self._all_phrases_cache

    def save_phrases(self, phrases):
        self._all_phrases_cache = phrases
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(phrases, f, ensure_ascii=False, indent=4)
        except OSError:
            pass

    # ──────────────────────────────────────────
    # RANDOM THEME
    # ──────────────────────────────────────────
    def load_or_generate_random_theme(self):
        if self._random_theme_cache is not None:
            return self._random_theme_cache
        path = os.path.join(self.base_dir, "data", "random_theme.json")
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    colors = json.load(f)
                if isinstance(colors, list) and len(colors) == 48:
                    self._random_theme_cache = colors
                    return self._random_theme_cache
            except (json.JSONDecodeError, OSError):
                pass
        new_colors = [f"#{random.randint(30, 220):02X}{random.randint(30, 220):02X}{random.randint(30, 220):02X}" for _ in range(48)]
        self._random_theme_cache = new_colors
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(new_colors, f, indent=4)
        except (json.JSONDecodeError, OSError):
            pass
        return self._random_theme_cache

    def load_or_generate_random_gray_theme(self):
        if self._random_gray_theme_cache is not None:
            return self._random_gray_theme_cache
        path = os.path.join(self.base_dir, "data", "random_gray_theme.json")
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    colors = json.load(f)
                if isinstance(colors, list) and len(colors) == 48:
                    self._random_gray_theme_cache = colors
                    return self._random_gray_theme_cache
            except (json.JSONDecodeError, OSError):
                pass
        new_gray_colors = []
        for _ in range(48):
            val = random.randint(40, 210)
            new_gray_colors.append(f"#{val:02X}{val:02X}{val:02X}")
        self._random_gray_theme_cache = new_gray_colors
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(new_gray_colors, f, indent=4)
        except (json.JSONDecodeError, OSError):
            pass
        return self._random_gray_theme_cache

    def get_random_color(self):
        return f"#{random.randint(0, 0xFFFFFF):06X}"

    # ──────────────────────────────────────────
    # SECURITY — Криптографическая защита JSON
    # ──────────────────────────────────────────
    @staticmethod
    def _get_normalized_hash(data):
        """Создает хэш, устойчивый к пробелам и порядку ключей"""
        normalized_str = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(normalized_str.encode('utf-8')).hexdigest()

    @staticmethod
    def save_json_with_hash(filepath, data):
        """Безопасное сохранение: пишет JSON и генерирует устойчивый .sha256"""
        json_str = json.dumps(data, ensure_ascii=False, indent=4)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(json_str)

        hash_str = StorageService._get_normalized_hash(data)
        with open(filepath + ".sha256", 'w', encoding='utf-8') as f:
            f.write(hash_str)

    @staticmethod
    def verify_json_file(filepath):
        """Проверяет целостность JSON (поддерживает старый и новый формат хэша)"""
        hash_file = filepath + ".sha256"
        if not os.path.exists(hash_file):
            return False, "Отсутствует файл цифровой подписи (.sha256).\nФайл мог быть создан или изменен вне программы."

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                json_str = f.read()
            with open(hash_file, 'r', encoding='utf-8') as f:
                expected_hash = f.read().strip()

            parsed_data = json.loads(json_str)

            # 1. Проверяем по НОВОЙ устойчивой схеме
            actual_hash = StorageService._get_normalized_hash(parsed_data)
            if actual_hash == expected_hash:
                return True, parsed_data

            # 2. ФОЛБЭК: Проверяем по СТАРОЙ схеме (сырой текст)
            old_hash = hashlib.sha256(json_str.encode('utf-8')).hexdigest()
            if old_hash == expected_hash:
                with open(hash_file, 'w', encoding='utf-8') as f:
                    f.write(actual_hash)
                return True, parsed_data

            return False, "КРИТИЧЕСКАЯ ОШИБКА: Хэш-сумма не совпадает!\nФайл поврежден или подменен злоумышленником."
        except json.JSONDecodeError:
            return False, "Файл имеет поврежденную структуру JSON."
        except Exception as e:
            return False, f"Ошибка чтения файлов: {e}"

    # ──────────────────────────────────────────
    # BACKUP
    # ──────────────────────────────────────────
    def _create_backup_if_needed(self, target_filepath):
        if not os.path.exists(target_filepath):
            return
        bak_path = target_filepath + ".bak"
        try:
            if not os.path.exists(bak_path):
                shutil.copy2(target_filepath, bak_path)
                return
            bak_mod_time = os.path.getmtime(bak_path)
            current_time = time.time()
            if (current_time - bak_mod_time) > self.BACKUP_COOLDOWN_SECONDS:
                shutil.copy2(target_filepath, bak_path)
        except Exception as e:
            print(f"[BACKUP ERROR] Не удалось создать {bak_path}: {e}")
