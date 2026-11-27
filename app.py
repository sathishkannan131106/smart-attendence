import os
import sys
import sqlite3
import shutil
import cv2
import numpy as np
import threading
import re

from flask import (
    Flask,
    render_template,
    Response,
    jsonify,
    request,
    session,
    redirect
)

from face_recognition import FaceEngine

from database import (
    create_database,
    create_attendance_table,
    get_settings
)

from report import (
    get_report,
    summary
)

from admin import (
    login_admin,
    get_admin_profile,
    update_admin_profile,
    change_admin_password,
    update_settings
)


# ============================================================
# BASE DIRECTORY
# ============================================================

if getattr(sys, "frozen", False):

    BASE_DIR = os.path.dirname(
        sys.executable
    )

else:

    BASE_DIR = os.path.dirname(
        os.path.abspath(__file__)
    )


# ============================================================
# PROJECT DIRECTORIES
# ============================================================

TEMPLATES_DIR = os.path.join(
    BASE_DIR,
    "templates"
)

STATIC_DIR = os.path.join(
    BASE_DIR,
    "static"
)

DB_NAME = os.path.join(
    BASE_DIR,
    "attendance.db"
)

STUDENT_FOLDER = os.path.join(
    BASE_DIR,
    "students"
)


# ============================================================
# CREATE DATABASE
# ============================================================

create_database()

create_attendance_table()


# ============================================================
# DEFAULT 8 PERIODS
# ============================================================

DEFAULT_PERIODS = [

    {
        "period": 1,
        "name": "Period 1",
        "start": "09:00",
        "end": "09:50"
    },

    {
        "period": 2,
        "name": "Period 2",
        "start": "09:50",
        "end": "10:40"
    },

    {
        "period": 3,
        "name": "Period 3",
        "start": "10:40",
        "end": "11:30"
    },

    {
        "period": 4,
        "name": "Period 4",
        "start": "11:30",
        "end": "12:20"
    },

    {
        "period": 5,
        "name": "Period 5",
        "start": "13:10",
        "end": "14:00"
    },

    {
        "period": 6,
        "name": "Period 6",
        "start": "14:00",
        "end": "14:50"
    },

    {
        "period": 7,
        "name": "Period 7",
        "start": "14:50",
        "end": "15:40"
    },

    {
        "period": 8,
        "name": "Period 8",
        "start": "15:40",
        "end": "16:30"
    }

]


# ============================================================
# PERIOD TABLE
# ============================================================

