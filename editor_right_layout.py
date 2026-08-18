# Путь: editor_right_layout.py
from PyQt6.QtWidgets import (QVBoxLayout, QHBoxLayout, QCheckBox, QLabel, QLineEdit,
QSlider, QRadioButton, QButtonGroup, QPushButton, QSizePolicy,
QGridLayout, QWidget, QComboBox, QMenu)
from PyQt6.QtCore import Qt, QByteArray, QPoint
from PyQt6.QtGui import QPixmap, QIcon, QPainter, QIntValidator
from PyQt6.QtSvg import QSvgRenderer
from icons import get_icon, ICON_OPEN, ICON_SAVE, ICON_HIDE, ICON_CLOSE, ICON_CROSS
from PyQt6.QtCore import QTimer

class UpComboBox(QComboBox):
    """Чистый PyQt список на базе QMenu. НЕ вызывает прыжков окна от Windows!"""
    def showPopup(self):
        if self.count() == 0: return
        menu = QMenu(self)
        menu.setStyleSheet("""
        QMenu { background-color: #242424; color: #E2E8F0; border: 1px solid #3E3E3E; border-radius: 6px; padding: 4px; }
        QMenu::item { padding: 6px 15px; border-radius: 4px; }
        QMenu::item:selected { background-color: #7C3AED; color: white; }
        """)
        for i in range(self.count()):
            action = menu.addAction(self.itemText(i))
            action.triggered.connect(lambda checked, idx=i: self._select_item(idx))
        point = self.mapToGlobal(self.rect().topLeft())
        menu.exec(point)

    def _select_item(self, index):
        self.blockSignals(True)
        self.setCurrentIndex(index)
        self.blockSignals(False)
        self.currentTextChanged.emit(self.itemText(index))


