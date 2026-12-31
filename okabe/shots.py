"""Draws every state of the two widgets with the shipped CSS into one picture. Usage: shots.py <css> <png>"""

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "src"))

from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import QApplication, QFrame, QHBoxLayout, QLabel, QVBoxLayout

from core.utils.css_processor import CSSProcessor
from core.validation.widgets.yasb.jerry import JerryConfig
from core.validation.widgets.yasb.lamp import LampConfig
from core.widgets.yasb import jerry
from core.widgets.yasb.jerry import JerryWidget
from core.widgets.yasb.lamp import LampWidget


class FakeSource(QObject):
    data_ready = pyqtSignal(dict)
    record: dict = {}

    @classmethod
    def get_instance(cls, *_):
        return cls()

    def latest(self):
        return dict(FakeSource.record)

    def refresh_now(self): ...
    def release(self): ...


def record(five, seven):
    now = datetime.now(UTC)
    return {
        "five": five,
        "five_reset_iso": (now + timedelta(hours=2, minutes=10)).isoformat(),
        "seven": seven,
        "seven_reset_iso": (now + timedelta(days=3, hours=4)).isoformat(),
        "fetched_at": now.timestamp() if five is not None else 0,
    }


app = QApplication([])
app.setStyle("Fusion")
jerry.ClaudeUsageService = FakeSource
page = QFrame()
page.setProperty("class", "yasb-bar")
page.setStyleSheet(CSSProcessor(sys.argv[1]).process())
column = QVBoxLayout(page)
menus = QHBoxLayout()
for (five, seven), light in zip([(12, 20), (55, 45), (80, 75), (100, 95), (None, None)], ["done", "needs_input", "dim", "done", "dim"]):
    FakeSource.record = record(five, seven)
    row = QHBoxLayout()
    widget = JerryWidget(JerryConfig())
    lamp = LampWidget(LampConfig())
    lamp.timer.stop()
    lamp._lamp.set_light(getattr(lamp.config.colors, light), light != "dim")
    for part in (QLabel(f"{five}/{seven} {light}: "), widget, lamp):
        row.addWidget(part)
    row.addStretch()
    column.addLayout(row)
    if five in (55, 100, None):
        menu = widget._build_menu()
        widget._menu = menu
        widget._update_mood()
        menu.adjustSize()
        menus.addWidget(QLabel("  "))
        menu.setParent(page)
        menus.addWidget(menu)
        menu.show()
column.addLayout(menus)
page.adjustSize()
page.show()
app.processEvents()
page.grab().save(sys.argv[2])