def init_period_table():

    with sqlite3.connect(DB_NAME) as conn:

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS periods (
                period INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL
            )
            """
        )

        count = conn.execute(
            "SELECT COUNT(*) FROM periods"
        ).fetchone()[0]

        if count == 0:

            conn.executemany(
                """
                INSERT INTO periods
                (
                    period,
                    name,
                    start_time,
                    end_time
                )
                VALUES (?, ?, ?, ?)
                """,
                [
                    (
                        p["period"],
                        p["name"],
                        p["start"],
                        p["end"]
                    )
                    for p in DEFAULT_PERIODS
                ]
            )

        conn.commit()


# ============================================================
# GET PERIODS
# ============================================================

def get_periods():

    with sqlite3.connect(DB_NAME) as conn:

        rows = conn.execute(
            """
            SELECT
                period,
                name,
                start_time,
                end_time
            FROM periods
            ORDER BY period
            """
        ).fetchall()

    return [

        {
            "period": int(row[0]),
            "name": row[1],
            "start": row[2],
            "end": row[3]
        }

        for row in rows

    ]


# ============================================================
# SAVE PERIODS
# ============================================================

def save_periods(periods):

    if not isinstance(periods, list):

        raise ValueError(
            "Invalid period data"
        )

    if len(periods) != 8:

        raise ValueError(
            "Exactly 8 periods are required"
        )

    cleaned = []

    for i, period_data in enumerate(
        periods,
        1
    ):

        if not isinstance(
            period_data,
            dict
        ):

            raise ValueError(
                "Invalid period data"
            )

        try:

            number = int(
                period_data.get(
                    "period",
                    i
                )
            )

        except Exception:

            raise ValueError(
                f"Invalid period number for Period {i}"
            )

        name = str(
            period_data.get(
                "name",
                ""
            )
        ).strip()

        start = str(
            period_data.get(
                "start",
                ""
            )
        ).strip()

        end = str(
            period_data.get(
                "end",
                ""
            )
        ).strip()

        if number != i:

            raise ValueError(
                "Periods must be numbered 1 to 8"
            )

        if not name:

            raise ValueError(
                f"Period {i} name is required"
            )

        time_pattern = (
            r"(?:[01]\d|2[0-3]):[0-5]\d"
        )

        if not re.fullmatch(
            time_pattern,
            start
        ):

            raise ValueError(
                f"Period {i} start time must be HH:MM"
            )

        if not re.fullmatch(
            time_pattern,
            end
        ):

            raise ValueError(
                f"Period {i} end time must be HH:MM"
            )

        cleaned.append(
            (
                number,
                name,
                start,
                end
            )
        )

    with sqlite3.connect(DB_NAME) as conn:

        conn.execute(
            "DELETE FROM periods"
        )

        conn.executemany(
            """
            INSERT INTO periods
            (
                period,
                name,
                start_time,
                end_time
            )
            VALUES (?, ?, ?, ?)
            """,
            cleaned
        )

        conn.commit()

    return get_periods()


# ============================================================
# INITIALIZE PERIODS
# ============================================================

init_period_table()


# ============================================================
# CREATE STUDENT FOLDER
# ============================================================

os.makedirs(
    STUDENT_FOLDER,
    exist_ok=True
)


# ============================================================
# FLASK APP
# ============================================================

app = Flask(
    __name__,
    template_folder=TEMPLATES_DIR,
    static_folder=STATIC_DIR
)


# ============================================================
# SECRET KEY
# ============================================================

app.secret_key = os.environ.get(
    "SMART_ATTENDANCE_SECRET_KEY",
    "smart-attendance-local-secret-key"
)


# ============================================================
# FACE ENGINE
# ============================================================

engine = FaceEngine()

camera_thread = None


# ============================================================
# GLOBAL SETTINGS
# ============================================================

@app.context_processor
def inject_global_settings():

    try:

        return {

            "app_settings":
                get_settings(),

            "app_periods":
                get_periods()

        }

    except Exception:

        return {

            "app_settings": {},

            "app_periods": []

        }


# ============================================================
# LOGIN REQUIRED HELPER
# ============================================================

def is_logged_in():

    return bool(
        session.get("admin_id")
    )


# ============================================================
# HOME
# ============================================================

@app.route("/")
def index():

    if not is_logged_in():

        return redirect("/login")

    return render_template(
        "dashboard.html"
    )


# ============================================================
# LOGIN PAGE
# ============================================================

@app.route("/login")
def login_page():

    if is_logged_in():

        return redirect("/")

    return render_template(
        "login.html"
    )


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/dashboard")
def dashboard_page():

    if not is_logged_in():

        return redirect("/login")

    return render_template(
        "dashboard.html"
    )


# ============================================================
# STUDENTS
# ============================================================

@app.route("/students")
def students_page():

    if not is_logged_in():

        return redirect("/login")

    return render_template(
        "students.html"
    )


# ============================================================
# ADD STUDENT
# ============================================================

@app.route("/add-student")
def add_student_page():

    if not is_logged_in():

        return redirect("/login")

    return render_template(
        "add_student.html"
    )


# ============================================================
# ATTENDANCE
# ============================================================

@app.route("/attendance")
def attendance_page():

    if not is_logged_in():

        return redirect("/login")

    return render_template(
        "attendance.html"
    )


# ============================================================
# REPORTS
# ============================================================

@app.route("/reports")
def reports_page():

    if not is_logged_in():

        return redirect("/login")

    return render_template(
        "reports.html"
    )


# ============================================================
# SETTINGS
# ============================================================

@app.route("/settings")
def settings_page():

    if not is_logged_in():

        return redirect("/login")

    return render_template(
        "settings.html"
    )


# ============================================================
# VIDEO FEED
# ============================================================

@app.route("/video_feed")
def video_feed():

    if not is_logged_in():

        return "Unauthorized", 401

    return Response(
        engine.generate_frames(),
        mimetype=(
            "multipart/x-mixed-replace; "
            "boundary=frame"
        )
    )


# ============================================================
# START ATTENDANCE
# ============================================================

@app.route(
    "/api/start",
    methods=["POST"]
)
def start_attendance():

    global camera_thread

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Please login first"
        ), 401

    try:

        # ----------------------------------------------------
        # GET REQUEST DATA
        # ----------------------------------------------------

        data = (
            request.get_json(
                silent=True
            )
            or {}
        )

        # ----------------------------------------------------
        # GET SELECTED PERIOD
        # ----------------------------------------------------

        period_value = data.get(
            "period",
            1
        )

        try:

            period = int(
                period_value
            )

        except (
            TypeError,
            ValueError
        ):

            period = 1

        # ----------------------------------------------------
        # VALIDATE PERIOD
        # ----------------------------------------------------

        if period < 1 or period > 8:

            return jsonify(
                success=False,
                message=(
                    "Invalid period. "
                    "Period must be between 1 and 8."
                )
            ), 400

        # ----------------------------------------------------
        # CHECK RUNNING
        # ----------------------------------------------------

        if engine.running:

            return jsonify(
                success=True,
                message=(
                    "Attendance session "
                    "already running"
                ),
                status=engine.get_status()
            )

        # ----------------------------------------------------
        # START ENGINE WITH SELECTED PERIOD
        # ----------------------------------------------------

        engine.start_session(
            period
        )

        # ----------------------------------------------------
        # CREATE CAMERA THREAD
        # ----------------------------------------------------

        camera_thread = threading.Thread(
            target=engine.run_camera,
            daemon=True
        )

        camera_thread.start()

        print(
            "[APP] Attendance started "
            f"for Period {period}"
        )

        return jsonify(
            success=True,
            message=(
                "Attendance started successfully"
            ),
            period=period,
            status=engine.get_status()
        )

    except Exception as e:

        print(
            f"[APP] Start attendance error: {e}"
        )

        return jsonify(
            success=False,
            message=(
                "Unable to start attendance: "
                f"{str(e)}"
            )
        ), 500


# ============================================================
# STOP ATTENDANCE
# ============================================================

@app.route(
    "/api/stop",
    methods=["POST"]
)
def stop_attendance():

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Please login first"
        ), 401

    try:

        if not engine.running:

            return jsonify(
                success=True,
                message=(
                    "Attendance session "
                    "is not running"
                ),
                status=engine.get_status()
            )

        # ----------------------------------------------------
        # STOP ENGINE
        # ----------------------------------------------------

        engine.stop_session()

        print(
            "[APP] Attendance stopped "
            f"for Period "
            f"{engine.current_period}"
        )

        return jsonify(
            success=True,
            message=(
                "Attendance stopped successfully"
            ),
            period=engine.current_period,
            status=engine.get_status()
        )

    except Exception as e:

        print(
            f"[APP] Stop attendance error: {e}"
        )

        return jsonify(
            success=False,
            message=(
                "Unable to stop attendance: "
                f"{str(e)}"
            )
        ), 500


# ============================================================
# SYSTEM STATUS
# ============================================================

@app.route("/api/status")
def status():

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    try:

        return jsonify(
            success=True,
            **engine.get_status()
        )

    except Exception as e:

        return jsonify(
            success=False,
            message=str(e)
        ), 500


# ============================================================
# GET PERIOD PARAMETER
# ============================================================

def get_requested_period():

    # New frontend parameter
    period = request.args.get(
        "period"
    )

    # Old frontend compatibility
    if period is None:

        period = request.args.get(
            "hour"
        )

    # Empty parameter = all periods
    if period in (
        None,
        "",
        "all",
        "All"
    ):

        return None

    try:

        period_number = int(
            period
        )

    except (
        TypeError,
        ValueError
    ):

        raise ValueError(
            "Invalid period"
        )

    if (
        period_number < 1
        or
        period_number > 8
    ):

        raise ValueError(
            "Period must be between 1 and 8"
        )

    return period_number


# ============================================================
# ATTENDANCE API
# ============================================================

@app.route("/api/attendance")
def attendance():

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    try:

        date = request.args.get(
            "date"
        )

        period = get_requested_period()

        rows = get_report(
            date,
            period
        )

        report_summary = summary(
            date,
            period
        )

        return jsonify(
            success=True,
            rows=rows,
            summary=report_summary,
            period=period
        )

    except ValueError as e:

        return jsonify(
            success=False,
            message=str(e),
            rows=[],
            summary={}
        ), 400

    except Exception as e:

        print(
            f"[APP] Attendance API error: {e}"
        )

        return jsonify(
            success=False,
            message=(
                "Unable to load attendance: "
                f"{str(e)}"
            ),
            rows=[],
            summary={}
        ), 500

#============================================================
#clear
#===========================================================
@app.route("/api/attendance/clear", methods=["POST"])
def clear_attendance_data():

    if not is_logged_in():
        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    try:

        if engine.running:
            return jsonify(
                success=False,
                message=(
                    "Please stop the current attendance "
                    "session before clearing attendance data."
                )
            ), 409

        with sqlite3.connect(DB_NAME) as conn:

            cursor = conn.execute(
                "DELETE FROM attendance"
            )

            deleted_count = cursor.rowcount

            conn.commit()

        if hasattr(engine, "recognized_students"):
            try:
                engine.recognized_students.clear()
            except Exception:
                pass

        print(
            "[APP] Attendance data cleared. "
            f"Deleted rows: {deleted_count}"
        )

        return jsonify(
            success=True,
            message="All attendance data cleared successfully.",
            deleted_count=deleted_count
        )

    except Exception as e:

        print(f"[APP] Clear attendance error: {e}")

        return jsonify(
            success=False,
            message=(
                "Unable to clear attendance data: "
                f"{str(e)}"
            )
        ), 500
# ============================================================
# REPORT API
# ============================================================

@app.route("/api/report")
def api_report():

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    try:

        date = request.args.get(
            "date"
        )

        period = get_requested_period()

        rows = get_report(
            date,
            period
        )

        report_summary = summary(
            date,
            period
        )

        return jsonify(
            success=True,
            rows=rows,
            summary=report_summary,
            period=period
        )

    except ValueError as e:

        return jsonify(
            success=False,
            message=str(e),
            rows=[],
            summary={}
        ), 400

    except Exception as e:

        print(
            f"[APP] Report API error: {e}"
        )

        return jsonify(
            success=False,
            message=(
                "Unable to load report: "
                f"{str(e)}"
            ),
            rows=[],
            summary={}
        ), 500


# ============================================================
# GET STUDENTS
# ============================================================

@app.route(
    "/api/students",
    methods=["GET"]
)
def get_students():

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    try:

        with sqlite3.connect(
            DB_NAME
        ) as conn:

            rows = conn.execute(
                """
                SELECT
                    student_id,
                    name,
                    department,
                    year,
                    section
                FROM students
                ORDER BY student_id
                """
            ).fetchall()

        students = []

        for row in rows:

            student_id = str(
                row[0]
            )

            folder = os.path.join(
                STUDENT_FOLDER,
                student_id
            )

            registered = False

            if os.path.isdir(folder):

                registered = any(
                    file.lower().endswith(
                        (
                            ".jpg",
                            ".jpeg",
                            ".png"
                        )
                    )
                    for file in os.listdir(
                        folder
                    )
                )

            students.append(
                {
                    "student_id": student_id,
                    "name": row[1],
                    "department": row[2],
                    "year": row[3],
                    "section": row[4],
                    "face_registered": registered
                }
            )

        return jsonify(
            success=True,
            students=students
        )

    except Exception as e:

        return jsonify(
            success=False,
            message=(
                "Unable to load students: "
                f"{str(e)}"
            ),
            students=[]
        ), 500


# ============================================================
# ADD / REGISTER STUDENT
# ============================================================

@app.route(
    "/api/students",
    methods=["POST"]
)
def add_student():

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    folder = None

    try:

        student_id = request.form.get(
            "student_id",
            ""
        ).strip()

        name = request.form.get(
            "name",
            ""
        ).strip()

        department = request.form.get(
            "department",
            ""
        ).strip()

        year = request.form.get(
            "year",
            ""
        ).strip()

        section = request.form.get(
            "section",
            ""
        ).strip()

        files = request.files.getlist(
            "faces[]"
        )

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        if not student_id:

            return jsonify(
                success=False,
                message="Student ID is required"
            ), 400

        if not re.fullmatch(
            r"[A-Za-z0-9_-]{1,50}",
            student_id
        ):

            return jsonify(
                success=False,
                message=(
                    "Student ID can contain only "
                    "letters, numbers, _ and -"
                )
            ), 400

        if not name:

            return jsonify(
                success=False,
                message="Student name is required"
            ), 400

        if not department:

            return jsonify(
                success=False,
                message="Department is required"
            ), 400

        if not year:

            return jsonify(
                success=False,
                message="Year is required"
            ), 400

        if not section:

            return jsonify(
                success=False,
                message="Section is required"
            ), 400

        # ----------------------------------------------------
        # GET SETTINGS
        # ----------------------------------------------------

        settings = get_settings()

        try:

            minimum_images = int(
                settings.get(
                    "minimum_face_images",
                    20
                )
            )

        except Exception:

            minimum_images = 20

        require_value = settings.get(
            "require_face_registration",
            True
        )

        if isinstance(
            require_value,
            str
        ):

            require_face_registration = (
                require_value.strip().lower()
                in (
                    "1",
                    "true",
                    "yes",
                    "on"
                )
            )

        else:

            require_face_registration = bool(
                require_value
            )

        # ----------------------------------------------------
        # MINIMUM UPLOAD CHECK
        # ----------------------------------------------------

        if require_face_registration:

            if len(files) < minimum_images:

                return jsonify(
                    success=False,
                    message=(
                        f"At least "
                        f"{minimum_images} "
                        "face frames are required. "
                        "Please capture again."
                    )
                ), 400

        # ----------------------------------------------------
        # DUPLICATE STUDENT ID
        # ----------------------------------------------------

        with sqlite3.connect(
            DB_NAME
        ) as conn:

            existing = conn.execute(
                """
                SELECT 1
                FROM students
                WHERE student_id = ?
                """,
                (
                    student_id,
                )
            ).fetchone()

        if existing:

            return jsonify(
                success=False,
                message="Student ID already exists"
            ), 409

        # ----------------------------------------------------
        # CREATE FOLDER
        # ----------------------------------------------------

        folder = os.path.join(
            STUDENT_FOLDER,
            student_id
        )

        os.makedirs(
            folder,
            exist_ok=True
        )

        # ----------------------------------------------------
        # PROCESS FACE IMAGES
        # ----------------------------------------------------

        valid = 0

        for file in files:

            if (
                not file
                or
                not file.filename
            ):

                continue

            try:

                data = file.read()

                if not data:

                    continue

                image = cv2.imdecode(
                    np.frombuffer(
                        data,
                        np.uint8
                    ),
                    cv2.IMREAD_COLOR
                )

                if image is None:

                    continue

                crop = engine.extract_face_crop(
                    image
                )

                if crop is None:

                    continue

                filename = (
                    f"face_{valid + 1:02d}.jpg"
                )

                path = os.path.join(
                    folder,
                    filename
                )

                success = cv2.imwrite(
                    path,
                    crop,
                    [
                        cv2.IMWRITE_JPEG_QUALITY,
                        95
                    ]
                )

                if not success:

                    continue

                valid += 1

            except Exception:

                continue

        # ----------------------------------------------------
        # VALID FACE CHECK
        # ----------------------------------------------------

        if require_face_registration:

            if valid < minimum_images:

                shutil.rmtree(
                    folder,
                    ignore_errors=True
                )

                return jsonify(
                    success=False,
                    message=(
                        f"Only {valid} "
                        "frames contained "
                        "a valid face. "
                        f"At least "
                        f"{minimum_images} "
                        "valid face images "
                        "are required."
                    )
                ), 400

        # ----------------------------------------------------
        # INSERT STUDENT
        # ----------------------------------------------------

        with sqlite3.connect(
            DB_NAME
        ) as conn:

            conn.execute(
                """
                INSERT INTO students
                (
                    student_id,
                    name,
                    department,
                    year,
                    section
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    student_id,
                    name,
                    department,
                    year,
                    section
                )
            )

            conn.commit()

        # ----------------------------------------------------
        # RELOAD STUDENTS
        # ----------------------------------------------------

        engine.load_students()

        return jsonify(
            success=True,
            message=(
                "Student registered successfully "
                f"with {valid} face images"
            ),
            student_id=student_id,
            face_count=valid
        )

    except sqlite3.IntegrityError:

        if folder:

            shutil.rmtree(
                folder,
                ignore_errors=True
            )

        return jsonify(
            success=False,
            message="Student ID already exists"
        ), 409

    except Exception as e:

        if folder:

            shutil.rmtree(
                folder,
                ignore_errors=True
            )

        return jsonify(
            success=False,
            message=(
                "Student registration failed: "
                f"{str(e)}"
            )
        ), 500


