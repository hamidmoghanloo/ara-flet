from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit,
    QDialog, QFormLayout, QMessageBox
)

from db import (
    get_all_users, count_users, update_user_profile, change_password,
    EMAIL_PATTERN, MIN_PASSWORD_LENGTH,
)
from i18n import tr, translator


def _warn(parent, key):
    QMessageBox.warning(parent, tr("invalid_title"), tr(key, n=MIN_PASSWORD_LENGTH))


class EditUserDialog(QDialog):
    """Edit the name, age and email of the selected user."""

    def __init__(self, user_id, name, age, email, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("edit_user_title"))
        self.setModal(True)
        self.setMinimumWidth(400)

        self.user_id = user_id
        self.new_values = None  # becomes (name, age, email) after a successful save

        self.name_input = QLineEdit(str(name))
        self.age_input = QLineEdit(str(age))
        self.email_input = QLineEdit(str(email))

        form = QFormLayout()
        form.addRow(tr("label_name"), self.name_input)
        form.addRow(tr("label_age"), self.age_input)
        form.addRow(tr("label_email"), self.email_input)

        save_btn = QPushButton(tr("btn_save"))
        save_btn.clicked.connect(self._save)
        cancel_btn = QPushButton(tr("btn_cancel"))
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.clicked.connect(self.reject)

        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(cancel_btn)
        buttons.addWidget(save_btn)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        layout.addLayout(form)
        layout.addLayout(buttons)

    def _save(self):
        name = self.name_input.text().strip()
        age_text = self.age_input.text().strip()
        email = self.email_input.text().strip().lower()

        if not name:
            return _warn(self, "msg_name_empty")
        if not age_text.isdigit() or not (1 <= int(age_text) <= 120):
            return _warn(self, "msg_age_range")
        if not EMAIL_PATTERN.match(email):
            return _warn(self, "msg_invalid_email")

        age = int(age_text)
        ok, key = update_user_profile(self.user_id, name, age, email)
        if not ok:
            QMessageBox.warning(self, tr("error_title"), tr(key))
            return

        self.new_values = (name, age, email)
        self.accept()


class ChangePasswordDialog(QDialog):
    """Logged-in user changes their own password (needs the current one)."""

    def __init__(self, user_id, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("change_pw_title"))
        self.setModal(True)
        self.setMinimumWidth(420)
        self.user_id = user_id

        self.current_input = QLineEdit()
        self.new_input = QLineEdit()
        self.confirm_input = QLineEdit()
        for field in (self.current_input, self.new_input, self.confirm_input):
            field.setEchoMode(QLineEdit.Password)

        form = QFormLayout()
        form.addRow(tr("label_current_password"), self.current_input)
        form.addRow(tr("label_new_password"), self.new_input)
        form.addRow(tr("label_confirm_new"), self.confirm_input)

        save_btn = QPushButton(tr("btn_change_password"))
        save_btn.clicked.connect(self._save)
        cancel_btn = QPushButton(tr("btn_cancel"))
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.clicked.connect(self.reject)

        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(cancel_btn)
        buttons.addWidget(save_btn)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        layout.addLayout(form)
        layout.addLayout(buttons)

    def _save(self):
        current = self.current_input.text()
        new = self.new_input.text()
        confirm = self.confirm_input.text()

        if not current or not new or not confirm:
            return _warn(self, "msg_fill_all")
        if len(new) < MIN_PASSWORD_LENGTH:
            return _warn(self, "msg_pw_short")
        if new != confirm:
            return _warn(self, "msg_pw_mismatch")
        if new == current:
            return _warn(self, "msg_pw_same")

        ok, key = change_password(self.user_id, current, new)
        if not ok:
            QMessageBox.warning(self, tr("error_title"), tr(key, n=MIN_PASSWORD_LENGTH))
            return

        QMessageBox.information(self, tr("success_title"), tr(key))
        self.accept()


class Sidebar(QFrame):
    def __init__(self, on_nav_users, on_change_password, on_logout):
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(230)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 30, 20, 20)
        layout.setSpacing(8)

        logo = QLabel("\u2b21  AdminPanel")
        logo.setObjectName("logo")
        layout.addWidget(logo)
        layout.addSpacing(30)

        self.main_label = QLabel()
        self.main_label.setObjectName("navSection")
        layout.addWidget(self.main_label)

        self.users_btn = QPushButton()
        self.users_btn.setObjectName("navBtn")
        self.users_btn.setCheckable(True)
        self.users_btn.setChecked(True)
        self.users_btn.clicked.connect(on_nav_users)
        layout.addWidget(self.users_btn)

        layout.addSpacing(14)

        self.account_label = QLabel()
        self.account_label.setObjectName("navSection")
        layout.addWidget(self.account_label)

        self.password_btn = QPushButton()
        self.password_btn.setObjectName("navBtn")
        self.password_btn.clicked.connect(on_change_password)
        layout.addWidget(self.password_btn)

        layout.addStretch()

        self.lang_btn = QPushButton()
        self.lang_btn.setObjectName("langBtn")
        self.lang_btn.clicked.connect(lambda _=False: translator.toggle())
        layout.addWidget(self.lang_btn)

        self.logout_btn = QPushButton()
        self.logout_btn.setObjectName("logoutBtn")
        self.logout_btn.clicked.connect(on_logout)
        layout.addWidget(self.logout_btn)

    def retranslate(self):
        self.main_label.setText(tr("section_main"))
        self.account_label.setText(tr("section_account"))
        self.users_btn.setText("  " + tr("nav_users"))
        self.password_btn.setText("  " + tr("nav_change_password"))
        self.lang_btn.setText(tr("lang_button"))
        self.logout_btn.setText("  " + tr("nav_logout"))


