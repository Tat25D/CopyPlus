from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextBrowser, QPushButton, QApplication
from PyQt6.QtCore import Qt, QPoint
from help_content import HELP_HTML

class EditorHelpLogic:
    def show_help_window(self):
        # Безопасное удаление предыдущего окна, если оно осталось в памяти
        if hasattr(self, '_help_dialog') and self._help_dialog:
            try:
                self._help_dialog.close()
                self._help_dialog.deleteLater()
            except Exception:
                pass
            self._help_dialog = None

        # Явно указываем, что это диалог (модальное окно)
        self._help_dialog = QDialog(self)
        self._help_dialog.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Dialog # Явный флаг диалога для Windows
        )
        self._help_dialog.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
        self._help_dialog.resize(550, 600)
        self._help_dialog.setStyleSheet("""
            QDialog { background-color: #1A1A1A; color: #E2E8F0; }
            QTextBrowser {
                background-color: #242424;
                border: 1px solid #3E3E3E;
                border-radius: 6px;
                padding: 10px;
                color: #E2E8F0;
            }
            QTextBrowser::verticalScrollBar {
                background: #1E1E1E;
                width: 10px;
                border-radius: 5px;
            }
            QTextBrowser::verticalScrollBar::handle:vertical {
                background: #444444;
                min-height: 20px;
                border-radius: 5px;
            }
            QPushButton {
                background-color: #7C3AED;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 16px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #8B5CF6; }
        """)

        layout = QVBoxLayout(self._help_dialog)
        layout.setContentsMargins(10, 10, 10, 10)

        text_browser = QTextBrowser()
        text_browser.setOpenExternalLinks(False)
        text_browser.setHtml(HELP_HTML)
        layout.addWidget(text_browser)

        close_btn = QPushButton("Закрыть")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self._help_dialog.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

        # Перетаскивание
        self._help_dialog._drag_pos = QPoint()
        self._help_dialog.mousePressEvent = self._help_mouse_press
        self._help_dialog.mouseMoveEvent = self._help_mouse_move
        self._help_dialog.mouseReleaseEvent = self._help_mouse_release

        # 1. Показываем окно, чтобы оно получило размеры
        self._help_dialog.show()

        # 2. ПРИНУДИТЕЛЬНО заставляем Qt отрисовать окно и рассчитать точную геометрию
        self._help_dialog.ensurePolished()
        QApplication.processEvents()

        # 3. Теперь геометрия 100% правильная. Центрируем строго по редактору.
        parent_geo = self.geometry()
        dialog_geo = self._help_dialog.geometry()

        x = parent_geo.left() + (parent_geo.width() - dialog_geo.width()) // 2
        y = parent_geo.top() + (parent_geo.height() - dialog_geo.height()) // 2

        self._help_dialog.move(x, y)

        # 4. Запускаем модальный цикл (редактор замораживается)
        self._help_dialog.exec()

    def _help_mouse_press(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._help_dialog._drag_pos = event.globalPosition().toPoint() - self._help_dialog.frameGeometry().topLeft()

    def _help_mouse_move(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self._help_dialog.move(event.globalPosition().toPoint() - self._help_dialog._drag_pos)

    def _help_mouse_release(self, event):
        pass
