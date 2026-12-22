
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView,
    QLineEdit, QDialog, QFormLayout, QDialogButtonBox,
    QMessageBox, QComboBox
)

from db import (
    get_all_users_with_roles,
    count_users,
    admin_add_user,
    admin_update_user,
    admin_change_user_password,
    admin_delete_user
)

from dashboard_page import Sidebar, Header, Footer


class AdminDashboardPage(QWidget):

    def __init__(self, current_user, on_logout):
        super().__init__()

        self.current_user = current_user
        self.on_logout = on_logout
        self.all_rows = []

        # Main layout
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Sidebar
        self.sidebar = Sidebar(self.load_users, on_logout)
        root.addWidget(self.sidebar)

        # Right container
        right_container = QWidget()

        right = QVBoxLayout(right_container)
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(0)

        # Header
        display_name = current_user[1]

        self.header = Header(display_name)
        self.header.findChild(QLabel, "headerTitle").setText(
            "Admin Dashboard"
        )

        right.addWidget(self.header)

        # Central area
        central = QFrame()
        central.setObjectName("central")

        central_layout = QVBoxLayout(central)
        central_layout.setContentsMargins(28, 24, 28, 24)
        central_layout.setSpacing(14)

        # Top row
        top_row = QHBoxLayout()

        self.stats_label = QLabel()
        self.stats_label.setObjectName("statsLabel")

        top_row.addWidget(self.stats_label)
        top_row.addStretch()

        # Search
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search by name or email..."
        )
        self.search_input.setFixedWidth(240)
        self.search_input.textChanged.connect(
            self.filter_table
        )

        top_row.addWidget(self.search_input)

        # Add user button
        add_btn = QPushButton("Add User")
        add_btn.setObjectName("primaryBtn")
        add_btn.clicked.connect(self.add_user)

        top_row.addWidget(add_btn)

        # Edit user button
        edit_btn = QPushButton("Edit User")
        edit_btn.setObjectName("secondaryBtn")
        edit_btn.clicked.connect(self.edit_user)

        top_row.addWidget(edit_btn)

        # Change password button
        password_btn = QPushButton("Change Password")
        password_btn.setObjectName("secondaryBtn")
        password_btn.clicked.connect(
            self.change_user_password
        )

        top_row.addWidget(password_btn)

        # Delete button
        delete_btn = QPushButton("Delete User")
        delete_btn.setObjectName("secondaryBtn")
        delete_btn.clicked.connect(self.delete_user)

        top_row.addWidget(delete_btn)

        # Refresh button
        refresh_btn = QPushButton("Refresh")
        refresh_btn.setObjectName("secondaryBtn")
        refresh_btn.clicked.connect(self.load_users)

        top_row.addWidget(refresh_btn)

        central_layout.addLayout(top_row)

        # Users table
        self.table = QTableWidget()

        self.table.setColumnCount(6)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Name",
            "Age",
            "Email",
            "Registered At",
            "Role"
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

        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        self.table.setAlternatingRowColors(True)

        central_layout.addWidget(self.table)

        right.addWidget(central)

        # Footer
        self.footer = Footer()
        right.addWidget(self.footer)

        root.addWidget(right_container)

        # Load users
        self.load_users()

    # ======================================
    # LOAD USERS
    # ======================================

    def load_users(self):

        try:
            self.all_rows = get_all_users_with_roles()

            total = count_users()

            self.stats_label.setText(
                f"Total registered users: {total}"
            )

            self.filter_table(
                self.search_input.text()
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Database Error",
                f"Could not load users:\n{error}"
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
            if text in row[1].lower()
            or text in row[3].lower()
        ]

        self._populate_table(filtered)

    # ======================================
    # GET SELECTED USER
    # ======================================

    def get_selected_user(self):

        selected_row = self.table.currentRow()

        if selected_row < 0:

            QMessageBox.warning(
                self,
                "No User Selected",
                "Please select a user from the table."
            )

            return None

        user_id_item = self.table.item(selected_row, 0)

        if user_id_item is None:
            return None

        user_id = int(user_id_item.text())

        for user in self.all_rows:

            if user[0] == user_id:
                return user

        return None

    # ======================================
    # ADD USER
    # ======================================

    def add_user(self):

        dialog = QDialog(self)
        dialog.setWindowTitle("Add New User")
        dialog.setFixedWidth(400)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        name_input = QLineEdit()
        age_input = QLineEdit()
        email_input = QLineEdit()
        password_input = QLineEdit()
        password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        role_input = QComboBox()
        role_input.addItems(["user", "admin"])

        form.addRow("Full Name:", name_input)
        form.addRow("Age:", age_input)
        form.addRow("Email:", email_input)
        form.addRow("Password:", password_input)
        form.addRow("Role:", role_input)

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
        password = password_input.text()
        role = role_input.currentText()

        # Validation
        if not name or not age_text or not email or not password:

            QMessageBox.warning(
                self,
                "Missing Information",
                "Please fill in all fields."
            )
            return

        if len(name) < 2:

            QMessageBox.warning(
                self,
                "Invalid Name",
                "Name must contain at least 2 characters."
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

        if len(password) < 8:

            QMessageBox.warning(
                self,
                "Weak Password",
                "Password must contain at least 8 characters."
            )
            return

        success, message = admin_add_user(
            name,
            int(age_text),
            email,
            password,
            role
        )

        if success:

            self.load_users()

            QMessageBox.information(
                self,
                "Success",
                message
            )

        else:

            QMessageBox.warning(
                self,
                "Create User Failed",
                message
            )

    # ======================================
    # EDIT USER
    # ======================================

    def edit_user(self):

        user = self.get_selected_user()

        if not user:
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Edit User")
        dialog.setFixedWidth(400)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        name_input = QLineEdit(user[1])
        age_input = QLineEdit(str(user[2]))
        email_input = QLineEdit(user[3])

        role_input = QComboBox()
        role_input.addItems(["user", "admin"])
        role_input.setCurrentText(user[5])

        form.addRow("Full Name:", name_input)
        form.addRow("Age:", age_input)
        form.addRow("Email:", email_input)
        form.addRow("Role:", role_input)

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
        role = role_input.currentText()

        if not name or not age_text or not email:

            QMessageBox.warning(
                self,
                "Missing Information",
                "Please fill in all fields."
            )
            return

        if len(name) < 2:

            QMessageBox.warning(
                self,
                "Invalid Name",
                "Name must contain at least 2 characters."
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

        success, message = admin_update_user(
            user[0],
            name,
            int(age_text),
            email,
            role
        )

        if success:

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
    # CHANGE USER PASSWORD
    # ======================================

    def change_user_password(self):

        user = self.get_selected_user()

        if not user:
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Change User Password")
        dialog.setFixedWidth(400)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        new_password_input = QLineEdit()
        new_password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        confirm_password_input = QLineEdit()
        confirm_password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        form.addRow(
            "New Password:",
            new_password_input
        )

        form.addRow(
            "Confirm Password:",
            confirm_password_input
        )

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

        new_password = new_password_input.text()
        confirm_password = confirm_password_input.text()

        if not new_password or not confirm_password:

            QMessageBox.warning(
                self,
                "Missing Information",
                "Please fill in both password fields."
            )
            return

        if new_password != confirm_password:

            QMessageBox.warning(
                self,
                "Password Mismatch",
                "Passwords do not match."
            )
            return

        if len(new_password) < 8:

            QMessageBox.warning(
                self,
                "Weak Password",
                "Password must contain at least 8 characters."
            )
            return

        success, message = admin_change_user_password(
            user[0],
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

    # ======================================
    # DELETE USER
    # ======================================

    def delete_user(self):

        user = self.get_selected_user()

        if not user:
            return

        answer = QMessageBox.question(
            self,
            "Delete User",
            f"Are you sure you want to delete "
            f"{user[1]} ({user[3]})?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        success, message = admin_delete_user(
            user[0],
            self.current_user[0]
        )

        if success:

            self.load_users()

            QMessageBox.information(
                self,
                "Success",
                message
            )

        else:

            QMessageBox.warning(
                self,
                "Delete Failed",
                message
            )
