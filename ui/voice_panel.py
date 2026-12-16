from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QComboBox,
                               QSlider, QPushButton, QCheckBox)
from core import settings as store


class VoicePanel(QWidget):
    preview_requested = Signal()

    def __init__(self, settings):
        super().__init__()
        self.settings = settings
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        head = QLabel("VOICE")
        head.setObjectName("status")
        layout.addWidget(head)

        self.speak = QCheckBox("Speak replies")
        self.speak.setChecked(settings["speak"])
        self.speak.toggled.connect(lambda v: self._set("speak", v))
        layout.addWidget(self.speak)

        self.combo = QComboBox()
        self.combo.addItems(["Male", "Female"])
        self.combo.setCurrentText(settings["voice"].capitalize())
        self.combo.currentTextChanged.connect(lambda t: self._set("voice", t.lower()))
        layout.addWidget(self.combo)

        self.rate_label = QLabel()
        self.rate_label.setObjectName("status")
        self.rate = QSlider(Qt.Horizontal)
        self.rate.setRange(100, 260)
        self.rate.setValue(int(settings["rate"]))
        self.rate.valueChanged.connect(self._rate)
        layout.addWidget(self.rate_label)
        layout.addWidget(self.rate)

        self.vol_label = QLabel()
        self.vol_label.setObjectName("status")
        self.vol = QSlider(Qt.Horizontal)
        self.vol.setRange(0, 100)
        self.vol.setValue(int(settings["volume"] * 100))
        self.vol.valueChanged.connect(self._vol)
        layout.addWidget(self.vol_label)
        layout.addWidget(self.vol)

        self.preview = QPushButton("Preview voice")
        self.preview.clicked.connect(self.preview_requested.emit)
        layout.addWidget(self.preview)

        self._rate(self.rate.value())
        self._vol(self.vol.value())

    def _set(self, key, value):
        self.settings[key] = value
        store.save(self.settings)

    def _rate(self, v):
        self.rate_label.setText(f"SPEED  {v}")
        self._set("rate", v)

    def _vol(self, v):
        self.vol_label.setText(f"VOLUME  {v}%")
        self._set("volume", v / 100)