# ============================================================
# DELETE STUDENT
# ============================================================

@app.route(
    "/api/students/<student_id>",
    methods=["DELETE"]
)
def delete_student(student_id):

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    try:

        student_id = str(
            student_id
        ).strip()

        if not re.fullmatch(
            r"[A-Za-z0-9_-]{1,50}",
            student_id
        ):

            return jsonify(
                success=False,
                message="Invalid student ID"
            ), 400

        settings = get_settings()

        allow_delete = settings.get(
            "allow_student_delete",
            True
        )

        if isinstance(
            allow_delete,
            str
        ):

            allow_delete = (
                allow_delete.strip().lower()
                in (
                    "1",
                    "true",
                    "yes",
                    "on"
                )
            )

        else:

            allow_delete = bool(
                allow_delete
            )

        if not allow_delete:

            return jsonify(
                success=False,
                message=(
                    "Student deletion "
                    "is disabled in Settings"
                )
            ), 403

        with sqlite3.connect(
            DB_NAME
        ) as conn:

            student = conn.execute(
                """
                SELECT 1
                FROM students
                WHERE student_id = ?
                """,
                (
                    student_id,
                )
            ).fetchone()

            if not student:

                return jsonify(
                    success=False,
                    message="Student not found"
                ), 404

            conn.execute(
                """
                DELETE FROM attendance
                WHERE student_id = ?
                """,
                (
                    student_id,
                )
            )

            conn.execute(
                """
                DELETE FROM students
                WHERE student_id = ?
                """,
                (
                    student_id,
                )
            )

            conn.commit()

        shutil.rmtree(
            os.path.join(
                STUDENT_FOLDER,
                student_id
            ),
            ignore_errors=True
        )

        engine.load_students()

        if hasattr(
            engine,
            "recognized_students"
        ):

            engine.recognized_students.discard(
                student_id
            )

        return jsonify(
            success=True,
            message=(
                "Student deleted successfully"
            )
        )

    except Exception as e:

        return jsonify(
            success=False,
            message=(
                "Unable to delete student: "
                f"{str(e)}"
            )
        ), 500


