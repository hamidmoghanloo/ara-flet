from PySide6.QtCore import QObject, Signal, Qt
from PySide6.QtWidgets import QApplication


STRINGS = {
    "en": {
        # window titles
        "win_login": "AdminPanel \u2014 Login",
        "win_register": "AdminPanel \u2014 Register",
        "win_dashboard": "AdminPanel \u2014 Dashboard",
        "lang_button": "\u0641\u0627\u0631\u0633\u06cc",

        # login page
        "login_title": "Welcome Back",
        "login_subtitle": "Sign in to continue to your dashboard",
        "ph_email": "Email address",
        "ph_password": "Password",
        "forgot_link": "Forgot password?",
        "login_btn": "LOG IN",
        "no_account": "Don't have an account?",
        "create_account": "Create Account",
        "login_failed_title": "Login failed",
        "login_failed_msg": "Incorrect email or password.",
        "missing_title": "Missing info",
        "msg_login_missing": "Please enter both email and password.",

        # register page
        "reg_title": "Create Account",
        "reg_subtitle": "Register to access the dashboard",
        "ph_name": "Full name",
        "ph_age": "Age",
        "ph_confirm_password": "Confirm password",
        "ph_captcha": "Type the code from the image",
        "captcha_tip": "New code",
        "register_btn": "REGISTER",
        "have_account": "Already have an account?",
        "back_login": "Log In",

        # reset password dialog (forgot password)
        "reset_title": "Reset Password",
        "reset_btn": "Reset Password",

        # shared dialog texts
        "label_email": "Email",
        "label_name": "Name",
        "label_age": "Age",
        "label_current_password": "Current password",
        "label_new_password": "New password",
        "label_confirm_new": "Confirm new password",
        "btn_save": "Save",
        "btn_cancel": "Cancel",
        "invalid_title": "Invalid input",
        "success_title": "Success",
        "error_title": "Error",

        # dashboard
        "dash_title": "Dashboard",
        "signed_in": "Signed in as {name}",
        "section_main": "MAIN",
        "section_account": "ACCOUNT",
        "nav_users": "Registered Users",
        "nav_change_password": "Change Password",
        "nav_logout": "Log Out",
        "stats_total": "Total registered users: {n}",
        "ph_search": "Search by name or email...",
        "btn_edit_selected": "Edit Selected User",
        "btn_refresh": "Refresh",
        "col_id": "ID",
        "col_name": "Name",
        "col_age": "Age",
        "col_email": "Email",
        "col_password": "Password (hash)",
        "col_registered": "Registered At",
        "footer_text": "\u00a9 2026 AdminPanel \u2014 Built with PySide6",
        "select_user_title": "Select a user",
        "msg_select_user": "Please click a user in the table first.",
        "edit_user_title": "Edit User",
        "change_pw_title": "Change Password",
        "btn_change_password": "Change Password",
        "msg_not_signed_in": "No user is signed in.",

        # messages (also returned by db.py as keys)
        "msg_fill_all": "Please fill in all fields.",
        "msg_name_empty": "Name cannot be empty.",
        "msg_name_long": "Name is too long (maximum 100 characters).",
        "msg_invalid_age": "Invalid age.",
        "msg_age_range": "Age must be a number between 1 and 120.",
        "msg_invalid_email": "Please enter a valid email address.",
        "msg_email_taken": "This email is already used by another account.",
        "msg_pw_short": "Password must be at least {n} characters.",
        "msg_pw_mismatch": "Password and confirmation do not match.",
        "msg_pw_same": "New password must be different from the current one.",
        "msg_captcha_wrong": "The security code is incorrect.",
        "msg_enter_email": "Please enter your email.",
        "msg_no_account": "No account found with this email.",
        "msg_user_not_found": "User not found.",
        "msg_current_wrong": "Current password is incorrect.",
        "msg_account_created": "Account created successfully.",
        "msg_create_failed": "Could not create account.",
        "msg_profile_updated": "Profile updated successfully.",
        "msg_profile_failed": "Could not update profile.",
        "msg_pw_changed": "Password changed successfully.",
        "msg_pw_change_failed": "Could not change password.",
        "msg_pw_reset": "Password reset successfully. You can now log in.",
        "msg_pw_reset_failed": "Could not reset password.",
    },
    "fa": {
        # window titles
        "win_login": "\u067e\u0646\u0644 \u0645\u062f\u06cc\u0631\u06cc\u062a \u2014 \u0648\u0631\u0648\u062f",
        "win_register": "\u067e\u0646\u0644 \u0645\u062f\u06cc\u0631\u06cc\u062a \u2014 \u062b\u0628\u062a\u200c\u0646\u0627\u0645",
        "win_dashboard": "\u067e\u0646\u0644 \u0645\u062f\u06cc\u0631\u06cc\u062a \u2014 \u062f\u0627\u0634\u0628\u0648\u0631\u062f",
        "lang_button": "English",

        # login page
        "login_title": "\u062e\u0648\u0634 \u0622\u0645\u062f\u06cc\u062f",
        "login_subtitle": "\u0628\u0631\u0627\u06cc \u0648\u0631\u0648\u062f \u0628\u0647 \u062f\u0627\u0634\u0628\u0648\u0631\u062f \u0648\u0627\u0631\u062f \u0634\u0648\u06cc\u062f",
        "ph_email": "\u0622\u062f\u0631\u0633 \u0627\u06cc\u0645\u06cc\u0644",
        "ph_password": "\u0631\u0645\u0632 \u0639\u0628\u0648\u0631",
        "forgot_link": "\u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u0631\u0627 \u0641\u0631\u0627\u0645\u0648\u0634 \u06a9\u0631\u062f\u0647\u200c\u0627\u06cc\u062f\u061f",
        "login_btn": "\u0648\u0631\u0648\u062f",
        "no_account": "\u062d\u0633\u0627\u0628 \u06a9\u0627\u0631\u0628\u0631\u06cc \u0646\u062f\u0627\u0631\u06cc\u062f\u061f",
        "create_account": "\u0627\u06cc\u062c\u0627\u062f \u062d\u0633\u0627\u0628",
        "login_failed_title": "\u0648\u0631\u0648\u062f \u0646\u0627\u0645\u0648\u0641\u0642",
        "login_failed_msg": "\u0627\u06cc\u0645\u06cc\u0644 \u06cc\u0627 \u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u0627\u0634\u062a\u0628\u0627\u0647 \u0627\u0633\u062a.",
        "missing_title": "\u0627\u0637\u0644\u0627\u0639\u0627\u062a \u0646\u0627\u0642\u0635",
        "msg_login_missing": "\u0644\u0637\u0641\u0627\u064b \u0627\u06cc\u0645\u06cc\u0644 \u0648 \u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u0631\u0627 \u0648\u0627\u0631\u062f \u06a9\u0646\u06cc\u062f.",

        # register page
        "reg_title": "\u0627\u06cc\u062c\u0627\u062f \u062d\u0633\u0627\u0628",
        "reg_subtitle": "\u0628\u0631\u0627\u06cc \u062f\u0633\u062a\u0631\u0633\u06cc \u0628\u0647 \u062f\u0627\u0634\u0628\u0648\u0631\u062f \u062b\u0628\u062a\u200c\u0646\u0627\u0645 \u06a9\u0646\u06cc\u062f",
        "ph_name": "\u0646\u0627\u0645 \u0648 \u0646\u0627\u0645 \u062e\u0627\u0646\u0648\u0627\u062f\u06af\u06cc",
        "ph_age": "\u0633\u0646",
        "ph_confirm_password": "\u062a\u06a9\u0631\u0627\u0631 \u0631\u0645\u0632 \u0639\u0628\u0648\u0631",
        "ph_captcha": "\u06a9\u062f \u062f\u0627\u062e\u0644 \u062a\u0635\u0648\u06cc\u0631 \u0631\u0627 \u0648\u0627\u0631\u062f \u06a9\u0646\u06cc\u062f",
        "captcha_tip": "\u06a9\u062f \u062c\u062f\u06cc\u062f",
        "register_btn": "\u062b\u0628\u062a\u200c\u0646\u0627\u0645",
        "have_account": "\u0642\u0628\u0644\u0627\u064b \u062b\u0628\u062a\u200c\u0646\u0627\u0645 \u06a9\u0631\u062f\u0647\u200c\u0627\u06cc\u062f\u061f",
        "back_login": "\u0648\u0631\u0648\u062f",

        # reset password dialog (forgot password)
        "reset_title": "\u0628\u0627\u0632\u0646\u0634\u0627\u0646\u06cc \u0631\u0645\u0632 \u0639\u0628\u0648\u0631",
        "reset_btn": "\u0628\u0627\u0632\u0646\u0634\u0627\u0646\u06cc \u0631\u0645\u0632 \u0639\u0628\u0648\u0631",

        # shared dialog texts
        "label_email": "\u0627\u06cc\u0645\u06cc\u0644",
        "label_name": "\u0646\u0627\u0645",
        "label_age": "\u0633\u0646",
        "label_current_password": "\u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u0641\u0639\u0644\u06cc",
        "label_new_password": "\u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u062c\u062f\u06cc\u062f",
        "label_confirm_new": "\u062a\u06a9\u0631\u0627\u0631 \u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u062c\u062f\u06cc\u062f",
        "btn_save": "\u0630\u062e\u06cc\u0631\u0647",
        "btn_cancel": "\u0627\u0646\u0635\u0631\u0627\u0641",
        "invalid_title": "\u0648\u0631\u0648\u062f\u06cc \u0646\u0627\u0645\u0639\u062a\u0628\u0631",
        "success_title": "\u0645\u0648\u0641\u0642",
        "error_title": "\u062e\u0637\u0627",

        # dashboard
        "dash_title": "\u062f\u0627\u0634\u0628\u0648\u0631\u062f",
        "signed_in": "\u0648\u0627\u0631\u062f \u0634\u062f\u0647 \u0628\u0647 \u0639\u0646\u0648\u0627\u0646 {name}",
        "section_main": "\u0627\u0635\u0644\u06cc",
        "section_account": "\u062d\u0633\u0627\u0628 \u06a9\u0627\u0631\u0628\u0631\u06cc",
        "nav_users": "\u06a9\u0627\u0631\u0628\u0631\u0627\u0646 \u062b\u0628\u062a\u200c\u0634\u062f\u0647",
        "nav_change_password": "\u062a\u063a\u06cc\u06cc\u0631 \u0631\u0645\u0632 \u0639\u0628\u0648\u0631",
        "nav_logout": "\u062e\u0631\u0648\u062c",
        "stats_total": "\u062a\u0639\u062f\u0627\u062f \u06a9\u0627\u0631\u0628\u0631\u0627\u0646 \u062b\u0628\u062a\u200c\u0634\u062f\u0647: {n}",
        "ph_search": "\u062c\u0633\u062a\u062c\u0648 \u0628\u0631 \u0627\u0633\u0627\u0633 \u0646\u0627\u0645 \u06cc\u0627 \u0627\u06cc\u0645\u06cc\u0644...",
        "btn_edit_selected": "\u0648\u06cc\u0631\u0627\u06cc\u0634 \u06a9\u0627\u0631\u0628\u0631 \u0627\u0646\u062a\u062e\u0627\u0628\u200c\u0634\u062f\u0647",
        "btn_refresh": "\u0628\u0631\u0648\u0632\u0631\u0633\u0627\u0646\u06cc",
        "col_id": "\u0634\u0646\u0627\u0633\u0647",
        "col_name": "\u0646\u0627\u0645",
        "col_age": "\u0633\u0646",
        "col_email": "\u0627\u06cc\u0645\u06cc\u0644",
        "col_password": "\u0631\u0645\u0632 \u0639\u0628\u0648\u0631 (\u0647\u0634)",
        "col_registered": "\u0632\u0645\u0627\u0646 \u062b\u0628\u062a\u200c\u0646\u0627\u0645",
        "footer_text": "\u00a9 \u06f2\u06f0\u06f2\u06f6 \u067e\u0646\u0644 \u0645\u062f\u06cc\u0631\u06cc\u062a \u2014 \u0633\u0627\u062e\u062a\u0647 \u0634\u062f\u0647 \u0628\u0627 PySide6",
        "select_user_title": "\u0627\u0646\u062a\u062e\u0627\u0628 \u06a9\u0627\u0631\u0628\u0631",
        "msg_select_user": "\u0644\u0637\u0641\u0627\u064b \u0627\u0628\u062a\u062f\u0627 \u06cc\u06a9 \u06a9\u0627\u0631\u0628\u0631 \u0631\u0627 \u062f\u0631 \u062c\u062f\u0648\u0644 \u0627\u0646\u062a\u062e\u0627\u0628 \u06a9\u0646\u06cc\u062f.",
        "edit_user_title": "\u0648\u06cc\u0631\u0627\u06cc\u0634 \u06a9\u0627\u0631\u0628\u0631",
        "change_pw_title": "\u062a\u063a\u06cc\u06cc\u0631 \u0631\u0645\u0632 \u0639\u0628\u0648\u0631",
        "btn_change_password": "\u062a\u063a\u06cc\u06cc\u0631 \u0631\u0645\u0632 \u0639\u0628\u0648\u0631",
        "msg_not_signed_in": "\u0647\u06cc\u0686 \u06a9\u0627\u0631\u0628\u0631\u06cc \u0648\u0627\u0631\u062f \u0646\u0634\u062f\u0647 \u0627\u0633\u062a.",

        # messages (also returned by db.py as keys)
        "msg_fill_all": "\u0644\u0637\u0641\u0627\u064b \u0647\u0645\u0647 \u0641\u06cc\u0644\u062f\u0647\u0627 \u0631\u0627 \u067e\u0631 \u06a9\u0646\u06cc\u062f.",
        "msg_name_empty": "\u0646\u0627\u0645 \u0646\u0645\u06cc\u200c\u062a\u0648\u0627\u0646\u062f \u062e\u0627\u0644\u06cc \u0628\u0627\u0634\u062f.",
        "msg_name_long": "\u0646\u0627\u0645 \u062e\u06cc\u0644\u06cc \u0637\u0648\u0644\u0627\u0646\u06cc \u0627\u0633\u062a (\u062d\u062f\u0627\u06a9\u062b\u0631 \u06f1\u06f0\u06f0 \u0646\u0648\u06cc\u0633\u0647).",
        "msg_invalid_age": "\u0633\u0646 \u0646\u0627\u0645\u0639\u062a\u0628\u0631 \u0627\u0633\u062a.",
        "msg_age_range": "\u0633\u0646 \u0628\u0627\u06cc\u062f \u0639\u062f\u062f\u06cc \u0628\u06cc\u0646 \u06f1 \u062a\u0627 \u06f1\u06f2\u06f0 \u0628\u0627\u0634\u062f.",
        "msg_invalid_email": "\u0644\u0637\u0641\u0627\u064b \u06cc\u06a9 \u0627\u06cc\u0645\u06cc\u0644 \u0645\u0639\u062a\u0628\u0631 \u0648\u0627\u0631\u062f \u06a9\u0646\u06cc\u062f.",
        "msg_email_taken": "\u0627\u06cc\u0646 \u0627\u06cc\u0645\u06cc\u0644 \u062a\u0648\u0633\u0637 \u062d\u0633\u0627\u0628 \u062f\u06cc\u06af\u0631\u06cc \u0627\u0633\u062a\u0641\u0627\u062f\u0647 \u0645\u06cc\u200c\u0634\u0648\u062f.",
        "msg_pw_short": "\u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u0628\u0627\u06cc\u062f \u062d\u062f\u0627\u0642\u0644 {n} \u0646\u0648\u06cc\u0633\u0647 \u0628\u0627\u0634\u062f.",
        "msg_pw_mismatch": "\u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u0648 \u062a\u06a9\u0631\u0627\u0631 \u0622\u0646 \u06cc\u06a9\u0633\u0627\u0646 \u0646\u06cc\u0633\u062a\u0646\u062f.",
        "msg_pw_same": "\u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u062c\u062f\u06cc\u062f \u0628\u0627\u06cc\u062f \u0628\u0627 \u0631\u0645\u0632 \u0641\u0639\u0644\u06cc \u0645\u062a\u0641\u0627\u0648\u062a \u0628\u0627\u0634\u062f.",
        "msg_captcha_wrong": "\u06a9\u062f \u0627\u0645\u0646\u06cc\u062a\u06cc \u0627\u0634\u062a\u0628\u0627\u0647 \u0627\u0633\u062a.",
        "msg_enter_email": "\u0644\u0637\u0641\u0627\u064b \u0627\u06cc\u0645\u06cc\u0644 \u062e\u0648\u062f \u0631\u0627 \u0648\u0627\u0631\u062f \u06a9\u0646\u06cc\u062f.",
        "msg_no_account": "\u062d\u0633\u0627\u0628\u06cc \u0628\u0627 \u0627\u06cc\u0646 \u0627\u06cc\u0645\u06cc\u0644 \u067e\u06cc\u062f\u0627 \u0646\u0634\u062f.",
        "msg_user_not_found": "\u06a9\u0627\u0631\u0628\u0631 \u067e\u06cc\u062f\u0627 \u0646\u0634\u062f.",
        "msg_current_wrong": "\u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u0641\u0639\u0644\u06cc \u0627\u0634\u062a\u0628\u0627\u0647 \u0627\u0633\u062a.",
        "msg_account_created": "\u062d\u0633\u0627\u0628 \u0628\u0627 \u0645\u0648\u0641\u0642\u06cc\u062a \u0627\u06cc\u062c\u0627\u062f \u0634\u062f.",
        "msg_create_failed": "\u0627\u06cc\u062c\u0627\u062f \u062d\u0633\u0627\u0628 \u0646\u0627\u0645\u0648\u0641\u0642 \u0628\u0648\u062f.",
        "msg_profile_updated": "\u0627\u0637\u0644\u0627\u0639\u0627\u062a \u06a9\u0627\u0631\u0628\u0631 \u0628\u0627 \u0645\u0648\u0641\u0642\u06cc\u062a \u0630\u062e\u06cc\u0631\u0647 \u0634\u062f.",
        "msg_profile_failed": "\u0630\u062e\u06cc\u0631\u0647 \u0627\u0637\u0644\u0627\u0639\u0627\u062a \u0646\u0627\u0645\u0648\u0641\u0642 \u0628\u0648\u062f.",
        "msg_pw_changed": "\u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u0628\u0627 \u0645\u0648\u0641\u0642\u06cc\u062a \u062a\u063a\u06cc\u06cc\u0631 \u06a9\u0631\u062f.",
        "msg_pw_change_failed": "\u062a\u063a\u06cc\u06cc\u0631 \u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u0646\u0627\u0645\u0648\u0641\u0642 \u0628\u0648\u062f.",
        "msg_pw_reset": "\u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u0628\u0627 \u0645\u0648\u0641\u0642\u06cc\u062a \u0628\u0627\u0632\u0646\u0634\u0627\u0646\u06cc \u0634\u062f. \u0627\u06a9\u0646\u0648\u0646 \u0645\u06cc\u200c\u062a\u0648\u0627\u0646\u06cc\u062f \u0648\u0627\u0631\u062f \u0634\u0648\u06cc\u062f.",
        "msg_pw_reset_failed": "\u0628\u0627\u0632\u0646\u0634\u0627\u0646\u06cc \u0631\u0645\u0632 \u0639\u0628\u0648\u0631 \u0646\u0627\u0645\u0648\u0641\u0642 \u0628\u0648\u062f.",
    },
}


class Translator(QObject):
    """Holds the current language and tells every page when it changes."""

    language_changed = Signal(str)

    def __init__(self):
        super().__init__()
        self.lang = "en"

    def tr(self, key, **kwargs):
        text = STRINGS[self.lang].get(key) or STRINGS["en"].get(key, key)
        return text.format(**kwargs) if kwargs else text

    def set_language(self, lang):
        if lang not in STRINGS:
            return
        self.lang = lang
        app = QApplication.instance()
        if app is not None:
            # Persian is written right-to-left, so mirror every layout
            app.setLayoutDirection(
                Qt.RightToLeft if lang == "fa" else Qt.LeftToRight
            )
        self.language_changed.emit(lang)

    def toggle(self):
        self.set_language("fa" if self.lang == "en" else "en")


translator = Translator()


def tr(key, **kwargs):
    return translator.tr(key, **kwargs)
