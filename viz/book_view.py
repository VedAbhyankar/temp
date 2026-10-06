"""A chapter of the book, docs/book/chapter<N>.html, shown in the lessons window by QtWebEngine.

The book is built by tools/build_book.py, one interactive page per tier. A link in a chapter to
preset:KEY loads that preset into the scene beside it; the chapter stays where it is. The book
names a preset by a link to its card, #preset-KEY, and gives the card the sandbox's command; in
the window a script run as each chapter loads turns both into ways to load the preset beside
it. A web address opens in the system's browser. Where QtWebEngine cannot run (it is not
installed, or the process runs as root without its sandbox switched off, which Chromium
refuses), `available` says so and the window shows the tier's notes in place of the chapter.
"""

import os

from PySide6.QtCore import QUrl, Signal
from PySide6.QtGui import QDesktopServices

PRESET_SCHEME = "preset"  # a link preset:KEY loads the preset KEY
CARD_PREFIX = "preset-"  # the book's card for the preset KEY has the id preset-KEY
ZOOM = 0.85  # the book is set for a browser's full width; its column here is narrower
LOAD_TEXT = "Load it in the scene beside the book"
_PRESET_SCRIPT = """
(function () {
  var prefix = "%s";
  document.querySelectorAll('a[href^="#' + prefix + '"]').forEach(function (link) {
    link.setAttribute("href", "preset:" + link.getAttribute("href").slice(prefix.length + 1));
  });
  document.querySelectorAll('aside[id^="' + prefix + '"]').forEach(function (card) {
    var key = card.id.slice(prefix.length);
    card.style.cursor = "pointer";
    card.title = "%s";
    var run = card.querySelector(".preset-run");
    if (run) { run.textContent = "%s"; }
    card.addEventListener("click", function () { window.location.href = "preset:" + key; });
  });
})();
""" % (CARD_PREFIX, LOAD_TEXT, LOAD_TEXT + " \u25b8")
_HEADING_SCRIPT = """
(function (title) {
  var found = Array.prototype.find.call(document.querySelectorAll("h1, h2, h3, h4"),
    function (h) { return h.textContent.trim() === title; });
  if (found) { found.scrollIntoView(); }
  return Boolean(found);
})(%s)
"""


def _sandbox_allowed():
    """Chromium refuses to run as root with its sandbox on; there it must be switched off."""
    if not hasattr(os, "geteuid") or os.geteuid() != 0:
        return True
    flags = os.environ.get("QTWEBENGINE_CHROMIUM_FLAGS", "")
    return bool(os.environ.get("QTWEBENGINE_DISABLE_SANDBOX")) or "--no-sandbox" in flags


def available():
    """Whether a chapter can be shown in the window: QtWebEngine imports and may run here."""
    if not _sandbox_allowed():
        return False
    try:
        import PySide6.QtWebEngineWidgets  # noqa: F401
    except ImportError:
        return False
    return True


def register_scheme():
    """Register preset: with QtWebEngine; called before the application is made."""
    from PySide6.QtWebEngineCore import QWebEngineUrlScheme

    if QWebEngineUrlScheme.schemeByName(PRESET_SCHEME.encode()).name():
        return
    scheme = QWebEngineUrlScheme(PRESET_SCHEME.encode())
    scheme.setSyntax(QWebEngineUrlScheme.Syntax.Path)
    QWebEngineUrlScheme.registerScheme(scheme)


def open_in_browser(path):
    """Open a chapter in the system's web browser."""
    return QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))


def make_view():
    """A BookView; made here so the module imports without QtWebEngine."""
    from PySide6.QtWebEngineCore import (
        QWebEnginePage,
        QWebEngineScript,
        QWebEngineUrlRequestJob,
        QWebEngineUrlSchemeHandler,
    )
    from PySide6.QtWebEngineWidgets import QWebEngineView

    class SchemeHandler(QWebEngineUrlSchemeHandler):
        """Makes preset: a scheme Chromium hands to the page; a request for it is refused."""

        def requestStarted(self, job):
            job.fail(QWebEngineUrlRequestJob.Error.RequestAborted)

    class BookPage(QWebEnginePage):
        """A chapter's page: a preset: link goes to the window, a web address to the browser."""

        preset_asked = Signal(str)

        def acceptNavigationRequest(self, url, kind, main_frame):
            if url.scheme() == PRESET_SCHEME:
                self.preset_asked.emit(url.path())
                return False
            clicked = kind == QWebEnginePage.NavigationType.NavigationTypeLinkClicked
            if clicked and url.scheme() in ("http", "https"):
                QDesktopServices.openUrl(url)
                return False
            return super().acceptNavigationRequest(url, kind, main_frame)

    class BookView(QWebEngineView):
        """The chapter shown; `preset_asked(KEY)` when a preset's link is clicked."""

        preset_asked = Signal(str)

        def __init__(self):
            super().__init__()
            profile = self.page().profile()
            if profile.urlSchemeHandler(PRESET_SCHEME.encode()) is None:
                self._handler = SchemeHandler(profile)
                profile.installUrlSchemeHandler(PRESET_SCHEME.encode(), self._handler)
            page = BookPage(profile, self)
            page.preset_asked.connect(self.preset_asked)
            script = QWebEngineScript()
            script.setName("presets")
            script.setSourceCode(_PRESET_SCRIPT)
            script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentReady)
            script.setWorldId(QWebEngineScript.ScriptWorldId.MainWorld)
            page.scripts().insert(script)  # each chapter's presets load beside it
            self.setPage(page)
            self.setZoomFactor(ZOOM)
            self.path = None

        def show_chapter(self, path):
            """Load the chapter at `path`, unless it is the one shown."""
            if path != self.path:
                self.path = path
                self.load(QUrl.fromLocalFile(str(path)))

        def scroll_to_heading(self, title):
            """Scroll the chapter to the heading whose text is `title`."""
            self.page().runJavaScript(_HEADING_SCRIPT % _js_string(title))

    return BookView()


def _js_string(text):
    """`text` as a JavaScript string literal."""
    escaped = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{escaped}"'
