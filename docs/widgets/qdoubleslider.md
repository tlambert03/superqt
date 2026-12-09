# QDoubleSlider

`QSlider` variant that accepts floating point values.

```python
from qtpy.QtCore import Qt
from qtpy.QtWidgets import QApplication

from superqt import QDoubleSlider

app = QApplication([])

slider = QDoubleSlider(Qt.Orientation.Horizontal)
slider.setRange(0, 1)
slider.setValue(0.5)
slider.show()

app.exec_()
```

{{ show_widget() }}

## Non-linear scales

For values spanning several orders of magnitude, use `setScale` to make the value a
non-linear function of the handle position. This works for all `superqt` sliders
except `QLabeledSlider`, including the range sliders.

```python
slider.setRange(0, 1)
# each decade gets equal room; values below 1e-4 are spaced linearly, so 0 is reachable
slider.setScale(QDoubleSlider.Scale.Log, 1e-4)
# or: value ∝ position ** 3
slider.setScale(QDoubleSlider.Scale.Power, 3)
```

Values set with `setValue` stay exact, and signals emit values (not handle positions).
`singleStep`, `pageStep` and `tickInterval` still measure handle travel, just as they
would on a linear slider with the same range.

{{ show_members('superqt.QDoubleSlider') }}
