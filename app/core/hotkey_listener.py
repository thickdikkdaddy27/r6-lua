"""Global hotkey listener wrapper."""

from __future__ import annotations

from collections.abc import Callable

from pynput import keyboard


class ToggleHotkeyListener:
    """Listens for a single key press and invokes a callback."""

    def __init__(self, on_toggle: Callable[[], None], key: keyboard.Key = keyboard.Key.f12) -> None:
        self._on_toggle = on_toggle
        self._key = key
        self._listener: keyboard.Listener | None = None

    def start(self) -> None:
        if self._listener is not None:
            return

        self._listener = keyboard.Listener(on_press=self._on_press)
        self._listener.daemon = True
        self._listener.start()

    def stop(self) -> None:
        if self._listener is None:
            return

        self._listener.stop()
        self._listener = None

    def _on_press(self, key: keyboard.KeyCode | keyboard.Key | None) -> None:
        if key == self._key:
            self._on_toggle()
