from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pytest
from qtpy.QtCore import Qt
from qtpy.QtWidgets import QApplication

from superqt import (
    QDoubleRangeSlider,
    QDoubleSlider,
    QLabeledDoubleRangeSlider,
    QLabeledDoubleSlider,
    QRangeSlider,
)

from ._testutil import _wheel_event

if TYPE_CHECKING:
    from pytestqt.qtbot import QtBot

Scale = QDoubleSlider.Scale


def _slider(qtbot: QtBot, scale: Scale, param: float | None = None, cls=QDoubleSlider):
    sld = cls(Qt.Orientation.Horizontal)
    qtbot.addWidget(sld)
    sld.setRange(0, 1)
    sld.setScale(scale, param)
    return sld


def test_log_decades_get_equal_travel(qtbot: QtBot) -> None:
    sld = _slider(qtbot, Scale.Log)
    sld.setRange(1e-4, 1)  # positive range: purely logarithmic
    positions = []
    for v in (1e-4, 1e-3, 1e-2, 1e-1, 1):
        sld.setValue(v)
        positions.append(sld._styleOption.sliderPosition)
    expected = [0, 1250, 2500, 3750, 5000]
    assert all(abs(a - b) <= 1 for a, b in zip(positions, expected))


def test_log_reaches_zero_exactly(qtbot: QtBot) -> None:
    sld = _slider(qtbot, Scale.Log, 1e-4)
    # values above the threshold are logarithmic, 0 sits at the very start
    assert sld._to_lin(0) == 0
    assert math.isclose(sld._to_lin(0.1) - sld._to_lin(0.01), 0.25, rel_tol=0.01)
    assert sld._from_lin(sld._pixelPosToRangeValue(-100)) == 0
    sld.setInvertedAppearance(True)
    assert sld._from_lin(sld._pixelPosToRangeValue(10_000)) == 0


def test_log_default_threshold_includes_zero(qtbot: QtBot) -> None:
    sld = _slider(qtbot, Scale.Log)
    sld.setValue(0)
    assert sld.value() == 0
    assert sld._styleOption.sliderPosition == 0
    sld.setValue(1e-4)
    assert 0 < sld._styleOption.sliderPosition < 500


def test_power_scale(qtbot: QtBot) -> None:
    sld = _slider(qtbot, Scale.Power, 2)
    assert sld._to_lin(0.25) == 0.5
    assert sld._from_lin(0.5) == 0.25
    sld.setRange(-1, 1)  # symmetric about zero
    assert sld._to_lin(0) == 0
    assert sld._to_lin(-0.25) == -sld._to_lin(0.25)


@pytest.mark.parametrize("scale", [Scale.Log, Scale.Power])
@pytest.mark.parametrize("cls", [QDoubleSlider, QLabeledDoubleSlider])
def test_values_stay_exact(qtbot: QtBot, cls, scale: Scale) -> None:
    sld = _slider(qtbot, scale, cls=cls)
    with qtbot.waitSignal(sld.valueChanged) as blocker:
        sld.setValue(0.005)
    assert blocker.args == [0.005]
    assert sld.value() == sld.sliderPosition() == 0.005

    sld.setRange(0.001, 0.5)  # still in range: unchanged
    assert sld.value() == 0.005
    with qtbot.waitSignal(sld.valueChanged) as blocker:
        sld.setRange(0.01, 0.5)
    assert blocker.args == [0.01]


def test_steps_measure_travel(qtbot: QtBot) -> None:
    sld = _slider(qtbot, Scale.Log, 1e-4)
    sld.setValue(0)
    sld.wheelEvent(_wheel_event(120))
    # one wheel notch moves the handle as far as on a linear slider...
    step = QApplication.wheelScrollLines() * sld.singleStep()
    assert math.isclose(sld._to_lin(sld.value()), step)
    # ...which is a much finer change in value near zero
    assert 0 < sld.value() < step / 10

    # ticks and steps are not affected by the scale
    lin_opt = _slider(qtbot, Scale.Linear)._styleOption
    opt = sld._styleOption
    assert (opt.tickInterval, opt.singleStep, opt.pageStep) == (
        lin_opt.tickInterval,
        lin_opt.singleStep,
        lin_opt.pageStep,
    )


def test_range_slider_moves_in_travel_space(qtbot: QtBot) -> None:
    sld = _slider(qtbot, Scale.Log, 1e-4, cls=QDoubleRangeSlider)
    sld.setValue((0.001, 0.01))
    assert sld.value() == (0.001, 0.01)
    lo, hi = (sld._to_lin(v) for v in sld.value())

    # dragging the bar keeps its on-screen length
    sld._offsetAllPositions(0.1)
    new_lo, new_hi = (sld._to_lin(v) for v in sld.value())
    assert math.isclose(new_lo - lo, 0.1)
    assert math.isclose(new_hi - new_lo, hi - lo)
    # ... and stops rigidly at the maximum
    sld._offsetAllPositions(10)
    assert sld.value()[1] == 1
    assert math.isclose(1 - sld._to_lin(sld.value()[0]), hi - lo)

    # handles are kept singleStep of travel apart, not singleStep of value
    sld.setValue((0, 1))
    sld.setSliderPosition([0.0001, 0.0002])
    assert sld.value() == (0.0001, 0.0002)


def test_int_range_slider_log(qtbot: QtBot) -> None:
    sld = QRangeSlider()
    qtbot.addWidget(sld)
    sld.setRange(0, 10_000)
    sld.setScale(Scale.Log)
    sld.setValue((3, 5000))
    sld._offsetAllPositions(100)
    assert all(isinstance(v, int) for v in sld.value())


def test_labeled_display_and_editing(qtbot: QtBot) -> None:
    sld = _slider(qtbot, Scale.Log, 1e-4, cls=QLabeledDoubleSlider)
    label = sld._label
    sld.setValue(0.0051234)
    assert label.text() == "0.0051"  # 2 significant digits, not "0.01"

    # pressing Enter on unmodified text does not snap the value to the display
    label.editingFinished.emit()
    assert sld.value() == 0.0051234

    # typed values are applied exactly
    label.setText("0.000123")
    label.setModified(True)
    label.editingFinished.emit()
    assert sld.value() == 0.000123

    sld.setScale(Scale.Linear)
    assert label.text() == "0.00"


def test_labeled_range_set_scale(qtbot: QtBot) -> None:
    sld = _slider(qtbot, Scale.Power, 3, cls=QLabeledDoubleRangeSlider)
    assert sld.scale() == QLabeledDoubleRangeSlider.Scale.Power
    sld.setValue((0.001, 0.2))
    assert [lbl.text() for lbl in sld._handle_labels] == ["0.0010", "0.20"]


def test_invalid_param(qtbot: QtBot) -> None:
    sld = QDoubleSlider()
    qtbot.addWidget(sld)
    with pytest.raises(ValueError):
        sld.setScale(Scale.Power, 0)
    with pytest.raises(ValueError):
        sld.setScale(Scale.Log, -1)
    assert sld.scale() == Scale.Linear
