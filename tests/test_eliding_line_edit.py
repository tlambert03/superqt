import pytest
from qtpy.QtCore import QSize, Qt
from qtpy.QtGui import QResizeEvent
from qtpy.QtWidgets import QLineEdit

from superqt import QElidingLineEdit
from superqt.utils import signals_blocked

TEXT = "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do"
ELLIPSIS = "…"


def test_init_text_eliding_line_edit(qtbot):
    wdg = QElidingLineEdit(TEXT)
    qtbot.addWidget(wdg)
    oldsize = QSize(100, 20)
    wdg.resize(oldsize)
    assert wdg._elidedText().endswith(ELLIPSIS)
    newsize = QSize(500, 20)
    wdg.resize(newsize)
    wdg.resizeEvent(QResizeEvent(oldsize, newsize))  # for test coverage
    assert wdg._elidedText() == TEXT
    assert wdg.text() == TEXT


def test_set_text_eliding_line_edit(qtbot):
    wdg = QElidingLineEdit()
    qtbot.addWidget(wdg)
    wdg.resize(500, 20)
    wdg.setText(TEXT)
    assert not wdg._elidedText().endswith(ELLIPSIS)
    wdg.resize(100, 20)
    assert wdg._elidedText().endswith(ELLIPSIS)


def test_set_elide_mode_eliding_line_edit(qtbot):
    wdg = QElidingLineEdit()
    qtbot.addWidget(wdg)
    wdg.resize(500, 20)
    wdg.setText(TEXT)
    assert not wdg._elidedText().endswith(ELLIPSIS)
    wdg.resize(100, 20)
    # ellipses should be to the right
    assert wdg._elidedText().endswith(ELLIPSIS)

    # ellipses should be to the left
    wdg.setElideMode(Qt.TextElideMode.ElideLeft)
    assert wdg._elidedText().startswith(ELLIPSIS)
    assert wdg.elideMode() == Qt.TextElideMode.ElideLeft

    # no ellipses should be shown
    wdg.setElideMode(Qt.TextElideMode.ElideNone)
    assert ELLIPSIS not in wdg._elidedText()


def test_set_ellipses_width_eliding_line_edit(qtbot):
    wdg = QElidingLineEdit()
    qtbot.addWidget(wdg)
    wdg.resize(500, 20)
    wdg.setText(TEXT)
    assert not wdg._elidedText().endswith(ELLIPSIS)
    wdg.setEllipsesWidth(int(wdg.width() / 2))
    assert wdg._elidedText().endswith(ELLIPSIS)


@pytest.mark.parametrize("ellipses_width", [2, 40])  # (the default, and large)
def test_ellipses_width_from_widget_width_eliding_line_edit(ellipses_width, qtbot):
    """The ellipses width is deducted from the widget's width."""
    wdg = QElidingLineEdit()
    qtbot.addWidget(wdg)
    wdg.setEllipsesWidth(ellipses_width)
    fm = wdg.fontMetrics()
    for width in range(150, 250, 5):
        wdg.resize(width, 30)
        wdg.setText(TEXT)
        expected = fm.elidedText(
            TEXT, Qt.TextElideMode.ElideRight, width - ellipses_width
        )
        assert QLineEdit.text(wdg) == expected


def test_clear_eliding_line_edit(qtbot):
    wdg = QElidingLineEdit(TEXT)
    qtbot.addWidget(wdg)
    wdg.clear()
    assert wdg.text() == ""


def test_clear_text_set_again_eliding_line_edit(qtbot):
    """A `textChanged` slot can set the text again, when it's cleared."""
    wdg = QElidingLineEdit("name")
    qtbot.addWidget(wdg)
    wdg.textChanged.connect(lambda text: text or wdg.setText("name"))
    wdg.clear()
    assert wdg.text() == QLineEdit.text(wdg) == "name"


def test_set_text_with_focus_eliding_line_edit(qtbot):
    """Text set while focused is shown, with `textChanged`, when the focus leaves."""
    wdg = QElidingLineEdit("old text")
    qtbot.addWidget(wdg)
    with qtbot.waitActive(wdg):
        wdg.show()
        wdg.activateWindow()
    wdg.setFocus()
    with signals_blocked(wdg):  # (e.g. napari sets its axis labels so)
        wdg.setText("new text")
    assert wdg.text() == "new text"
    with qtbot.waitSignal(wdg.textChanged):  # (e.g. napari resizes them then)
        wdg.clearFocus()
    assert QLineEdit.text(wdg) == "new text"


def test_set_text_while_typing_eliding_line_edit(qtbot):
    """Setting the text being typed (e.g. from a model) doesn't move the cursor."""
    wdg = QElidingLineEdit("time")
    qtbot.addWidget(wdg)
    with qtbot.waitActive(wdg):
        wdg.show()
        wdg.activateWindow()
    wdg.setFocus()
    wdg.textEdited.connect(wdg.setText)
    wdg.setCursorPosition(2)
    qtbot.keyClicks(wdg, "XY")
    assert wdg.text() == "tiXYme"
