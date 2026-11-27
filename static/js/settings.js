console.log("🔥 SETTINGS JS LOADED");


/* =========================================================
   SMART ATTENDANCE
   SETTINGS JAVASCRIPT
   ========================================================= */

let currentSettings = {};
let saveToastTimer = null;


/* =========================================================
   NAVIGATION
   ========================================================= */

function goDashboard() {
    window.location.href = "/dashboard";
}


function goStudents() {
    window.location.href = "/students";
}


function goAttendance() {
    window.location.href = "/attendance";
}


function goReports() {
    window.location.href = "/reports";
}


function goSettings() {
    window.location.href = "/settings";
}


/* =========================================================
   MOBILE SIDEBAR
   ========================================================= */

function toggleSidebar() {

    const sidebar =
        document.getElementById("sidebar");

    if (sidebar) {
        sidebar.classList.toggle("open");
    }
}


/* =========================================================
   API HELPER
   ========================================================= */

async function api(url, options = {}) {

    try {

        const fetchOptions = {
            credentials: "same-origin",
            ...options
        };


        /*
         * Only add JSON Content-Type when body
         * is actually JSON.
         */

        if (
            options.body &&
            typeof options.body === "string"
        ) {

            fetchOptions.headers = {
                "Content-Type": "application/json",
                ...(options.headers || {})
            };

        } else {

            fetchOptions.headers = {
                ...(options.headers || {})
            };
        }


        const response =
            await fetch(
                url,
                fetchOptions
            );


        /* -----------------------------------------
           LOGIN EXPIRED
        ----------------------------------------- */

        if (response.status === 401) {

            window.location.href =
                "/login";

            return null;
        }


        let data = {};

        try {

            data =
                await response.json();

        } catch {

            data = {};
        }


        if (!response.ok) {

            throw new Error(
                data.message ||
                data.error ||
                "Request failed"
            );
        }


        return data;

    } catch (error) {

        console.error(
            "API ERROR:",
            error
        );

        throw error;
    }
}


/* =========================================================
   STATUS MESSAGE
   ========================================================= */

function showStatus(
    message,
    type = "success"
) {

    const status =
        document.getElementById(
            "statusMessage"
        );


    if (!status) {
        return;
    }


    status.textContent =
        message;


    status.className =
        "settings-status " +
        type;


    setTimeout(
        () => {

            status.className =
                "settings-status";

        },
        3500
    );
}


/* =========================================================
   GREEN SAVE TOAST
   ========================================================= */

function showSaveToast(
    title = "Saved",
    message = "Changes saved successfully"
) {

    const toast =
        document.getElementById(
            "saveToast"
        );


    const toastTitle =
        document.getElementById(
            "saveToastTitle"
        );


    const toastText =
        document.getElementById(
            "saveToastText"
        );


    if (!toast) {
        return;
    }


    if (toastTitle) {

        toastTitle.textContent =
            title;
    }


    if (toastText) {

        toastText.textContent =
            message;
    }


    toast.classList.add(
        "show"
    );


    if (saveToastTimer) {

        clearTimeout(
            saveToastTimer
        );
    }


    saveToastTimer =
        setTimeout(
            () => {

                toast.classList.remove(
                    "show"
                );

            },
            3000
        );
}


/* =========================================================
   LOAD PROFILE
   ========================================================= */

async function loadProfile() {

    try {

        const data =
            await api(
                "/api/admin/profile"
            );


        if (!data) {
            return;
        }


        const profile =
            data.profile || {};


        setValue(
            "adminUsername",
            profile.username || ""
        );


        setValue(
            "adminName",
            profile.name || ""
        );


        setValue(
            "adminEmail",
            profile.email || ""
        );


        const topUsername =
            document.getElementById(
                "topUsername"
            );


        if (topUsername) {

            topUsername.textContent =
                profile.name ||
                profile.username ||
                "Admin";
        }


        /*
         * Some settings pages use dashboardUsername
         * instead of topUsername.
         */

        const dashboardUsername =
            document.getElementById(
                "dashboardUsername"
            );


        if (dashboardUsername) {

            dashboardUsername.textContent =
                profile.name ||
                profile.username ||
                "Admin";
        }


    } catch (error) {

        console.error(
            "Profile load error:",
            error
        );


        showStatus(
            "✕ " + error.message,
            "error"
        );
    }
}


/* =========================================================
   SAVE PROFILE
   ========================================================= */

