import sqlite3
import os
import hashlib
import secrets

DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attendance.db")


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    conn = sqlite3.connect(DB_NAME)

    conn.row_factory = sqlite3.Row

    return conn


# ============================================================
# PASSWORD HASH
# ============================================================

def hash_password(password):

    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    )

    return f"{salt}${hashed.hex()}"


# ============================================================
# VERIFY PASSWORD
# ============================================================

def verify_password(password, stored_hash):

    try:

        salt, saved_hash = stored_hash.split("$")

        hashed = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            100000
        )

        return secrets.compare_digest(
            hashed.hex(),
            saved_hash
        )

    except Exception:

        return False


# ============================================================
# DATABASE COLUMN MIGRATION
# ============================================================

def ensure_column(
    conn,
    table,
    column,
    definition
):

    columns = conn.execute(
        f"PRAGMA table_info({table})"
    ).fetchall()

    existing_columns = [
        row["name"]
        for row in columns
    ]

    if column not in existing_columns:

        conn.execute(
            f"""
            ALTER TABLE {table}
            ADD COLUMN {column} {definition}
            """
        )


# ============================================================
# CREATE DATABASE
# ============================================================

def create_database():

    conn = get_connection()

    cursor = conn.cursor()


    # --------------------------------------------------------
    # STUDENTS
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (

            student_id TEXT PRIMARY KEY,

            name TEXT NOT NULL,

            department TEXT NOT NULL,

            year TEXT NOT NULL,

            section TEXT NOT NULL

        )
    """)


    # --------------------------------------------------------
    # ADMIN
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT UNIQUE NOT NULL,

            password_hash TEXT NOT NULL,

            name TEXT DEFAULT 'Administrator',

            email TEXT DEFAULT '',

            created_at
            TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)


    # --------------------------------------------------------
    # ADMIN SETTINGS
    # --------------------------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin_settings (

            id INTEGER PRIMARY KEY CHECK (id = 1),

            recognition_threshold
            REAL DEFAULT 0.363,

            session_duration
            INTEGER DEFAULT 60,

            camera_index
            INTEGER DEFAULT 0,

            camera_width
            INTEGER DEFAULT 1280,

            camera_height
            INTEGER DEFAULT 720,

            camera_fps
            INTEGER DEFAULT 30,

            auto_mark_absent
            INTEGER DEFAULT 1,

            duplicate_attendance
            INTEGER DEFAULT 0,

            minimum_face_images
            INTEGER DEFAULT 20,

            allow_student_delete
            INTEGER DEFAULT 1,

            require_face_registration
            INTEGER DEFAULT 1,

            report_format
            TEXT DEFAULT 'CSV',

            include_absent
            INTEGER DEFAULT 1,

            include_time
            INTEGER DEFAULT 1,

            theme
            TEXT DEFAULT 'light',

            college_name
            TEXT DEFAULT 'Smart Attendance System',

            department_name
            TEXT DEFAULT 'Computer Science',

            updated_at
            TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)


    # --------------------------------------------------------
    # MIGRATE OLD DATABASE
    # --------------------------------------------------------

    settings_columns = {

        "recognition_threshold":
            "REAL DEFAULT 0.363",

        "session_duration":
            "INTEGER DEFAULT 60",

        "camera_index":
            "INTEGER DEFAULT 0",

        "camera_width":
            "INTEGER DEFAULT 1280",

        "camera_height":
            "INTEGER DEFAULT 720",

        "camera_fps":
            "INTEGER DEFAULT 30",

        "auto_mark_absent":
            "INTEGER DEFAULT 1",

        "duplicate_attendance":
            "INTEGER DEFAULT 0",

        "minimum_face_images":
            "INTEGER DEFAULT 20",

        "allow_student_delete":
            "INTEGER DEFAULT 1",

        "require_face_registration":
            "INTEGER DEFAULT 1",

        "report_format":
            "TEXT DEFAULT 'CSV'",

        "include_absent":
            "INTEGER DEFAULT 1",

        "include_time":
            "INTEGER DEFAULT 1",

        "theme":
            "TEXT DEFAULT 'light'",

        "college_name":
            "TEXT DEFAULT 'Smart Attendance System'",

        "department_name":
            "TEXT DEFAULT 'Computer Science'",

        "updated_at":
            "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
    }


    for column, definition in settings_columns.items():

        ensure_column(
            conn,
            "admin_settings",
            column,
            definition
        )


    # --------------------------------------------------------
    # DEFAULT ADMIN
    # --------------------------------------------------------

    admin_exists = cursor.execute("""
        SELECT id
        FROM admin
        LIMIT 1
    """).fetchone()


    if not admin_exists:

        password_hash = hash_password(
            "admin123"
        )

        cursor.execute("""
            INSERT INTO admin
            (
                username,
                password_hash,
                name,
                email
            )
            VALUES (?, ?, ?, ?)
        """, (
            "admin",
            password_hash,
            "Administrator",
            ""
        ))


    # --------------------------------------------------------
    # DEFAULT SETTINGS
    # --------------------------------------------------------

    settings_exists = cursor.execute("""
        SELECT id
        FROM admin_settings
        WHERE id = 1
    """).fetchone()


    if not settings_exists:

        cursor.execute("""
            INSERT INTO admin_settings
            (
                id
            )
            VALUES
            (
                1
            )
        """)


    conn.commit()

    conn.close()


# ============================================================
# ATTENDANCE TABLE
# ============================================================

def create_attendance_table():

    conn = get_connection()

    cursor = conn.cursor()


    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            student_id TEXT NOT NULL,

            date TEXT NOT NULL,

            time TEXT,

            hour INTEGER,

            status TEXT DEFAULT 'Present',

            created_at
            TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(student_id)
            REFERENCES students(student_id)
            ON DELETE CASCADE

        )
    """)


    conn.commit()

    conn.close()


# ============================================================
# GET SETTINGS
# ============================================================

def get_settings():

    conn = get_connection()


    row = conn.execute("""
        SELECT *
        FROM admin_settings
        WHERE id = 1
    """).fetchone()


    conn.close()


    if not row:

        return {}


    data = dict(row)


    boolean_fields = [

        "auto_mark_absent",

        "duplicate_attendance",

        "allow_student_delete",

        "require_face_registration",

        "include_absent",

        "include_time"

    ]


    for field in boolean_fields:

        if field in data:

            data[field] = bool(
                data[field]
            )


    return data