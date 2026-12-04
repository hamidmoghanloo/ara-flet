
import os
import hashlib
import secrets
import hmac
from contextlib import contextmanager

import psycopg2
from psycopg2 import errors
from dotenv import load_dotenv

load_dotenv()


# ==========================================
# 1. POSTGRESQL CONFIGURATION
# ==========================================

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "users_db"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "1234")
}


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

@contextmanager
def get_connection():
    conn = psycopg2.connect(**DB_CONFIG)

    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# ==========================================
# 3. PASSWORD HASHING
# ==========================================

def hash_password(password):
    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        600000
    ).hex()

    return f"{salt}${hashed}"


def check_password(password, stored_hash):
    try:
        salt, original_hash = stored_hash.split("$")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            600000
        ).hex()

        return hmac.compare_digest(new_hash, original_hash)

    except (ValueError, AttributeError):
        return False


# ==========================================
# 4. INITIALIZE DATABASE
# ==========================================

def init_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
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
# 5. REGISTER USER
# ==========================================

def add_user(name, age, email, password):
    try:
        name = name.strip()
        email = email.strip().lower()
        age = int(age)

        if not name or not email or "@" not in email:
            return False, "Please enter valid information."

        if not 1 <= age <= 120:
            return False, "Age must be between 1 and 120."

        if len(password) < 8:
            return False, "Password must contain at least 8 characters."

        secure_password = hash_password(password)

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO users
                    (name, age, email, password_hash)
                    VALUES (%s, %s, %s, %s);
                """, (name, age, email, secure_password))

        return True, "Account created successfully."

    except errors.UniqueViolation:
        return False, "This email is already registered."

    except (ValueError, TypeError):
        return False, "Invalid age."

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "Could not create account."


# ==========================================
# 6. FIND USER BY EMAIL
# ==========================================

def get_user_by_email(email):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, name, age, email, password_hash, created_at
                FROM users
                WHERE email = %s;
            """, (email.strip().lower(),))

            user = cur.fetchone()

    return user


# ==========================================
# 7. FIND USER BY ID
# ==========================================

def get_user_by_id(user_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, name, age, email, password_hash, created_at
                FROM users
                WHERE id = %s;
            """, (user_id,))

            user = cur.fetchone()

    return user


# ==========================================
# 8. LOGIN VERIFICATION
# ==========================================

def verify_login(email, password):
    user = get_user_by_email(email)

    if user and check_password(password, user[4]):
        return user

    return None


# ==========================================
# 9. UPDATE USER PROFILE
# ==========================================

def update_user_profile(user_id, name, age, email):
    try:
        name = name.strip()
        email = email.strip().lower()
        age = int(age)

        if not name:
            return False, "Name cannot be empty."

        if not email or "@" not in email:
            return False, "Please enter a valid email."

        if not 1 <= age <= 120:
            return False, "Age must be between 1 and 120."

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE users
                    SET name = %s,
                        age = %s,
                        email = %s
                    WHERE id = %s;
                """, (name, age, email, user_id))

                if cur.rowcount == 0:
                    return False, "User not found."

        return True, "Profile updated successfully."

    except errors.UniqueViolation:
        return False, "This email is already registered."

    except (ValueError, TypeError):
        return False, "Invalid age."

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "Could not update profile."


# ==========================================
# 10. CHANGE PASSWORD
# ==========================================

def change_password(user_id, current_password, new_password):
    try:
        user = get_user_by_id(user_id)

        if not user:
            return False, "User not found."

        if not check_password(current_password, user[4]):
            return False, "Current password is incorrect."

        if len(new_password) < 8:
            return False, "New password must contain at least 8 characters."

        if current_password == new_password:
            return False, "New password must be different."

        new_hash = hash_password(new_password)

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    UPDATE users
                    SET password_hash = %s
                    WHERE id = %s;
                """, (new_hash, user_id))

        return True, "Password changed successfully."

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "Could not change password."


# ==========================================
# 11. GET ALL USERS FOR DASHBOARD
# ==========================================

def get_all_users():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, name, age, email, created_at
                FROM users
                ORDER BY id DESC;
            """)

            users = cur.fetchall()

    return users


# ==========================================
# 12. DELETE USER
# ==========================================

def delete_user(user_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                DELETE FROM users
                WHERE id = %s;
            """, (user_id,))

            deleted = cur.rowcount

    return deleted > 0


# ==========================================
# 13. COUNT USERS
# ==========================================

def count_users():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM users;")
            total = cur.fetchone()[0]

    return total


# ==========================================
# 14. TEST CONNECTION
# ==========================================

if __name__ == "__main__":
    try:
        init_db()

        print("PostgreSQL connected successfully!")
        print("Total registered users:", count_users())

    except psycopg2.Error as error:
        print("Database connection failed:", error)

def reset_user_password(user_id, new_password):
    if len(new_password) < 8:
        return False, "Password must be at least 8 characters."

    try:
        password_hash = hash_password(new_password)

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE users
                    SET password_hash = %s
                    WHERE id = %s
                    """,
                    (password_hash, user_id)
                )

                if cur.rowcount == 0:
                    return False, "User not found."

        return True, "Password changed successfully."

    except Exception as e:
        return False, str(e)