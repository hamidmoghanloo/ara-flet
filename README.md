# AdminPanel (PySide6 + PostgreSQL)

Desktop admin panel with English / Persian (RTL) language switch.

## Features
- Register (with image captcha) and log in; passwords hashed with PBKDF2 + salt
- **Language button** (English / فارسی) on every page; Persian switches the layout to right-to-left
- **Edit name, age, email** of any user: click a row in the table, then "Edit Selected User"
- **Change password** (sidebar > ACCOUNT): signed-in user, needs the current password
- **Forgot password?** link on the login page (no identity check, see warning)
- Users table shows each user's stored password **hash** (real passwords cannot be shown, they are not stored)

## Run
1. Install PostgreSQL and create a database (default name: `users_db`).
2. `pip install -r requirements.txt`
3. Set your database login, either by editing `DB_CONFIG` in `db.py` or with the
   environment variables `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`.
4. `python main.py`

## Warning
"Forgot password?" resets a password for **anyone who knows the email**. Use it only for
learning/testing. For real use, add email verification.
