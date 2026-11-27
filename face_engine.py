import cv2
import os
import sys
import threading
import time
import sqlite3

from attendance import (
    mark_present,
    mark_absent_students
)

from database import get_settings


# ============================================================
# APPLICATION BASE DIRECTORY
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
# DATABASE PATH
# ============================================================

DB_NAME = os.path.join(
    BASE_DIR,
    "attendance.db"
)


# ============================================================
# MODEL PATHS
# ============================================================

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "face_detection_yunet_2023mar.onnx"
)

RECOGNITION_MODEL = os.path.join(
    BASE_DIR,
    "models",
    "face_recognition_sface_2021dec.onnx"
)


# ============================================================
# DEFAULT SETTINGS
# ============================================================

DEFAULT_THRESHOLD = 0.363

DEFAULT_SESSION_MINUTES = 60

DEFAULT_CAMERA_INDEX = 0

DEFAULT_CAMERA_WIDTH = 1280

DEFAULT_CAMERA_HEIGHT = 720

DEFAULT_CAMERA_FPS = 30


# ============================================================
# DEFAULT PERIOD DURATIONS
# ============================================================

DEFAULT_PERIOD_DURATIONS = {

    1: 50,
    2: 50,
    3: 50,
    4: 50,
    5: 50,
    6: 50,
    7: 50,
    8: 50

}


# ============================================================
# FACE ENGINE
# ============================================================

