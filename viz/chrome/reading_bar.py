"""The bar over the lesson in the lessons window: what is read, a switch between the lesson and
the book, and a button that opens the book in the system's browser."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QSizePolicy, QToolButton

from viz.chrome.widgets import Segmented, caption

BUILD = "python tools/build_book.py"


class ReadingBar(QFrame):
    """`switched(True)` when the book is chosen, `switched(False)` for the lesson."""

    switched = Signal(bool)

    def __init__(self):
        super().__init__()
        self.setObjectName("Rail")
        self.what = caption()  # wrapped: the reading column may be narrow
        self.what.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Minimum)
        self.switch = Segmented()
        self.switch.add(False, "Lesson", "The tier's lesson, docs/notes/tier_notes")
        self.switch.add(True, "Book", "The book, docs/book: its presets load beside it")
        self.browser_button = QToolButton()
        self.browser_button.setText("Open the book in the browser")
        self.browser_button.setToolTip("Open the book, docs/book/index.html, in the web browser")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 4, 10, 4)
        layout.setSpacing(8)
        layout.addWidget(self.switch)
        layout.addWidget(self.what, 1)
        layout.addWidget(self.browser_button)
        self.switch.changed.connect(lambda key: self.switched.emit(bool(key)))

    def show_lesson(self, lesson, built, can_show, book_shown):
        """Say what is read: the lesson, or the book; and where the book is not shown, why."""
        if book_shown:
            text = "The book, docs/book: a preset's link loads it beside the book"
        elif not built:
            text = f"The lesson, tier{lesson.tier}.md. The book is not built yet ({BUILD})"
        elif not can_show:
            text = f"The lesson, tier{lesson.tier}.md. The book opens in the browser"
        else:
            text = f"The lesson, tier{lesson.tier}.md"
        self.what.setText(text)
        self.what.setToolTip(text)
        self.switch.setVisible(can_show)
        self.switch.set_current(book_shown)
        self.browser_button.setEnabled(built)