async function saveProfile() {

    const name =
        getValue(
            "adminName"
        ).trim();


    const email =
        getValue(
            "adminEmail"
        ).trim();


    if (!name) {

        showStatus(
            "Administrator name is required.",
            "error"
        );

        return;
    }


    try {

        await api(
            "/api/admin/profile",
            {
                method: "PUT",

                body:
                    JSON.stringify({

                        name:
                            name,

                        email:
                            email

                    })
            }
        );


        const topUsername =
            document.getElementById(
                "topUsername"
            );


        if (topUsername) {

            topUsername.textContent =
                name;
        }


        const dashboardUsername =
            document.getElementById(
                "dashboardUsername"
            );


        if (dashboardUsername) {

            dashboardUsername.textContent =
                name;
        }


        showStatus(
            "✓ Profile updated successfully.",
            "success"
        );


        showSaveToast(
            "Saved",
            "Profile updated successfully"
        );


    } catch (error) {

        console.error(
            "Save profile error:",
            error
        );


        showStatus(
            "✕ " + error.message,
            "error"
        );


        showSaveToast(
            "Save Failed",
            error.message
        );
    }
}


/* =========================================================
   LOAD SETTINGS
   ========================================================= */

async function loadSettings() {

    try {

        const data =
            await api(
                "/api/admin/settings"
            );


        if (!data) {
            return;
        }


        currentSettings =
            data.settings || {};


        const s =
            currentSettings;


        console.log(
            "Loaded settings:",
            s
        );


        /* =================================================
           FACE RECOGNITION
        ================================================= */

        setValue(
            "recognitionThreshold",
            s.recognition_threshold ??
            0.363
        );


        setValue(
            "minimumFaceImages",
            s.minimum_face_images ??
            20
        );


        /* =================================================
           ATTENDANCE
        ================================================= */

        setChecked(
            "autoMarkAbsent",
            s.auto_mark_absent ??
            false
        );


        setChecked(
            "duplicateAttendance",
            s.duplicate_attendance ??
            true
        );


        setChecked(
            "requireFaceRegistration",
            s.require_face_registration ??
            true
        );


        setValue(
            "sessionDuration",
            s.session_duration ??
            60
        );


        /* =================================================
           CAMERA
        ================================================= */

        setValue(
            "cameraIndex",
            s.camera_index ??
            0
        );


        setValue(
            "cameraWidth",
            s.camera_width ??
            1280
        );


        setValue(
            "cameraHeight",
            s.camera_height ??
            720
        );


        setValue(
            "cameraFps",
            s.camera_fps ??
            30
        );


        /* =================================================
           STUDENT
        ================================================= */

        setChecked(
            "allowStudentDelete",
            s.allow_student_delete ??
            true
        );


        setValue(
            "studentMinimumImages",
            s.minimum_face_images ??
            20
        );


        /* =================================================
           REPORT
        ================================================= */

        setValue(
            "reportFormat",
            s.report_format ??
            "pdf"
        );


        setChecked(
            "includeAbsent",
            s.include_absent ??
            true
        );


        setChecked(
            "includeTime",
            s.include_time ??
            true
        );


        /* =================================================
           INSTITUTION
        ================================================= */

        setValue(
            "collegeName",
            s.college_name ||
            "Smart Attendance System"
        );


        setValue(
            "departmentName",
            s.department_name ||
            "Computer Science"
        );


        /* =================================================
           THEME FROM BACKEND
        ================================================= */

        if (
            s.theme === "dark"
        ) {

            document.body.classList.add(
                "dark-mode"
            );

        } else {

            document.body.classList.remove(
                "dark-mode"
            );
        }


        updateThemeIcon();


        /* =================================================
           PERIODS
        ================================================= */

        await loadPeriods();


        /* =================================================
           THRESHOLD
        ================================================= */

        updateThresholdLabel();


        console.log(
            "✅ Settings loaded successfully"
        );


    } catch (error) {

        console.error(
            "Settings load error:",
            error
        );


        showStatus(
            "✕ " + error.message,
            "error"
        );
    }
}


/* =========================================================
   LOAD 8 PERIODS
   ========================================================= */

async function loadPeriods() {

    try {

        const data =
            await api(
                "/api/periods"
            );


        if (!data) {
            return;
        }


        const periods =
            data.periods || [];


        periods.forEach(
            period => {

                const number =
                    period.period;


                if (
                    !number ||
                    number < 1 ||
                    number > 8
                ) {
                    return;
                }


                setValue(
                    `period${number}Name`,
                    period.name || ""
                );


                /*
                 * Backend uses:
                 * start
                 * end
                 */

                setValue(
                    `period${number}Start`,
                    period.start || ""
                );


                setValue(
                    `period${number}End`,
                    period.end || ""
                );
            }
        );


        console.log(
            "✅ Periods loaded"
        );


    } catch (error) {

        console.error(
            "Periods load error:",
            error
        );
    }
}


