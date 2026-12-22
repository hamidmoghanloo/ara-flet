
import os
import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QStackedWidget
)

from pages.login_page import LoginPage
from pages.register_page import RegisterPage
from pages.dashboard_page import DashboardPage


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("AdminPanel")
        self.setMinimumSize(1200, 800)
        self.resize(1280, 820)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.show_login_page()

    def show_login_page(self):

        self.login_page = LoginPage(
            on_login_success=self.show_dashboard_page,
            on_go_register=self.show_register_page
        )

        self.stack.addWidget(self.login_page)
        self.stack.setCurrentWidget(self.login_page)

    def show_register_page(self):

        self.register_page = RegisterPage(
            on_register_success=self.show_login_page,
            on_go_login=self.show_login_page
        )

        self.stack.addWidget(self.register_page)
        self.stack.setCurrentWidget(self.register_page)

    def show_dashboard_page(self, user):

        self.dashboard_page = DashboardPage(
            current_user=user,
            on_logout=self.show_login_page
        )

        self.stack.addWidget(self.dashboard_page)
        self.stack.setCurrentWidget(self.dashboard_page)


def main():

    app = QApplication(sys.argv)

    app.setStyle("Fusion")

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    qss_path = os.path.join(
        BASE_DIR,
        "style.qss"
    )

    with open(
        qss_path,
        "r",
        encoding="utf-8"
    ) as f:

        app.setStyleSheet(f.read())

    window = MainWindow()
    window.show()

    sys.exit(app.exec())



if __name__ == "__main__":
    main()
