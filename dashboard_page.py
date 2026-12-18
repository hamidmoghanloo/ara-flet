from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit,
    QDialog, QFormLayout, QSpinBox, QMessageBox
)

import re

import psycopg2

from db import add_user, get_all_users, update_user, update_user_password, delete_user


class AddUserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add User")
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)
        form = QFormLayout()
        self.name_input = QLineEdit()
        self.age_input = QSpinBox()
        self.age_input.setRange(1, 150)
        self.email_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        form.addRow("Full name", self.name_input)
        form.addRow("Age", self.age_input)
        form.addRow("Email", self.email_input)
        form.addRow("Password", self.password_input)
        form.addRow("Confirm password", self.confirm_input)
        layout.addLayout(form)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Cancel")
        cancel.setObjectName("secondaryBtn")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Add User")
        save.setObjectName("primaryBtn")
        save.clicked.connect(self.save_user)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)

    def save_user(self):
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text()
        if not name or not email or not password or not self.confirm_input.text():
            QMessageBox.warning(self, "Missing info", "Please fill in every field.")
            return
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            QMessageBox.warning(self, "Invalid email", "Please enter a valid email address.")
            return
        if password != self.confirm_input.text():
            QMessageBox.warning(self, "Password mismatch", "Passwords do not match.")
            return
        try:
            ok, message = add_user(name, self.age_input.value(), email, password)
        except psycopg2.Error:
            QMessageBox.critical(self, "Database error", "Could not save the user. Please check the database connection.")
            return
        if not ok:
            QMessageBox.warning(self, "Add user failed", message)
            return
        self.accept()


class EditUserDialog(QDialog):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user_id = user[0]
        self.setWindowTitle("Edit User")
        self.setMinimumWidth(420)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)
        form = QFormLayout()
        self.name_input = QLineEdit(str(user[1]))
        self.age_input = QSpinBox()
        self.age_input.setRange(1, max(150, int(user[2])))
        self.age_input.setValue(int(user[2]))
        self.email_input = QLineEdit(str(user[3]))
        form.addRow("Full name", self.name_input)
        form.addRow("Age", self.age_input)
        form.addRow("Email", self.email_input)
        layout.addLayout(form)
        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Cancel")
        cancel.setObjectName("secondaryBtn")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Save Changes")
        save.setObjectName("primaryBtn")
        save.clicked.connect(self.save_user)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)

    def save_user(self):
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        if not name or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            QMessageBox.warning(self, "Invalid details", "Enter a name and a valid email address.")
            return
        try:
            ok, message = update_user(self.user_id, name, self.age_input.value(), email)
        except psycopg2.Error:
            QMessageBox.critical(self, "Database error", "Could not update the user. Please check the database connection.")
            return
        if not ok:
            QMessageBox.warning(self, "Edit user failed", message)
            return
        self.accept()


class ChangePasswordDialog(QDialog):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user_id = user[0]
        self.setWindowTitle("Change Password")
        self.setMinimumWidth(420)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)
        layout.addWidget(QLabel(f"User: {user[1]} ({user[3]})"))
        form = QFormLayout()
        self.password_input = QLineEdit()
        self.confirm_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setEchoMode(QLineEdit.Password)
        form.addRow("New password", self.password_input)
        form.addRow("Confirm password", self.confirm_input)
        layout.addLayout(form)
        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Cancel")
        cancel.setObjectName("secondaryBtn")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Change Password")
        save.setObjectName("primaryBtn")
        save.clicked.connect(self.save_password)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        layout.addLayout(buttons)

    def save_password(self):
        password = self.password_input.text()
        if not password or password != self.confirm_input.text():
            QMessageBox.warning(self, "Invalid password", "Enter a password and make sure both entries match.")
            return
        try:
            ok, message = update_user_password(self.user_id, password)
        except psycopg2.Error:
            QMessageBox.critical(self, "Database error", "Could not change the password. Please check the database connection.")
            return
        if not ok:
            QMessageBox.warning(self, "Change password failed", message)
            return
        self.accept()


class Sidebar(QFrame):
    def __init__(self, on_nav_users, on_logout):
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(220)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 30, 20, 20)
        layout.setSpacing(8)

        logo = QLabel("\u2b21  AdminPanel")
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

        welcome = QLabel(f"Signed in as {user_name}")
        welcome.setObjectName("headerWelcome")

        layout.addWidget(title)
        layout.addStretch()
        layout.addWidget(welcome)


class Footer(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("footer")
        self.setFixedHeight(36)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 0, 28, 0)

        label = QLabel("\u00a9 2026 AdminPanel \u2014 Built with PySide6")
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

        add_btn = QPushButton("Add User")
        add_btn.setObjectName("primaryBtn")
        add_btn.clicked.connect(self.show_add_user)
        top_row.addWidget(add_btn)

        central_layout.addLayout(top_row)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Name", "Age", "Email", "Password", "Registered At", "Actions"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.Fixed)
        self.table.setColumnWidth(6, 250)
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

    def show_add_user(self):
        dialog = AddUserDialog(self)
        if dialog.exec() == QDialog.Accepted:
            self.search_input.clear()
            self.load_users()
            QMessageBox.information(self, "Success", "Account created successfully.")

    def edit_user(self, user):
        dialog = EditUserDialog(user, self)
        if dialog.exec() == QDialog.Accepted:
            self.load_users()
            QMessageBox.information(self, "Success", "User details updated.")

    def change_password(self, user):
        dialog = ChangePasswordDialog(user, self)
        if dialog.exec() == QDialog.Accepted:
            self.load_users()
            QMessageBox.information(self, "Success", "Password changed successfully.")

    def delete_user(self, user):
        answer = QMessageBox.question(
            self, "Delete User",
            f"Permanently delete {user[1]} ({user[3]})? This cannot be undone.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        try:
            ok, message = delete_user(user[0])
        except psycopg2.Error:
            QMessageBox.critical(self, "Database error", "Could not delete the user. Please check the database connection.")
            return
        if not ok:
            QMessageBox.warning(self, "Delete user failed", message)
            return
        self.load_users()
        QMessageBox.information(self, "Success", message)

    def load_users(self):
        try:
            self.all_rows = get_all_users()
        except psycopg2.Error:
            QMessageBox.critical(self, "Database error", "Could not refresh users. Please check the database connection.")
            return
        self.stats_label.setText(f"Total registered users: {len(self.all_rows)}")
        self.filter_table(self.search_input.text())

    def _populate_table(self, rows):
        self.table.setRowCount(0)
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                self.table.setItem(r, c, item)
            actions = QWidget()
            layout = QHBoxLayout(actions)
            layout.setContentsMargins(4, 2, 4, 2)
            layout.setSpacing(4)
            user = row[:4]
            for label, style, action in (
                ("Edit", "actionBtn", self.edit_user),
                ("Change Password", "actionBtn", self.change_password),
                ("Delete", "deleteBtn", self.delete_user),
            ):
                button = QPushButton(label)
                button.setObjectName(style)
                button.clicked.connect(lambda checked=False, action=action, user=user: action(user))
                layout.addWidget(button)
            self.table.setCellWidget(r, 6, actions)
            self.table.setRowHeight(r, 40)

    def filter_table(self, text):
        text = text.lower().strip()
        if not text:
            self._populate_table(self.all_rows)
            return
        filtered = [
            row for row in self.all_rows
            if text in row[1].lower() or text in row[3].lower()
        ]
        self._populate_table(filtered)