/* =========================================================
   SAVE SETTINGS
   ========================================================= */

async function saveSettings() {

    const saveButtons =
        document.querySelectorAll(
            'button[onclick="saveSettings()"]'
        );


    /* =====================================================
       DISABLE SAVE BUTTONS
    ===================================================== */

    saveButtons.forEach(
        button => {

            button.disabled =
                true;


            button.dataset.originalText =
                button.innerHTML;


            button.innerHTML =
                "⏳ Saving...";


            button.style.opacity =
                "0.7";


            button.style.cursor =
                "not-allowed";
        }
    );


    try {

        /* =================================================
           READ VALUES
        ================================================= */

        const threshold =
            parseFloat(
                getValue(
                    "recognitionThreshold"
                )
            );


        const sessionDuration =
            parseInt(
                getValue(
                    "sessionDuration"
                ),
                10
            );


        const minimumImages =
            parseInt(
                getValue(
                    "minimumFaceImages"
                ),
                10
            );


        const studentMinimum =
            parseInt(
                getValue(
                    "studentMinimumImages"
                ),
                10
            );


        /* =================================================
           VALIDATION
        ================================================= */

        if (
            Number.isNaN(threshold) ||
            threshold <= 0 ||
            threshold >= 1
        ) {

            throw new Error(
                "Recognition threshold must be between 0 and 1."
            );
        }


        if (
            Number.isNaN(sessionDuration) ||
            sessionDuration < 1 ||
            sessionDuration > 1440
        ) {

            throw new Error(
                "Session duration must be between 1 and 1440 minutes."
            );
        }


        if (
            Number.isNaN(minimumImages) ||
            minimumImages < 5 ||
            minimumImages > 100
        ) {

            throw new Error(
                "Minimum face images must be between 5 and 100."
            );
        }


        if (
            Number.isNaN(studentMinimum) ||
            studentMinimum < 5 ||
            studentMinimum > 100
        ) {

            throw new Error(
                "Minimum registration images must be between 5 and 100."
            );
        }


        /* =================================================
           SETTINGS DATA
        ================================================= */

        const settingsData = {

            recognition_threshold:
                threshold,


            session_duration:
                sessionDuration,


            camera_index:
                parseInt(
                    getValue(
                        "cameraIndex"
                    ),
                    10
                ) || 0,


            camera_width:
                parseInt(
                    getValue(
                        "cameraWidth"
                    ),
                    10
                ) || 1280,


            camera_height:
                parseInt(
                    getValue(
                        "cameraHeight"
                    ),
                    10
                ) || 720,


            camera_fps:
                parseInt(
                    getValue(
                        "cameraFps"
                    ),
                    10
                ) || 30,


            auto_mark_absent:
                getChecked(
                    "autoMarkAbsent"
                ),


            duplicate_attendance:
                getChecked(
                    "duplicateAttendance"
                ),


            minimum_face_images:
                minimumImages,


            allow_student_delete:
                getChecked(
                    "allowStudentDelete"
                ),


            require_face_registration:
                getChecked(
                    "requireFaceRegistration"
                ),


            report_format:
                getValue(
                    "reportFormat"
                ),


            include_absent:
                getChecked(
                    "includeAbsent"
                ),


            include_time:
                getChecked(
                    "includeTime"
                ),


            theme:
                document.body.classList.contains(
                    "dark-mode"
                )
                    ? "dark"
                    : "light",


            college_name:
                getValue(
                    "collegeName"
                ).trim(),


            department_name:
                getValue(
                    "departmentName"
                ).trim()

        };


        console.log(
            "Saving settings:",
            settingsData
        );


        /* =================================================
           SAVE MAIN SETTINGS
        ================================================= */

        const result =
            await api(
                "/api/admin/settings",
                {
                    method: "PUT",

                    body:
                        JSON.stringify(
                            settingsData
                        )
                }
            );


        console.log(
            "Settings save response:",
            result
        );


        /* =================================================
           SAVE 8 PERIODS
        ================================================= */

        const periods =
            collectPeriods();


        await api(
            "/api/periods",
            {
                method: "PUT",

                body:
                    JSON.stringify({
                        periods:
                            periods
                    })
            }
        );


        console.log(
            "✅ Periods saved"
        );


        /* =================================================
           UPDATE LOCAL SETTINGS
        ================================================= */

        currentSettings =
            result?.settings ||
            settingsData;


        /* =================================================
           BUTTON SAVED
        ================================================= */

        saveButtons.forEach(
            button => {

                button.disabled =
                    false;


                button.innerHTML =
                    "✓ Saved";


                button.style.opacity =
                    "1";


                button.style.cursor =
                    "pointer";
            }
        );


        /* =================================================
           SUCCESS STATUS
        ================================================= */

        showStatus(
            "✓ Settings saved successfully.",
            "success"
        );


        /* =================================================
           GREEN TOAST
        ================================================= */

        showSaveToast(
            "Saved",
            "All settings saved successfully"
        );


        /* =================================================
           RESTORE BUTTON TEXT
        ================================================= */

        setTimeout(
            () => {

                saveButtons.forEach(
                    button => {

                        button.innerHTML =
                            button.dataset.originalText ||
                            "💾 Save Settings";
                    }
                );

            },
            2000
        );


    } catch (error) {

        console.error(
            "❌ Settings save error:",
            error
        );


        restoreSaveButtons();


        showStatus(
            "✕ " + error.message,
            "error"
        );


        showSaveToast(
            "Save Failed",
            error.message
        );
    }
}


