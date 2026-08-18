from PyQt6.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QButtonGroup, QPushButton, QCheckBox, QListWidget, QSizePolicy, QWidget
from PyQt6.QtGui import QPixmap
from icons import get_icon, ICON_PLUS, ICON_MINUS, ICON_CLOSE, ICON_SAVE, ICON_MOVE_TOP, ICON_MOVE_UP, ICON_MOVE_DOWN, ICON_MOVE_BOTTOM, ICON_LOCK


class EditorLeftUILogic:
    def create_left_panel_layout(self):
        """Сборка левой панели управления словарями и списками фраз"""
        left_layout = QVBoxLayout()
        left_layout.setSpacing(5)  # Отступы между блоками слева

        # === Блок выбора словаря 1-8 + Закрепить ===
        # Оборачиваем в QWidget, чтобы строка гарантированно растянулась на 100% ширины списка
        dict_select_widget = QWidget()
        dict_select_widget.setStyleSheet("background: transparent; border: none;")
        dict_select_layout = QHBoxLayout(dict_select_widget)
        dict_select_layout.setContentsMargins(0, 0, 0, 0)
        dict_select_layout.setSpacing(5)

        self.selector_btn_group = QButtonGroup(self)
        self.selector_btn_group.setExclusive(True)
        for i in range(1, 10):
            btn = QPushButton(str(i))
            btn.setFixedHeight(30)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            btn.setCheckable(True)
            btn.setStyleSheet("QPushButton{ padding: 0px; font-size: 12px; border-radius: 4px;} QPushButton:checked{ background-color:#7C3AED; color: white;}")
            self.selector_btn_group.addButton(btn, i)
            dict_select_layout.addWidget(btn)

        dict_select_layout.addSpacing(10)

        # Иконка замка вместо текста "Закрепить"
        self.chk_pin_dict = QPushButton()
        self.chk_pin_dict.setIcon(get_icon(ICON_LOCK, 18))
        self.chk_pin_dict.setCheckable(True)
        self.chk_pin_dict.setFixedHeight(30)
        self.chk_pin_dict.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.chk_pin_dict.setToolTip("Закрепить словарь")
        self.chk_pin_dict.setStyleSheet("""
            QPushButton {
                background-color: #242424;
                border: 1px solid #3E3E3E;
                border-radius: 4px;
            }
            QPushButton:hover {
                border: 1px solid #7C3AED;
            }
            QPushButton:checked {
                background-color: #7C3AED;
                border: 1px solid #7C3AED;
            }
        """)
        dict_select_layout.addWidget(self.chk_pin_dict)

        # ВАЖНО: добавляем сам виджет, а не лейаут!
        left_layout.addWidget(dict_select_widget)

        # === Блок сортировки фраз (Стрелки вверх/вниз) ===
        sort_layout = QHBoxLayout()
        sort_layout.setSpacing(4)
        sort_layout.setContentsMargins(0, 0, 0, 0) # Убраны пустые места сверху и снизу

        self.btn_move_top = QPushButton()
        self.btn_move_top.setIcon(get_icon(ICON_MOVE_TOP, 16))
        self.btn_move_top.setFixedHeight(26)
        self.btn_move_top.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.btn_move_top.setToolTip("Вверх (в начало списка)")
        sort_layout.addWidget(self.btn_move_top)

        self.btn_move_up = QPushButton()
        self.btn_move_up.setIcon(get_icon(ICON_MOVE_UP, 16))
        self.btn_move_up.setFixedHeight(26)
        self.btn_move_up.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.btn_move_up.setToolTip("Выше (на 1 позицию)")
        sort_layout.addWidget(self.btn_move_up)

        self.btn_move_down = QPushButton()
        self.btn_move_down.setIcon(get_icon(ICON_MOVE_DOWN, 16))
        self.btn_move_down.setFixedHeight(26)
        self.btn_move_down.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.btn_move_down.setToolTip("Ниже (на 1 позицию)")
        sort_layout.addWidget(self.btn_move_down)

        self.btn_move_bottom = QPushButton()
        self.btn_move_bottom.setIcon(get_icon(ICON_MOVE_BOTTOM, 16))
        self.btn_move_bottom.setFixedHeight(26)
        self.btn_move_bottom.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.btn_move_bottom.setToolTip("Вниз (в конец списка)")
        sort_layout.addWidget(self.btn_move_bottom)

        left_layout.addLayout(sort_layout)

        # === Список фраз ===
        self.list_widget = QListWidget()
        left_layout.addWidget(self.list_widget)

        # === БЛОК 1: Одна строка из 4 кнопок-иконок (+, -, ×, 💾) ===
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(6)
        # Кнопка "+" (Добавить)
        self.add_btn = QPushButton()
        self.add_btn.setIcon(get_icon(ICON_PLUS, 18))
        self.add_btn.setFixedHeight(30)
        self.add_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.add_btn.setToolTip("Добавить")
        actions_layout.addWidget(self.add_btn)

        # Кнопка "-" (Удалить)
        self.del_btn = QPushButton()
        self.del_btn.setIcon(get_icon(ICON_MINUS, 18))
        self.del_btn.setFixedHeight(30)
        self.del_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.del_btn.setToolTip("Удалить")
        actions_layout.addWidget(self.del_btn)

        # Кнопка "×" (Очистить текущий словарь)
        self.reset_db_btn = QPushButton()
        self.reset_db_btn.setIcon(get_icon(ICON_CLOSE, 18))
        self.reset_db_btn.setFixedHeight(30)
        self.reset_db_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.reset_db_btn.setToolTip("Очистить текущий словарь")
        actions_layout.addWidget(self.reset_db_btn)

        # Кнопка "💾" (Экспорт txt) (Сохранить исходный как словарь)
        self.export_btn = QPushButton()
        self.export_btn.setIcon(get_icon(ICON_SAVE, 18))
        self.export_btn.setFixedHeight(30)
        self.export_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.export_btn.setToolTip("Сохранить текущий словарь")
        actions_layout.addWidget(self.export_btn)
        left_layout.addLayout(actions_layout)

        # === БЛОК 2: Две кнопки "Сохранить как..." и "Загрузить из..." ===
        bottom_actions_layout = QHBoxLayout()
        bottom_actions_layout.setSpacing(5)
        self.save_as_txt_btn = QPushButton("Сохранить как...")
        self.save_as_txt_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bottom_actions_layout.addWidget(self.save_as_txt_btn)

        self.load_from_btn = QPushButton("Загрузить из...")
        self.load_from_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        bottom_actions_layout.addWidget(self.load_from_btn)
        left_layout.addLayout(bottom_actions_layout)

        return left_layout
