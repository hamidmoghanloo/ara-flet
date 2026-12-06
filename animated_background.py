import random

from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QRadialGradient
from PySide6.QtWidgets import QWidget


class AnimatedBackground(QWidget):
    """Dark blue gradient with softly glowing floating dots."""

    PARTICLE_COUNT = 45

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.particles = []

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(33)

    def _spawn(self, width, height):
        return {
            "x": random.uniform(0, width),
            "y": random.uniform(0, height),
            "r": random.uniform(3, 9),
            "vx": random.uniform(-0.4, 0.4),
            "vy": random.uniform(-0.4, 0.4),
            "a": random.randint(60, 140),
        }

    def resizeEvent(self, event):
        if not self.particles:
            self.particles = [
                self._spawn(max(self.width(), 1), max(self.height(), 1))
                for _ in range(self.PARTICLE_COUNT)
            ]
        super().resizeEvent(event)

    def _tick(self):
        if not self.isVisible():
            return
        w, h = self.width(), self.height()
        for p in self.particles:
            p["x"] = (p["x"] + p["vx"]) % max(w, 1)
            p["y"] = (p["y"] + p["vy"]) % max(h, 1)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0.0, QColor("#050912"))
        gradient.setColorAt(1.0, QColor("#0b1f44"))
        painter.fillRect(self.rect(), gradient)

        painter.setPen(Qt.NoPen)
        for p in self.particles:
            radius = p["r"] * 4
            glow = QRadialGradient(QPointF(p["x"], p["y"]), radius)
            glow.setColorAt(0.0, QColor(77, 163, 255, p["a"]))
            glow.setColorAt(1.0, QColor(77, 163, 255, 0))
            painter.setBrush(QBrush(glow))
            painter.drawEllipse(QPointF(p["x"], p["y"]), radius, radius)
