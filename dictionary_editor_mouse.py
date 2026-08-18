from PyQt6.QtCore import Qt

class EditorMouseLogic:
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_position is not None:
            # Вычисляем, куда формула хочет сдвинуть окно
            target_pos = event.globalPosition().toPoint() - self.drag_position
            current_pos = self.pos()

            # ====================================================================
            # КРИТИЧЕСКИ ВАЖНЫЙ ФИКС: Предотвращение "прыжка" окна при клике по QSlider
            # ====================================================================
            # Суть бага: Из-за прозрачного фона стилей QSlider, при клике по краю
            # ползунка метод childAt() возвращает None. Код думает, что клик пришелся
            # на пустой фон окна, и вычисляет drag_position так, будто пользователь
            # схватил окно ровно под курсором (в центре окна).
            # При малейшем движении мыши формула move() бросает окно на 1000+ пикселей.
            #
            # Решение: Мы сравниваем текущую позицию окна с целевой.
            # Если разница больше 50 пикселей за один такт — это 100% фантомный прыжок.
            # Мы обнуляем drag_position, полностью блокируя перетаскивание.
            # ====================================================================
            # ВНИМАНИЕ: НЕ УДАЛЯТЬ И НЕ ИЗМЕНЯТЬ ЭТОТ БЛОК ИФА!
            # ====================================================================
            if abs(target_pos.x() - current_pos.x()) > 50 or abs(target_pos.y() - current_pos.y()) > 50:
                self.drag_position = None
                event.accept()
                return

            # Если математика выдает адекватные значения (сдвиг 1-5 пикселей) — двигаем окно
            self.move(target_pos)
            event.accept()
