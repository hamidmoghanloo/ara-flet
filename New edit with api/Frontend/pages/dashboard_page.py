
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit,
    QDialog, QFormLayout, QDialogButtonBox, QMessageBox
)

from services.api_service import (
    get_all_users,
    count_users,
    update_user_profile,
    change_user_password
)


# ==========================================
# SIDEBAR
# ==========================================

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


# ==========================================
# HEADER
# ==========================================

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


# ==========================================
# FOOTER
# ==========================================

class Footer(QFrame):

    def __init__(self):
        super().__init__()

        self.setObjectName("footer")
        self.setFixedHeight(36)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 0, 28, 0)

        label = QLabel(
            "© 2026 AdminPanel — Built with PySide6"
        )
        label.setObjectName("footerLabel")

        layout.addWidget(label)
        layout.addStretch()


# ==========================================
# DASHBOARD PAGE
# ==========================================

class DashboardPage(QWidget):

    def __init__(self, current_user, on_logout):
        super().__init__()

        self.current_user = current_user
        self.on_logout = on_logout
        self.all_rows = []

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = Sidebar(
            self.load_users,
            self.logout
        )

        root.addWidget(self.sidebar)

        right_container = QWidget()

        right = QVBoxLayout(right_container)
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(0)

        display_name = (
            current_user[1] if current_user else "Admin"
        )

        self.header = Header(display_name)
        right.addWidget(self.header)

        central = QFrame()
        central.setObjectName("central")

        central_layout = QVBoxLayout(central)
        central_layout.setContentsMargins(28, 24, 28, 24)
        central_layout.setSpacing(14)

        # TOP ROW

        top_row = QHBoxLayout()

        self.stats_label = QLabel()
        self.stats_label.setObjectName("statsLabel")

        top_row.addWidget(self.stats_label)
        top_row.addStretch()

        # SEARCH

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search by name or email..."
        )
        self.search_input.setFixedWidth(260)
        self.search_input.textChanged.connect(
            self.filter_table
        )

        top_row.addWidget(self.search_input)

        # EDIT PROFILE

        edit_btn = QPushButton("Edit My Profile")
        edit_btn.setObjectName("secondaryBtn")
        edit_btn.clicked.connect(self.edit_profile)

        top_row.addWidget(edit_btn)

        # CHANGE PASSWORD

        password_btn = QPushButton("Change Password")
        password_btn.setObjectName("secondaryBtn")
        password_btn.clicked.connect(self.change_password)

        top_row.addWidget(password_btn)

        # REFRESH

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setObjectName("secondaryBtn")
        refresh_btn.clicked.connect(self.load_users)

        top_row.addWidget(refresh_btn)

        central_layout.addLayout(top_row)

        # USERS TABLE

        self.table = QTableWidget()
        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Name",
            "Age",
            "Email",
            "Registered At"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.verticalHeader().setVisible(False)

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.table.setAlternatingRowColors(True)

        central_layout.addWidget(self.table)

        right.addWidget(central)

        self.footer = Footer()
        right.addWidget(self.footer)

        root.addWidget(right_container)

        self.load_users()

    # ======================================
    # LOGOUT
    # ======================================

    def logout(self):

        self.on_logout()

    # ======================================
    # LOAD USERS
    # ======================================

    def load_users(self):

        try:
            self.all_rows = get_all_users()

            total = count_users()

            self.stats_label.setText(
                f"Total registered users: {total}"
            )

            self._populate_table(self.all_rows)

        except Exception as error:

            QMessageBox.critical(
                self,
                "Connection Error",
                f"Could not load users.\n{error}"
            )

    # ======================================
    # POPULATE TABLE
    # ======================================

    def _populate_table(self, rows):

        self.table.setRowCount(len(rows))

        for r, row in enumerate(rows):

            for c, value in enumerate(row):

                item = QTableWidgetItem(str(value))
                self.table.setItem(r, c, item)

    # ======================================
    # SEARCH
    # ======================================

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

    # ======================================
    # EDIT MY PROFILE
    # ======================================

    def edit_profile(self):

        dialog = QDialog(self)
        dialog.setWindowTitle("Edit My Profile")
        dialog.setFixedWidth(380)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        name_input = QLineEdit(str(self.current_user[1]))
        age_input = QLineEdit(str(self.current_user[2]))
        email_input = QLineEdit(str(self.current_user[3]))

        form.addRow("Full Name:", name_input)
        form.addRow("Age:", age_input)
        form.addRow("Email:", email_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addWidget(buttons)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        name = name_input.text().strip()
        age_text = age_input.text().strip()
        email = email_input.text().strip()

        if not name or not age_text or not email:

            QMessageBox.warning(
                self,
                "Missing Information",
                "Please fill in all fields."
            )
            return

        if not age_text.isdigit() or not 1 <= int(age_text) <= 120:

            QMessageBox.warning(
                self,
                "Invalid Age",
                "Age must be between 1 and 120."
            )
            return

        if "@" not in email or "." not in email:

            QMessageBox.warning(
                self,
                "Invalid Email",
                "Please enter a valid email address."
            )
            return

        success, message, updated_user = update_user_profile(
            self.current_user[0],
            name,
            int(age_text),
            email
        )

        if success:

            self.current_user = updated_user

            self.header.welcome.setText(
                f"Signed in as {self.current_user[1]}"
            )

            self.load_users()

            QMessageBox.information(
                self,
                "Success",
                message
            )

        else:

            QMessageBox.warning(
                self,
                "Update Failed",
                message
            )

    # ======================================
    # CHANGE PASSWORD
    # ======================================

    def change_password(self):

        dialog = QDialog(self)
        dialog.setWindowTitle("Change Password")
        dialog.setFixedWidth(380)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        current_input = QLineEdit()
        current_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        new_input = QLineEdit()
        new_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        confirm_input = QLineEdit()
        confirm_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        form.addRow("Current Password:", current_input)
        form.addRow("New Password:", new_input)
        form.addRow("Confirm New Password:", confirm_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        layout.addWidget(buttons)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        current_password = current_input.text()
        new_password = new_input.text()
        confirm_password = confirm_input.text()

        if not current_password or not new_password or not confirm_password:

            QMessageBox.warning(
                self,
                "Missing Information",
                "Please fill in all fields."
            )
            return

        if new_password != confirm_password:

            QMessageBox.warning(
                self,
                "Password Mismatch",
                "New passwords do not match."
            )
            return

        if len(new_password) < 8:

            QMessageBox.warning(
                self,
                "Weak Password",
                "New password must contain at least 8 characters."
            )
            return

        success, message = change_user_password(
            self.current_user[0],
            current_password,
            new_password
        )

        if success:

            QMessageBox.information(
                self,
                "Success",
                message
            )

        else:

            QMessageBox.warning(
                self,
                "Password Change Failed",
                message
            )