# ============================================================
# ADMIN LOGIN
# ============================================================

@app.route(
    "/api/admin/login",
    methods=["POST"]
)
def admin_login():

    try:

        data = (
            request.get_json()
            or {}
        )

        username = str(
            data.get(
                "username",
                ""
            )
        ).strip()

        password = str(
            data.get(
                "password",
                ""
            )
        )

        if not username or not password:

            return jsonify(
                success=False,
                message=(
                    "Username and password "
                    "are required"
                )
            ), 400

        admin = login_admin(
            username,
            password
        )

        if not admin:

            return jsonify(
                success=False,
                message=(
                    "Invalid username "
                    "or password"
                )
            ), 401

        session["admin_id"] = (
            admin["id"]
        )

        session["admin_username"] = (
            admin["username"]
        )

        return jsonify(
            success=True,
            message="Login successful",
            admin=admin
        )

    except Exception as e:

        return jsonify(
            success=False,
            message=str(e)
        ), 500


# ============================================================
# ADMIN LOGOUT
# ============================================================

@app.route(
    "/api/admin/logout",
    methods=["POST"]
)
def admin_logout():

    session.clear()

    return jsonify(
        success=True,
        message="Logged out successfully"
    )


# ============================================================
# ADMIN PROFILE
# ============================================================

