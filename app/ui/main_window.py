"""Main UI for the accessibility recoil assistance desktop application."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSlider,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app.core.mouse_controller import MouseAssistEngine
from app.core.presets import Preset, PresetStore


@dataclass
class SliderConfig:
    min_value: int
    max_value: int
    scale: int


class MainWindow(QMainWindow):
    hotkey_toggled = pyqtSignal()

    def __init__(self, engine: MouseAssistEngine, preset_store: PresetStore) -> None:
        super().__init__()
        self.engine = engine
        self.preset_store = preset_store
        self.presets: List[Preset] = self.preset_store.load()

        self.vertical_cfg = SliderConfig(min_value=0, max_value=100000, scale=10000)
        self.horizontal_cfg = SliderConfig(min_value=-50000, max_value=50000, scale=10000)

        self.setWindowTitle("Accessibility Recoil Assistance Tool")
        self.setMinimumSize(760, 560)

        self.hotkey_toggled.connect(self._toggle_enabled)

        self._build_ui()
        self._apply_styles()
        self._refresh_preset_list()
        self._sync_engine_values()

    def _build_ui(self) -> None:
        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(24, 24, 24, 24)
        root_layout.setSpacing(16)

        title = QLabel("Accessibility Recoil Assistance Tool")
        title.setObjectName("title")

        subtitle = QLabel(
            "Designed to support users with disabilities that affect fine motor control."
        )
        subtitle.setWordWrap(True)
        subtitle.setObjectName("subtitle")

        self.status_label = QLabel("Status: OFF (toggle key: F12)")
        self.status_label.setObjectName("status")

        tabs = QTabWidget()
        tabs.addTab(self._build_control_tab(), "Controls")
        tabs.addTab(self._build_presets_tab(), "Presets")

        root_layout.addWidget(title)
        root_layout.addWidget(subtitle)
        root_layout.addWidget(self.status_label)
        root_layout.addWidget(tabs)

        self.setCentralWidget(root)

    def _build_control_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(18)

        control_card = QFrame()
        control_layout = QVBoxLayout(control_card)
        control_layout.setSpacing(14)

        self.vertical_value = QLabel("0.0000")
        self.vertical_slider = QSlider(Qt.Orientation.Horizontal)
        self.vertical_slider.setRange(self.vertical_cfg.min_value, self.vertical_cfg.max_value)
        self.vertical_slider.valueChanged.connect(self._sync_engine_values)

        vertical_header = QHBoxLayout()
        vertical_header.addWidget(QLabel("Vertical Pull (Downward)"))
        vertical_header.addStretch(1)
        vertical_header.addWidget(self.vertical_value)

        self.horizontal_value = QLabel("0.0000 (center)")
        self.horizontal_slider = QSlider(Qt.Orientation.Horizontal)
        self.horizontal_slider.setRange(
            self.horizontal_cfg.min_value, self.horizontal_cfg.max_value
        )
        self.horizontal_slider.setValue(0)
        self.horizontal_slider.valueChanged.connect(self._sync_engine_values)

        horizontal_header = QHBoxLayout()
        horizontal_header.addWidget(QLabel("Horizontal Pull (Left/Right)"))
        horizontal_header.addStretch(1)
        horizontal_header.addWidget(self.horizontal_value)

        direction_hint = QLabel("Left ← negative | 0 center | positive → right")
        direction_hint.setObjectName("hint")

        self.toggle_button = QPushButton("Enable (F12)")
        self.toggle_button.clicked.connect(self._toggle_enabled)

        control_layout.addLayout(vertical_header)
        control_layout.addWidget(self.vertical_slider)
        control_layout.addLayout(horizontal_header)
        control_layout.addWidget(self.horizontal_slider)
        control_layout.addWidget(direction_hint)
        control_layout.addWidget(self.toggle_button)

        layout.addWidget(control_card)
        layout.addStretch(1)
        return tab

    def _build_presets_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)

        card = QFrame()
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(12)

        form = QFormLayout()
        self.preset_name = QLineEdit()
        self.preset_name.setPlaceholderText("Preset name")
        form.addRow("Name", self.preset_name)

        self.preset_list = QListWidget()
        self.preset_list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

        actions = QHBoxLayout()
        save_button = QPushButton("Save Current")
        save_button.clicked.connect(self._save_preset)

        load_button = QPushButton("Load Selected")
        load_button.clicked.connect(self._load_selected_preset)

        delete_button = QPushButton("Delete Selected")
        delete_button.clicked.connect(self._delete_selected_preset)

        actions.addWidget(save_button)
        actions.addWidget(load_button)
        actions.addWidget(delete_button)

        card_layout.addLayout(form)
        card_layout.addWidget(self.preset_list)
        card_layout.addLayout(actions)

        layout.addWidget(card)
        return tab

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            QWidget {
                color: #f4f0ff;
                font-size: 14px;
            }
            QMainWindow {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #39125d,
                    stop: 0.55 #180728,
                    stop: 1 #050207
                );
            }
            #title {
                font-size: 24px;
                font-weight: 700;
            }
            #subtitle {
                color: #ccb7f6;
            }
            #status {
                border: 1px solid #6e38a5;
                border-radius: 12px;
                padding: 8px 12px;
                background-color: rgba(36, 11, 58, 0.66);
            }
            QFrame {
                border-radius: 18px;
                background-color: rgba(32, 16, 47, 0.72);
                border: 1px solid #562a88;
                padding: 14px;
            }
            QPushButton {
                border-radius: 12px;
                border: 1px solid #7e3fc2;
                background-color: #6b30ab;
                padding: 8px 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #8244c9;
            }
            QSlider::groove:horizontal {
                height: 8px;
                border-radius: 4px;
                background: #2e173f;
            }
            QSlider::sub-page:horizontal {
                background: #8a40d6;
                border-radius: 4px;
            }
            QSlider::add-page:horizontal {
                background: #211229;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                width: 18px;
                margin: -6px 0;
                border-radius: 9px;
                background: #f6ecff;
                border: 1px solid #8a40d6;
            }
            QTabWidget::pane {
                border: 1px solid #562a88;
                border-radius: 14px;
                padding: 8px;
                background-color: rgba(20, 9, 30, 0.72);
            }
            QTabBar::tab {
                border-radius: 10px;
                padding: 8px 14px;
                margin-right: 6px;
                background-color: #2b183e;
            }
            QTabBar::tab:selected {
                background-color: #7338b5;
            }
            QLineEdit, QListWidget {
                border-radius: 10px;
                border: 1px solid #6e38a5;
                background-color: #12091a;
                padding: 6px;
            }
            #hint {
                color: #bc9eed;
                font-size: 12px;
            }
            """
        )

    def _sync_engine_values(self) -> None:
        vertical = self.vertical_slider.value() / self.vertical_cfg.scale
        horizontal = self.horizontal_slider.value() / self.horizontal_cfg.scale

        self.engine.set_strength(vertical=vertical, horizontal=horizontal)
        self.vertical_value.setText(f"{vertical:.4f}")

        if horizontal < 0:
            direction = "left"
        elif horizontal > 0:
            direction = "right"
        else:
            direction = "center"

        self.horizontal_value.setText(f"{horizontal:.4f} ({direction})")

    def _toggle_enabled(self) -> None:
        enabled = self.engine.toggle_enabled()
        status = "ON" if enabled else "OFF"
        button_text = "Disable (F12)" if enabled else "Enable (F12)"
        self.status_label.setText(f"Status: {status} (toggle key: F12)")
        self.toggle_button.setText(button_text)

    def _save_preset(self) -> None:
        name = self.preset_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing Name", "Please enter a preset name.")
            return

        preset = Preset(
            name=name,
            vertical=round(self.vertical_slider.value() / self.vertical_cfg.scale, 2),
            horizontal=round(self.horizontal_slider.value() / self.horizontal_cfg.scale, 2),
        )

        self.presets = [p for p in self.presets if p.name.lower() != name.lower()]
        self.presets.append(preset)
        self.presets.sort(key=lambda item: item.name.lower())
        self.preset_store.save(self.presets)
        self._refresh_preset_list()
        self.preset_name.clear()

    def _load_selected_preset(self) -> None:
        item = self.preset_list.currentItem()
        if item is None:
            QMessageBox.information(self, "No Selection", "Select a preset to load.")
            return

        preset = item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(preset, Preset):
            return

        self._animate_slider_to(self.vertical_slider, int(preset.vertical * self.vertical_cfg.scale))
        self._animate_slider_to(
            self.horizontal_slider, int(preset.horizontal * self.horizontal_cfg.scale)
        )

    def _delete_selected_preset(self) -> None:
        item = self.preset_list.currentItem()
        if item is None:
            QMessageBox.information(self, "No Selection", "Select a preset to delete.")
            return

        preset = item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(preset, Preset):
            return

        self.presets = [p for p in self.presets if p.name != preset.name]
        self.preset_store.save(self.presets)
        self._refresh_preset_list()

    def _refresh_preset_list(self) -> None:
        self.preset_list.clear()
        for preset in self.presets:
            row = QListWidgetItem(
                f"{preset.name}  |  V:{preset.vertical:.2f}  H:{preset.horizontal:.2f}"
            )
            row.setData(Qt.ItemDataRole.UserRole, preset)
            self.preset_list.addItem(row)

    def _animate_slider_to(self, slider: QSlider, target: int) -> None:
        # Keep an animation reference on the slider to avoid garbage collection.
        anim = QPropertyAnimation(slider, b"value", self)
        anim.setDuration(280)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.setStartValue(slider.value())
        anim.setEndValue(target)
        slider._active_animation = anim  # type: ignore[attr-defined]
        anim.start()