class FaceEngine:

    # ========================================================
    # INITIALIZATION
    # ========================================================

    def __init__(self):

        self.running = False

        self.session_start = None

        self.session_finalized = False

        # ----------------------------------------------------
        # CURRENT PERIOD
        # ----------------------------------------------------

        self.current_period = 1

        # ----------------------------------------------------
        # CURRENT PERIOD DURATION
        # ----------------------------------------------------

        self.current_period_duration = (
            DEFAULT_PERIOD_DURATIONS[1] * 60
        )

        # ----------------------------------------------------
        # ALL PERIOD DURATIONS
        # ----------------------------------------------------

        self.period_durations = dict(
            DEFAULT_PERIOD_DURATIONS
        )

        # ----------------------------------------------------
        # RECOGNIZED STUDENTS
        # ----------------------------------------------------

        self.recognized_students = set()

        # ----------------------------------------------------
        # STUDENT FACE REFERENCES
        # ----------------------------------------------------

        self.reference_features = {}

        # ----------------------------------------------------
        # STUDENT NAMES
        #
        # Student ID -> Student Name
        # ----------------------------------------------------

        self.student_names = {}

        # ----------------------------------------------------
        # LAST CAMERA FRAME
        # ----------------------------------------------------

        self.last_frame = None

        # ----------------------------------------------------
        # THREAD LOCK
        # ----------------------------------------------------

        self.lock = threading.Lock()

        # ----------------------------------------------------
        # SETTINGS
        # ----------------------------------------------------

        self.settings = {}

        self.recognition_threshold = (
            DEFAULT_THRESHOLD
        )

        self.session_minutes = (
            DEFAULT_SESSION_MINUTES
        )

        self.camera_index = (
            DEFAULT_CAMERA_INDEX
        )

        self.camera_width = (
            DEFAULT_CAMERA_WIDTH
        )

        self.camera_height = (
            DEFAULT_CAMERA_HEIGHT
        )

        self.camera_fps = (
            DEFAULT_CAMERA_FPS
        )

        self.auto_mark_absent = True

        self.duplicate_attendance = False

        self.minimum_face_images = 20

        self.allow_student_delete = True

        self.require_face_registration = True

        # ----------------------------------------------------
        # OPENCV MODELS
        # ----------------------------------------------------

        self.detector = None

        self.recognizer = None

        # ----------------------------------------------------
        # LOAD EVERYTHING
        # ----------------------------------------------------

        self.load_settings()

        self.load_periods()

        self.load_models()

        self.load_students()


    # ========================================================
    # LOAD SETTINGS
    # ========================================================

    def load_settings(self):

        try:

            settings = get_settings()

            if not settings:

                settings = {}

            self.settings = settings

            # ------------------------------------------------
            # RECOGNITION THRESHOLD
            # ------------------------------------------------

            self.recognition_threshold = float(
                settings.get(
                    "recognition_threshold",
                    DEFAULT_THRESHOLD
                )
            )

            # ------------------------------------------------
            # GENERAL SESSION SETTING
            # ------------------------------------------------

            self.session_minutes = int(
                settings.get(
                    "session_duration",
                    DEFAULT_SESSION_MINUTES
                )
            )

            # ------------------------------------------------
            # CAMERA
            # ------------------------------------------------

            self.camera_index = int(
                settings.get(
                    "camera_index",
                    DEFAULT_CAMERA_INDEX
                )
            )

            self.camera_width = int(
                settings.get(
                    "camera_width",
                    DEFAULT_CAMERA_WIDTH
                )
            )

            self.camera_height = int(
                settings.get(
                    "camera_height",
                    DEFAULT_CAMERA_HEIGHT
                )
            )

            self.camera_fps = int(
                settings.get(
                    "camera_fps",
                    DEFAULT_CAMERA_FPS
                )
            )

            # ------------------------------------------------
            # OTHER SETTINGS
            # ------------------------------------------------

            self.auto_mark_absent = self.to_bool(
                settings.get(
                    "auto_mark_absent",
                    True
                )
            )

            self.duplicate_attendance = self.to_bool(
                settings.get(
                    "duplicate_attendance",
                    False
                )
            )

            self.minimum_face_images = int(
                settings.get(
                    "minimum_face_images",
                    20
                )
            )

            self.allow_student_delete = self.to_bool(
                settings.get(
                    "allow_student_delete",
                    True
                )
            )

            self.require_face_registration = self.to_bool(
                settings.get(
                    "require_face_registration",
                    True
                )
            )

            # ------------------------------------------------
            # SAFETY LIMITS
            # ------------------------------------------------

            self.recognition_threshold = max(
                0.01,
                min(
                    self.recognition_threshold,
                    0.99
                )
            )

            self.session_minutes = max(
                1,
                min(
                    self.session_minutes,
                    1440
                )
            )

            self.camera_width = max(
                320,
                self.camera_width
            )

            self.camera_height = max(
                240,
                self.camera_height
            )

            self.camera_fps = max(
                1,
                min(
                    self.camera_fps,
                    120
                )
            )

            self.minimum_face_images = max(
                5,
                min(
                    self.minimum_face_images,
                    100
                )
            )

            print(
                "\n[FaceEngine] Settings loaded:"
            )

            print(
                f"  Threshold       : "
                f"{self.recognition_threshold}"
            )

            print(
                f"  Session Setting : "
                f"{self.session_minutes} minutes "
                f"(NOT period timer)"
            )

            print(
                f"  Camera          : "
                f"{self.camera_index}"
            )

            print(
                f"  Resolution      : "
                f"{self.camera_width}x"
                f"{self.camera_height}"
            )

            print(
                f"  FPS             : "
                f"{self.camera_fps}"
            )

            print(
                f"  Auto Absent     : "
                f"{self.auto_mark_absent}"
            )

            print(
                f"  Duplicate       : "
                f"{self.duplicate_attendance}"
            )

            print(
                f"  Minimum Images  : "
                f"{self.minimum_face_images}"
            )

        except Exception as e:

            print(
                f"[FaceEngine] Settings error: {e}"
            )

            self.settings = {}


    # ========================================================
    # BOOLEAN HELPER
    # ========================================================

    def to_bool(self, value):

        if isinstance(value, str):

            return (
                value.strip().lower()
                in (
                    "1",
                    "true",
                    "yes",
                    "on"
                )
            )

        return bool(value)


    # ========================================================
    # LOAD PERIODS
    # ========================================================

    def load_periods(self):

        durations = dict(
            DEFAULT_PERIOD_DURATIONS
        )

        try:

            with sqlite3.connect(
                DB_NAME
            ) as conn:

                cursor = conn.cursor()

                cursor.execute(
                    """
                    SELECT name
                    FROM sqlite_master
                    WHERE type = 'table'
                    AND name = 'periods'
                    """
                )

                if cursor.fetchone() is None:

                    print(
                        "[FaceEngine] "
                        "Periods table not found."
                    )

                    self.period_durations = durations

                    return

                cursor.execute(
                    """
                    SELECT
                        period,
                        start_time,
                        end_time
                    FROM periods
                    ORDER BY period
                    """
                )

                rows = cursor.fetchall()

            # ------------------------------------------------
            # Calculate durations
            # ------------------------------------------------

            for row in rows:

                try:

                    period_number = int(
                        row[0]
                    )

                    if (
                        period_number < 1
                        or
                        period_number > 8
                    ):

                        continue

                    start_minutes = (
                        self.time_to_minutes(
                            row[1]
                        )
                    )

                    end_minutes = (
                        self.time_to_minutes(
                            row[2]
                        )
                    )

                    if (
                        start_minutes is None
                        or
                        end_minutes is None
                    ):

                        continue

                    duration = (
                        end_minutes
                        -
                        start_minutes
                    )

                    # ------------------------------------------------
                    # Midnight support
                    # ------------------------------------------------

                    if duration <= 0:

                        duration += (
                            24 * 60
                        )

                    if duration <= 0:

                        continue

                    durations[
                        period_number
                    ] = int(
                        duration
                    )

                except Exception as e:

                    print(
                        "[FaceEngine] "
                        f"Period parse error: {e}"
                    )

            self.period_durations = durations

            print(
                "\n[FaceEngine] "
                "Period durations from Settings:"
            )

            for period_number in range(
                1,
                9
            ):

                duration = (
                    self.period_durations.get(
                        period_number,
                        50
                    )
                )

                print(
                    f"  Period {period_number}: "
                    f"{duration} minutes"
                )

        except Exception as e:

            self.period_durations = durations

            print(
                "[FaceEngine] "
                f"Period loading error: {e}"
            )

            print(
                "[FaceEngine] "
                "Using fallback durations."
            )


    # ========================================================
    # TIME STRING TO MINUTES
    # ========================================================

    def time_to_minutes(
        self,
        value
    ):

        try:

            value = str(
                value
            ).strip()

            parts = value.split(":")

            if len(parts) < 2:

                return None

            hour = int(
                parts[0]
            )

            minute = int(
                parts[1]
            )

            if (
                hour < 0
                or
                hour > 23
                or
                minute < 0
                or
                minute > 59
            ):

                return None

            return (
                hour * 60
                +
                minute
            )

        except Exception:

            return None


    # ========================================================
    # GET PERIOD DURATION
    # ========================================================

    def get_period_duration(
        self,
        period
    ):

        try:

            period = int(
                period
            )

        except Exception:

            period = 1

        duration_minutes = (
            self.period_durations.get(
                period
            )
        )

        if duration_minutes is None:

            duration_minutes = (
                DEFAULT_PERIOD_DURATIONS.get(
                    period,
                    50
                )
            )

        try:

            duration_minutes = int(
                duration_minutes
            )

        except Exception:

            duration_minutes = 50

        duration_minutes = max(
            1,
            duration_minutes
        )

        return (
            duration_minutes * 60
        )


    # ========================================================
    # RELOAD SETTINGS
    # ========================================================

    def reload_settings(self):

        try:

            old_period_durations = dict(
                self.period_durations
            )

            old_threshold = (
                self.recognition_threshold
            )

            old_camera = (
                self.camera_index,
                self.camera_width,
                self.camera_height,
                self.camera_fps
            )

            # ------------------------------------------------
            # Reload general settings
            # ------------------------------------------------

            self.load_settings()

            # ------------------------------------------------
            # Reload period settings
            # ------------------------------------------------

            self.load_periods()

            print(
                "[FaceEngine] "
                "Settings reloaded."
            )

            # ------------------------------------------------
            # Threshold change
            # ------------------------------------------------

            if (
                old_threshold
                !=
                self.recognition_threshold
            ):

                print(
                    "[FaceEngine] "
                    "Recognition threshold changed: "
                    f"{old_threshold} -> "
                    f"{self.recognition_threshold}"
                )

            # ------------------------------------------------
            # Camera change
            # ------------------------------------------------

            new_camera = (
                self.camera_index,
                self.camera_width,
                self.camera_height,
                self.camera_fps
            )

            if old_camera != new_camera:

                print(
                    "[FaceEngine] "
                    "Camera settings changed."
                )

            # ------------------------------------------------
            # Period timing change
            # ------------------------------------------------

            if (
                old_period_durations
                !=
                self.period_durations
            ):

                print(
                    "[FaceEngine] "
                    "Period timings changed."
                )

            # ------------------------------------------------
            # UPDATE RUNNING SESSION TIMER
            # ------------------------------------------------

            with self.lock:

                running = self.running

                current_period = (
                    self.current_period
                )

            if running:

                try:

                    new_duration = (
                        self.get_period_duration(
                            current_period
                        )
                    )

                    with self.lock:

                        self.current_period_duration = (
                            new_duration
                        )

                    print(
                        "[FaceEngine] "
                        "Running session timer updated:"
                    )

                    print(
                        f"  Current Period : "
                        f"{current_period}"
                    )

                    print(
                        f"  New Duration   : "
                        f"{new_duration // 60} minutes"
                    )

                except Exception as runtime_error:

                    print(
                        "[FaceEngine] "
                        "Runtime timer update error: "
                        f"{runtime_error}"
                    )

            return True

        except Exception as e:

            print(
                "[FaceEngine] "
                f"Reload settings error: {e}"
            )

            return False


    # ========================================================
    # LOAD MODELS
    # ========================================================

    def load_models(self):

        detection_model = os.path.join(
            BASE_DIR,
            "models",
            "face_detection_yunet_2023mar.onnx"
        )

        recognition_model = os.path.join(
            BASE_DIR,
            "models",
            "face_recognition_sface_2021dec.onnx"
        )

        print(
            "[FaceEngine] Checking model files..."
        )

        print(
            f"[FaceEngine] YuNet path: "
            f"{detection_model}"
        )

        print(
            f"[FaceEngine] SFace path: "
            f"{recognition_model}"
        )

        if not os.path.isfile(
            detection_model
        ):

            raise FileNotFoundError(
                "YuNet model not found:\n"
                f"{detection_model}\n\n"
                "Make sure the models folder is "
                "inside the Smart-Attendance folder."
            )

        if not os.path.isfile(
            recognition_model
        ):

            raise FileNotFoundError(
                "SFace model not found:\n"
                f"{recognition_model}\n\n"
                "Make sure the models folder is "
                "inside the Smart-Attendance folder."
            )

        # ----------------------------------------------------
        # YuNet
        # ----------------------------------------------------

        self.detector = cv2.FaceDetectorYN_create(
            detection_model,
            "",
            (320, 320),
            0.9,
            0.3,
            5000
        )

        # ----------------------------------------------------
        # SFace
        # ----------------------------------------------------

        self.recognizer = cv2.FaceRecognizerSF_create(
            recognition_model,
            ""
        )

        print(
            "[FaceEngine] "
            "Models loaded successfully."
        )


    # ========================================================
    # DETECT
    # ========================================================

    def _detect(
        self,
        image
    ):

        try:

            if image is None:

                return None

            if self.detector is None:

                return None

            h, w = image.shape[:2]

            self.detector.setInputSize(
                (w, h)
            )

            _, faces = (
                self.detector.detect(
                    image
                )
            )

            return faces

        except Exception as e:

            print(
                "[FaceEngine] "
                f"Detection error: {e}"
            )

            return None


    # ========================================================
    # EXTRACT FACE CROP
    # ========================================================

    def extract_face_crop(
        self,
        image
    ):

        try:

            faces = self._detect(
                image
            )

            if faces is None:

                return None

            if len(faces) == 0:

                return None

            face = max(
                faces,
                key=lambda f:
                float(f[2]) *
                float(f[3])
            )

            x, y, fw, fh = [
                int(v)
                for v in face[:4]
            ]

            pad = int(
                max(
                    fw,
                    fh
                )
                *
                0.15
            )

            x = max(
                0,
                x - pad
            )

            y = max(
                0,
                y - pad
            )

            x2 = min(
                image.shape[1],
                x + fw + (2 * pad)
            )

            y2 = min(
                image.shape[0],
                y + fh + (2 * pad)
            )

            crop = image[
                y:y2,
                x:x2
            ].copy()

            if crop.size == 0:

                return None

            return crop

        except Exception:

            return None


    # ========================================================
    # EXTRACT FEATURE
    # ========================================================

    def extract_feature(
        self,
        image
    ):

        try:

            faces = self._detect(
                image
            )

            if faces is None:

                return None

            if len(faces) == 0:

                return None

            face = max(
                faces,
                key=lambda f:
                float(f[2]) *
                float(f[3])
            )

            aligned = (
                self.recognizer.alignCrop(
                    image,
                    face
                )
            )

            feature = (
                self.recognizer.feature(
                    aligned
                )
            )

            return feature

        except Exception:

            return None


    # ========================================================
    # LOAD STUDENTS
    #
    # Loads:
    # 1. Face features from students folders
    # 2. Student names from SQLite database
    # ========================================================

    def load_students(self):

        refs = {}

        names = {}

        root = os.path.join(
            BASE_DIR,
            "students"
        )

        os.makedirs(
            root,
            exist_ok=True
        )

        print(
            f"[FaceEngine] "
            f"Students path: {root}"
        )

        # ====================================================
        # LOAD STUDENT NAMES FROM DATABASE
        # ====================================================

        try:

            with sqlite3.connect(
                DB_NAME
            ) as conn:

                cursor = conn.cursor()

                cursor.execute(
                    """
                    SELECT
                        student_id,
                        name
                    FROM students
                    """
                )

                rows = cursor.fetchall()

                for row in rows:

                    student_id = str(
                        row[0]
                    ).strip()

                    student_name = str(
                        row[1]
                    ).strip()

                    if student_id:

                        names[
                            student_id
                        ] = student_name

        except Exception as e:

            print(
                "[FaceEngine] "
                f"Student name loading error: {e}"
            )

        # ====================================================
        # LOAD FACE FEATURES
        # ====================================================

        for sid in os.listdir(
            root
        ):

            folder = os.path.join(
                root,
                sid
            )

            if not os.path.isdir(
                folder
            ):

                continue

            student_id = str(
                sid
            ).strip()

            if not student_id:

                continue

            features = []

            try:

                files = os.listdir(
                    folder
                )

            except Exception:

                continue

            for filename in files:

                if not filename.lower().endswith(
                    (
                        ".jpg",
                        ".jpeg",
                        ".png"
                    )
                ):

                    continue

                path = os.path.join(
                    folder,
                    filename
                )

                try:

                    image = cv2.imread(
                        path
                    )

                    if image is None:

                        continue

                    feature = (
                        self.extract_feature(
                            image
                        )
                    )

                    if feature is not None:

                        features.append(
                            feature
                        )

                except Exception:

                    continue

            if features:

                refs[
                    student_id
                ] = features

                # --------------------------------------------
                # FALLBACK
                # --------------------------------------------

                if student_id not in names:

                    names[
                        student_id
                    ] = student_id

        # ====================================================
        # SAVE TO MEMORY
        # ====================================================

        with self.lock:

            self.reference_features = refs

            self.student_names = names

        print(
            "[FaceEngine] Loaded "
            f"{len(refs)} students."
        )

        print(
            "[FaceEngine] Loaded "
            f"{len(names)} student names."
        )


    # ========================================================
    # RECOGNIZE
    # ========================================================

    def recognize(
        self,
        frame,
        face
    ):
        """Return (student_id, similarity) only for a confident match.

        Unknown faces are rejected using both an absolute cosine-similarity
        threshold and a margin over the next-best *different student*.
        """
        try:
            if self.recognizer is None or face is None:
                return (None, 0.0)

            aligned = self.recognizer.alignCrop(frame, face)
            if aligned is None or aligned.size == 0:
                return (None, 0.0)

            feature = self.recognizer.feature(aligned)
            if feature is None:
                return (None, 0.0)

            with self.lock:
                refs = {
                    sid: list(features)
                    for sid, features in self.reference_features.items()
                }
                configured_threshold = float(self.recognition_threshold)

            if not refs:
                return (None, 0.0)

            # Conservative floor: a low value in Settings must not make
            # unknown people automatically match a registered student.
            minimum_threshold = 0.42
            effective_threshold = max(configured_threshold, minimum_threshold)

            # Keep the best score for each student, not the best image overall.
            student_scores = {}
            for sid, features in refs.items():
                best_for_student = -1.0
                for reference in features:
                    try:
                        score = float(self.recognizer.match(
                            feature,
                            reference,
                            cv2.FaceRecognizerSF_FR_COSINE
                        ))
                    except Exception:
                        continue

                    if score > best_for_student:
                        best_for_student = score

                if best_for_student >= 0:
                    student_scores[str(sid)] = best_for_student

            if not student_scores:
                return (None, 0.0)

            ranked = sorted(
                student_scores.items(),
                key=lambda item: item[1],
                reverse=True
            )
            best_sid, best_score = ranked[0]
            second_score = ranked[1][1] if len(ranked) > 1 else -1.0

            # Reject low-confidence matches.
            if best_score < effective_threshold:
                return (None, best_score)

            # Reject ambiguous matches where two different students score
            # almost the same. This prevents arbitrary selection by loop order.
            minimum_margin = 0.04
            if len(ranked) > 1 and (best_score - second_score) < minimum_margin:
                return (None, best_score)

            return (best_sid, best_score)

        except Exception as e:
            print(f"[FaceEngine] Recognition error: {e}")
            return (None, 0.0)


    # ========================================================
    # START SESSION
    # ========================================================

    def start_session(
        self,
        period=1
    ):

        # ----------------------------------------------------
        # Reload latest settings
        # ----------------------------------------------------

        self.reload_settings()

        self.load_students()

        # ----------------------------------------------------
        # Validate period
        # ----------------------------------------------------

        try:

            period = int(
                period
            )

        except (
            TypeError,
            ValueError
        ):

            period = 1

        if (
            period < 1
            or
            period > 8
        ):

            period = 1

        # ----------------------------------------------------
        # Set current period
        # ----------------------------------------------------

        with self.lock:

            self.current_period = period

            self.current_period_duration = (
                self.get_period_duration(
                    period
                )
            )

            self.recognized_students = set()

            self.last_frame = None

            self.session_finalized = False

            self.session_start = time.time()

            self.running = True

        print(
            "\n========================================"
        )

        print(
            " Attendance Session Started"
        )

        print(
            f" Period   : "
            f"{self.current_period}"
        )

        print(
            f" Duration : "
            f"{self.current_period_duration // 60} minutes"
        )

        print(
            " Timer    : Settings Based"
        )

        print(
            f" Students : "
            f"{len(self.reference_features)}"
        )

        print(
            f" Threshold: "
            f"{self.recognition_threshold}"
        )

        print(
            "========================================\n"
        )


    # ========================================================
    # FINALIZE CURRENT PERIOD
    # ========================================================

    def finalize_period(
        self,
        period=None
    ):

        with self.lock:

            if period is None:

                period = self.current_period

            recognized = set(
                self.recognized_students
            )

        try:

            if self.auto_mark_absent:

                mark_absent_students(
                    recognized,
                    period=period
                )

                print(
                    "[FaceEngine] "
                    "Absent marking completed "
                    f"for Period {period}."
                )

        except Exception as e:

            print(
                "[FaceEngine] "
                "Absent marking error: "
                f"{e}"
            )


    # ========================================================
    # FINALIZE SESSION
    # ========================================================

    def finalize_session(self):

        with self.lock:

            if self.session_finalized:

                return

            self.session_finalized = True

            current_period = (
                self.current_period
            )

            recognized = set(
                self.recognized_students
            )

        try:

            if self.auto_mark_absent:

                mark_absent_students(
                    recognized,
                    period=current_period
                )

                print(
                    "[FaceEngine] "
                    "Absent marking completed "
                    f"for Period {current_period}."
                )

        except Exception as e:

            print(
                "[FaceEngine] "
                f"Finalization error: {e}"
            )


    # ========================================================
    # MOVE TO NEXT PERIOD
    # ========================================================

    def move_to_next_period(self):

        with self.lock:

            old_period = (
                self.current_period
            )

        # ----------------------------------------------------
        # PERIOD 8 = FINAL PERIOD
        # ----------------------------------------------------

        if old_period >= 8:

            print(
                "\n========================================"
            )

            print(
                " All 8 Periods Completed"
            )

            print(
                " Attendance Session Finished"
            )

            print(
                "========================================\n"
            )

            self.finalize_session()

            with self.lock:

                self.running = False

            return False

        # ----------------------------------------------------
        # FINALIZE OLD PERIOD
        # ----------------------------------------------------

        self.finalize_period(
            old_period
        )

        # ----------------------------------------------------
        # NEXT PERIOD
        # ----------------------------------------------------

        next_period = (
            old_period + 1
        )

        # ----------------------------------------------------
        # Reload Settings
        # ----------------------------------------------------

        self.reload_settings()

        self.load_students()

        # ----------------------------------------------------
        # Get next duration
        # ----------------------------------------------------

        next_duration = (
            self.get_period_duration(
                next_period
            )
        )

        # ----------------------------------------------------
        # Start new period timer
        # ----------------------------------------------------

        with self.lock:

            self.current_period = (
                next_period
            )

            self.current_period_duration = (
                next_duration
            )

            self.recognized_students = set()

            self.session_start = time.time()

            self.session_finalized = False

            self.running = True

        print(
            "\n========================================"
        )

        print(
            " AUTOMATIC PERIOD CHANGE"
        )

        print(
            f" Previous Period : "
            f"{old_period}"
        )

        print(
            f" New Period      : "
            f"{next_period}"
        )

        print(
            f" Duration        : "
            f"{next_duration // 60} minutes"
        )

        print(
            " Camera          : CONTINUING"
        )

        print(
            " Attendance      : NEW PERIOD"
        )

        print(
            " Timer           : SETTINGS BASED"
        )

        print(
            "========================================\n"
        )

        return True


    # ========================================================
    # STOP SESSION
    # ========================================================

    def stop_session(self):

        with self.lock:

            self.running = False

        self.finalize_session()

        print(
            "[FaceEngine] "
            "Attendance session stopped."
        )


    # ========================================================
    # OPEN CAMERA
    # ========================================================

    def _open_camera(self):

        print(
            "[FaceEngine] "
            f"Opening camera {self.camera_index}..."
        )

        cap = cv2.VideoCapture(
            self.camera_index,
            cv2.CAP_DSHOW
        )

        if not cap.isOpened():

            cap.release()

            cap = cv2.VideoCapture(
                self.camera_index
            )

        if not cap.isOpened():

            print(
                "[FaceEngine] "
                "Unable to open camera."
            )

            return None

        cap.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            self.camera_width
        )

        cap.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            self.camera_height
        )

        cap.set(
            cv2.CAP_PROP_FPS,
            self.camera_fps
        )

        actual_width = int(
            cap.get(
                cv2.CAP_PROP_FRAME_WIDTH
            )
        )

        actual_height = int(
            cap.get(
                cv2.CAP_PROP_FRAME_HEIGHT
            )
        )

        actual_fps = int(
            cap.get(
                cv2.CAP_PROP_FPS
            )
        )

        print(
            "[FaceEngine] Camera opened: "
            f"{actual_width}x"
            f"{actual_height} @ "
            f"{actual_fps} FPS"
        )

        return cap


    # ========================================================
    # RUN CAMERA
    # ========================================================

    def run_camera(self):

        cap = self._open_camera()

        if cap is None:

            with self.lock:

                self.running = False

            return

        try:

            while True:

                with self.lock:

                    if not self.running:

                        break

                # ------------------------------------------------
                # READ FRAME
                # ------------------------------------------------

                ok, frame = cap.read()

                if not ok:

                    print(
                        "[FaceEngine] "
                        "Camera frame read failed."
                    )

                    break

                # ------------------------------------------------
                # FACE DETECTION
                # ------------------------------------------------

                faces = self._detect(
                    frame
                )

                if faces is not None:

                    for face in faces:

                        sid, score = (
                            self.recognize(
                                frame,
                                face
                            )
                        )

                        x, y, w, h = [
                            int(v)
                            for v in face[:4]
                        ]

                        # =========================================
                        # RECOGNIZED
                        # =========================================

                        if sid is not None:

                            sid = str(
                                sid
                            )

                            with self.lock:

                                already_marked = (
                                    sid
                                    in
                                    self.recognized_students
                                )

                                self.recognized_students.add(
                                    sid
                                )

                                current_period = (
                                    self.current_period
                                )

                                # --------------------------------
                                # GET STUDENT NAME
                                # --------------------------------

                                student_name = (
                                    self.student_names.get(
                                        sid,
                                        sid
                                    )
                                )

                            # =====================================
                            # ATTENDANCE MARKING
                            # =====================================

                            should_mark = True

                            if (
                                not self.duplicate_attendance
                                and
                                already_marked
                            ):

                                should_mark = False

                            if should_mark:

                                try:

                                    mark_present(
                                        sid,
                                        period=current_period
                                    )

                                except Exception as e:

                                    print(
                                        "[FaceEngine] "
                                        f"Attendance error: {e}"
                                    )

                            # =====================================
                            # FACE RECTANGLE
                            # =====================================

                            cv2.rectangle(
                                frame,
                                (x, y),
                                (
                                    x + w,
                                    y + h
                                ),
                                (0, 200, 0),
                                2
                            )

                            # =====================================
                            # STUDENT NAME
                            # =====================================

                            cv2.putText(
                                frame,
                                str(student_name),
                                (
                                    x,
                                    max(
                                        25,
                                        y - 30
                                    )
                                ),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.65,
                                (0, 255, 0),
                                2
                            )

                            # =====================================
                            # STUDENT ID + SCORE
                            # =====================================

                            cv2.putText(
                                frame,
                                (
                                    f"ID: {sid}  "
                                    f"Score: {score:.2f}"
                                ),
                                (
                                    x,
                                    max(
                                        50,
                                        y - 8
                                    )
                                ),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.50,
                                (0, 255, 0),
                                2
                            )

                        # =========================================
                        # UNKNOWN
                        # =========================================

                        else:

                            cv2.rectangle(
                                frame,
                                (x, y),
                                (
                                    x + w,
                                    y + h
                                ),
                                (0, 0, 255),
                                2
                            )

                            cv2.putText(
                                frame,
                                f"Unknown {score:.2f}",
                                (
                                    x,
                                    max(
                                        25,
                                        y - 8
                                    )
                                ),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.55,
                                (0, 0, 255),
                                2
                            )

                # =================================================
                # TIMER / STATUS
                # =================================================

                with self.lock:

                    session_start = (
                        self.session_start
                    )

                    current_period = (
                        self.current_period
                    )

                    current_period_duration = (
                        self.current_period_duration
                    )

                    present_count = len(
                        self.recognized_students
                    )

                    total_students = len(
                        self.reference_features
                    )

                elapsed = 0

                if session_start:

                    elapsed = int(
                        time.time()
                        -
                        session_start
                    )

                total_seconds = (
                    current_period_duration
                )

                remaining = max(
                    0,
                    total_seconds - elapsed
                )

                minutes = (
                    remaining // 60
                )

                seconds = (
                    remaining % 60
                )

                absent_count = max(
                    0,
                    total_students -
                    present_count
                )

                # =================================================
                # STATUS BAR
                # =================================================

                cv2.rectangle(
                    frame,
                    (0, 0),
                    (
                        frame.shape[1],
                        55
                    ),
                    (15, 23, 42),
                    -1
                )

                cv2.putText(
                    frame,
                    f"Period: {current_period}",
                    (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (255, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    f"Present: {present_count}",
                    (145, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (0, 255, 100),
                    2
                )

                cv2.putText(
                    frame,
                    f"Absent: {absent_count}",
                    (300, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (0, 165, 255),
                    2
                )

                cv2.putText(
                    frame,
                    (
                        f"Time: "
                        f"{minutes:02d}:"
                        f"{seconds:02d}"
                    ),
                    (455, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (255, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    (
                        f"Threshold: "
                        f"{self.recognition_threshold:.3f}"
                    ),
                    (630, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (200, 220, 255),
                    2
                )

                # =================================================
                # SAVE FRAME
                # =================================================

                with self.lock:

                    self.last_frame = (
                        frame.copy()
                    )

                # =================================================
                # PERIOD COMPLETE
                # =================================================

                if elapsed >= total_seconds:

                    print(
                        "\n[FaceEngine] "
                        f"Period {current_period} "
                        "time completed."
                    )

                    next_period_started = (
                        self.move_to_next_period()
                    )

                    if not next_period_started:

                        break

                    continue

        except Exception as e:

            print(
                "[FaceEngine] "
                f"Camera loop error: {e}"
            )

        finally:

            cap.release()

            with self.lock:

                self.running = False

            print(
                "[FaceEngine] "
                "Camera released."
            )


    # ========================================================
    # GENERATE FRAMES
    # ========================================================

    def generate_frames(self):

        while True:

            with self.lock:

                if self.last_frame is None:

                    frame = None

                else:

                    frame = (
                        self.last_frame.copy()
                    )

            if frame is None:

                time.sleep(
                    0.1
                )

                continue

            try:

                ok, buffer = cv2.imencode(
                    ".jpg",
                    frame,
                    [
                        cv2.IMWRITE_JPEG_QUALITY,
                        85
                    ]
                )

                if ok:

                    yield (
                        b"--frame\r\n"
                        b"Content-Type: image/jpeg\r\n\r\n"
                        +
                        buffer.tobytes()
                        +
                        b"\r\n"
                    )

            except Exception:

                pass

            time.sleep(
                0.05
            )


    # ========================================================
    # STATUS
    # ========================================================

    def get_status(self):

        with self.lock:

            total = len(
                self.reference_features
            )

            present = len(
                self.recognized_students
            )

            running = self.running

            session_start = (
                self.session_start
            )

            current_period = (
                self.current_period
            )

            current_period_duration = (
                self.current_period_duration
            )

        elapsed = 0

        if (
            running
            and
            session_start
        ):

            elapsed = int(
                time.time()
                -
                session_start
            )

        total_seconds = (
            current_period_duration
        )

        remaining = max(
            0,
            total_seconds - elapsed
        )

        absent = max(
            0,
            total -
            present
        )

        return {

            "running":
                running,

            "current_period":
                current_period,

            "total_students":
                total,

            "present":
                present,

            "absent":
                absent,

            "remaining_seconds":
                remaining,

            "elapsed_seconds":
                elapsed,

            "recognition_threshold":
                self.recognition_threshold,

            "session_duration":
                self.session_minutes,

            "period_duration":
                current_period_duration,

            "period_duration_minutes":
                current_period_duration // 60,

            "camera_index":
                self.camera_index,

            "camera_width":
                self.camera_width,

            "camera_height":
                self.camera_height,

            "camera_fps":
                self.camera_fps,

            "auto_mark_absent":
                self.auto_mark_absent,

            "duplicate_attendance":
                self.duplicate_attendance,

            "minimum_face_images":
                self.minimum_face_images

        }