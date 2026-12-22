
from db import (
    get_connection,
    hash_password,
    get_user_by_email,
    verify_login
)

email = "zahra@gmail.com"
new_password = "zahra123456"

# Generate a secure password hash
new_hash = hash_password(new_password)

# Update admin password in database
with get_connection() as conn:
    with conn.cursor() as cur:
        cur.execute("""
            UPDATE users
            SET password_hash = %s,
                name = %s,
                role = 'admin'
            WHERE email = %s;
        """, (new_hash, "zahrajafari", email))

        print("Updated rows:", cur.rowcount)

# Test login
user = verify_login(email, new_password)

if user:
    print("Admin login successful!")
    print("Name:", user[1])
    print("Role:", user[6])
else:
    print("Admin login failed!")
