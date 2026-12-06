import random

from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPixmap

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O/1/I to avoid confusion


def generate_code(length=5):
    return "".join(random.choice(ALPHABET) for _ in range(length))


def draw_captcha(code, width=170, height=56):
    pixmap = QPixmap(width, height)
    pixmap.fill(QColor("#0b1424"))

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    for _ in range(7):
        pen = QPen(QColor(random.randint(40, 120), random.randint(100, 180), 255, 130))
        pen.setWidth(random.randint(1, 2))
        painter.setPen(pen)
        painter.drawLine(
            random.randint(0, width), random.randint(0, height),
            random.randint(0, width), random.randint(0, height),
        )

    painter.setFont(QFont("Consolas", 22, QFont.Bold))
    step = width / (len(code) + 1)
    for i, char in enumerate(code):
        painter.save()
        painter.translate(step * (i + 1), height / 2 + random.randint(-5, 5))
        painter.rotate(random.randint(-22, 22))
        painter.setPen(QColor(random.randint(130, 255), random.randint(170, 255), 255))
        painter.drawText(-10, 9, char)
        painter.restore()

    painter.setPen(QColor(120, 170, 255, 150))
    for _ in range(40):
        painter.drawPoint(random.randint(0, width), random.randint(0, height))

    painter.end()
    return pixmap
