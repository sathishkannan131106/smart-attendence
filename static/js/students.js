let stream = null;

let imageCount = 0;

const MAX_IMAGES = 30;


/* ================= ELEMENTS ================= */

const form = document.getElementById("studentForm");

const camera = document.getElementById("camera");

const canvas = document.getElementById("canvas");

const placeholder =
    document.getElementById("cameraPlaceholder");

const overlay =
    document.getElementById("cameraOverlay");

const startCameraBtn =
    document.getElementById("startCameraBtn");

const captureBtn =
    document.getElementById("captureBtn");

const imageCountText =
    document.getElementById("imageCount");

const progressBar =
    document.getElementById("progressBar");


/* ================= START CAMERA ================= */

startCameraBtn.addEventListener("click", async () => {

    try {

        stream = await navigator.mediaDevices.getUserMedia({
            video: {
                width: 640,
                height: 480,
                facingMode: "user"
            },
            audio: false
        });

        camera.srcObject = stream;

        camera.style.display = "block";

        placeholder.style.display = "none";

        overlay.style.display = "flex";

        captureBtn.disabled = false;

        startCameraBtn.style.display = "none";

        updateStatus(
            "Camera Started",
            "Camera is ready. Start capturing face images."
        );

    } catch (error) {

        console.error(error);

        alert(
            "Camera access denied or camera is not available."
        );

    }

});


/* ================= CAPTURE ================= */

captureBtn.addEventListener("click", () => {

    if (imageCount >= MAX_IMAGES) {

        alert("30 face images already captured.");

        return;
    }


    const context = canvas.getContext("2d");

    canvas.width = camera.videoWidth;

    canvas.height = camera.videoHeight;


    context.drawImage(
        camera,
        0,
        0,
        canvas.width,
        canvas.height
    );


    imageCount++;


    updateProgress();


    if (imageCount === MAX_IMAGES) {

        captureBtn.disabled = true;

        updateStatus(
            "Face Registration Completed",
            "30 face images have been captured successfully."
        );

    } else {

        updateStatus(
            "Capturing Face",
            `${imageCount} of ${MAX_IMAGES} images captured.`
        );

    }

});


/* ================= PROGRESS ================= */

function updateProgress() {

    imageCountText.textContent = imageCount;

    const percentage =
        (imageCount / MAX_IMAGES) * 100;

    progressBar.style.width =
        percentage + "%";

}


/* ================= STATUS ================= */

function updateStatus(title, message) {

    const status =
        document.getElementById(
            "registrationStatus"
        );

    status.querySelector("strong").textContent =
        title;

    status.querySelector("p").textContent =
        message;

}


/* ================= FORM SUBMIT ================= */

form.addEventListener("submit", async (event) => {

    event.preventDefault();


    const studentId =
        document.getElementById("studentId").value.trim();

    const studentName =
        document.getElementById("studentName").value.trim();

    const department =
        document.getElementById("studentDepartment").value.trim();

    const year =
        document.getElementById("studentYear").value;

    const email =
        document.getElementById("studentEmail").value.trim();

    const phone =
        document.getElementById("studentPhone").value.trim();


    if (!studentId ||
        !studentName ||
        !department ||
        !year) {

        alert(
            "Please fill all required fields."
        );

        return;
    }


    if (imageCount < MAX_IMAGES) {

        const confirmRegister = confirm(
            `Only ${imageCount}/30 face images captured.\n\n` +
            "Do you want to register without completing face registration?"
        );

        if (!confirmRegister) {
            return;
        }

    }


    const studentData = {

        student_id: studentId,

        name: studentName,

        department: department,

        year: year,

        email: email,

        phone: phone,

        face_images: imageCount

    };


    console.log(
        "Student Data:",
        studentData
    );


    /*
       NEXT STEP:

       Send studentData + captured images
       to Python Flask backend.

       Example:

       fetch("/api/add-student", {
           method: "POST",
           headers: {
               "Content-Type": "application/json"
           },
           body: JSON.stringify(studentData)
       });
    */


    alert(
        "Student registered successfully!"
    );


    resetForm();

});


/* ================= RESET ================= */

function resetForm() {

    form.reset();

    imageCount = 0;

    updateProgress();


    if (stream) {

        stream.getTracks().forEach(
            track => track.stop()
        );

        stream = null;
    }


    camera.srcObject = null;

    camera.style.display = "none";

    overlay.style.display = "none";

    placeholder.style.display = "flex";

    captureBtn.disabled = true;

    startCameraBtn.style.display = "inline-block";


    updateStatus(
        "Face Registration Ready",
        "Start the camera to begin face registration."
    );

}


/* ================= BACK ================= */

function goBack() {

    if (
        confirm(
            "Are you sure you want to leave this page?"
        )
    ) {

        window.history.back();

    }

}


/* ================= PHONE VALIDATION ================= */

document
    .getElementById("studentPhone")
    .addEventListener("input", function () {

        this.value =
            this.value.replace(
                /[^0-9]/g,
                ""
            );

    });
function goDashboard(){location.href="/dashboard";}
function goStudents(){location.href="/students";}
function goAttendance(){location.href="/attendance";}
function goReports(){location.href="/reports";}
