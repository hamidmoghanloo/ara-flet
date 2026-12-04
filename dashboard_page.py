
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView,
    QLineEdit, QDialog, QFormLayout, QDialogButtonBox,
    QMessageBox, QToolButton, QMenu
)

from db import (
    get_all_users,
    count_users,
    get_user_by_id,
    update_user_profile,
    reset_user_password
)


class Sidebar(QFrame):
    def __init__(self, on_nav_users, on_logout):
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(220)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 30, 20, 20)
        layout.setSpacing(8)

        logo = QLabel("⬡  AdminPanel")
        logo.setObjectName("logo")
        layout.addWidget(logo)
        layout.addSpacing(30)

        section_label = QLabel("MAIN")
        section_label.setObjectName("navSection")
        layout.addWidget(section_label)

        users_btn = QPushButton("  Registered Users")
        users_btn.setObjectName("navBtn")
        users_btn.setCheckable(True)
        users_btn.setChecked(True)
        users_btn.clicked.connect(on_nav_users)
        layout.addWidget(users_btn)

        layout.addStretch()

        logout_btn = QPushButton("  Log Out")
        logout_btn.setObjectName("logoutBtn")
        logout_btn.clicked.connect(on_logout)
        layout.addWidget(logout_btn)


class Header(QFrame):
    def __init__(self, user_name):
        super().__init__()
        self.setObjectName("header")
        self.setFixedHeight(70)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 0, 28, 0)

        title = QLabel("Dashboard")
        title.setObjectName("headerTitle")

        self.welcome = QLabel(f"Signed in as {user_name}")
        self.welcome.setObjectName("headerWelcome")

        layout.addWidget(title)
        layout.addStretch()
        layout.addWidget(self.welcome)

    def set_user_name(self, name):
        self.welcome.setText(f"Signed in as {name}")


class Footer(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("footer")
        self.setFixedHeight(36)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 0, 28, 0)

        label = QLabel("© 2026 AdminPanel — Built with PySide6")
        label.setObjectName("footerLabel")

        layout.addWidget(label)
        layout.addStretch()


