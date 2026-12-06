import os
import re
import hashlib
import secrets
import hmac
from contextlib import contextmanager

import psycopg2
from psycopg2 import errors


# ==========================================
# 1. SETTINGS
# ==========================================

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "users_db"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "12345678"),
}

MIN_PASSWORD_LENGTH = 8
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ==========================================
# 2. CONNECTION HELPERS
# ==========================================

def get_connection():
    return psycopg2.connect(**DB_CONFIG)


@contextmanager
def db_cursor():
    """Open a cursor, commit on success, roll back on error, always close."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        yield cur
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


# ==========================================
# 3. PASSWORD SECURITY (PBKDF2 + random salt)
# ==========================================

def hash_password(password):
    salt = secrets.token_hex(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 600000
    ).hex()
    return salt + "$" + password_hash


def check_password(password, stored_hash):
    try:
        salt, original_hash = stored_hash.split("$")
        new_hash = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt.encode("utf-8"), 600000
        ).hex()
        return hmac.compare_digest(new_hash, original_hash)
    except (ValueError, AttributeError):
        return False


# ==========================================
# 4. CREATE USERS TABLE
# ==========================================

def init_db():
    with db_cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                age INTEGER NOT NULL CHECK (age BETWEEN 1 AND 120),
                email VARCHAR(255) NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
    print("Users table initialized successfully!")


# ==========================================
# 5. REGISTER NEW USER
# Every function below returns (ok, message_key).
# The UI translates the key, so messages work in English and Persian.
# ==========================================

def add_user(name, age, email, password):
    name = (name or "").strip()
    email = (email or "").strip().lower()

    if not name:
        return False, "msg_name_empty"
    if len(name) > 100:
        return False, "msg_name_long"
    try:
        age = int(age)
    except (ValueError, TypeError):
        return False, "msg_invalid_age"
    if not 1 <= age <= 120:
        return False, "msg_age_range"
    if len(email) > 255 or not EMAIL_PATTERN.match(email):
        return False, "msg_invalid_email"
    if len(password or "") < MIN_PASSWORD_LENGTH:
        return False, "msg_pw_short"

    try:
        secure_password = hash_password(password)
        with db_cursor() as cur:
            cur.execute("""
                INSERT INTO users (name, age, email, password_hash)
                VALUES (%s, %s, %s, %s);
            """, (name, age, email, secure_password))
        return True, "msg_account_created"

    except errors.UniqueViolation:
        return False, "msg_email_taken"

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "msg_create_failed"


# ==========================================
# 6. FIND USER / LOGIN
# ==========================================

def get_user_by_email(email):
    with db_cursor() as cur:
        cur.execute("""
            SELECT id, name, age, email, password_hash, created_at
            FROM users
            WHERE email = %s;
        """, ((email or "").strip().lower(),))
        return cur.fetchone()


def verify_login(email, password):
    user = get_user_by_email(email)
    if user and check_password(password, user[4]):
        return user
    return None


# ==========================================
# 7. LIST / COUNT / DELETE
# ==========================================

def get_all_users():
    """Returns (id, name, age, email, password_hash, created_at)."""
    with db_cursor() as cur:
        cur.execute("""
            SELECT id, name, age, email, password_hash, created_at
            FROM users
            ORDER BY id DESC;
        """)
        return cur.fetchall()


def count_users():
    with db_cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM users;")
        return cur.fetchone()[0]


def delete_user(user_id):
    with db_cursor() as cur:
        cur.execute("DELETE FROM users WHERE id = %s;", (user_id,))
        return cur.rowcount > 0


# ==========================================
# 8. EDIT NAME / AGE / EMAIL OF ANY USER
# ==========================================

def update_user_profile(user_id, name, age, email):
    name = (name or "").strip()
    email = (email or "").strip().lower()

    if not name:
        return False, "msg_name_empty"
    if len(name) > 100:
        return False, "msg_name_long"
    try:
        age = int(age)
    except (ValueError, TypeError):
        return False, "msg_invalid_age"
    if not 1 <= age <= 120:
        return False, "msg_age_range"
    if len(email) > 255 or not EMAIL_PATTERN.match(email):
        return False, "msg_invalid_email"

    try:
        with db_cursor() as cur:
            cur.execute("""
                UPDATE users
                SET name = %s, age = %s, email = %s
                WHERE id = %s;
            """, (name, age, email, user_id))
            updated = cur.rowcount

    except errors.UniqueViolation:
        return False, "msg_email_taken"

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "msg_profile_failed"

    if updated == 0:
        return False, "msg_user_not_found"
    return True, "msg_profile_updated"


# ==========================================
# 9. CHANGE PASSWORD (logged-in user, needs the current password)
# ==========================================

def change_password(user_id, current_password, new_password):
    if len(new_password or "") < MIN_PASSWORD_LENGTH:
        return False, "msg_pw_short"

    try:
        with db_cursor() as cur:
            cur.execute(
                "SELECT password_hash FROM users WHERE id = %s;", (user_id,)
            )
            row = cur.fetchone()

            if row is None:
                return False, "msg_user_not_found"
            if not check_password(current_password, row[0]):
                return False, "msg_current_wrong"

            cur.execute(
                "UPDATE users SET password_hash = %s WHERE id = %s;",
                (hash_password(new_password), user_id),
            )
        return True, "msg_pw_changed"

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "msg_pw_change_failed"


# ==========================================
# 10. FORGOT PASSWORD (no verification - insecure by request)
# ==========================================

def reset_password(email, new_password):
    email = (email or "").strip().lower()

    if not email:
        return False, "msg_enter_email"
    if len(new_password or "") < MIN_PASSWORD_LENGTH:
        return False, "msg_pw_short"

    try:
        with db_cursor() as cur:
            cur.execute(
                "UPDATE users SET password_hash = %s WHERE email = %s;",
                (hash_password(new_password), email),
            )
            updated = cur.rowcount

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "msg_pw_reset_failed"

    if updated == 0:
        return False, "msg_no_account"
    return True, "msg_pw_reset"


# ==========================================
# 11. TEST DATABASE CONNECTION
# ==========================================

if __name__ == "__main__":
    try:
        init_db()
        print("PostgreSQL connected successfully :) !")
        print("Total registered users:", count_users())
    except psycopg2.Error as error:
        print("Database connection failed:", error)
