from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFrame, QMessageBox, QDialog, QFormLayout
)

from animated_background import AnimatedBackground
from db import verify_login, reset_password, MIN_PASSWORD_LENGTH
from i18n import tr, translator


class ResetPasswordDialog(QDialog):
    """Forgot password popup.

    WARNING: there is no identity check (by request). Anyone who knows an
    email address can reset that account's password.
    """

    def __init__(self, email="", parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("reset_title"))
        self.setModal(True)
        self.setMinimumWidth(400)

        self.email_input = QLineEdit(email)
        self.new_input = QLineEdit()
        self.confirm_input = QLineEdit()
        self.new_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setEchoMode(QLineEdit.Password)

        form = QFormLayout()
        form.addRow(tr("label_email"), self.email_input)
        form.addRow(tr("label_new_password"), self.new_input)
        form.addRow(tr("label_confirm_new"), self.confirm_input)

        save_btn = QPushButton(tr("reset_btn"))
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

    def _warn(self, key):
        QMessageBox.warning(self, tr("invalid_title"), tr(key, n=MIN_PASSWORD_LENGTH))

    def _save(self):
        email = self.email_input.text().strip()
        new = self.new_input.text()
        confirm = self.confirm_input.text()

        if not email or not new or not confirm:
            return self._warn("msg_fill_all")
        if len(new) < MIN_PASSWORD_LENGTH:
            return self._warn("msg_pw_short")
        if new != confirm:
            return self._warn("msg_pw_mismatch")

        ok, key = reset_password(email, new)
        if not ok:
            QMessageBox.warning(self, tr("error_title"), tr(key, n=MIN_PASSWORD_LENGTH))
            return

        QMessageBox.information(self, tr("success_title"), tr(key))
        self.accept()


class LoginPage(QWidget):
    def __init__(self, on_login_success, on_go_register):
        super().__init__()
        self.on_login_success = on_login_success
        self.on_go_register = on_go_register

        self.bg = AnimatedBackground(self)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        top_row = QHBoxLayout()
        top_row.setContentsMargins(24, 18, 24, 0)
        self.lang_btn = QPushButton()
        self.lang_btn.setObjectName("langBtn")
        self.lang_btn.clicked.connect(lambda _=False: translator.toggle())
        top_row.addStretch()
        top_row.addWidget(self.lang_btn)
        outer.addLayout(top_row)
        outer.addStretch()

        card = QFrame()
        card.setObjectName("card")
        card.setFixedWidth(420)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(40, 40, 40, 40)
        card_layout.setSpacing(14)

        self.title = QLabel()
        self.title.setObjectName("title")
        self.subtitle = QLabel()
        self.subtitle.setObjectName("subtitle")
        self.subtitle.setWordWrap(True)

        self.email_input = QLineEdit()
        self.email_input.returnPressed.connect(self.handle_login)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(self.handle_login)

        forgot_row = QHBoxLayout()
        self.forgot_btn = QPushButton()
        self.forgot_btn.setObjectName("linkBtn")
        self.forgot_btn.clicked.connect(self.open_reset_password)
        forgot_row.addWidget(self.forgot_btn)
        forgot_row.addStretch()

        self.login_btn = QPushButton()
        self.login_btn.setObjectName("primaryBtn")
        self.login_btn.clicked.connect(self.handle_login)

        register_row = QHBoxLayout()
        self.register_label = QLabel()
        self.register_label.setObjectName("mutedLabel")
        self.register_btn = QPushButton()
        self.register_btn.setObjectName("linkBtn")
        self.register_btn.clicked.connect(self.on_go_register)
        register_row.addWidget(self.register_label)
        register_row.addWidget(self.register_btn)
        register_row.addStretch()

        card_layout.addWidget(self.title)
        card_layout.addWidget(self.subtitle)
        card_layout.addSpacing(8)
        card_layout.addWidget(self.email_input)
        card_layout.addWidget(self.password_input)
        card_layout.addLayout(forgot_row)
        card_layout.addSpacing(4)
        card_layout.addWidget(self.login_btn)
        card_layout.addLayout(register_row)

        center_row = QHBoxLayout()
        center_row.addStretch()
        center_row.addWidget(card)
        center_row.addStretch()
        outer.addLayout(center_row)
        outer.addStretch()

        translator.language_changed.connect(self.retranslate)
        self.retranslate()

    def retranslate(self, *_):
        self.lang_btn.setText(tr("lang_button"))
        self.title.setText(tr("login_title"))
        self.subtitle.setText(tr("login_subtitle"))
        self.email_input.setPlaceholderText(tr("ph_email"))
        self.password_input.setPlaceholderText(tr("ph_password"))
        self.forgot_btn.setText(tr("forgot_link"))
        self.login_btn.setText(tr("login_btn"))
        self.register_label.setText(tr("no_account"))
        self.register_btn.setText(tr("create_account"))

    def resizeEvent(self, event):
        self.bg.setGeometry(0, 0, self.width(), self.height())
        self.bg.lower()
        super().resizeEvent(event)

    def clear_fields(self):
        self.email_input.clear()
        self.password_input.clear()

    def open_reset_password(self):
        dialog = ResetPasswordDialog(self.email_input.text().strip(), self)
        dialog.exec()

    def handle_login(self):
        email = self.email_input.text().strip()
        password = self.password_input.text()

        if not email or not password:
            QMessageBox.warning(self, tr("missing_title"), tr("msg_login_missing"))
            return

        user = verify_login(email, password)
        if user:
            self.clear_fields()
            self.on_login_success(user)
        else:
            QMessageBox.critical(self, tr("login_failed_title"), tr("login_failed_msg"))
