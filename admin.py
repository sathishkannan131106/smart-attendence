from database import (
    get_connection,
    hash_password,
    verify_password,
    get_settings as db_get_settings
)


# ============================================================
# ADMIN LOGIN
# ============================================================

def login_admin(
    username,
    password
):

    conn = get_connection()


    admin = conn.execute("""
        SELECT
            id,
            username,
            password_hash,
            name,
            email
        FROM admin
        WHERE username = ?
    """, (
        username,
    )).fetchone()


    conn.close()


    if not admin:

        return None


    if not verify_password(
        password,
        admin["password_hash"]
    ):

        return None


    return {

        "id":
            admin["id"],

        "username":
            admin["username"],

        "name":
            admin["name"],

        "email":
            admin["email"]

    }


# ============================================================
# GET ADMIN PROFILE
# ============================================================

def get_admin_profile(
    admin_id
):

    conn = get_connection()


    row = conn.execute("""
        SELECT
            id,
            username,
            name,
            email
        FROM admin
        WHERE id = ?
    """, (
        admin_id,
    )).fetchone()


    conn.close()


    if not row:

        return None


    return dict(row)


# ============================================================
# UPDATE ADMIN PROFILE
# ============================================================

def update_admin_profile(
    admin_id,
    name,
    email
):

    conn = get_connection()


    conn.execute("""
        UPDATE admin

        SET
            name = ?,
            email = ?

        WHERE id = ?
    """, (
        name,
        email,
        admin_id
    ))


    conn.commit()

    conn.close()


# ============================================================
# CHANGE ADMIN PASSWORD
# ============================================================

def change_admin_password(
    admin_id,
    current_password,
    new_password
):

    conn = get_connection()


    row = conn.execute("""
        SELECT password_hash
        FROM admin
        WHERE id = ?
    """, (
        admin_id,
    )).fetchone()


    if not row:

        conn.close()

        return (
            False,
            "Admin account not found"
        )


    if not verify_password(
        current_password,
        row["password_hash"]
    ):

        conn.close()

        return (
            False,
            "Current password is incorrect"
        )


    if len(new_password) < 6:

        conn.close()

        return (
            False,
            "New password must contain at least 6 characters"
        )


    new_hash = hash_password(
        new_password
    )


    conn.execute("""
        UPDATE admin

        SET password_hash = ?

        WHERE id = ?
    """, (
        new_hash,
        admin_id
    ))


    conn.commit()

    conn.close()


    return (
        True,
        "Password changed successfully"
    )


# ============================================================
# GET SETTINGS
# ============================================================

def get_settings():

    return db_get_settings()


# ============================================================
# UPDATE SETTINGS
# ============================================================

def update_settings(data):

    allowed_fields = [

        "recognition_threshold",

        "session_duration",

        "camera_index",

        "camera_width",

        "camera_height",

        "camera_fps",

        "auto_mark_absent",

        "duplicate_attendance",

        "minimum_face_images",

        "allow_student_delete",

        "require_face_registration",

        "report_format",

        "include_absent",

        "include_time",

        "theme",

        "college_name",

        "department_name"

    ]


    fields = []

    values = []


    for field in allowed_fields:

        if field not in data:

            continue


        value = data[field]


        # ----------------------------------------------------
        # Convert boolean values for SQLite
        # ----------------------------------------------------

        if field in [

            "auto_mark_absent",

            "duplicate_attendance",

            "allow_student_delete",

            "require_face_registration",

            "include_absent",

            "include_time"

        ]:

            value = 1 if bool(value) else 0


        fields.append(
            f"{field} = ?"
        )

        values.append(
            value
        )


    if not fields:

        return False


    values.append(1)


    conn = get_connection()


    conn.execute(
        f"""
        UPDATE admin_settings

        SET
            {", ".join(fields)},
            updated_at = CURRENT_TIMESTAMP

        WHERE id = ?
        """,
        values
    )


    conn.commit()

    conn.close()


    return True