class EditorRightLayoutLogic:
    def create_right_panel_layout(self):
        """Изолированная сборка правой текстовой и цветовой панели редактора словаря"""
        right_layout = QVBoxLayout()
        initial_cfg = self.storage.load_default_settings() or {}
        saved_text_color = initial_cfg.get("default_btn_text_color", "#FFFFFF")
        saved_bg_color = initial_cfg.get("default_btn_bg_color", "#242424")

        # БЛОК 1: Склонять, Скруглить, Прозрачность, Размер шрифта
        action_row_layout = QHBoxLayout()
        action_row_layout.setSpacing(10)

        decline_container = QWidget()
        decline_container.setStyleSheet("background: transparent;")
        decline_layout = QHBoxLayout(decline_container)
        decline_layout.setContentsMargins(0, 0, 0, 0)
        decline_layout.setSpacing(6)

        self.decline_btn = QPushButton("Склонять")
        self.decline_btn.setStyleSheet("""
            QPushButton { background-color: #242424; color: #E2E8F0; border: 1px solid #3E3E3E; border-radius: 6px; font-weight: bold; padding: 6px 12px; }
            QPushButton:hover { background-color: #2D2D2D; border: 1px solid #7C3AED; color: #FFFFFF; }
        """)
        decline_layout.addWidget(self.decline_btn)
        action_row_layout.addWidget(decline_container)
        action_row_layout.addSpacing(20)

        action_row_layout.addWidget(QLabel("Скруглить:"))
        self.chk_rounded = QCheckBox("")
        self.chk_rounded.setChecked(True)
        action_row_layout.addWidget(self.chk_rounded)
        action_row_layout.addStretch(1)

        opacity_lbl = QLabel("Прозрачность:")
        opacity_lbl.setStyleSheet("color: #A3A6A9;")
        action_row_layout.addWidget(opacity_lbl)
        self.slider_opacity = QSlider(Qt.Orientation.Horizontal)
        self.slider_opacity.setRange(0, 100)
        self.slider_opacity.setFixedWidth(120)
        action_row_layout.addWidget(self.slider_opacity)
        self.lbl_opacity_val = QLabel("45%")
        self.lbl_opacity_val.setFixedWidth(40)
        self.lbl_opacity_val.setStyleSheet("color: #A3A6A9;")
        action_row_layout.addWidget(self.lbl_opacity_val)
        action_row_layout.addSpacing(15)

        font_size_lbl = QLabel("Размер шрифта:")
        font_size_lbl.setStyleSheet("color: #A3A6A9;")
        action_row_layout.addWidget(font_size_lbl)
        self.slider_font_size = QSlider(Qt.Orientation.Horizontal)
        self.slider_font_size.setRange(10, 24)
        self.slider_font_size.setFixedWidth(100)
        action_row_layout.addWidget(self.slider_font_size)
        self.lbl_font_size_val = QLabel("13px")
        self.lbl_font_size_val.setFixedWidth(35)
        self.lbl_font_size_val.setStyleSheet("color: #A3A6A9;")
        action_row_layout.addWidget(self.lbl_font_size_val)
        right_layout.addLayout(action_row_layout)

        # БЛОК 2: Краткое имя + Шрифт + Кнопка B
        alias_layout = QHBoxLayout()
        alias_layout.setSpacing(10)
        lbl_alias = QLabel("<< Краткое имя >>:")
        lbl_alias.setStyleSheet("color:#A3A6A9;")
        lbl_alias.setFixedWidth(140)
        alias_layout.addWidget(lbl_alias)
        self.inp_alias = QLineEdit()
        self.inp_alias.setPlaceholderText("Оставьте пустым для обычной работы")
        alias_layout.addWidget(self.inp_alias, stretch=1)
        alias_layout.addStretch()

        alias_layout.addWidget(QLabel("Шрифт:"))
        self.combo_font_family = UpComboBox()
        self.combo_font_family.addItems(["Segoe UI", "Arial", "Verdana", "Tahoma", "Roboto", "Open Sans", "Times New Roman", "Consolas"])
        self.combo_font_family.setFixedWidth(130)
        alias_layout.addWidget(self.combo_font_family)

        self.btn_toggle_bold = QPushButton("B")
        self.btn_toggle_bold.setFixedSize(30, 30)
        self.btn_toggle_bold.setCheckable(True)
        self.btn_toggle_bold.setToolTip("Жирный шрифт в парящем окне")
        self.btn_toggle_bold.setStyleSheet("""
            QPushButton { background-color: #242424; color: #E2E8F0; border: 1px solid #3E3E3E; border-radius: 6px; font-weight: bold; font-size: 14px; }
            QPushButton:hover { border: 1px solid #7C3AED; }
            QPushButton:checked { background-color: #7C3AED; color: white; border: 1px solid #8B5CF6; }
        """)
        alias_layout.addWidget(self.btn_toggle_bold)
        right_layout.addLayout(alias_layout)

        # БЛОК 3: Поля падежей
        grid = QGridLayout()
        grid.setSpacing(8)
        self.inputs = {}
        for i, (key, label) in enumerate(self.cases):
            grid.addWidget(QLabel(label), i, 0)
            self.inputs[key] = QLineEdit()
            grid.addWidget(self.inputs[key], i, 1)
        right_layout.addLayout(grid)

        # БЛОК 4: ааа, Ааа, ААА, ПРОБЕЛ, Текст, Фон
        checkboxes_row = QHBoxLayout()
        from PyQt6.QtWidgets import QFrame
        case_frame = QFrame(); case_frame.setObjectName("caseFrame")
        case_frame.setStyleSheet("#caseFrame { border: 1px solid #3E3E3E; border-radius: 4px; padding: 2px 0px; }")
        case_layout = QHBoxLayout(case_frame); case_layout.setContentsMargins(4, 0, 4, 0); case_layout.setSpacing(0)
        self.chk_lowercase = QCheckBox("ааа"); self.chk_first_capital = QCheckBox("Ааа"); self.chk_caps = QCheckBox("ААА")
        case_layout.addWidget(self.chk_lowercase); case_layout.addWidget(self.chk_first_capital); case_layout.addWidget(self.chk_caps)




        space_frame = QFrame(); space_frame.setObjectName("spaceFrame")
        space_frame.setStyleSheet("#spaceFrame { border: 1px solid #3E3E3E; border-radius: 4px; padding: 2px 0px; }")
        space_layout = QHBoxLayout(space_frame); space_layout.setContentsMargins(4, 0, 4, 0); space_layout.setSpacing(8)

        lbl_space = QLabel("Пробел: ")
        lbl_space.setStyleSheet("color:#A3A6A9; border:none;")
        space_layout.addWidget(lbl_space)

        self.chk_space = QCheckBox("Перед")
        self.chk_space.setStyleSheet("color:#A3A6A9; border:none;")
        space_layout.addWidget(self.chk_space)

        self.chk_space_after = QCheckBox("После")
        self.chk_space_after.setStyleSheet("color:#A3A6A9; border:none;")
        space_layout.addWidget(self.chk_space_after)




        checkboxes_row.addWidget(case_frame); checkboxes_row.addWidget(space_frame); checkboxes_row.addStretch()

        color_frame = QFrame(); color_frame.setObjectName("colorFrame")
        color_frame.setStyleSheet("#colorFrame { border: 1px solid #3E3E3E; border-radius: 4px; padding: 2px 6px; }")
        color_frame.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        color_layout = QHBoxLayout(color_frame); color_layout.setContentsMargins(0, 0, 0, 0); color_layout.setSpacing(0)

        self.lbl_text_color_title = QLabel("Текст:"); self.lbl_text_color_title.setStyleSheet("color:#A3A6A9; border:none;"); color_layout.addWidget(self.lbl_text_color_title)
        self.btn_text_color_picker = QPushButton(); self.btn_text_color_picker.setFixedSize(50, 24)
        self.btn_text_color_picker.setStyleSheet(f"background-color:{saved_text_color}; border: 1px solid #555555; border-radius: 4px;"); color_layout.addWidget(self.btn_text_color_picker)
        color_layout.addSpacing(8)
        self.lbl_bg_color_title = QLabel("Фон:"); self.lbl_bg_color_title.setStyleSheet("color:#A3A6A9; border:none; margin-left:0;"); color_layout.addWidget(self.lbl_bg_color_title)
        self.btn_bg_color_picker = QPushButton(); self.btn_bg_color_picker.setFixedSize(50, 24)
        self.btn_bg_color_picker.setStyleSheet(f"background-color:{saved_bg_color}; border: 1px solid #555555; border-radius: 4px;"); color_layout.addWidget(self.btn_bg_color_picker)
        color_layout.addSpacing(8)
        color_layout.addWidget(QLabel("Кнопка:"))
        self.chk_custom_color = QCheckBox(); self.chk_custom_color.setToolTip("Использовать ручной цвет вместо цвета темы"); self.chk_custom_color.setEnabled(False); color_layout.addWidget(self.chk_custom_color)
        color_layout.addSpacing(4)
        self.btn_phrase_color_picker = QPushButton(); self.btn_phrase_color_picker.setFixedSize(50, 24); self.btn_phrase_color_picker.setToolTip("Выберите слово в списке")
        self.btn_phrase_color_picker.setStyleSheet("background-color:#000000; border: 2px solid #000000; border-radius: 4px;"); color_layout.addWidget(self.btn_phrase_color_picker)
        checkboxes_row.addWidget(color_frame)
        right_layout.addLayout(checkboxes_row)

        # БЛОК 5: Кратко / С начала / С конца / Слово-Фраза
        new_params_row = QHBoxLayout(); new_params_row.setContentsMargins(0, 0, 0, 0); new_params_row.setSpacing(0)
        short_frame = QFrame(); short_frame.setObjectName("shortFrame")
        short_frame.setStyleSheet("#shortFrame { border: 1px solid #3E3E3E; border-radius: 4px; padding: 2px 6px; }")
        short_frame.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        short_layout = QHBoxLayout(short_frame); short_layout.setContentsMargins(0, 0, 0, 0); short_layout.setSpacing(0)
        self.chk_short = QCheckBox("Кратко"); short_layout.addWidget(self.chk_short)
        int_validator = QIntValidator(0, 99, self)
        lbl_start = QLabel("С начала:"); lbl_start.setStyleSheet("color:#A3A6A9; border:none;"); short_layout.addWidget(lbl_start)
        self.inp_from_start = QLineEdit(); self.inp_from_start.setFixedSize(42, 26); self.inp_from_start.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.inp_from_start.setValidator(int_validator); self.inp_from_start.setText("8")
        self.inp_from_start.setStyleSheet("QLineEdit{ border: 1px solid #4A5568; background-color:#1A202C; border-radius: 4px; color:#FFFFFF; padding: 0px 4px;}"); short_layout.addWidget(self.inp_from_start)
        short_layout.addSpacing(12)
        lbl_end = QLabel("С конца:"); lbl_end.setStyleSheet("color:#A3A6A9; border:none;"); short_layout.addWidget(lbl_end)
        self.inp_from_end = QLineEdit(); self.inp_from_end.setFixedSize(42, 26); self.inp_from_end.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.inp_from_end.setValidator(int_validator); self.inp_from_end.setText("5")
        self.inp_from_end.setStyleSheet("QLineEdit{ border: 1px solid #4A5568; background-color:#1A202C; border-radius: 4px; color:#FFFFFF; padding: 0px 4px;}"); short_layout.addWidget(self.inp_from_end)
        short_layout.addSpacing(12)
        self.rad_word = QRadioButton("Слово"); self.rad_phrase = QRadioButton("Фраза"); self.rad_word.setChecked(True)
        self.type_mode_group = QButtonGroup(self); self.type_mode_group.addButton(self.rad_word, 0); self.type_mode_group.addButton(self.rad_phrase, 1)
        short_layout.addWidget(self.rad_word); short_layout.addWidget(self.rad_phrase)
        new_params_row.addWidget(short_frame); new_params_row.addStretch()
        right_layout.addLayout(new_params_row)

        # БЛОК 6: Палитра цветов
        self.picker_container = QWidget(); self.picker_container.setStyleSheet("background: transparent; border: none;")
        self.picker_grid = QGridLayout(self.picker_container); self.picker_grid.setContentsMargins(0, 0, 0, 0); self.picker_grid.setSpacing(6)
        self.color_group = QButtonGroup(self)
        right_layout.addWidget(self.picker_container)

        # БЛОК 7: Сплошной цвет
        self.solid_container_widget = QWidget(); self.solid_container_widget.setStyleSheet("background: transparent; border: none;")
        solid_box_layout = QHBoxLayout(self.solid_container_widget); solid_box_layout.setContentsMargins(0, 0, 0, 0)
        self.solid_color_pick_btn = QPushButton("Выбрать сплошной цвет"); self.solid_color_pick_btn.setFixedWidth(240); self.solid_color_pick_btn.setMinimumHeight(32)
        solid_box_layout.addStretch(1); solid_box_layout.addWidget(self.solid_color_pick_btn); solid_box_layout.addStretch(1)
        self.solid_container_widget.hide()
        right_layout.addWidget(self.solid_container_widget)

        # БЛОК 8: Тема, Обновить, Сохранить, Открыть, Скрыть, Закрыть
        editor_exit_layout = QHBoxLayout(); editor_exit_layout.setSpacing(8)
        editor_exit_layout.addWidget(QLabel("Тема:"))
        self.combo_theme = UpComboBox(); self.combo_theme.addItems(["Obsidian", "Оттенки", "Случайная"]); self.combo_theme.setFixedWidth(105)
        editor_exit_layout.addWidget(self.combo_theme)
        self.combo_theme.currentTextChanged.connect(self.toggle_gradient_ui)

        svg_icon_xml = """<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#E2E8F0" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 4 23 10 17 10"></polyline><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"></path></svg>"""
        renderer = QSvgRenderer(QByteArray(svg_icon_xml.encode('utf-8')))
        icon_pixmap = QPixmap(16, 16); icon_pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(icon_pixmap); renderer.render(painter); painter.end()
        self.btn_refresh_random = QPushButton(); self.btn_refresh_random.setIcon(QIcon(icon_pixmap)); self.btn_refresh_random.setIconSize(icon_pixmap.size())
        self.btn_refresh_random.setFixedSize(26, 26); self.btn_refresh_random.clicked.connect(self.trigger_theme_update)
        editor_exit_layout.addWidget(self.btn_refresh_random)

        self.btn_save = QPushButton(); self.btn_save.setIcon(get_icon(ICON_SAVE, 18)); self.btn_save.setFixedSize(26, 26); self.btn_save.clicked.connect(self.unified_save_action)
        editor_exit_layout.addWidget(self.btn_save)
        self.btn_open = QPushButton(); self.btn_open.setIcon(get_icon(ICON_OPEN, 18)); self.btn_open.setFixedSize(26, 26); self.btn_open.clicked.connect(self.unified_open_action)
        editor_exit_layout.addWidget(self.btn_open)

        self.theme_settings_container = QWidget(); self.theme_settings_container.setStyleSheet("background: transparent;")
        self.theme_settings_layout = QHBoxLayout(self.theme_settings_container); self.theme_settings_layout.setContentsMargins(0, 0, 0, 0); self.theme_settings_layout.setSpacing(5)
        self.theme_settings_container.hide()

        self.gradient_widget = QWidget(); self.gradient_widget.setStyleSheet("background: transparent;")
        grad_lay = QHBoxLayout(self.gradient_widget); grad_lay.setContentsMargins(0, 0, 0, 0); grad_lay.setSpacing(5)
        self.grad_pick1 = QPushButton(); self.grad_pick1.setFixedSize(24, 24); self.grad_pick1.clicked.connect(lambda: self.trigger_gradient_picker(1))
        grad_lay.addWidget(QLabel("C1:")); grad_lay.addWidget(self.grad_pick1)
        self.grad_pick2 = QPushButton(); self.grad_pick2.setFixedSize(24, 24); self.grad_pick2.clicked.connect(lambda: self.trigger_gradient_picker(2))
        grad_lay.addWidget(QLabel("C2:")); grad_lay.addWidget(self.grad_pick2)
        self.grad_pick3 = QPushButton(); self.grad_pick3.setFixedSize(24, 24); self.grad_pick3.clicked.connect(lambda: self.trigger_gradient_picker(3))
        grad_lay.addWidget(QLabel("C3:")); grad_lay.addWidget(self.grad_pick3); grad_lay.addSpacing(10)
        self.chk_gradient_random = QCheckBox("Случайно"); self.chk_gradient_random.setStyleSheet("color: #E2E8F0;")
        self.chk_gradient_random.clicked.connect(self.trigger_gradient_random_toggle); grad_lay.addWidget(self.chk_gradient_random)
        self.theme_settings_layout.addWidget(self.gradient_widget)

        self.random_widget = QWidget(); self.random_widget.setStyleSheet("background: transparent;")
        rand_lay = QHBoxLayout(self.random_widget); rand_lay.setContentsMargins(0, 0, 0, 0); rand_lay.setSpacing(5)
        init_cfg = self.storage.load_default_settings() or {}
        dark_c = init_cfg.get("random_dark_bound", "#3C3C3C"); light_c = init_cfg.get("random_light_bound", "#DCDCDC")
        rand_lay.addWidget(QLabel("Тёмный:"))
        self.btn_random_dark = QPushButton(); self.btn_random_dark.setFixedSize(24, 24)
        self.btn_random_dark.setStyleSheet(f"background-color:{dark_c}; border: 1px solid #FFF; border-radius: 4px;")
        self.btn_random_dark.clicked.connect(lambda: self.pick_grayscale("dark")); rand_lay.addWidget(self.btn_random_dark)
        rand_lay.addWidget(QLabel("Светлый:"))
        self.btn_random_light = QPushButton(); self.btn_random_light.setFixedSize(24, 24)
        self.btn_random_light.setStyleSheet(f"background-color:{light_c}; border: 1px solid #FFF; border-radius: 4px;")
        self.btn_random_light.clicked.connect(lambda: self.pick_grayscale("light")); rand_lay.addWidget(self.btn_random_light)
        self.theme_settings_layout.addWidget(self.random_widget)
        editor_exit_layout.addWidget(self.theme_settings_container)
        editor_exit_layout.addStretch()

        self.hide_editor_btn = QPushButton(); self.hide_editor_btn.setIcon(get_icon(ICON_HIDE, 20)); self.hide_editor_btn.setFixedSize(100, 30)
        editor_exit_layout.addWidget(self.hide_editor_btn)
        self.exit_app_btn = QPushButton(); self.exit_app_btn.setIcon(get_icon(ICON_CLOSE, 20)); self.exit_app_btn.setFixedSize(100, 30)
        editor_exit_layout.addWidget(self.exit_app_btn)
        right_layout.addLayout(editor_exit_layout)

        # Привязка сигналов чекбоксов заглавных
        self.chk_lowercase.clicked.connect(self._manage_lowercase)
        self.chk_first_capital.clicked.connect(self._manage_first_capital)
        self.chk_caps.clicked.connect(self._manage_all_caps)

        return right_layout
