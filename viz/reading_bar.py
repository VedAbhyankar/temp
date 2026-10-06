"""The bar over the lesson in the lessons window: what is read, the book or the notes, and a
button that opens the chapter in the system's browser."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QSizePolicy, QToolButton

from viz.widgets import Segmented, caption

BUILD = "python tools/build_book.py"


class ReadingBar(QFrame):
    """`switched(True)` when the book is chosen, `switched(False)` for the notes."""

    switched = Signal(bool)

    def __init__(self):
        super().__init__()
        self.setObjectName("Rail")
        self.what = caption(wrap=False)
        self.what.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.switch = Segmented()
        self.switch.add(True, "Book", "Read the lesson in the book's chapter")
        self.switch.add(False, "Notes", "Read the lesson in the tier's notes, docs/tier_notes")
        self.browser_button = QToolButton()
        self.browser_button.setText("Open in the browser")
        self.browser_button.setToolTip("Open the book's chapter in the system's web browser")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 4, 10, 4)
        layout.setSpacing(8)
        layout.addWidget(self.switch)
        layout.addWidget(self.what, 1)
        layout.addWidget(self.browser_button)
        self.switch.changed.connect(lambda key: self.switched.emit(bool(key)))

    def show_lesson(self, lesson, chapter, can_show, book_shown):
        """Say what is read: the chapter, or the notes and why the chapter is not shown."""
        name = f"chapter{lesson.tier}.html"
        if book_shown:
            text = f"The book, {name}"
        elif not chapter:
            text = f"The notes, tier{lesson.tier}.md: the book's chapter is not built ({BUILD})"
        elif not can_show:
            text = f"The notes, tier{lesson.tier}.md: open {name} in the browser"
        else:
            text = f"The notes, tier{lesson.tier}.md"
        self.what.setText(text)
        self.what.setToolTip(text)
        self.switch.setVisible(can_show)
        self.switch.set_current(book_shown)
        self.browser_button.setEnabled(chapter)
