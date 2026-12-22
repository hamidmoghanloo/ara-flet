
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
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "users_db"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "yourpassword"),
}

ADMIN_NAME = "zahrajafari"
ADMIN_EMAIL = "zahra@gmail.com"
ADMIN_PASSWORD = "zahra123456"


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

                    age INTEGER NOT NULL
                        CHECK (age BETWEEN 1 AND 120),

                    email VARCHAR(255) NOT NULL UNIQUE,

                    password_hash TEXT NOT NULL,

                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)

            # Add role to existing users table
            cur.execute("""
                ALTER TABLE users
                ADD COLUMN IF NOT EXISTS role
                VARCHAR(20) NOT NULL DEFAULT 'user';
            """)

            # Validate roles
            cur.execute("""
                DO $$
                BEGIN
                    IF NOT EXISTS (
                        SELECT 1
                        FROM pg_constraint
                        WHERE conname = 'users_role_check'
                          AND conrelid = 'users'::regclass
                    ) THEN
                        ALTER TABLE users
                        ADD CONSTRAINT users_role_check
                        CHECK (role IN ('user', 'admin'));
                    END IF;
                END
                $$;
            """)

            # Create initial admin
            cur.execute("""
                SELECT id
                FROM users
                WHERE email = %s;
            """, (ADMIN_EMAIL,))

            admin = cur.fetchone()

            if admin is None:

                cur.execute("""
                    INSERT INTO users
                    (name, age, email, password_hash, role)

                    VALUES (%s, %s, %s, %s, 'admin');
                """, (
                    ADMIN_NAME,
                    25,
                    ADMIN_EMAIL,
                    hash_password(ADMIN_PASSWORD)
                ))

                print("Admin account created successfully!")

            else:

                cur.execute("""
                    UPDATE users
                    SET name = %s,
                        role = 'admin'
                    WHERE id = %s;
                """, (ADMIN_NAME, admin[0]))

                print("Existing admin account verified.")

    print("Users table initialized successfully!")


# ==========================================
# 5. REGISTER NORMAL USER
# ==========================================

def add_user(name, age, email, password):

    try:

        secure_password = hash_password(password)

        with get_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    INSERT INTO users
                    (name, age, email, password_hash, role)

                    VALUES (%s, %s, %s, %s, 'user');
                """, (
                    name.strip(),
                    int(age),
                    email.strip().lower(),
                    secure_password
                ))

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
                SELECT
                    id,
                    name,
                    age,
                    email,
                    password_hash,
                    created_at,
                    role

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
                SELECT
                    id,
                    name,
                    age,
                    email,
                    password_hash,
                    created_at,
                    role

                FROM users

                WHERE id = %s;
            """, (user_id,))

            return cur.fetchone()


# ==========================================
# 8. LOGIN VERIFICATION
# ==========================================

def verify_login(email, password):

    user = get_user_by_email(email)

    if user and check_password(password, user[4]):
        return user

    return None


# ==========================================
# 9. GET ALL USERS
# ==========================================

# For existing dashboard (5 columns)

def get_all_users():

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT
                    id,
                    name,
                    age,
                    email,
                    created_at

                FROM users

                ORDER BY id DESC;
            """)

            return cur.fetchall()


# For admin dashboard (6 columns)

def get_all_users_with_roles():

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT
                    id,
                    name,
                    age,
                    email,
                    created_at,
                    role

                FROM users

                ORDER BY id DESC;
            """)

            return cur.fetchall()


# ==========================================
# 10. COUNT USERS
# ==========================================

def count_users():

    with get_connection() as conn:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT COUNT(*)
                FROM users;
            """)

            return cur.fetchone()[0]


# ==========================================
# 11. UPDATE USER PROFILE
# ==========================================

def update_user_profile(user_id, name, age, email):

    try:

        with get_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    UPDATE users
                    SET name = %s,
                        age = %s,
                        email = %s

                    WHERE id = %s
                      AND role = 'user';
                """, (
                    name.strip(),
                    int(age),
                    email.strip().lower(),
                    user_id
                ))

                if cur.rowcount == 0:
                    return False, "User not found.", None

        updated_user = get_user_by_email(email)

        return True, "Profile updated successfully.", updated_user

    except errors.UniqueViolation:
        return False, "This email is already used by another account.", None

    except (ValueError, TypeError):
        return False, "Please enter a valid age.", None

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "Could not update profile.", None


# ==========================================
# 12. CHANGE OWN PASSWORD
# ==========================================

