import math
import psutil
from datetime import datetime
from PySide6.QtCore import Qt, QTimer, QRectF, QPointF
from PySide6.QtGui import QPainter, QPen, QColor, QRadialGradient, QBrush
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar


class ReactorWidget(QWidget):
    """Animated JARVIS-style ring. States: idle, thinking, speaking."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(240, 240)
        self.angle = 0.0
        self.pulse = 0.0
        self.state = "idle"
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(33)

    def set_state(self, state):
        self.state = state

    def tick(self):
        speed = {"idle": 1.0, "thinking": 4.0, "speaking": 2.5}.get(self.state, 1.0)
        self.angle = (self.angle + speed) % 360
        self.pulse += 0.06 * speed
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        c = QPointF(w / 2, h / 2)
        r = min(w, h) / 2 - 12
        pulse = (math.sin(self.pulse) + 1) / 2

        # glowing core
        g = QRadialGradient(c, r * 0.55)
        g.setColorAt(0, QColor(0, 229, 255, int(110 + 110 * pulse)))
        g.setColorAt(1, QColor(0, 229, 255, 0))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(g))
        p.drawEllipse(c, r * 0.55, r * 0.55)

        p.setBrush(Qt.NoBrush)

        # outer segmented ring (rotates forward)
        pen = QPen(QColor(0, 229, 255, 230), 4)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        rect = QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r)
        for i in range(3):
            start = self.angle + i * 120
            p.drawArc(rect, int(start * 16), int(80 * 16))

        # middle segmented ring (rotates backward)
        r2 = r * 0.78
        pen = QPen(QColor(0, 170, 210, 200), 3)
        pen.setCapStyle(Qt.RoundCap)
        p.setPen(pen)
        rect2 = QRectF(c.x() - r2, c.y() - r2, 2 * r2, 2 * r2)
        for i in range(4):
            start = -self.angle * 1.5 + i * 90
            p.drawArc(rect2, int(start * 16), int(55 * 16))

        # thin inner circle
        r3 = r * 0.58
        p.setPen(QPen(QColor(0, 229, 255, 120), 1))
        p.drawEllipse(c, r3, r3)

        # tick marks
        p.save()
        p.translate(c)
        p.setPen(QPen(QColor(0, 229, 255, 90), 1))
        for i in range(60):
            p.drawLine(QPointF(r * 0.9, 0), QPointF(r * 0.95, 0))
            p.rotate(6)
        p.restore()

        # center dot
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(200, 250, 255, int(180 + 70 * pulse)))
        p.drawEllipse(c, r * 0.08, r * 0.08)


class StatsPanel(QWidget):
    """Clock + CPU / RAM / battery, refreshed every second."""

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.clock = QLabel("")
        self.clock.setObjectName("clock")
        self.clock.setAlignment(Qt.AlignCenter)
        self.date = QLabel("")
        self.date.setObjectName("status")
        self.date.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.clock)
        layout.addWidget(self.date)

        self.cpu_label, self.cpu_bar = self._row(layout, "CPU")
        self.ram_label, self.ram_bar = self._row(layout, "RAM")
        self.bat_label, self.bat_bar = self._row(layout, "BATTERY")

        psutil.cpu_percent(interval=None)  # prime the first reading
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(1000)
        self.refresh()

    def _row(self, layout, name):
        label = QLabel(name)
        label.setObjectName("status")
        bar = QProgressBar()
        bar.setRange(0, 100)
        bar.setTextVisible(False)
        bar.setFixedHeight(10)
        layout.addWidget(label)
        layout.addWidget(bar)
        return label, bar

    def refresh(self):
        now = datetime.now()
        self.clock.setText(now.strftime("%H:%M:%S"))
        self.date.setText(now.strftime("%A, %d %B %Y"))

        cpu = psutil.cpu_percent(interval=None)
        self.cpu_label.setText(f"CPU  {cpu:.0f}%")
        self.cpu_bar.setValue(int(cpu))

        ram = psutil.virtual_memory().percent
        self.ram_label.setText(f"RAM  {ram:.0f}%")
        self.ram_bar.setValue(int(ram))

        bat = psutil.sensors_battery()
        if bat is None:
            self.bat_label.setText("BATTERY  not detected")
            self.bat_bar.setValue(0)
        else:
            charging = "  (charging)" if bat.power_plugged else ""
            self.bat_label.setText(f"BATTERY  {bat.percent:.0f}%{charging}")
            self.bat_bar.setValue(int(bat.percent))