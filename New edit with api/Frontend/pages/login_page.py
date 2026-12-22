
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFrame,
    QMessageBox
)

from pages.animated_background import AnimatedBackground
from services.api_service import login_user


class LoginPage(QWidget):

    def __init__(self, on_login_success, on_go_register):
        super().__init__()

        self.on_login_success = on_login_success
        self.on_go_register = on_go_register

        # Animated Background
        self.bg = AnimatedBackground(self)

        # Main Layout
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        # Login Card
        card = QFrame()
        card.setObjectName("card")
        card.setFixedWidth(420)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(40, 40, 40, 40)
        card_layout.setSpacing(14)

        # Title
        title = QLabel("Welcome Back")
        title.setObjectName("title")

        subtitle = QLabel(
            "Sign in to continue to your dashboard"
        )
        subtitle.setObjectName("subtitle")

        # Email Input
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email address")
        self.email_input.returnPressed.connect(
            self.handle_login
        )

        # Password Input
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.password_input.returnPressed.connect(
            self.handle_login
        )

        # Login Button
        login_btn = QPushButton("LOG IN")
        login_btn.setObjectName("primaryBtn")
        login_btn.clicked.connect(
            self.handle_login
        )

        # Register Section
        register_row = QHBoxLayout()

        register_label = QLabel(
            "Don't have an account?"
        )
        register_label.setObjectName("mutedLabel")

        register_btn = QPushButton("Create Account")
        register_btn.setObjectName("linkBtn")
        register_btn.clicked.connect(
            self.on_go_register
        )

        register_row.addWidget(register_label)
        register_row.addWidget(register_btn)
        register_row.addStretch()

        # Add Widgets
        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(8)
        card_layout.addWidget(self.email_input)
        card_layout.addWidget(self.password_input)
        card_layout.addSpacing(4)
        card_layout.addWidget(login_btn)
        card_layout.addLayout(register_row)

        # Center Card
        outer.addStretch()

        center_row = QHBoxLayout()
        center_row.addStretch()
        center_row.addWidget(card)
        center_row.addStretch()

        outer.addLayout(center_row)
        outer.addStretch()

    # =====================================
    # RESIZE EVENT
    # =====================================

    def resizeEvent(self, event):

        self.bg.setGeometry(
            0,
            0,
            self.width(),
            self.height()
        )

        self.bg.lower()

        super().resizeEvent(event)

    # =====================================
    # CLEAR INPUTS
    # =====================================

    def clear_fields(self):

        self.email_input.clear()
        self.password_input.clear()

    # =====================================
    # LOGIN
    # =====================================

    def handle_login(self):

        email = self.email_input.text().strip()
        password = self.password_input.text()

        # Check Empty Fields
        if not email or not password:

            QMessageBox.warning(
                self,
                "Missing Information",
                "Please enter both email and password."
            )

            return

        # Send Request To FastAPI
        success, result = login_user(
            email,
            password
        )

        if success:

            # Create Current User Tuple
            user = (
                result["user_id"],
                result["name"],
                result["age"],
                result["email"]
            )

            self.clear_fields()

            # Go To Dashboard
            self.on_login_success(user)

        else:

            QMessageBox.critical(
                self,
                "Login Failed",
                str(result)
            )

