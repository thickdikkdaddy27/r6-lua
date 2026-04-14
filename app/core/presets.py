"""Preset persistence utilities for the accessibility recoil assistance tool."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List


@dataclass
class Preset:
    """A user-defined movement configuration."""

    name: str
    vertical: float
    horizontal: float


class PresetStore:
    """Loads and saves presets to a local JSON file."""

    def __init__(self, path: Path | None = None) -> None:
        default_path = Path.home() / ".access_recoil_presets.json"
        self.path = path or default_path

    def load(self) -> List[Preset]:
        if not self.path.exists():
            return []

        try:
            content = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []

        presets: List[Preset] = []
        for row in content:
            try:
                presets.append(
                    Preset(
                        name=str(row["name"]),
                        vertical=round(float(row["vertical"]), 2),
                        horizontal=round(float(row["horizontal"]), 2),
                    )
                )
            except (KeyError, TypeError, ValueError):
                continue
        return presets

    def save(self, presets: List[Preset]) -> None:
        payload = [asdict(preset) for preset in presets]
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
