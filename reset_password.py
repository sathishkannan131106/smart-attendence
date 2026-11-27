import sqlite3
import os
import hashlib
import secrets

DB_NAME = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "attendance.db"
)


def hash_password(password):

    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    )

    return f"{salt}${hashed.hex()}"


conn = sqlite3.connect(DB_NAME)

new_password = "admin123"

new_hash = hash_password(new_password)

conn.execute(
    """
    UPDATE admin
    SET password_hash = ?
    WHERE username = ?
    """,
    (
        new_hash,
        "admin"
    )
)

conn.commit()

print("========================================")
print(" ADMIN PASSWORD RESET SUCCESSFUL")
print("========================================")
print("Username : admin")
print("Password : admin123")
print("========================================")

conn.close()