/* =========================================================
   COLLECT 8 PERIODS
   ========================================================= */

function collectPeriods() {

    const periods = [];


    for (
        let i = 1;
        i <= 8;
        i++
    ) {

        const name =
            getValue(
                `period${i}Name`
            );


        const startTime =
            getValue(
                `period${i}Start`
            );


        const endTime =
            getValue(
                `period${i}End`
            );


        /*
         * IMPORTANT:
         * Backend expects:
         * period
         * name
         * start
         * end
         */

        periods.push({

            period:
                i,

            name:
                name ||
                `Period ${i}`,

            start:
                startTime,

            end:
                endTime

        });
    }


    return periods;
}


/* =========================================================
   RESTORE SAVE BUTTONS
   ========================================================= */

function restoreSaveButtons() {

    const saveButtons =
        document.querySelectorAll(
            'button[onclick="saveSettings()"]'
        );


    saveButtons.forEach(
        button => {

            button.disabled =
                false;


            button.innerHTML =
                button.dataset.originalText ||
                "💾 Save Settings";


            button.style.opacity =
                "1";


            button.style.cursor =
                "pointer";
        }
    );
}


/* =========================================================
   CHANGE PASSWORD
   ========================================================= */

async function changePassword() {

    const currentPassword =
        getValue(
            "currentPassword"
        );


    const newPassword =
        getValue(
            "newPassword"
        );


    const confirmPassword =
        getValue(
            "confirmPassword"
        );


    if (!currentPassword) {

        showStatus(
            "Enter your current password.",
            "error"
        );

        return;
    }


    if (
        newPassword.length < 6
    ) {

        showStatus(
            "New password must contain at least 6 characters.",
            "error"
        );

        return;
    }


    if (
        newPassword !==
        confirmPassword
    ) {

        showStatus(
            "New passwords do not match.",
            "error"
        );

        return;
    }


    try {

        await api(
            "/api/admin/password",
            {
                method: "POST",

                body:
                    JSON.stringify({

                        current_password:
                            currentPassword,

                        new_password:
                            newPassword,

                        confirm_password:
                            confirmPassword

                    })
            }
        );


        setValue(
            "currentPassword",
            ""
        );


        setValue(
            "newPassword",
            ""
        );


        setValue(
            "confirmPassword",
            ""
        );


        showStatus(
            "✓ Password changed successfully.",
            "success"
        );


        showSaveToast(
            "Saved",
            "Password changed successfully"
        );


    } catch (error) {

        console.error(
            "Password change error:",
            error
        );


        showStatus(
            "✕ " + error.message,
            "error"
        );


        showSaveToast(
            "Save Failed",
            error.message
        );
    }
}


/* =========================================================
   LOGOUT
   ========================================================= */

async function logout() {

    const confirmed =
        confirm(
            "Are you sure you want to logout?"
        );


    if (!confirmed) {
        return;
    }


    try {

        await api(
            "/api/admin/logout",
            {
                method: "POST"
            }
        );


        window.location.href =
            "/login";


    } catch (error) {

        console.error(
            "Logout error:",
            error
        );


        window.location.href =
            "/login";
    }
}


/* =========================================================
   THEME
   ========================================================= */

function toggleTheme() {

    document.body.classList.toggle(
        "dark-mode"
    );


    const isDark =
        document.body.classList.contains(
            "dark-mode"
        );


    updateThemeIcon();


    localStorage.setItem(
        "smartAttendanceTheme",
        isDark
            ? "dark"
            : "light"
    );
}


/* =========================================================
   UPDATE THEME ICON
   ========================================================= */

