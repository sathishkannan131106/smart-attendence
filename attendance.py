import sqlite3
from datetime import datetime
import os


# ============================================================
# SMART ATTENDANCE SYSTEM
# ATTENDANCE DATABASE MODULE
#
# IMPORTANT:
# Database "hour" column is used to store PERIOD NUMBER.
#
# Period 1 -> hour = 1
# Period 2 -> hour = 2
# Period 3 -> hour = 3
# ...
# Period 8 -> hour = 8
# ============================================================


# ============================================================
# DATABASE PATH
# ============================================================

DB_NAME = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "attendance.db"
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    conn = sqlite3.connect(DB_NAME)

    conn.row_factory = sqlite3.Row

    return conn


# ============================================================
# NORMALIZE PERIOD
# ============================================================

def normalize_period(period=None, hour=None):

    # New system uses period
    if period is None and hour is not None:
        period = hour

    # Default = Period 1
    if period is None:
        period = 1

    try:
        period = int(period)

    except (TypeError, ValueError):
        period = 1

    # Only allow Period 1 - Period 8
    if period < 1 or period > 8:
        period = 1

    return period


# ============================================================
# MARK STUDENT PRESENT
# ============================================================

def mark_present(
    student_id,
    date=None,
    period=None,
    hour=None
):

    now = datetime.now()

    # --------------------------------------------------------
    # DATE
    # --------------------------------------------------------

    if date is None:
        date = now.strftime("%Y-%m-%d")

    # --------------------------------------------------------
    # PERIOD
    # --------------------------------------------------------

    period = normalize_period(
        period=period,
        hour=hour
    )

    # --------------------------------------------------------
    # CURRENT TIME
    # --------------------------------------------------------

    current_time = now.strftime("%H:%M:%S")

    # --------------------------------------------------------
    # STUDENT ID
    # --------------------------------------------------------

    student_id = str(student_id).strip()

    if not student_id:

        print(
            "[Attendance] ERROR: Empty student ID"
        )

        return False

    try:

        with sqlite3.connect(DB_NAME) as conn:

            cursor = conn.cursor()

            # =================================================
            # CHECK EXISTING ATTENDANCE
            # =================================================

            cursor.execute(
                """
                SELECT id, status
                FROM attendance
                WHERE student_id = ?
                  AND date = ?
                  AND hour = ?
                LIMIT 1
                """,
                (
                    student_id,
                    date,
                    period
                )
            )

            existing = cursor.fetchone()

            # =================================================
            # EXISTING RECORD
            # =================================================

            if existing:

                attendance_id = existing[0]

                cursor.execute(
                    """
                    UPDATE attendance
                    SET status = ?,
                        time = ?
                    WHERE id = ?
                    """,
                    (
                        "Present",
                        current_time,
                        attendance_id
                    )
                )

            # =================================================
            # NEW RECORD
            # =================================================

            else:

                cursor.execute(
                    """
                    INSERT INTO attendance
                    (
                        student_id,
                        date,
                        time,
                        hour,
                        status
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        student_id,
                        date,
                        current_time,
                        period,
                        "Present"
                    )
                )

            conn.commit()

        # =====================================================
        # SUCCESS LOG
        # =====================================================

        print(
            f"[Attendance] PRESENT | "
            f"Student: {student_id} | "
            f"Date: {date} | "
            f"Period: {period}"
        )

        return True

    except sqlite3.Error as e:

        print(
            f"[Attendance] DATABASE ERROR: {e}"
        )

        return False

    except Exception as e:

        print(
            f"[Attendance] ERROR: {e}"
        )

        return False


# ============================================================
# MARK ABSENT STUDENTS
# ============================================================

def mark_absent_students(
    recognized_students,
    date=None,
    period=None,
    hour=None
):

    now = datetime.now()

    # --------------------------------------------------------
    # DATE
    # --------------------------------------------------------

    if date is None:
        date = now.strftime("%Y-%m-%d")

    # --------------------------------------------------------
    # PERIOD
    # --------------------------------------------------------

    period = normalize_period(
        period=period,
        hour=hour
    )

    # --------------------------------------------------------
    # CURRENT TIME
    # --------------------------------------------------------

    current_time = now.strftime("%H:%M:%S")

    # --------------------------------------------------------
    # RECOGNIZED STUDENTS
    # --------------------------------------------------------

    recognized = {
        str(student_id).strip()
        for student_id in recognized_students
    }

    try:

        with sqlite3.connect(DB_NAME) as conn:

            cursor = conn.cursor()

            # =================================================
            # GET ALL REGISTERED STUDENTS
            # =================================================

            cursor.execute(
                """
                SELECT student_id
                FROM students
                """
            )

            students = cursor.fetchall()

            # =================================================
            # PROCESS EACH STUDENT
            # =================================================

            for row in students:

                student_id = str(row[0]).strip()

                # ------------------------------------------------
                # STUDENT WAS RECOGNIZED
                # ------------------------------------------------

                if student_id in recognized:

                    continue

                # ------------------------------------------------
                # CHECK EXISTING ATTENDANCE
                # ------------------------------------------------

                cursor.execute(
                    """
                    SELECT id
                    FROM attendance
                    WHERE student_id = ?
                      AND date = ?
                      AND hour = ?
                    LIMIT 1
                    """,
                    (
                        student_id,
                        date,
                        period
                    )
                )

                existing = cursor.fetchone()

                # ------------------------------------------------
                # ALREADY HAS ATTENDANCE
                # ------------------------------------------------

                if existing:

                    continue

                # ------------------------------------------------
                # INSERT ABSENT
                # ------------------------------------------------

                cursor.execute(
                    """
                    INSERT INTO attendance
                    (
                        student_id,
                        date,
                        time,
                        hour,
                        status
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        student_id,
                        date,
                        current_time,
                        period,
                        "Absent"
                    )
                )

            # =================================================
            # SAVE CHANGES
            # =================================================

            conn.commit()

        # =====================================================
        # SUCCESS LOG
        # =====================================================

        print(
            f"[Attendance] ABSENT FINALIZED | "
            f"Date: {date} | "
            f"Period: {period}"
        )

        return True

    except sqlite3.Error as e:

        print(
            f"[Attendance] DATABASE ERROR: {e}"
        )

        return False

    except Exception as e:

        print(
            f"[Attendance] ERROR: {e}"
        )

        return False


