from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFrame, QMessageBox
)

from animated_background import AnimatedBackground
from captcha import generate_code, draw_captcha
from db import add_user, EMAIL_PATTERN, MIN_PASSWORD_LENGTH
from i18n import tr, translator


class RegisterPage(QWidget):
    def __init__(self, on_registered, on_go_login):
        super().__init__()
        self.on_registered = on_registered
        self.on_go_login = on_go_login
        self.captcha_code = ""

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
        card.setFixedWidth(440)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(40, 32, 40, 32)
        card_layout.setSpacing(12)

        self.title = QLabel()
        self.title.setObjectName("title")
        self.subtitle = QLabel()
        self.subtitle.setObjectName("subtitle")
        self.subtitle.setWordWrap(True)

        self.name_input = QLineEdit()
        self.age_input = QLineEdit()
        self.email_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)

        captcha_row = QHBoxLayout()
        self.captcha_label = QLabel()
        self.captcha_label.setObjectName("captchaImage")
        self.captcha_refresh = QPushButton("\u27f3")
        self.captcha_refresh.setObjectName("secondaryBtn")
        self.captcha_refresh.setFixedWidth(46)
        self.captcha_refresh.clicked.connect(self.refresh_captcha)
        captcha_row.addWidget(self.captcha_label)
        captcha_row.addWidget(self.captcha_refresh)
        captcha_row.addStretch()

        self.captcha_input = QLineEdit()
        self.captcha_input.returnPressed.connect(self.handle_register)

        self.register_btn = QPushButton()
        self.register_btn.setObjectName("primaryBtn")
        self.register_btn.clicked.connect(self.handle_register)

        login_row = QHBoxLayout()
        self.login_label = QLabel()
        self.login_label.setObjectName("mutedLabel")
        self.login_btn = QPushButton()
        self.login_btn.setObjectName("linkBtn")
        self.login_btn.clicked.connect(self.on_go_login)
        login_row.addWidget(self.login_label)
        login_row.addWidget(self.login_btn)
        login_row.addStretch()

        card_layout.addWidget(self.title)
        card_layout.addWidget(self.subtitle)
        card_layout.addSpacing(6)
        for widget in (self.name_input, self.age_input, self.email_input,
                       self.password_input, self.confirm_input):
            card_layout.addWidget(widget)
        card_layout.addLayout(captcha_row)
        card_layout.addWidget(self.captcha_input)
        card_layout.addSpacing(4)
        card_layout.addWidget(self.register_btn)
        card_layout.addLayout(login_row)

        center_row = QHBoxLayout()
        center_row.addStretch()
        center_row.addWidget(card)
        center_row.addStretch()
        outer.addLayout(center_row)
        outer.addStretch()

        self.refresh_captcha()
        translator.language_changed.connect(self.retranslate)
        self.retranslate()

    def retranslate(self, *_):
        self.lang_btn.setText(tr("lang_button"))
        self.title.setText(tr("reg_title"))
        self.subtitle.setText(tr("reg_subtitle"))
        self.name_input.setPlaceholderText(tr("ph_name"))
        self.age_input.setPlaceholderText(tr("ph_age"))
        self.email_input.setPlaceholderText(tr("ph_email"))
        self.password_input.setPlaceholderText(tr("ph_password"))
        self.confirm_input.setPlaceholderText(tr("ph_confirm_password"))
        self.captcha_input.setPlaceholderText(tr("ph_captcha"))
        self.captcha_refresh.setToolTip(tr("captcha_tip"))
        self.register_btn.setText(tr("register_btn"))
        self.login_label.setText(tr("have_account"))
        self.login_btn.setText(tr("back_login"))

    def resizeEvent(self, event):
        self.bg.setGeometry(0, 0, self.width(), self.height())
        self.bg.lower()
        super().resizeEvent(event)

    def refresh_captcha(self):
        self.captcha_code = generate_code()
        self.captcha_label.setPixmap(draw_captcha(self.captcha_code))
        self.captcha_input.clear()

    def clear_fields(self):
        for field in (self.name_input, self.age_input, self.email_input,
                      self.password_input, self.confirm_input):
            field.clear()
        self.refresh_captcha()

    def _warn(self, key):
        QMessageBox.warning(self, tr("invalid_title"), tr(key, n=MIN_PASSWORD_LENGTH))

    def handle_register(self):
        name = self.name_input.text().strip()
        age = self.age_input.text().strip()
        email = self.email_input.text().strip().lower()
        password = self.password_input.text()
        confirm = self.confirm_input.text()
        captcha = self.captcha_input.text().strip().upper()

        if not name or not age or not email or not password or not confirm or not captcha:
            return self._warn("msg_fill_all")
        if not age.isdigit() or not (1 <= int(age) <= 120):
            return self._warn("msg_age_range")
        if not EMAIL_PATTERN.match(email):
            return self._warn("msg_invalid_email")
        if len(password) < MIN_PASSWORD_LENGTH:
            return self._warn("msg_pw_short")
        if password != confirm:
            return self._warn("msg_pw_mismatch")
        if captcha != self.captcha_code:
            self.refresh_captcha()
            return self._warn("msg_captcha_wrong")

        ok, key = add_user(name, int(age), email, password)
        if not ok:
            self.refresh_captcha()
            QMessageBox.warning(self, tr("error_title"), tr(key, n=MIN_PASSWORD_LENGTH))
            return

        QMessageBox.information(self, tr("success_title"), tr(key))
        self.clear_fields()
        self.on_registered()
