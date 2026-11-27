
import cv2
import os
import sys
import sqlite3
import shutil

MODEL_PATH = "face_detection_yunet_2023mar.onnx"

TOTAL_IMAGES = 30
DB_NAME = "attendance.db"


# ==========================================
# GET STUDENT DETAILS FROM COMMAND LINE
# ==========================================

if len(sys.argv) < 6:

    print("Missing student details!")

    sys.exit(1)


student_id = sys.argv[1].strip()
name = sys.argv[2].strip()
department = sys.argv[3].strip()
year = sys.argv[4].strip()
section = sys.argv[5].strip()


# ==========================================
# STUDENT FOLDER
# ==========================================

save_path = os.path.join(
    "students",
    student_id
)

os.makedirs(
    save_path,
    exist_ok=True
)


# ==========================================
# LOAD FACE DETECTOR
# ==========================================

detector = cv2.FaceDetectorYN.create(
    MODEL_PATH,
    "",
    (320, 320),
    0.9,
    0.3,
    5000
)


# ==========================================
# OPEN CAMERA
# ==========================================

camera = cv2.VideoCapture(0)

if not camera.isOpened():

    print("Camera open aagala!")

    sys.exit(1)


camera.set(
    cv2.CAP_PROP_FRAME_WIDTH,
    1280
)

camera.set(
    cv2.CAP_PROP_FRAME_HEIGHT,
    720
)


count = 0

print()
print("====================================")
print("     STUDENT FACE REGISTRATION")
print("====================================")
print()
print("Student ID :", student_id)
print("Name       :", name)
print("Department :", department)
print("Year       :", year)
print("Section    :", section)
print()
print("Camera started!")
print()
print("S = Capture")
print("Q = Quit")
print()
print(f"Target: {TOTAL_IMAGES} images")
print()


# ==========================================
# CAMERA LOOP
# ==========================================

while True:

    ret, frame = camera.read()

    if not ret:

        print("Camera frame read panna mudiyala!")

        break


    height, width = frame.shape[:2]

    detector.setInputSize(
        (width, height)
    )

    _, faces = detector.detect(frame)

    face_image = None


    # ======================================
    # FACE DETECTION
    # ======================================

    if faces is not None and len(faces) > 0:

        if len(faces) > 1:

            cv2.putText(
                frame,
                "ONLY ONE PERSON",
                (30, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 0, 255),
                2
            )

        else:

            face = faces[0]

            x, y, w, h = (
                face[:4].astype(int)
            )

            margin = 25

            x1 = max(
                0,
                x - margin
            )

            y1 = max(
                0,
                y - margin
            )

            x2 = min(
                width,
                x + w + margin
            )

            y2 = min(
                height,
                y + h + margin
            )

            face_image = frame[
                y1:y2,
                x1:x2
            ]

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Face: {count}/{TOTAL_IMAGES}",
                (x1, max(30, y1 - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

    else:

        cv2.putText(
            frame,
            "NO FACE DETECTED",
            (30, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 0, 255),
            2
        )


    # ======================================
    # BOTTOM INFO
    # ======================================

    cv2.rectangle(
        frame,
        (0, height - 70),
        (width, height),
        (15, 23, 42),
        -1
    )

    cv2.putText(
        frame,
        "S = Capture     Q = Quit",
        (25, height - 38),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        f"{count}/{TOTAL_IMAGES}",
        (width - 150, height - 38),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )


    cv2.imshow(
        "Student Face Registration",
        frame
    )


    # ======================================
    # KEY
    # ======================================

    key = cv2.waitKey(1) & 0xFF


    # QUIT

    if key == ord("q"):

        print()
        print("Registration cancelled.")

        camera.release()
        cv2.destroyAllWindows()

        shutil.rmtree(
            save_path,
            ignore_errors=True
        )

        sys.exit(1)


    # CAPTURE

    if key == ord("s"):

        if faces is None or len(faces) == 0:

            print(
                "Face detect aagala."
            )

            continue


        if len(faces) > 1:

            print(
                "Only one person should be "
                "in front of camera."
            )

            continue


        if face_image is None or face_image.size == 0:

            continue


        count += 1

        filename = os.path.join(
            save_path,
            f"face_{count}.jpg"
        )


        success = cv2.imwrite(
            filename,
            face_image,
            [
                cv2.IMWRITE_JPEG_QUALITY,
                95
            ]
        )


        if success:

            print(
                f"Saved face: "
                f"{count}/{TOTAL_IMAGES}"
            )

        else:

            count -= 1

            print(
                "Image save failed!"
            )


    # ======================================
    # COMPLETE
    # ======================================

    if count >= TOTAL_IMAGES:

        break


# ==========================================
# CAMERA CLEANUP
# ==========================================

camera.release()

cv2.destroyAllWindows()


# ==========================================
# CHECK
# ==========================================

if count < TOTAL_IMAGES:

    print(
        "Registration incomplete."
    )

    shutil.rmtree(
        save_path,
        ignore_errors=True
    )

    sys.exit(1)


# ==========================================
# SAVE STUDENT TO DATABASE
# ==========================================

try:

    connection = sqlite3.connect(
        DB_NAME
    )

    cursor = connection.cursor()


    cursor.execute(
        """
        SELECT student_id
        FROM students
        WHERE student_id = ?
        """,
        (student_id,)
    )


    existing = cursor.fetchone()


    if existing:

        print(
            "Student ID already exists!"
        )

        connection.close()

        shutil.rmtree(
            save_path,
            ignore_errors=True
        )

        sys.exit(1)


    cursor.execute(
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


    connection.commit()

    connection.close()


except Exception as e:

    print(
        "Database error:",
        e
    )

    shutil.rmtree(
        save_path,
        ignore_errors=True
    )

    sys.exit(1)


print()
print("====================================")
print(" STUDENT REGISTERED SUCCESSFULLY")
print("====================================")
print()
print("Student ID :", student_id)
print("Name       :", name)
print("Images     :", count)
print("Folder     :", save_path)
print()

