"""Smooth movement engine that applies subtle accessibility cursor adjustments."""

from __future__ import annotations

import threading
import time
from typing import Tuple

from pynput.mouse import Controller


class MouseAssistEngine:
    """Applies smooth movement offsets while enabled."""

    def __init__(self, tick_rate_hz: int = 120) -> None:
        self._mouse = Controller()
        self._tick_rate_hz = tick_rate_hz
        self._tick_seconds = 1.0 / float(tick_rate_hz)

        self._enabled = False
        self._running = False
        self._vertical = 0.0
        self._horizontal = 0.0

        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._residual_x = 0.0
        self._residual_y = 0.0

    def start(self) -> None:
        if self._running:
            return

        self._running = True
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=0.5)

    def set_enabled(self, value: bool) -> None:
        with self._lock:
            self._enabled = value

    def toggle_enabled(self) -> bool:
        with self._lock:
            self._enabled = not self._enabled
            return self._enabled

    def set_strength(self, vertical: float, horizontal: float) -> None:
        with self._lock:
            self._vertical = vertical
            self._horizontal = horizontal

    def get_state(self) -> Tuple[bool, float, float]:
        with self._lock:
            return self._enabled, self._vertical, self._horizontal

    def _run_loop(self) -> None:
        while self._running:
            enabled, vertical, horizontal = self.get_state()

            if enabled:
                self._apply_step(vertical, horizontal)

            time.sleep(self._tick_seconds)

    def _apply_step(self, vertical: float, horizontal: float) -> None:
        """Accumulate fractional movement and emit integral deltas smoothly."""
        step_x = horizontal / self._tick_rate_hz
        step_y = vertical / self._tick_rate_hz

        self._residual_x += step_x
        self._residual_y += step_y

        move_x = int(self._residual_x)
        move_y = int(self._residual_y)

        if move_x == 0 and move_y == 0:
            return

        self._residual_x -= move_x
        self._residual_y -= move_y
        self._mouse.move(move_x, move_y)