@app.route(
    "/api/admin/profile"
)
def admin_profile():

    admin_id = session.get(
        "admin_id"
    )

    if not admin_id:

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    profile = get_admin_profile(
        admin_id
    )

    if not profile:

        return jsonify(
            success=False,
            message="Admin not found"
        ), 404

    return jsonify(
        success=True,
        profile=profile
    )


# ============================================================
# UPDATE ADMIN PROFILE
# ============================================================

@app.route(
    "/api/admin/profile",
    methods=["PUT"]
)
def update_profile():

    admin_id = session.get(
        "admin_id"
    )

    if not admin_id:

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    data = (
        request.get_json()
        or {}
    )

    name = str(
        data.get(
            "name",
            ""
        )
    ).strip()

    email = str(
        data.get(
            "email",
            ""
        )
    ).strip()

    if not name:

        return jsonify(
            success=False,
            message="Admin name is required"
        ), 400

    update_admin_profile(
        admin_id,
        name,
        email
    )

    return jsonify(
        success=True,
        message=(
            "Profile updated successfully"
        )
    )


# ============================================================
# GET ADMIN SETTINGS
# ============================================================

@app.route(
    "/api/admin/settings"
)
def admin_settings():

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    return jsonify(
        success=True,
        settings=get_settings(),
        periods=get_periods(),
        total_periods=8
    )


