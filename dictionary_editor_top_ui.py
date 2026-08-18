import math
from PyQt6.QtWidgets import QHBoxLayout, QVBoxLayout, QLabel, QCheckBox, QLineEdit, QComboBox, QSlider, QPushButton
from PyQt6.QtCore import Qt, QRegularExpression
from PyQt6.QtGui import QRegularExpressionValidator
class EditorTopUI:
    def create_top_layout(self):
        top_layout = QHBoxLayout()
        top_layout.setSpacing(10)

        # === Хоткеи ===
        top_layout.addWidget(QLabel("Хоткей:"))
        self.chk_ctrl = QCheckBox("Ctrl")
        self.chk_ctrl.setMinimumWidth(75)
        self.chk_shift = QCheckBox("Shift")
        self.chk_shift.setMinimumWidth(75)
        self.chk_alt = QCheckBox("Alt")
        self.chk_alt.setMinimumWidth(65)
        top_layout.addWidget(self.chk_ctrl)
        top_layout.addWidget(self.chk_shift)
        top_layout.addWidget(self.chk_alt)
        top_layout.addWidget(QLabel("Символ:"))
        self.inp_char = QLineEdit()
        self.inp_char.setFixedWidth(35)
        self.inp_char.setMaxLength(1)
        self.inp_char.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.inp_char.setValidator(QRegularExpressionValidator(QRegularExpression("[A-Za-z0-9]")))
        top_layout.addWidget(self.inp_char)
        top_layout.addWidget(QLabel("или"))
        self.combo_f_keys = QComboBox()
        self.combo_f_keys.addItems(["Нет"] + [f"F{i}" for i in range(1, 13)])
        top_layout.addWidget(self.combo_f_keys)

        # === Ширина ===
        top_layout.addWidget(QLabel(" | Ширина:"))
        self.slider_width = QSlider(Qt.Orientation.Horizontal)
        self.slider_width.setRange(350, 1600)
        top_layout.addWidget(self.slider_width, stretch=1)
        self.lbl_width_val = QLabel("350px")
        self.lbl_width_val.setMinimumWidth(55)
        top_layout.addWidget(self.lbl_width_val)

        # === Ширина меню ===
        top_layout.addWidget(QLabel("Ширина меню:"))
        self.slider_menu_width = QSlider(Qt.Orientation.Horizontal)
        self.slider_menu_width.setRange(0, 100) # Виртуальная шкала 0-100 вместо 150-800
        self.slider_menu_width.setFixedWidth(160) # Было 200, стало на 20% короче (160)
        top_layout.addWidget(self.slider_menu_width)
        self.lbl_menu_width_val = QLabel("350px")
        self.lbl_menu_width_val.setMinimumWidth(50)
        top_layout.addWidget(self.lbl_menu_width_val)

        return top_layout

    # Константы для логарифмического слайдера
    MIN_MENU_W = 150
    MAX_MENU_W = 800

    def get_real_menu_width(self):
        """Конвертирует позицию ползунка (0-100) в реальные пиксели по логарифме"""
        pos = self.slider_menu_width.value()
        if pos <= 0: return self.MIN_MENU_W
        if pos >= 100: return self.MAX_MENU_W
        log_min = math.log(self.MIN_MENU_W)
        log_max = math.log(self.MAX_MENU_W)
        return int(math.exp(log_min + (log_max - log_min) * pos / 100.0))

    def set_real_menu_width(self, real_val):
        """Конвертирует реальные пиксели в позицию ползунка (0-100) для загрузки"""
        real_val = max(self.MIN_MENU_W, min(self.MAX_MENU_W, real_val))
        log_min = math.log(self.MIN_MENU_W)
        log_max = math.log(self.MAX_MENU_W)
        pos = int(100 * (math.log(real_val) - log_min) / (log_max - log_min))
        self.slider_menu_width.setValue(pos)