class DashboardPage(QWidget):
    def __init__(self, current_user, on_logout):
        super().__init__()

        self.current_user = current_user
        self.on_logout = on_logout
        self.all_rows = []

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = Sidebar(self.load_users, on_logout)
        root.addWidget(self.sidebar)

        right_container = QWidget()
        right = QVBoxLayout(right_container)
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(0)

        display_name = current_user[1] if current_user else "Admin"
        self.header = Header(display_name)
        right.addWidget(self.header)

        central = QFrame()
        central.setObjectName("central")

        central_layout = QVBoxLayout(central)
        central_layout.setContentsMargins(28, 24, 28, 24)
        central_layout.setSpacing(14)

        top_row = QHBoxLayout()

        self.stats_label = QLabel()
        self.stats_label.setObjectName("statsLabel")
        top_row.addWidget(self.stats_label)

        top_row.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name or email...")
        self.search_input.setFixedWidth(260)
        self.search_input.textChanged.connect(self.filter_table)
        top_row.addWidget(self.search_input)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setObjectName("secondaryBtn")
        refresh_btn.clicked.connect(self.load_users)
        top_row.addWidget(refresh_btn)

        central_layout.addLayout(top_row)

        self.table = QTableWidget()
        self.table.setColumnCount(6)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Name",
            "Age",
            "Email",
            "Registered At",
            "Actions"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.table.horizontalHeader().setSectionResizeMode(
            5, QHeaderView.ResizeToContents
        )

        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)

        central_layout.addWidget(self.table)

        right.addWidget(central)

        self.footer = Footer()
        right.addWidget(self.footer)

        root.addWidget(right_container)

        self.load_users()

    # ---------------- USERS TABLE ----------------

    def load_users(self):
        self.all_rows = get_all_users()

        self.stats_label.setText(
            f"Total registered users: {count_users()}"
        )

        self.filter_table(self.search_input.text())

    def _populate_table(self, rows):
        self.table.setRowCount(len(rows))

        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                self.table.setItem(r, c, item)

            user_id = int(row[0])

            # Three dots menu
            menu_button = QToolButton()
            menu_button.setText("⋮")
            menu_button.setToolTip("User options")
            menu_button.setCursor(__import__("PySide6.QtCore").QtCore.Qt.PointingHandCursor)
            menu_button.setFixedSize(36, 28)
            menu_button.setStyleSheet("""
                QToolButton {
                    border: none;
                    font-size: 22px;
                    font-weight: bold;
                    border-radius: 5px;
                }
                QToolButton:hover {
                    background-color: #dddddd;
                }
            """)

            menu_button.clicked.connect(
                lambda checked=False, uid=user_id, btn=menu_button:
                self.open_user_menu(uid, btn)
            )

            self.table.setCellWidget(r, 5, menu_button)

    def filter_table(self, text):
        text = text.lower().strip()

        if not text:
            self._populate_table(self.all_rows)
            return

        filtered = [
            row for row in self.all_rows
            if text in str(row[1]).lower()
            or text in str(row[3]).lower()
        ]

        self._populate_table(filtered)

    # ---------------- THREE DOTS MENU ----------------

    def open_user_menu(self, user_id, button):
        menu = QMenu(self)

        change_username_action = menu.addAction("Change Username")
        change_password_action = menu.addAction("Change Password")

        selected_action = menu.exec(
            button.mapToGlobal(button.rect().bottomLeft())
        )

        if selected_action == change_username_action:
            self.change_username(user_id)

        elif selected_action == change_password_action:
            self.change_user_password(user_id)

    # ---------------- CHANGE USERNAME ----------------

    def change_username(self, user_id):
        user = get_user_by_id(user_id)

        if not user:
            QMessageBox.warning(self, "Error", "User not found.")
            self.load_users()
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Change Username")
        dialog.setMinimumWidth(350)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        name_input = QLineEdit(str(user[1]))
        form.addRow("New Username:", name_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addWidget(buttons)

        if dialog.exec() != QDialog.Accepted:
            return

        new_name = name_input.text().strip()

        if not new_name:
            QMessageBox.warning(
                self, "Invalid Username", "Username cannot be empty."
            )
            return

        success, message = update_user_profile(
            user_id,
            new_name,
            user[2],
            user[3]
        )

        if success:
            if self.current_user and int(self.current_user[0]) == user_id:
                self.current_user = get_user_by_id(user_id)
                if self.current_user:
                    self.header.set_user_name(self.current_user[1])

            QMessageBox.information(
                self, "Success", "Username changed successfully."
            )
            self.load_users()

        else:
            QMessageBox.warning(self, "Error", str(message))

    # ---------------- CHANGE PASSWORD ----------------

    def change_user_password(self, user_id):
        user = get_user_by_id(user_id)

        if not user:
            QMessageBox.warning(self, "Error", "User not found.")
            self.load_users()
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Change Password")
        dialog.setMinimumWidth(350)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        new_password = QLineEdit()
        new_password.setEchoMode(QLineEdit.Password)

        confirm_password = QLineEdit()
        confirm_password.setEchoMode(QLineEdit.Password)

        form.addRow("New Password:", new_password)
        form.addRow("Confirm Password:", confirm_password)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addWidget(buttons)

        if dialog.exec() != QDialog.Accepted:
            return

        password = new_password.text()
        confirmation = confirm_password.text()

        if not password or not confirmation:
            QMessageBox.warning(
                self, "Error", "Please fill in both password fields."
            )
            return

        if password != confirmation:
            QMessageBox.warning(
                self, "Error", "Passwords do not match."
            )
            return

        success, message = reset_user_password(user_id, password)

        if success:
            QMessageBox.information(
                self, "Success", "Password changed successfully."
            )
        else:
            QMessageBox.warning(self, "Error", str(message))