# ============================================================
# UPDATE ADMIN SETTINGS
# ============================================================

@app.route(
    "/api/admin/settings",
    methods=["PUT"]
)
def save_admin_settings():

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    data = (
        request.get_json()
        or {}
    )

    if not isinstance(
        data,
        dict
    ):

        return jsonify(
            success=False,
            message="Invalid settings data"
        ), 400

    try:

        data = dict(data)

        periods = data.pop(
            "periods",
            None
        )

        validated_periods = None

        # ----------------------------------------------------
        # VALIDATE PERIODS
        # ----------------------------------------------------

        if periods is not None:

            if not isinstance(
                periods,
                list
            ):

                raise ValueError(
                    "Invalid period data"
                )

            if len(periods) != 8:

                raise ValueError(
                    "Exactly 8 periods are required"
                )

            validated_periods = []

            for i, period_data in enumerate(
                periods,
                1
            ):

                if not isinstance(
                    period_data,
                    dict
                ):

                    raise ValueError(
                        "Invalid period data"
                    )

                number = int(
                    period_data.get(
                        "period",
                        i
                    )
                )

                name = str(
                    period_data.get(
                        "name",
                        ""
                    )
                ).strip()

                start = str(
                    period_data.get(
                        "start",
                        ""
                    )
                ).strip()

                end = str(
                    period_data.get(
                        "end",
                        ""
                    )
                ).strip()

                if number != i:

                    raise ValueError(
                        "Periods must be numbered 1 to 8"
                    )

                if not name:

                    raise ValueError(
                        f"Period {i} name is required"
                    )

                pattern = (
                    r"(?:[01]\d|2[0-3]):[0-5]\d"
                )

                if not re.fullmatch(
                    pattern,
                    start
                ):

                    raise ValueError(
                        f"Period {i} start time must be HH:MM"
                    )

                if not re.fullmatch(
                    pattern,
                    end
                ):

                    raise ValueError(
                        f"Period {i} end time must be HH:MM"
                    )

                validated_periods.append(
                    {
                        "period": number,
                        "name": name,
                        "start": start,
                        "end": end
                    }
                )

        # ----------------------------------------------------
        # RECOGNITION THRESHOLD
        # ----------------------------------------------------

        if "recognition_threshold" in data:

            value = float(
                data[
                    "recognition_threshold"
                ]
            )

            if (
                value <= 0
                or
                value >= 1
            ):

                return jsonify(
                    success=False,
                    message=(
                        "Recognition threshold "
                        "must be between 0 and 1"
                    )
                ), 400

            data[
                "recognition_threshold"
            ] = value

        # ----------------------------------------------------
        # SESSION DURATION
        # ----------------------------------------------------

        if "session_duration" in data:

            value = int(
                data[
                    "session_duration"
                ]
            )

            if (
                value < 1
                or
                value > 1440
            ):

                return jsonify(
                    success=False,
                    message=(
                        "Session duration must "
                        "be between 1 and "
                        "1440 minutes"
                    )
                ), 400

            data[
                "session_duration"
            ] = value

        # ----------------------------------------------------
        # MINIMUM FACE IMAGES
        # ----------------------------------------------------

        if "minimum_face_images" in data:

            value = int(
                data[
                    "minimum_face_images"
                ]
            )

            if (
                value < 5
                or
                value > 100
            ):

                return jsonify(
                    success=False,
                    message=(
                        "Face image count must "
                        "be between 5 and 100"
                    )
                ), 400

            data[
                "minimum_face_images"
            ] = value

        # ----------------------------------------------------
        # CAMERA INDEX
        # ----------------------------------------------------

        if "camera_index" in data:

            value = int(
                data[
                    "camera_index"
                ]
            )

            if value < 0 or value > 20:

                return jsonify(
                    success=False,
                    message=(
                        "Camera index must "
                        "be between 0 and 20"
                    )
                ), 400

            data[
                "camera_index"
            ] = value

        # ----------------------------------------------------
        # CAMERA WIDTH
        # ----------------------------------------------------

        if "camera_width" in data:

            value = int(
                data[
                    "camera_width"
                ]
            )

            if (
                value < 320
                or
                value > 7680
            ):

                return jsonify(
                    success=False,
                    message=(
                        "Camera width must "
                        "be between 320 and 7680"
                    )
                ), 400

            data[
                "camera_width"
            ] = value

        # ----------------------------------------------------
        # CAMERA HEIGHT
        # ----------------------------------------------------

        if "camera_height" in data:

            value = int(
                data[
                    "camera_height"
                ]
            )

            if (
                value < 240
                or
                value > 4320
            ):

                return jsonify(
                    success=False,
                    message=(
                        "Camera height must "
                        "be between 240 and 4320"
                    )
                ), 400

            data[
                "camera_height"
            ] = value

        # ----------------------------------------------------
        # CAMERA FPS
        # ----------------------------------------------------

        if "camera_fps" in data:

            value = int(
                data[
                    "camera_fps"
                ]
            )

            if (
                value < 1
                or
                value > 120
            ):

                return jsonify(
                    success=False,
                    message=(
                        "Camera FPS must "
                        "be between 1 and 120"
                    )
                ), 400

            data[
                "camera_fps"
            ] = value

        # ----------------------------------------------------
        # BOOLEAN SETTINGS
        # ----------------------------------------------------

        boolean_keys = [
            "require_face_registration",
            "allow_student_delete"
        ]

        for key in boolean_keys:

            if key not in data:

                continue

            value = data[key]

            if isinstance(
                value,
                str
            ):

                data[key] = (
                    value.strip().lower()
                    in (
                        "1",
                        "true",
                        "yes",
                        "on"
                    )
                )

            else:

                data[key] = bool(
                    value
                )

        # ----------------------------------------------------
        # SAVE PERIODS
        # ----------------------------------------------------

        if validated_periods is not None:

            save_periods(
                validated_periods
            )

        # ----------------------------------------------------
        # SAVE SETTINGS
        # ----------------------------------------------------

        updated = False

        if data:

            updated = update_settings(
                data
            )

        if (
            not updated
            and
            validated_periods is None
        ):

            return jsonify(
                success=False,
                message=(
                    "No valid settings "
                    "were supplied"
                )
            ), 400

       

        # ----------------------------------------------------
        # RELOAD ENGINE SETTINGS
        # ----------------------------------------------------

        engine.reload_settings()

        # ----------------------------------------------------
        # APPLY UPDATED PERIOD TIME
        # TO CURRENT RUNNING SESSION
        # ----------------------------------------------------

        if engine.running:

            try:

                current_period = int(
                    engine.current_period
                )

                # Get newly saved duration
                new_duration = (
                    engine.get_period_duration(
                        current_period
                    )
                )

                # Update running timer
                with engine.lock:

                    engine.current_period_duration = (
                        new_duration
                    )

                print(
                    "[APP] Runtime period duration "
                    "updated: "
                    f"Period {current_period} = "
                    f"{new_duration // 60} minutes"
                )

            except Exception as runtime_error:

                print(
                    "[APP] Runtime period update error: "
                    f"{runtime_error}"
                )

        current_settings = get_settings()

        camera_message = ""

        if engine.running:

            camera_message = (
                " Updated period time has been "
                "applied to the current session."
            )

        return jsonify(
            success=True,
            message=(
                "Settings saved and "
                "runtime settings applied."
                + camera_message
            ),
            settings=current_settings,
            periods=get_periods(),
            total_periods=8,
            runtime=engine.get_status()
        )

    except ValueError as e:

        return jsonify(
            success=False,
            message=str(e)
        ), 400

    except Exception as e:

        return jsonify(
            success=False,
            message=str(e)
        ), 500


