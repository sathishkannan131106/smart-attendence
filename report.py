import sqlite3
import os
from datetime import datetime


# ============================================================
# DATABASE
# ============================================================

DB_NAME = os.path.join(
    os.path.dirname(
        os.path.abspath(__file__)
    ),
    "attendance.db"
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    conn = sqlite3.connect(
        DB_NAME
    )

    conn.row_factory = sqlite3.Row

    return conn


# ============================================================
# NORMALIZE STUDENT ID
# ============================================================

def normalize_student_id(student_id):

    if student_id is None:
        return ""

    return str(
        student_id
    ).strip()


# ============================================================
# GET REPORT
# ============================================================

def get_report(
    date=None,
    hour=None,
    student_id=None
):

    date = (
        date
        or datetime.now().strftime(
            "%Y-%m-%d"
        )
    )


    # --------------------------------------------------------
    # NORMALIZE STUDENT ID
    # --------------------------------------------------------

    search_student_id = (
        normalize_student_id(
            student_id
        )
        if student_id is not None
        else ""
    )


    conn = get_connection()

    cur = conn.cursor()


    # ========================================================
    # ALL PERIODS
    # ========================================================

    if hour is None or str(hour).strip() == "":

        # ----------------------------------------------------
        # WITHOUT STUDENT SEARCH
        # ----------------------------------------------------

        if search_student_id == "":

            cur.execute(
                """
                SELECT

                    s.student_id AS student_id,

                    s.name AS name,

                    s.department AS department,

                    s.year AS year,

                    s.section AS section,

                    COALESCE(
                        a.status,
                        'Not Marked'
                    ) AS status,

                    COALESCE(
                        a.time,
                        '--'
                    ) AS time,

                    a.hour AS hour,

                    COALESCE(
                        p.name,
                        CASE
                            WHEN a.hour IS NOT NULL
                            THEN 'Period ' || a.hour
                            ELSE '--'
                        END
                    ) AS period_name

                FROM students s

                LEFT JOIN attendance a
                    ON a.student_id = s.student_id
                    AND a.date = ?

                LEFT JOIN periods p
                    ON p.period = a.hour

                ORDER BY
                    s.student_id,
                    a.hour
                """,
                (
                    date,
                )
            )


        # ----------------------------------------------------
        # EXACT STUDENT ID SEARCH
        # ----------------------------------------------------

        else:

            cur.execute(
                """
                SELECT

                    s.student_id AS student_id,

                    s.name AS name,

                    s.department AS department,

                    s.year AS year,

                    s.section AS section,

                    COALESCE(
                        a.status,
                        'Not Marked'
                    ) AS status,

                    COALESCE(
                        a.time,
                        '--'
                    ) AS time,

                    a.hour AS hour,

                    COALESCE(
                        p.name,
                        CASE
                            WHEN a.hour IS NOT NULL
                            THEN 'Period ' || a.hour
                            ELSE '--'
                        END
                    ) AS period_name

                FROM students s

                LEFT JOIN attendance a
                    ON a.student_id = s.student_id
                    AND a.date = ?

                LEFT JOIN periods p
                    ON p.period = a.hour

                WHERE
                    CAST(s.student_id AS TEXT) = ?

                ORDER BY
                    a.hour
                """,
                (
                    date,
                    search_student_id
                )
            )


    # ========================================================
    # SPECIFIC PERIOD
    # ========================================================

    else:

        try:

            period_number = int(
                str(hour).strip()
            )

        except (
            ValueError,
            TypeError
        ):

            conn.close()

            return []


        # ----------------------------------------------------
        # VALID PERIOD
        # ----------------------------------------------------

        if not (
            1 <= period_number <= 8
        ):

            conn.close()

            return []


        # ----------------------------------------------------
        # WITHOUT STUDENT SEARCH
        # ----------------------------------------------------

        if search_student_id == "":

            cur.execute(
                """
                SELECT

                    s.student_id AS student_id,

                    s.name AS name,

                    s.department AS department,

                    s.year AS year,

                    s.section AS section,

                    COALESCE(
                        a.status,
                        'Not Marked'
                    ) AS status,

                    COALESCE(
                        a.time,
                        '--'
                    ) AS time,

                    a.hour AS hour,

                    COALESCE(
                        p.name,
                        'Period ' || ?
                    ) AS period_name

                FROM students s

                LEFT JOIN attendance a
                    ON a.student_id = s.student_id
                    AND a.date = ?
                    AND a.hour = ?

                LEFT JOIN periods p
                    ON p.period = ?

                ORDER BY
                    s.student_id
                """,
                (
                    period_number,
                    date,
                    period_number,
                    period_number
                )
            )


        # ----------------------------------------------------
        # EXACT STUDENT ID + PERIOD
        # ----------------------------------------------------

        else:

            cur.execute(
                """
                SELECT

                    s.student_id AS student_id,

                    s.name AS name,

                    s.department AS department,

                    s.year AS year,

                    s.section AS section,

                    COALESCE(
                        a.status,
                        'Not Marked'
                    ) AS status,

                    COALESCE(
                        a.time,
                        '--'
                    ) AS time,

                    a.hour AS hour,

                    COALESCE(
                        p.name,
                        'Period ' || ?
                    ) AS period_name

                FROM students s

                LEFT JOIN attendance a
                    ON a.student_id = s.student_id
                    AND a.date = ?
                    AND a.hour = ?

                LEFT JOIN periods p
                    ON p.period = ?

                WHERE
                    CAST(s.student_id AS TEXT) = ?

                ORDER BY
                    s.student_id
                """,
                (
                    period_number,
                    date,
                    period_number,
                    period_number,
                    search_student_id
                )
            )


    # ========================================================
    # CONVERT ROWS TO DICTIONARIES
    # ========================================================

    rows = []

    for row in cur.fetchall():

        item = dict(row)

        # ----------------------------------------------------
        # Make sure student_id is always a clean string
        # ----------------------------------------------------

        item["student_id"] = normalize_student_id(
            item.get("student_id")
        )

        # ----------------------------------------------------
        # Keep period name available
        # ----------------------------------------------------

        if (
            item.get("period_name")
            is None
        ):

            item["period_name"] = "--"


        rows.append(
            item
        )


    conn.close()

    return rows


# ============================================================
# SUMMARY
# ============================================================

def summary(
    date=None,
    hour=None,
    student_id=None
):

    date = (
        date
        or datetime.now().strftime(
            "%Y-%m-%d"
        )
    )


    rows = get_report(
        date=date,
        hour=hour,
        student_id=student_id
    )


    # ========================================================
    # UNIQUE STUDENTS
    # ========================================================

    student_ids = set()


    for row in rows:

        student_id_value = normalize_student_id(
            row.get(
                "student_id"
            )
        )


        if student_id_value:

            student_ids.add(
                student_id_value
            )


    total = len(
        student_ids
    )


    # ========================================================
    # PRESENT / ABSENT
    # ========================================================

    present_students = set()

    absent_students = set()


    for row in rows:

        student_id_value = normalize_student_id(
            row.get(
                "student_id"
            )
        )


        if not student_id_value:
            continue


        status = str(
            row.get(
                "status",
                ""
            )
        ).strip().lower()


        if status == "present":

            present_students.add(
                student_id_value
            )


        elif status == "absent":

            absent_students.add(
                student_id_value
            )


    # ========================================================
    # COUNTS
    # ========================================================

    present = len(
        present_students
    )

    absent = len(
        absent_students
    )


    # ========================================================
    # NOT MARKED
    # ========================================================

    not_marked = max(
        total
        - present
        - absent,
        0
    )


    # ========================================================
    # ATTENDANCE PERCENTAGE
    # ========================================================

    percentage = (

        round(
            (
                present
                / total
            ) * 100,
            1
        )

        if total

        else 0

    )


    # ========================================================
    # RETURN SUMMARY
    # ========================================================

    return {

        "date":
            date,

        "hour":
            hour,

        "student_id":
            normalize_student_id(
                student_id
            )
            if student_id is not None
            else "",

        "total":
            total,

        "present":
            present,

        "absent":
            absent,

        "not_marked":
            not_marked,

        "percentage":
            percentage
    }