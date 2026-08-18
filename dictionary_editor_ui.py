from PyQt6.QtCore import Qt, QSize
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, QCheckBox, QPushButton
from dictionary_editor_styles import EditorStyles
from dictionary_editor_top_ui import EditorTopUI
from dictionary_editor_left_ui import EditorLeftUILogic
from icons import get_icon, ICON_SCALES, ICON_UNDO

class DictionaryEditorUI(QWidget, EditorTopUI, EditorLeftUILogic):

    def update_fields_availability(self):
        """Заглушка-предохранитель."""
        pass

    def setup_ui(self):
        self.cases = [
            ("nominative", "Именительный (Кто? Что?)"),
            ("genitive", "Родительный (Кого? Чего?)"),
            ("dative", "Дательный (Кому? Чему?)"),
            ("accusative", "Винительный (Кого? Что?)"),
            ("instrumental", "Творительный (Кем? Чем?)"),
            ("prepositional", "Предложный (О ком? О чём?)")
        ]
        self.setWindowTitle("Редактор словаря")
        self.setMinimumWidth(1200)
        self.resize(1200, 640)

        # Включаем прозрачный фон для окна, чтобы сработал border-radius
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setObjectName("MainEditorWindow")

        # Корневой лейаут без отступов (он прозрачный)
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ФИЗИЧЕСКИ ВИДИМЫЙ КОНТЕЙНЕР С СЕРЫМ ФОНОМ И СКРУГЛЕННЫМИ УГЛАМИ
        main_frame = QFrame()
        main_frame.setObjectName("MainEditorFrame")
        main_frame.setStyleSheet("""
            QFrame#MainEditorFrame {
                background-color: #1A1A1A;
                border-radius: 15px;
                border: 1px solid #3E3E3E;
            }
        """)

        # Внутренний лейаут с отступами от краев скругленного окна
        inner_layout = QVBoxLayout(main_frame)
        inner_layout.setContentsMargins(20, 20, 20, 20)
        inner_layout.setSpacing(12)

        # ═══════════════════════════════════════════════════════════════
        # ВЕРХНЯЯ СТРОКА: Правосудие | Блокировка | Кнопка "?"
        # ═══════════════════════════════════════════════════════════════
        security_frame = QFrame()
        security_frame.setObjectName("securityTopFrame")
        security_frame.setStyleSheet("""
            QFrame#securityTopFrame {
                background-color: #1E1E2E;
                border: 1px solid #3E3E3E;
                border-radius: 6px;
            }
            QFrame#securityTopFrame QLabel { background: transparent; border: none; }
            QFrame#securityTopFrame QCheckBox { background: transparent; border: none; color: #E2E8F0; font-size: 12px; spacing: 8px; }
            QFrame#securityTopFrame QPushButton { background-color: #7C3AED; color: #FFFFFF; border: none; border-radius: 14px; font-size: 18px; font-weight: bold; }
            QFrame#securityTopFrame QPushButton:hover { background-color: #9D6AFF; }
        """)
        security_layout = QHBoxLayout(security_frame)
        security_layout.setContentsMargins(12, 8, 12, 8)
        security_layout.setSpacing(10)

        icon_label = QLabel()
        icon_label.setPixmap(get_icon(ICON_SCALES, 20).pixmap(20, 20))

        _t =  "<H1>SuDOCX CopyPlus</H1>"
        lbl_security_title = QLabel(_t)
        lbl_security_title.setStyleSheet("color: #A78BFA; font-weight: bold; font-size: 12px; background: transparent; border: none;")

        security_layout.addWidget(icon_label)
        security_layout.addWidget(lbl_security_title)
        security_layout.addStretch(1)

        self.chk_lock_file = QCheckBox("Заблокировать от других пользователей")
        self.chk_lock_file.setToolTip("Закрывает доступ к файлу phrases.json для других учетных записей Windows на этом ПК")
        security_layout.addWidget(self.chk_lock_file)

        # --- НОВАЯ КНОПКА: Восстановление из резерва ---
        self.btn_restore_backup = QPushButton()
        self.btn_restore_backup.setIcon(get_icon(ICON_UNDO, 16))
        self.btn_restore_backup.setIconSize(QSize(16, 16))
        self.btn_restore_backup.setFixedSize(28, 28)
        self.btn_restore_backup.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_restore_backup.setStyleSheet("""
            QPushButton {
                background: transparent;
                border: 1px solid #3E3E3E;
                border-radius: 14px;
            }
            QPushButton:hover {
                border: 1px solid #A78BFA;
            }
        """)
        security_layout.addWidget(self.btn_restore_backup)

        # Надпись справа от кнопки
        lbl_restore = QLabel("Восстановить из .bak")
        lbl_restore.setStyleSheet("color: #A3A6A9; font-size: 12px; background: transparent; border: none;")
        security_layout.addWidget(lbl_restore)
        # ------------------------------------------------

        # Кнопка помощи "?" перенесена сюда
        self.help_btn = QPushButton("?")
        self.help_btn.setFixedSize(28, 28)
        self.help_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.help_btn.setToolTip("Помощь (?)")
        security_layout.addWidget(self.help_btn)

        inner_layout.addWidget(security_frame)
        # ═══════════════════════════════════════════════════════════════

        inner_layout.addLayout(self.create_top_layout())

        main_layout = QHBoxLayout()
        main_layout.setSpacing(20)

        left_layout = self.create_left_panel_layout()
        right_layout = self.create_right_panel_layout()

        main_layout.addLayout(left_layout, stretch=2)
        main_layout.addLayout(right_layout, stretch=3)

        inner_layout.addLayout(main_layout)

        # Помещаем контейнер в прозрачное окно
        root_layout.addWidget(main_frame)
        self.setLayout(root_layout)

        # Применяем базовые стили, но заставляем корневое окно оставаться прозрачным
        self.setStyleSheet("QWidget#MainEditorWindow { background: transparent; border: none; } " + EditorStyles.QSS)
