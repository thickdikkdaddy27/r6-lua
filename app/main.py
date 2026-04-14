"""Application entry point."""

from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from app.core.hotkey_listener import ToggleHotkeyListener
from app.core.mouse_controller import MouseAssistEngine
from app.core.presets import PresetStore
from app.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)

    engine = MouseAssistEngine(tick_rate_hz=120)
    engine.start()

    window = MainWindow(engine=engine, preset_store=PresetStore())
    hotkey_listener = ToggleHotkeyListener(on_toggle=window.hotkey_toggled.emit)
    hotkey_listener.start()

    window.show()

    exit_code = app.exec()
    hotkey_listener.stop()
    engine.stop()
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