# ============================================================
# GET ATTENDANCE FOR DATE + PERIOD
# ============================================================

def get_attendance(
    date=None,
    period=None,
    hour=None
):

    now = datetime.now()

    if date is None:

        date = now.strftime("%Y-%m-%d")

    period = normalize_period(
        period=period,
        hour=hour
    )

    try:

        with sqlite3.connect(DB_NAME) as conn:

            conn.row_factory = sqlite3.Row

            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT
                    id,
                    student_id,
                    date,
                    time,
                    hour,
                    status
                FROM attendance
                WHERE date = ?
                  AND hour = ?
                ORDER BY student_id
                """,
                (
                    date,
                    period
                )
            )

            rows = cursor.fetchall()

            return [dict(row) for row in rows]

    except Exception as e:

        print(
            f"[Attendance] ERROR getting attendance: {e}"
        )

        return []


# ============================================================
# CHECK SINGLE STUDENT ATTENDANCE
# ============================================================

def get_student_attendance(
    student_id,
    date=None,
    period=None,
    hour=None
):

    now = datetime.now()

    if date is None:

        date = now.strftime("%Y-%m-%d")

    period = normalize_period(
        period=period,
        hour=hour
    )

    student_id = str(student_id).strip()

    try:

        with sqlite3.connect(DB_NAME) as conn:

            conn.row_factory = sqlite3.Row

            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT
                    id,
                    student_id,
                    date,
                    time,
                    hour,
                    status
                FROM attendance
                WHERE student_id = ?
                  AND date = ?
                  AND hour = ?
                LIMIT 1
                """,
                (
                    student_id,
                    date,
                    period
                )
            )

            row = cursor.fetchone()

            if row:

                return dict(row)

            return None

    except Exception as e:

        print(
            f"[Attendance] ERROR checking student: {e}"
        )

        return None


# ============================================================
# DELETE ATTENDANCE FOR DATE + PERIOD
# ============================================================

def delete_period_attendance(
    date=None,
    period=None,
    hour=None
):

    now = datetime.now()

    if date is None:

        date = now.strftime("%Y-%m-%d")

    period = normalize_period(
        period=period,
        hour=hour
    )

    try:

        with sqlite3.connect(DB_NAME) as conn:

            cursor = conn.cursor()

            cursor.execute(
                """
                DELETE FROM attendance
                WHERE date = ?
                  AND hour = ?
                """,
                (
                    date,
                    period
                )
            )

            deleted_count = cursor.rowcount

            conn.commit()

        print(
            f"[Attendance] DELETED | "
            f"Date: {date} | "
            f"Period: {period} | "
            f"Records: {deleted_count}"
        )

        return True

    except Exception as e:

        print(
            f"[Attendance] ERROR deleting attendance: {e}"
        )

        return False


# ============================================================
# TEST / DEBUG
# ============================================================

if __name__ == "__main__":

    print("==============================================")
    print(" SMART ATTENDANCE - ATTENDANCE MODULE TEST")
    print("==============================================")

    today = datetime.now().strftime("%Y-%m-%d")

    print(
        f"Database : {DB_NAME}"
    )

    print(
        f"Date     : {today}"
    )

    print(
        "Periods  : 1 - 8"
    )

    print("==============================================")