function updateThemeIcon() {

    const button =
        document.getElementById(
            "themeButton"
        );


    if (!button) {
        return;
    }


    if (
        document.body.classList.contains(
            "dark-mode"
        )
    ) {

        button.textContent =
            "☀️";

    } else {

        button.textContent =
            "🌙";
    }
}


/* =========================================================
   THRESHOLD LABEL
   ========================================================= */

function updateThresholdLabel() {

    const slider =
        document.getElementById(
            "recognitionThreshold"
        );


    const label =
        document.getElementById(
            "thresholdValue"
        );


    if (
        !slider ||
        !label
    ) {

        return;
    }


    const value =
        parseFloat(
            slider.value
        );


    if (
        Number.isNaN(value)
    ) {

        return;
    }


    label.textContent =
        value.toFixed(3);
}


/* =========================================================
   GET VALUE
   ========================================================= */

function getValue(id) {

    const element =
        document.getElementById(id);


    if (!element) {
        return "";
    }


    return element.value;
}


/* =========================================================
   SET VALUE
   ========================================================= */

function setValue(
    id,
    value
) {

    const element =
        document.getElementById(id);


    if (element) {

        element.value =
            value ?? "";
    }
}


/* =========================================================
   GET CHECKED
   ========================================================= */

function getChecked(id) {

    const element =
        document.getElementById(id);


    if (!element) {
        return false;
    }


    return element.checked;
}


/* =========================================================
   SET CHECKED
   ========================================================= */

function setChecked(
    id,
    value
) {

    const element =
        document.getElementById(id);


    if (element) {

        element.checked =
            Boolean(value);
    }
}


/* =========================================================
   SYNC MINIMUM IMAGES
   ========================================================= */

function syncMinimumImages() {

    const studentValue =
        parseInt(
            getValue(
                "studentMinimumImages"
            ),
            10
        );


    if (
        Number.isNaN(studentValue)
    ) {

        return;
    }


    const minimumFaceImages =
        document.getElementById(
            "minimumFaceImages"
        );


    if (minimumFaceImages) {

        minimumFaceImages.value =
            studentValue;
    }
}


/* =========================================================
   LIVE CLOCK
   ========================================================= */

function updateClock() {

    const clock =
        document.getElementById(
            "liveClock"
        );


    if (!clock) {
        return;
    }


    const now =
        new Date();


    let hours =
        now.getHours();


    const minutes =
        String(
            now.getMinutes()
        ).padStart(
            2,
            "0"
        );


    const seconds =
        String(
            now.getSeconds()
        ).padStart(
            2,
            "0"
        );


    const ampm =
        hours >= 12
            ? "PM"
            : "AM";


    hours =
        hours % 12 ||
        12;


    clock.textContent =
        `${String(hours).padStart(2, "0")}:${minutes}:${seconds} ${ampm}`;
}


/* =========================================================
   LOAD LOCAL THEME
   ========================================================= */

function loadLocalTheme() {

    const theme =
        localStorage.getItem(
            "smartAttendanceTheme"
        );


    if (
        theme === "dark"
    ) {

        document.body.classList.add(
            "dark-mode"
        );

    } else if (
        theme === "light"
    ) {

        document.body.classList.remove(
            "dark-mode"
        );
    }


    updateThemeIcon();
}


/* =========================================================
   INITIALIZATION
   ========================================================= */

document.addEventListener(
    "DOMContentLoaded",
    async function () {

        console.log(
            "🚀 Settings page initializing..."
        );


        /* -----------------------------------------
           LOCAL THEME
        ----------------------------------------- */

        loadLocalTheme();


        /* -----------------------------------------
           THRESHOLD SLIDER
        ----------------------------------------- */

        const thresholdSlider =
            document.getElementById(
                "recognitionThreshold"
            );


        if (thresholdSlider) {

            thresholdSlider.addEventListener(
                "input",
                updateThresholdLabel
            );
        }


        updateThresholdLabel();


        /* -----------------------------------------
           CLOCK
        ----------------------------------------- */

        updateClock();


        setInterval(
            updateClock,
            1000
        );


        /* -----------------------------------------
           LOAD PROFILE
        ----------------------------------------- */

        await loadProfile();


        /* -----------------------------------------
           LOAD SETTINGS
        ----------------------------------------- */

        await loadSettings();


        console.log(
            "✅ Settings page ready"
        );
    }
);


/* =========================================================
   CLEANUP
   ========================================================= */

window.addEventListener(
    "beforeunload",
    () => {

        if (saveToastTimer) {

            clearTimeout(
                saveToastTimer
            );
        }
    }
);