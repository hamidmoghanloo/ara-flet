import os
import sys

import psycopg2
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox, QStackedWidget

from db import init_db
from i18n import tr, translator
from login_page import LoginPage
from register_page import RegisterPage
from dashboard_page import DashboardPage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(1200, 800)
        self.resize(1280, 820)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.login_page = LoginPage(self.handle_login_success, self.show_register)
        self.register_page = RegisterPage(self.show_login, self.show_login)

        self.stack.addWidget(self.login_page)
        self.stack.addWidget(self.register_page)
        self.dashboard_page = None

        translator.language_changed.connect(self.update_title)
        self.show_login()

    def update_title(self, *_):
        self.setWindowTitle(tr(self._title_key))

    def _go(self, widget, title_key):
        self._title_key = title_key
        self.stack.setCurrentWidget(widget)
        self.update_title()

    def show_register(self):
        self._go(self.register_page, "win_register")

    def show_login(self):
        self._go(self.login_page, "win_login")

    def handle_login_success(self, user):
        self.dashboard_page = DashboardPage(user, self.handle_logout)
        self.stack.addWidget(self.dashboard_page)
        self._go(self.dashboard_page, "win_dashboard")

    def handle_logout(self):
        self.show_login()
        if self.dashboard_page is not None:
            self.stack.removeWidget(self.dashboard_page)
            self.dashboard_page.deleteLater()
            self.dashboard_page = None


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    qss_path = os.path.join(BASE_DIR, "style.qss")
    with open(qss_path, "r", encoding="utf-8") as f:
        app.setStyleSheet(f.read())

    try:
        init_db()
    except psycopg2.Error as error:
        QMessageBox.critical(
            None, "Database error",
            f"Could not connect to PostgreSQL.\n\nCheck DB_HOST, DB_NAME, DB_USER "
            f"and DB_PASSWORD in db.py.\n\n{error}"
        )
        sys.exit(1)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