# ============================================================
# PERIOD API
# ============================================================

@app.route(
    "/api/periods",
    methods=["GET"]
)
def api_get_periods():

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    return jsonify(
        success=True,
        periods=get_periods(),
        total_periods=8
    )


@app.route(
    "/api/periods",
    methods=["PUT"]
)
def api_save_periods():

    if not is_logged_in():

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    try:

        data = (
            request.get_json()
            or {}
        )

        if isinstance(
            data,
            list
        ):

            periods = data

        else:

            periods = data.get(
                "periods"
            )

        saved = save_periods(
            periods
        )

        # ----------------------------------------------------
        # Reload latest period settings
        # ----------------------------------------------------

        engine.reload_settings()

        return jsonify(
            success=True,
            message=(
                "8 periods saved successfully"
            ),
            periods=saved,
            total_periods=8,
            runtime=engine.get_status()
        )

    except (
        TypeError,
        ValueError
    ) as e:

        return jsonify(
            success=False,
            message=str(e)
        ), 400

    except Exception as e:

        return jsonify(
            success=False,
            message=str(e)
        ), 500




# ============================================================
# CHANGE ADMIN PASSWORD
# ============================================================

@app.route(
    "/api/admin/password",
    methods=["POST"]
)
def admin_password():

    admin_id = session.get(
        "admin_id"
    )

    if not admin_id:

        return jsonify(
            success=False,
            message="Unauthorized"
        ), 401

    data = (
        request.get_json()
        or {}
    )

    current_password = str(
        data.get(
            "current_password",
            ""
        )
    )

    new_password = str(
        data.get(
            "new_password",
            ""
        )
    )

    confirm_password = str(
        data.get(
            "confirm_password",
            ""
        )
    )

    if not current_password:

        return jsonify(
            success=False,
            message=(
                "Current password "
                "is required"
            )
        ), 400

    if not new_password:

        return jsonify(
            success=False,
            message=(
                "New password "
                "is required"
            )
        ), 400

    if new_password != confirm_password:

        return jsonify(
            success=False,
            message=(
                "New passwords "
                "do not match"
            )
        ), 400

    success, message = change_admin_password(
        admin_id,
        current_password,
        new_password
    )

    if not success:

        return jsonify(
            success=False,
            message=message
        ), 400

    return jsonify(
        success=True,
        message=message
    )


# ============================================================
# 404 ERROR
# ============================================================

@app.errorhandler(404)
def page_not_found(error):

    if request.path.startswith(
        "/api/"
    ):

        return jsonify(
            success=False,
            message="API endpoint not found"
        ), 404

    return (
        "Page not found",
        404
    )


# ============================================================
# 500 ERROR
# ============================================================

@app.errorhandler(500)
def internal_server_error(error):

    if request.path.startswith(
        "/api/"
    ):

        return jsonify(
            success=False,
            message="Internal server error"
        ), 500

    return (
        "Internal server error",
        500
    )


# ============================================================
# RUN SERVER
# ============================================================

if __name__ == "__main__":

    print("=" * 60)

    print(
        " SMART ATTENDANCE SYSTEM"
    )

    print("=" * 60)

    print(
        " Server  : http://127.0.0.1:5000"
    )

    print(
        " Camera  : YuNet + SFace"
    )

    print(
        " Database: attendance.db"
    )

    print(
        " Periods : 8"
    )

    print("=" * 60)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        threaded=True,
        use_reloader=False
    )