def change_user_password(user_id, current_password, new_password):

    try:

        with get_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    SELECT password_hash
                    FROM users
                    WHERE id = %s;
                """, (user_id,))

                result = cur.fetchone()

                if not result:
                    return False, "User not found."

                if not check_password(current_password, result[0]):
                    return False, "Current password is incorrect."

                new_hash = hash_password(new_password)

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
# 13. ADMIN: CREATE USER
# ==========================================

def admin_add_user(name, age, email, password, role):

    try:

        name = name.strip()
        email = email.strip().lower()
        role = role.strip().lower()

        if not name or len(name) < 2:
            return False, "Name must contain at least 2 characters."

        if role not in ("user", "admin"):
            return False, "Invalid user role."

        if len(password) < 8:
            return False, "Password must contain at least 8 characters."

        age = int(age)

        if not 1 <= age <= 120:
            return False, "Age must be between 1 and 120."

        secure_password = hash_password(password)

        with get_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    INSERT INTO users
                    (name, age, email, password_hash, role)

                    VALUES (%s, %s, %s, %s, %s);
                """, (
                    name,
                    age,
                    email,
                    secure_password,
                    role
                ))

        return True, "User created successfully."

    except errors.UniqueViolation:
        return False, "This email is already registered."

    except (ValueError, TypeError):
        return False, "Please enter valid information."

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "Could not create user."


# ==========================================
# 14. ADMIN: UPDATE ANY USER
# ==========================================

def admin_update_user(user_id, name, age, email, role):

    try:

        name = name.strip()
        email = email.strip().lower()
        role = role.strip().lower()
        age = int(age)

        if not name or len(name) < 2:
            return False, "Invalid name."

        if not 1 <= age <= 120:
            return False, "Invalid age."

        if role not in ("user", "admin"):
            return False, "Invalid role."

        with get_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    SELECT role
                    FROM users
                    WHERE id = %s
                    FOR UPDATE;
                """, (user_id,))

                result = cur.fetchone()

                if not result:
                    return False, "User not found."

                old_role = result[0]

                if old_role == "admin" and role == "user":

                    cur.execute("""
                        SELECT COUNT(*)
                        FROM users
                        WHERE role = 'admin';
                    """)

                    if cur.fetchone()[0] <= 1:
                        return False, "At least one admin must exist."

                cur.execute("""
                    UPDATE users
                    SET name = %s,
                        age = %s,
                        email = %s,
                        role = %s

                    WHERE id = %s;
                """, (
                    name,
                    age,
                    email,
                    role,
                    user_id
                ))

        return True, "User updated successfully."

    except errors.UniqueViolation:
        return False, "This email is already used."

    except (ValueError, TypeError):
        return False, "Invalid information."

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "Could not update user."


# ==========================================
# 15. ADMIN: CHANGE ANY USER PASSWORD
# ==========================================

def admin_change_user_password(user_id, new_password):

    try:

        if len(new_password) < 8:
            return False, "Password must contain at least 8 characters."

        new_hash = hash_password(new_password)

        with get_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    UPDATE users
                    SET password_hash = %s
                    WHERE id = %s;
                """, (new_hash, user_id))

                if cur.rowcount == 0:
                    return False, "User not found."

        return True, "User password updated successfully."

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "Could not change password."


# ==========================================
# 16. ADMIN: DELETE USER
# ==========================================

def admin_delete_user(user_id, current_admin_id=None):

    try:

        with get_connection() as conn:
            with conn.cursor() as cur:

                if current_admin_id is not None:
                    if int(user_id) == int(current_admin_id):
                        return False, "You cannot delete your own account."

                cur.execute("""
                    SELECT role
                    FROM users
                    WHERE id = %s
                    FOR UPDATE;
                """, (user_id,))

                result = cur.fetchone()

                if not result:
                    return False, "User not found."

                if result[0] == "admin":

                    cur.execute("""
                        SELECT COUNT(*)
                        FROM users
                        WHERE role = 'admin';
                    """)

                    if cur.fetchone()[0] <= 1:
                        return False, "At least one admin must exist."

                cur.execute("""
                    DELETE FROM users
                    WHERE id = %s;
                """, (user_id,))

        return True, "User deleted successfully."

    except (ValueError, TypeError):
        return False, "Invalid user ID."

    except psycopg2.Error as error:
        print("Database error:", error)
        return False, "Could not delete user."


# ==========================================
# 17. TEST DATABASE CONNECTION
# ==========================================

if __name__ == "__main__":

    try:

        init_db()

        print("PostgreSQL connected successfully!")
        print("Total registered users:", count_users())

        admin = get_user_by_email(ADMIN_EMAIL)

        if admin:
            print("Admin name:", admin[1])
            print("Admin role:", admin[6])

    except psycopg2.Error as error:
        print("Database connection failed:", error)
