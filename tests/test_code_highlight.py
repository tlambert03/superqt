from qtpy.QtWidgets import QTextEdit

from superqt.utils import CodeSyntaxHighlight


def test_code_highlight(qtbot):
    widget = QTextEdit()
    qtbot.addWidget(widget)
    code_highlight = CodeSyntaxHighlight(widget, "python", "default")
    assert code_highlight.background_color == "#f8f8f8"
    widget.setText("from argparse import ArgumentParser")


def test_code_highlight_by_name(qtbot):
    widget = QTextEdit()
    qtbot.addWidget(widget)
    code_highlight = CodeSyntaxHighlight(widget, "Python Traceback", "monokai")
    assert code_highlight.background_color == "#272822"
    widget.setText("from argparse import ArgumentParser")


def test_set_language(qtbot):
    widget = QTextEdit()
    qtbot.addWidget(widget)
    widget.setPlainText("import os")
    code_highlight = CodeSyntaxHighlight(widget, "python", "default")
    formats = widget.document().firstBlock().layout().formats
    assert formats()
    code_highlight.setLanguage("text")  # (no highlighting)
    assert not formats()


def test_set_language_from_text_changed(qtbot):
    """Setting the language from `textChanged` (e.g. to detect it) doesn't loop."""
    widget = QTextEdit()
    qtbot.addWidget(widget)
    code_highlight = CodeSyntaxHighlight(widget, "python", "default")
    calls = []
    widget.textChanged.connect(lambda: calls.append(1))
    widget.textChanged.connect(lambda: code_highlight.setLanguage("text"))
    widget.setPlainText("x = 1")  # (the language changes, then stays the same)
    assert len(calls) < 5


def test_subclass_set_language(qtbot):
    """`__init__` uses `setLanguage`, so subclasses can override it."""

    class Highlight(CodeSyntaxHighlight):
        def setLanguage(self, lang: str) -> None:
            super().setLanguage({"traceback": "pytb"}.get(lang, lang))

    widget = QTextEdit()
    qtbot.addWidget(widget)
    highlight = Highlight(widget, "traceback")
    assert highlight.lexer.name == "Python Traceback"