class Header(QFrame):
    def __init__(self, user_name):
        super().__init__()
        self.setObjectName("header")
        self.setFixedHeight(70)
        self.user_name = user_name

        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 0, 28, 0)

        self.title = QLabel()
        self.title.setObjectName("headerTitle")
        self.welcome = QLabel()
        self.welcome.setObjectName("headerWelcome")

        layout.addWidget(self.title)
        layout.addStretch()
        layout.addWidget(self.welcome)

    def set_user_name(self, user_name):
        self.user_name = user_name
        self.retranslate()

    def retranslate(self):
        self.title.setText(tr("dash_title"))
        self.welcome.setText(tr("signed_in", name=self.user_name))


class Footer(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("footer")
        self.setFixedHeight(36)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 0, 28, 0)

        self.label = QLabel()
        self.label.setObjectName("footerLabel")
        layout.addWidget(self.label)
        layout.addStretch()

    def retranslate(self):
        self.label.setText(tr("footer_text"))


class DashboardPage(QWidget):
    def __init__(self, current_user, on_logout):
        super().__init__()
        self.current_user = current_user
        self.on_logout = on_logout
        self.all_rows = []
        self.total_users = 0

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = Sidebar(self.load_users, self.open_change_password, on_logout)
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
        self.search_input.setFixedWidth(260)
        self.search_input.textChanged.connect(self.filter_table)
        top_row.addWidget(self.search_input)

        self.edit_btn = QPushButton()
        self.edit_btn.setObjectName("secondaryBtn")
        self.edit_btn.clicked.connect(self.open_edit_user)
        top_row.addWidget(self.edit_btn)

        self.refresh_btn = QPushButton()
        self.refresh_btn.setObjectName("secondaryBtn")
        self.refresh_btn.clicked.connect(self.load_users)
        top_row.addWidget(self.refresh_btn)

        central_layout.addLayout(top_row)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setAlternatingRowColors(True)
        central_layout.addWidget(self.table)

        right.addWidget(central)

        self.footer = Footer()
        right.addWidget(self.footer)

        root.addWidget(right_container)

        translator.language_changed.connect(self.retranslate)
        self.retranslate()
        self.load_users()

    def retranslate(self, *_):
        self.sidebar.retranslate()
        self.header.retranslate()
        self.footer.retranslate()
        self.search_input.setPlaceholderText(tr("ph_search"))
        self.edit_btn.setText(tr("btn_edit_selected"))
        self.refresh_btn.setText(tr("btn_refresh"))
        self.stats_label.setText(tr("stats_total", n=self.total_users))
        self.table.setHorizontalHeaderLabels([
            tr("col_id"), tr("col_name"), tr("col_age"),
            tr("col_email"), tr("col_password"), tr("col_registered"),
        ])

    def load_users(self):
        self.all_rows = get_all_users()
        self.total_users = count_users()
        self.stats_label.setText(tr("stats_total", n=self.total_users))
        self._populate_table(self.all_rows)

    def _populate_table(self, rows):
        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                if c == 4:
                    # Passwords are stored as one-way hashes, so the real
                    # password can never be shown. Show the start of the hash.
                    text = str(value)[:18] + "\u2026"
                elif c == 5 and hasattr(value, "strftime"):
                    text = value.strftime("%Y-%m-%d %H:%M")
                else:
                    text = str(value)
                self.table.setItem(r, c, QTableWidgetItem(text))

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

    # ---- edit any user selected in the table ------------------------------

    def open_edit_user(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(
                self, tr("select_user_title"), tr("msg_select_user")
            )
            return

        # read straight from the selected row (also correct when search is active)
        user_id = int(self.table.item(row, 0).text())
        name = self.table.item(row, 1).text()
        age = self.table.item(row, 2).text()
        email = self.table.item(row, 3).text()

        dialog = EditUserDialog(user_id, name, age, email, self)
        if dialog.exec() == QDialog.Accepted and dialog.new_values:
            new_name, new_age, new_email = dialog.new_values

            # if the edited user is the one signed in, keep the header in sync
            if self.current_user and self.current_user[0] == user_id:
                self.current_user = (
                    user_id, new_name, new_age, new_email, *self.current_user[4:]
                )
                self.header.set_user_name(new_name)

            self.load_users()

    # ---- change the signed-in user's password -----------------------------

    def open_change_password(self):
        if not self.current_user:
            QMessageBox.warning(self, tr("error_title"), tr("msg_not_signed_in"))
            return
        ChangePasswordDialog(self.current_user[0], self).exec()
        self.load_users()
