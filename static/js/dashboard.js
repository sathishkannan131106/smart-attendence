
/* =========================================================
   SMART ATTENDANCE SYSTEM - FRONTEND SCRIPT
   ========================================================= */

let studentsData = [];
let attendanceData = [];
let reportData = [];

let captureStream = null;
let capturedBlobs = [];
let captureRunning = false;

let dashboardTimer = null;
let cameraState = false;
let statusRequestRunning = false;


/* =========================================================
   PERIOD SYSTEM
========================================================= */

const TOTAL_PERIODS = 8;

let selectedPeriod = 1;

let periodsData = [];


/* =========================================================
   SHORTCUT
========================================================= */

const $ = id => document.getElementById(id);

/* =========================================================
   PROFESSIONAL POPUP ALERT SYSTEM
========================================================= */

let smartAlertContainer = null;


/* =========================================================
   POPUP CSS
========================================================= */

function ensureSmartAlertStyles() {

    if (document.getElementById("smartAlertStyles")) {
        return;
    }

    const style = document.createElement("style");

    style.id = "smartAlertStyles";

    style.textContent = `

        #smartAlertContainer {

            position: fixed;

            top: 24px;
            right: 24px;

            z-index: 999999;

            width: min(
                390px,
                calc(100vw - 32px)
            );

            display: flex;

            flex-direction: column;

            gap: 12px;

            pointer-events: none;

            font-family:
                Inter,
                -apple-system,
                BlinkMacSystemFont,
                "Segoe UI",
                sans-serif;
        }


        /* =====================================================
           MAIN POPUP
        ===================================================== */

        .smart-alert {

            --accent: #2563eb;

            position: relative;

            display: grid;

            grid-template-columns:
                46px
                1fr
                30px;

            align-items: center;

            gap: 12px;

            min-height: 76px;

            padding:
                13px
                12px
                13px
                14px;

            overflow: hidden;

            border:
                1px solid
                rgba(148,163,184,.22);

            border-radius: 18px;

            background:
                rgba(255,255,255,.97);

            color: #0f172a;

            box-shadow:
                0 20px 45px
                rgba(15,23,42,.16),

                0 4px 14px
                rgba(15,23,42,.08);

            backdrop-filter:
                blur(18px);

            -webkit-backdrop-filter:
                blur(18px);

            pointer-events: auto;

            animation:
                smartAlertIn
                .42s
                cubic-bezier(.2,.8,.2,1)
                forwards;
        }


        .smart-alert::before {

            content: "";

            position: absolute;

            left: 0;
            top: 0;
            bottom: 0;

            width: 4px;

            background:
                var(--accent);
        }


        /* =====================================================
           TYPES
        ===================================================== */

        .smart-alert.success {

            --accent: #16a34a;
        }


        .smart-alert.error {

            --accent: #dc2626;
        }


        .smart-alert.warning {

            --accent: #d97706;
        }


        .smart-alert.info {

            --accent: #2563eb;
        }


        /* =====================================================
           ICON
        ===================================================== */

        .smart-alert-icon {

            width: 46px;
            height: 46px;

            border-radius: 14px;

            display: grid;

            place-items: center;

            color:
                var(--accent);

            background:
                color-mix(
                    in srgb,
                    var(--accent) 11%,
                    transparent
                );

            font-size: 21px;

            font-weight: 800;

            user-select: none;
        }


        /* =====================================================
           CONTENT
        ===================================================== */

        .smart-alert-content {

            min-width: 0;
        }


        .smart-alert-title {

            margin: 0 0 4px;

            font-size: 14px;

            line-height: 1.25;

            font-weight: 750;

            letter-spacing: -.01em;

            color: #0f172a;
        }


        .smart-alert-message {

            margin: 0;

            font-size: 13px;

            line-height: 1.45;

            font-weight: 500;

            color: #64748b;

            white-space: pre-line;

            overflow-wrap: anywhere;
        }


        /* =====================================================
           CLOSE BUTTON
        ===================================================== */

        .smart-alert-close {

            width: 30px;
            height: 30px;

            padding: 0;

            border: 0;

            border-radius: 10px;

            background: transparent;

            color: #94a3b8;

            cursor: pointer;

            display: grid;

            place-items: center;

            font-size: 19px;

            line-height: 1;

            transition:
                .2s ease;
        }


        .smart-alert-close:hover {

            color: #334155;

            background:
                #f1f5f9;

            transform:
                scale(1.04);
        }


        /* =====================================================
           PROGRESS BAR
        ===================================================== */

        .smart-alert-progress {

            position: absolute;

            left: 0;
            bottom: 0;

            height: 3px;

            width: 100%;

            background:
                var(--accent);

            transform-origin: left;

            animation:
                smartAlertProgress
                var(--alert-duration,4s)
                linear
                forwards;

            opacity: .75;
        }


        /* =====================================================
           HIDE
        ===================================================== */

        .smart-alert.hiding {

            animation:
                smartAlertOut
                .28s
                ease
                forwards;
        }


        /* =====================================================
           ANIMATION
        ===================================================== */

        @keyframes smartAlertIn {

            from {

                opacity: 0;

                transform:
                    translate3d(
                        35px,
                        -8px,
                        0
                    )
                    scale(.96);
            }

            to {

                opacity: 1;

                transform:
                    translate3d(
                        0,
                        0,
                        0
                    )
                    scale(1);
            }
        }


        @keyframes smartAlertOut {

            from {

                opacity: 1;

                transform:
                    translate3d(
                        0,
                        0,
                        0
                    )
                    scale(1);
            }

            to {

                opacity: 0;

                transform:
                    translate3d(
                        35px,
                        -8px,
                        0
                    )
                    scale(.96);
            }
        }


        @keyframes smartAlertProgress {

            from {

                transform:
                    scaleX(1);
            }

            to {

                transform:
                    scaleX(0);
            }
        }


        /* =====================================================
           MOBILE
        ===================================================== */

        @media (max-width: 600px) {

            #smartAlertContainer {

                top: 14px;

                right: 14px;

                width:
                    calc(100vw - 28px);
            }


            .smart-alert {

                border-radius:
                    16px;
            }
        }


        /* =====================================================
           DARK MODE
        ===================================================== */

        @media (prefers-color-scheme: dark) {

            .smart-alert {

                background:
                    rgba(15,23,42,.97);

                border-color:
                    rgba(148,163,184,.16);

                color:
                    #f8fafc;
            }


            .smart-alert-title {

                color:
                    #f8fafc;
            }


            .smart-alert-message {

                color:
                    #94a3b8;
            }


            .smart-alert-close:hover {

                color:
                    #e2e8f0;

                background:
                    rgba(148,163,184,.12);
            }
        }

    `;

    document.head.appendChild(style);
}


/* =========================================================
   DETECT POPUP TYPE
========================================================= */

function detectSmartAlertType(
    message,
    requestedType = ""
) {

    if (requestedType) {

        return requestedType;
    }


    const text =
        String(message || "")
            .toLowerCase();


    if (

        text.includes("success") ||

        text.includes("successfully") ||

        text.includes("started") ||

        text.includes("stopped") ||

        text.includes("registered") ||

        text.includes("cleared")

    ) {

        return "success";
    }


    if (

        text.includes("failed") ||

        text.includes("error") ||

        text.includes("unable") ||

        text.includes("invalid") ||

        text.includes("not found") ||

        text.includes("not available") ||

        text.includes("could not")

    ) {

        return "error";
    }


    if (

        text.includes("please") ||

        text.includes("select") ||

        text.includes("attention")

    ) {

        return "warning";
    }


    return "info";
}


/* =========================================================
   POPUP META
========================================================= */

function smartAlertMeta(type) {

    const meta = {

        success: {

            icon: "✓",

            title: "Success"
        },

        error: {

            icon: "×",

            title: "Something went wrong"
        },

        warning: {

            icon: "!",

            title: "Attention"
        },

        info: {

            icon: "i",

            title: "Information"
        }

    };


    return meta[type] || meta.info;
}


/* =========================================================
   SHOW PROFESSIONAL POPUP
========================================================= */

function showProfessionalAlert(
    message,
    type = "",
    duration = 4200
) {

    ensureSmartAlertStyles();


    if (
        !smartAlertContainer ||
        !document.body.contains(
            smartAlertContainer
        )
    ) {

        smartAlertContainer =
            document.getElementById(
                "smartAlertContainer"
            );


        if (!smartAlertContainer) {

            smartAlertContainer =
                document.createElement(
                    "div"
                );

            smartAlertContainer.id =
                "smartAlertContainer";

            document.body.appendChild(
                smartAlertContainer
            );
        }
    }


    const safeMessage =
        String(
            message ?? ""
        );


    const alertType =
        detectSmartAlertType(
            safeMessage,
            type
        );


    const meta =
        smartAlertMeta(
            alertType
        );


    const alert =
        document.createElement(
            "div"
        );


    alert.className =
        `smart-alert ${alertType}`;


    alert.setAttribute(
        "role",
        "alert"
    );


    alert.setAttribute(
        "aria-live",
        "polite"
    );


    /* ICON */

    const icon =
        document.createElement(
            "div"
        );

    icon.className =
        "smart-alert-icon";

    icon.textContent =
        meta.icon;


    /* CONTENT */

    const content =
        document.createElement(
            "div"
        );

    content.className =
        "smart-alert-content";


    const title =
        document.createElement(
            "div"
        );

    title.className =
        "smart-alert-title";

    title.textContent =
        meta.title;


    const messageEl =
        document.createElement(
            "div"
        );

    messageEl.className =
        "smart-alert-message";

    messageEl.textContent =
        safeMessage;


    content.appendChild(title);

    content.appendChild(
        messageEl
    );


    /* CLOSE */

    const close =
        document.createElement(
            "button"
        );

    close.type =
        "button";

    close.className =
        "smart-alert-close";

    close.setAttribute(
        "aria-label",
        "Close notification"
    );

    close.innerHTML =
        "&times;";


    /* PROGRESS */

    const progress =
        document.createElement(
            "div"
        );

    progress.className =
        "smart-alert-progress";


    alert.style.setProperty(
        "--alert-duration",
        `${duration}ms`
    );


    alert.appendChild(icon);

    alert.appendChild(content);

    alert.appendChild(close);

    alert.appendChild(progress);


    smartAlertContainer.appendChild(
        alert
    );


    let closed =
        false;


    function removeAlert() {

        if (closed) {
            return;
        }

        closed = true;

        alert.classList.add(
            "hiding"
        );


        setTimeout(
            () => {

                alert.remove();

            },
            300
        );
    }


    close.addEventListener(
        "click",
        removeAlert
    );


    setTimeout(
        removeAlert,
        duration
    );


    return alert;
}


/* =========================================================
   EASY FUNCTION
   Use this everywhere instead of alert()
========================================================= */

function showAlert(
    message,
    type = "",
    duration = 4200
) {

    return showProfessionalAlert(
        message,
        type,
        duration
    );
}

/* =========================================================
   SAFE DOM HELPERS
========================================================= */

function setText(id, value) {

    const el = $(id);

    if (el) {
        el.textContent = value ?? "";
    }
}


function setValue(id, value) {

    const el = $(id);

    if (el) {
        el.value = value ?? "";
    }
}


function getValue(id) {

    const el = $(id);

    return el
        ? String(el.value || "").trim()
        : "";
}


function setDisabled(id, value) {

    const el = $(id);

    if (el) {
        el.disabled = value;
    }
}


function showElement(id, display = "") {

    const el = $(id);

    if (el) {
        el.style.display = display;
    }
}


function hideElement(id) {

    const el = $(id);

    if (el) {
        el.style.display = "none";
    }
}


/* =========================================================
   ESCAPE HTML
========================================================= */

function escapeHTML(value) {

    return String(value ?? "").replace(
        /[&<>'"]/g,
        char => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            "'": "&#39;",
            '"': "&quot;"
        })[char]
    );
}


/* =========================================================
   API HELPER
========================================================= */

async function apiFetch(url, options = {}) {

    


    const response =
        await fetch(
            url,
            {
                cache: "no-store",
                ...options
            }
        );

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
            `Request failed (${response.status})`
        );
    }

    return data;
}


/* =========================================================
   PERIOD HELPERS
========================================================= */

function getPeriodName(periodNumber) {

    const number =
        Number(periodNumber);

    const period =
        periodsData.find(
            item =>
                Number(item.period) === number
        );

    if (
        period &&
        period.name
    ) {

        return period.name;
    }

    return `Period ${number}`;
}


/* =========================================================
   LOAD PERIODS FROM SETTINGS
========================================================= */

async function loadPeriods() {

    try {

        const data =
            await apiFetch(
                "/api/periods"
            );

        periodsData =
            Array.isArray(
                data.periods
            )
                ? data.periods
                : [];


        if (
            !periodsData.length
        ) {

            periodsData =
                Array.from(
                    {
                        length:
                            TOTAL_PERIODS
                    },
                    (_, index) => ({

                        period:
                            index + 1,

                        name:
                            `Period ${
                                index + 1
                            }`,

                        start_time:
                            "",

                        end_time:
                            ""
                    })
                );
        }


        renderPeriodSelectors();


        console.log(
            "📚 Periods loaded:",
            periodsData
        );


        return periodsData;


    } catch (error) {

        console.error(
            "Load periods error:",
            error
        );


        periodsData =
            Array.from(
                {
                    length:
                        TOTAL_PERIODS
                },
                (_, index) => ({

                    period:
                        index + 1,

                    name:
                        `Period ${
                            index + 1
                        }`,

                    start_time:
                        "",

                    end_time:
                        ""
                })
            );


        renderPeriodSelectors();


        return periodsData;
    }
}


/* =========================================================
   RENDER PERIOD SELECTORS
========================================================= */

function renderPeriodSelectors() {

    /*
     * Dashboard selector
     */

    const dashboardSelect =
        $("dashboardPeriodSelect");


    if (dashboardSelect) {

        dashboardSelect.innerHTML = "";


        periodsData.forEach(
            period => {

                const option =
                    document.createElement(
                        "option"
                    );


                option.value =
                    String(
                        period.period
                    );


                option.textContent =
                    period.name;


                dashboardSelect.appendChild(
                    option
                );
            }
        );


        setSelectedPeriod(
            selectedPeriod
        );
    }


    /*
     * Attendance selector
     */

    const attendanceSelect =
        $("attendanceHour");


    if (attendanceSelect) {

        const current =
            attendanceSelect.value;


        attendanceSelect.innerHTML =
            "";


        const allOption =
            document.createElement(
                "option"
            );


        allOption.value =
            "";


        allOption.textContent =
            "All Periods";


        attendanceSelect.appendChild(
            allOption
        );


        periodsData.forEach(
            period => {

                const option =
                    document.createElement(
                        "option"
                    );


                option.value =
                    String(
                        period.period
                    );


                option.textContent =
                    period.name;


                attendanceSelect.appendChild(
                    option
                );
            }
        );


        if (
            current !== "" &&
            [
                ...attendanceSelect.options
            ].some(
                option =>
                    option.value === current
            )
        ) {

            attendanceSelect.value =
                current;

        } else {

            attendanceSelect.value =
                "";
        }
    }


    /*
     * Report selector
     */

    const reportSelect =
        $("reportHour");


    if (reportSelect) {

        const current =
            reportSelect.value;


        reportSelect.innerHTML =
            "";


        const allOption =
            document.createElement(
                "option"
            );


        allOption.value =
            "";


        allOption.textContent =
            "All Periods";


        reportSelect.appendChild(
            allOption
        );


        periodsData.forEach(
            period => {

                const option =
                    document.createElement(
                        "option"
                    );


                option.value =
                    String(
                        period.period
                    );


                option.textContent =
                    period.name;


                reportSelect.appendChild(
                    option
                );
            }
        );


        if (
            current !== "" &&
            [
                ...reportSelect.options
            ].some(
                option =>
                    option.value === current
            )
        ) {

            reportSelect.value =
                current;

        } else {

            reportSelect.value =
                "";
        }
    }
}


/* =========================================================
   GET SELECTED PERIOD
========================================================= */

function getSelectedPeriod() {

    const select =
        $("dashboardPeriodSelect");


    if (!select) {

        return selectedPeriod;
    }


    const value =
        Number(
            select.value
        );


    return (
        Number.isInteger(value) &&
        value >= 1 &&
        value <= TOTAL_PERIODS
    )
        ? value
        : 1;
}


/* =========================================================
   SET SELECTED PERIOD
========================================================= */

function setSelectedPeriod(period) {

    const safePeriod =
        Math.min(
            TOTAL_PERIODS,
            Math.max(
                1,
                Number(period) || 1
            )
        );


    selectedPeriod =
        safePeriod;


    const select =
        $("dashboardPeriodSelect");


    if (select) {

        select.value =
            String(
                safePeriod
            );
    }
}


/* =========================================================
   LOAD SAVED PERIOD
========================================================= */

function loadSelectedPeriod() {

    const saved =
        localStorage.getItem(
            "smartAttendanceSelectedPeriod"
        );


    const period =
        Number(saved);


    if (
        Number.isInteger(period) &&
        period >= 1 &&
        period <= TOTAL_PERIODS
    ) {

        setSelectedPeriod(
            period
        );

    } else {

        setSelectedPeriod(1);
    }
}


/* =========================================================
   SAVE SELECTED PERIOD
========================================================= */

function saveSelectedPeriod(period) {

    const safePeriod =
        Math.min(
            TOTAL_PERIODS,
            Math.max(
                1,
                Number(period) || 1
            )
        );


    selectedPeriod =
        safePeriod;


    localStorage.setItem(
        "smartAttendanceSelectedPeriod",
        String(
            safePeriod
        )
    );
}


/* =========================================================
   PERIOD CHANGE
========================================================= */

function handlePeriodChange(event) {

    const newPeriod =
        Number(
            event.target.value
        );


    if (cameraState) {

        alert(
            "Attendance is currently running.\n\n" +
            "Please stop the current session before changing the period."
        );


        event.target.value =
            String(
                selectedPeriod
            );


        return;
    }


    if (
        !Number.isInteger(newPeriod) ||
        newPeriod < 1 ||
        newPeriod > TOTAL_PERIODS
    ) {

        setSelectedPeriod(1);

        return;
    }


    saveSelectedPeriod(
        newPeriod
    );


    console.log(
        `📚 Attendance Period selected: ${
            getPeriodName(newPeriod)
        }`
    );
}


/* =========================================================
   PERIOD SELECTOR SETUP
========================================================= */

function setupPeriodSelector() {

    const select =
        $("dashboardPeriodSelect");


    loadSelectedPeriod();


    if (!select) {
        return;
    }


    select.onchange =
        handlePeriodChange;
}


/* =========================================================
   FACE CAPTURE STAGES
========================================================= */

const stages = [

    ["Look Straight", 6],

    ["Turn Left", 6],

    ["Turn Right", 6],

    ["Look Up", 4],

    ["Look Down", 4],

    ["Natural Face", 4]

];


const TOTAL_CAPTURE_FRAMES =
    stages.reduce(
        (total, stage) =>
            total + stage[1],
        0
    );


/* =========================================================
   NAVIGATION
========================================================= */

function showSection(id, title) {

    const section =
        $(id);


    if (!section) {

        console.warn(
            `Section not found: ${id}`
        );

        return;
    }


    document
        .querySelectorAll(".section")
        .forEach(
            section =>
                section.classList.remove(
                    "active"
                )
        );


    section.classList.add(
        "active"
    );


    setText(
        "pageTitle",
        title
    );


    const map = {

        dashboardSection: 0,

        studentsSection: 1,

        attendanceSection: 2,

        reportsSection: 3,

        settingsSection: 4

    };


    document
        .querySelectorAll(".nav")
        .forEach(
            nav =>
                nav.classList.remove(
                    "active"
                )
        );


    const navIndex =
        map[id];


    if (
        navIndex !== undefined &&
        document.querySelectorAll(
            ".nav"
        )[navIndex]
    ) {

        document
            .querySelectorAll(
                ".nav"
            )[navIndex]
            .classList.add(
                "active"
            );
    }


    document
        .querySelector(
            ".sidebar"
        )
        ?.classList.remove(
            "open"
        );


    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}


function showDashboard() {

    showSection(
        "dashboardSection",
        "Dashboard"
    );

    updateDashboard();
}


function showStudents() {

    showSection(
        "studentsSection",
        "Students"
    );

    loadStudents();
}


function showAttendance() {

    showSection(
        "attendanceSection",
        "Attendance"
    );

    setDefaultDates();

    loadAttendance();
}


function showReports() {

    showSection(
        "reportsSection",
        "Reports"
    );

    setDefaultDates();

    loadReport();
}


function showSettings() {

    window.location.href =
        "/settings";
}


function toggleSidebar() {

    const sidebar =
        $("sidebar");


    if (sidebar) {

        sidebar.classList.toggle(
            "open"
        );
    }
}


/* =========================================================
   DATE FILTERS
========================================================= */

function getToday() {

    const now =
        new Date();


    const year =
        now.getFullYear();


    const month =
        String(
            now.getMonth() + 1
        ).padStart(
            2,
            "0"
        );


    const day =
        String(
            now.getDate()
        ).padStart(
            2,
            "0"
        );


    return `${year}-${month}-${day}`;
}


/* =========================================================
   SET DEFAULT DATES
========================================================= */

function setDefaultDates() {

    const today =
        getToday();


    const attendanceDate =
        $("attendanceDate");


    const reportDate =
        $("reportDate");


    if (
        attendanceDate &&
        !attendanceDate.value
    ) {

        attendanceDate.value =
            today;
    }


    if (
        reportDate &&
        !reportDate.value
    ) {

        reportDate.value =
            today;
    }


    renderPeriodSelectors();
}


/* =========================================================
   OLD fillHours REPLACED
========================================================= */

function fillHours(id) {

    const select =
        $(id);


    if (!select) {
        return;
    }


    renderPeriodSelectors();
}


/* =========================================================
   START ATTENDANCE
========================================================= */

async function startAttendance() {

    try {

        const period =
            getSelectedPeriod();


        if (
            !Number.isInteger(period) ||
            period < 1 ||
            period > TOTAL_PERIODS
        ) {

            alert(
                "Please select a valid attendance period."
            );

            return;
        }


        saveSelectedPeriod(
            period
        );


        /*
         * IMPORTANT:
         * Send ONLY selected PERIOD NUMBER.
         *
         * Backend decides the duration from
         * Settings database.
         */

        const data =
            await apiFetch(
                "/api/start",
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify({
                            period:
                                period
                        })
                }
            );


        if (!data.success) {

            alert(
                data.message ||
                "Unable to start attendance."
            );

            return;
        }


        const periodSelect =
            $("dashboardPeriodSelect");


        if (periodSelect) {

            periodSelect.disabled =
                true;


            periodSelect
                .closest(
                    ".period-select-box"
                )
                ?.classList.add(
                    "period-locked"
                );
        }


        alert(
            data.message ||
            `Attendance started for ${
                getPeriodName(period)
            }.`
        );


        /*
         * Immediately request fresh
         * server timer after starting.
         */

        await updateDashboard();

        await loadAttendance();


    } catch (error) {

        console.error(
            "Start attendance error:",
            error
        );


        alert(
            error.message ||
            "Unable to start attendance session."
        );
    }
}


/* =========================================================
   STOP ATTENDANCE
========================================================= */

async function stopAttendance() {

    try {

        const data =
            await apiFetch(
                "/api/stop",
                {
                    method: "POST"
                }
            );


        alert(
            data.message ||
            "Attendance session stopped."
        );


        const periodSelect =
            $("dashboardPeriodSelect");


        if (periodSelect) {

            periodSelect.disabled =
                false;


            periodSelect
                .closest(
                    ".period-select-box"
                )
                ?.classList.remove(
                    "period-locked"
                );
        }


        await updateDashboard();

        await loadAttendance();

        await loadReport();


    } catch (error) {

        console.error(
            "Stop attendance error:",
            error
        );


        alert(
            error.message ||
            "Unable to stop attendance session."
        );
    }
}


/* =========================================================
   CAMERA STATUS
========================================================= */

function updateCameraFromStatus(status) {

    const running =
        Boolean(
            status?.running
        );


    const camera =
        $("camera");


    const placeholder =
        $("cameraPlaceholder");


    if (camera) {

        camera.style.display =
            running
                ? "block"
                : "none";


        if (running) {

            if (
                !camera.src.includes(
                    "/video_feed"
                )
            ) {

                camera.src =
                    `/video_feed?ts=${Date.now()}`;
            }

        } else {

            camera.removeAttribute(
                "src"
            );
        }
    }


    if (placeholder) {

        placeholder.style.display =
            running
                ? "none"
                : "flex";
    }


    setText(
        "recognitionStatus",
        running
            ? "Recognition: Active"
            : "Recognition: Idle"
    );


    const cameraStatus =
        $("cameraStatus");


    if (cameraStatus) {

        cameraStatus.innerHTML =
            `<i></i> ${
                running
                    ? "Live"
                    : "Offline"
            }`;


        cameraStatus.classList.toggle(
            "offline",
            !running
        );
    }


    const livePill =
        $("dashboardLivePill");


    if (livePill) {

        livePill.innerHTML =
            `<i></i> ${
                running
                    ? "Attendance Live"
                    : "System Online"
            }`;
    }


    setText(
        "cameraServiceText",
        running
            ? "Live camera connected"
            : "Waiting for session"
    );


    setText(
        "cameraServiceState",
        running
            ? "Active"
            : "Idle"
    );


    const serviceState =
        $("cameraServiceState");


    if (serviceState) {

        serviceState.className =
            running
                ? "good"
                : "muted";
    }


    cameraState =
        running;
}


/* =========================================================
   UPDATE CAMERA
========================================================= */

async function updateCamera() {

    try {

        const status =
            await apiFetch(
                "/api/status"
            );


        updateCameraFromStatus(
            status
        );


        return status;


    } catch (error) {

        console.error(
            "Camera status error:",
            error
        );


        return null;
    }
}


/* =========================================================
   DASHBOARD
   SERVER-SYNCED TIMER
========================================================= */

async function updateDashboard() {

    if (
        statusRequestRunning
    ) {

        return;
    }


    statusRequestRunning =
        true;


    try {

        /* =================================================
           MASTER STUDENT LIST
        ================================================= */

        let students = [];


        try {

            const studentResponse =
                await apiFetch(
                    "/api/students"
                );


            students =
                Array.isArray(
                    studentResponse.students
                )
                    ? studentResponse.students
                    : [];


            studentsData =
                students;


        } catch (studentError) {

            console.error(
                "Dashboard student load error:",
                studentError
            );


            students =
                Array.isArray(
                    studentsData
                )
                    ? studentsData
                    : [];
        }


        /* =================================================
           STUDENT COUNT
        ================================================= */

        const uniqueStudentIds =
            new Set(
                students
                    .map(
                        student =>
                            String(
                                student.student_id ??
                                ""
                            ).trim()
                    )
                    .filter(Boolean)
            );


        const total =
            uniqueStudentIds.size;


        /* =================================================
           LIVE SERVER STATUS
        ================================================= */

        const status =
            await apiFetch(
                "/api/status"
            );

/* =================================================
   CURRENT PERIOD SYNC
   IMPORTANT:
   Server period should update the dropdown ONLY
   while an attendance session is actually running.
   Otherwise keep the user's selected period.
================================================= */

if (status.running) {

    const serverPeriod =
        Number(
            status.current_period
        );

    if (
        Number.isInteger(serverPeriod) &&
        serverPeriod >= 1 &&
        serverPeriod <= TOTAL_PERIODS
    ) {

        selectedPeriod =
            serverPeriod;

        saveSelectedPeriod(
            serverPeriod
        );

        const periodSelect =
            $("dashboardPeriodSelect");

        if (periodSelect) {

            periodSelect.value =
                String(serverPeriod);
        }
    }

} else {

    /*
     * Session is stopped.
     * Do NOT reset dropdown to Period 1.
     * Keep the period selected by the user.
     */

    const periodSelect =
        $("dashboardPeriodSelect");

    if (periodSelect) {

        periodSelect.value =
            String(selectedPeriod);
    }
}


        /* =================================================
           PRESENT / ABSENT
        ================================================= */

        const present =
            Math.max(
                0,
                Number(
                    status.present ?? 0
                )
            );


        const absent =
            Math.max(
                0,
                Number(
                    status.absent ?? 0
                )
            );


        const safePresent =
            Math.min(
                present,
                total
            );


        const safeAbsent =
            Math.min(
                absent,
                Math.max(
                    0,
                    total - safePresent
                )
            );


        /* =================================================
           SERVER TIMER
           
           IMPORTANT:
           Timer NEVER uses local settings.

           Backend values:
             remaining_seconds
             period_duration
             period_duration_minutes

           are the source of truth.
        ================================================= */

        let remaining =
            Number(
                status.remaining_seconds
            );


        let periodDuration =
            Number(
                status.period_duration
            );


        if (
            !Number.isFinite(
                remaining
            )
        ) {

            remaining = 0;
        }


        if (
            !Number.isFinite(
                periodDuration
            )
        ) {

            periodDuration = 0;
        }


        remaining =
            Math.max(
                0,
                Math.floor(
                    remaining
                )
            );


        periodDuration =
            Math.max(
                0,
                Math.floor(
                    periodDuration
                )
            );


        /* =================================================
           TIMER DISPLAY
        ================================================= */

        const minutes =
            String(
                Math.floor(
                    remaining / 60
                )
            ).padStart(
                2,
                "0"
            );


        const seconds =
            String(
                remaining % 60
            ).padStart(
                2,
                "0"
            );


        setText(
            "sessionTime",
            `${minutes}:${seconds}`
        );


        /* =================================================
           SESSION STATUS
        ================================================= */

        setText(
            "sessionStatus",
            status.running
                ? `Session running • ${
                    getPeriodName(
                        status.current_period ||
                        selectedPeriod
                    )
                }`
                : "Session stopped"
        );


        /* =================================================
           OPTIONAL DURATION DISPLAY
        ================================================= */

        const durationMinutes =
            Math.floor(
                periodDuration / 60
            );


        setText(
            "periodDuration",
            durationMinutes > 0
                ? `${durationMinutes} min`
                : ""
        );


        setText(
            "currentPeriod",
            status.current_period
                ? getPeriodName(
                    status.current_period
                )
                : getPeriodName(
                    selectedPeriod
                )
        );


        /* =================================================
           DASHBOARD COUNTERS
        ================================================= */

        setText(
            "totalStudents",
            total
        );


        setText(
            "presentStudents",
            safePresent
        );


        setText(
            "absentStudents",
            safeAbsent
        );


        /* =================================================
           ATTENDANCE %
        ================================================= */

        const percentage =
            total > 0
                ? Math.round(
                    (
                        safePresent /
                        total
                    ) * 100
                )
                : 0;


        setText(
            "attendancePercent",
            `${percentage}%`
        );


        setText(
            "overviewPresent",
            safePresent
        );


        setText(
            "overviewAbsent",
            safeAbsent
        );


        setText(
            "overviewTotal",
            total
        );


        setRing(
            percentage
        );


        /* =================================================
           CAMERA
        ================================================= */

        updateCameraFromStatus(
            status
        );


        /* =================================================
           TIMER DEBUG
        ================================================= */

        console.log(
            "[TIMER SYNC]",
            {
                running:
                    status.running,

                period:
                    status.current_period,

                duration_seconds:
                    periodDuration,

                duration_minutes:
                    status.period_duration_minutes,

                remaining_seconds:
                    remaining,

                remaining_display:
                    `${minutes}:${seconds}`
            }
        );


    } catch (error) {

        console.error(
            "Dashboard update error:",
            error
        );


    } finally {

        statusRequestRunning =
            false;
    }
}


/* =========================================================
   ATTENDANCE RING
========================================================= */

function setRing(percent) {

    const ring =
        $("attendanceRing");


    if (!ring) {
        return;
    }


    const safePercent =
        Math.min(
            100,
            Math.max(
                0,
                Number(percent) || 0
            )
        );


    const degrees =
        safePercent * 3.6;


    ring.style.background =
        `conic-gradient(
            #2563eb 0deg ${degrees}deg,
            #edf2f7 ${degrees}deg 360deg
        )`;
}


/* =========================================================
   STUDENTS
========================================================= */

async function loadStudents() {

    try {

        const data =
            await apiFetch(
                "/api/students"
            );


        studentsData =
            Array.isArray(
                data.students
            )
                ? data.students
                : [];


        renderStudents(
            studentsData
        );


        updateStudentStats();


    } catch (error) {

        console.error(
            "Load students error:",
            error
        );


        studentsData = [];


        renderStudents([]);


        alert(
            error.message ||
            "Unable to load students."
        );
    }
}


/* =========================================================
   RENDER STUDENTS
========================================================= */

function renderStudents(list) {

    const resultCount =
        $("studentResultCount");


    const tableBody =
        $("studentTableBody");


    if (resultCount) {

        resultCount.textContent =
            `${list.length} student${
                list.length === 1
                    ? ""
                    : "s"
            }`;
    }


    if (!tableBody) {
        return;
    }


    tableBody.innerHTML =
        list.map(
            student => {

                const studentId =
                    escapeHTML(
                        student.student_id
                    );


                return `
                    <tr>

                        <td>
                            <b>
                                ${studentId}
                            </b>
                        </td>

                        <td>
                            <b>
                                ${escapeHTML(
                                    student.name
                                )}
                            </b>
                        </td>

                        <td>
                            ${escapeHTML(
                                student.department
                            )}
                        </td>

                        <td>
                            ${escapeHTML(
                                student.year
                            )}
                        </td>

                        <td>
                            ${escapeHTML(
                                student.section
                            )}
                        </td>

                        <td>

                            <span
                                class="badge ${
                                    student.face_registered
                                        ? "ok"
                                        : "bad"
                                }"
                            >

                                ${
                                    student.face_registered
                                        ? "Registered"
                                        : "Missing"
                                }

                            </span>

                        </td>

                        <td>

                            <button
                                class="delete"
                                onclick="deleteStudentById('${encodeURIComponent(
                                    String(
                                        student.student_id ??
                                        ""
                                    )
                                )}')"
                            >
                                Delete
                            </button>

                        </td>

                    </tr>
                `;
            }
        ).join("") || `

            <tr>

                <td
                    colspan="7"
                    class="empty"
                >
                    No students found
                </td>

            </tr>

        `;
}


/* =========================================================
   STUDENT STATS
========================================================= */

function updateStudentStats() {

    setText(
        "studentTotal",
        studentsData.length
    );


    setText(
        "faceRegistered",
        studentsData.filter(
            student =>
                Boolean(
                    student.face_registered
                )
        ).length
    );


    setText(
        "departmentCount",
        new Set(
            studentsData
                .map(
                    student =>
                        student.department
                )
                .filter(Boolean)
        ).size
    );
}


/* =========================================================
   REPORT SEARCH
   EXACT STUDENT ID MATCH
========================================================= */

function setReportSearchStatus(message, type = "") {

    const status =
        document.getElementById("reportSearchStatus");

    if (!status) {
        return;
    }

    status.textContent = message || "";

    status.className = "search-status";

    if (type) {
        status.classList.add(type);
    }
}


/* =========================================================
   SEARCH STUDENT ID
   EXACT MATCH ONLY
========================================================= */

function searchReportStudent() {

    const input =
        document.getElementById("reportStudentSearch");

    if (!input) {
        return;
    }

    const searchId =
        String(input.value || "").trim();

    /* -----------------------------------------------------
       EMPTY SEARCH
       Show complete generated report
    ----------------------------------------------------- */

    if (searchId === "") {

        renderReportTable(reportData);

        setReportSearchStatus("", "");

        return;
    }


    /* -----------------------------------------------------
       EXACT STUDENT ID MATCH
       
       35  -> 35     YES
       37  -> 35     NO
       135 -> 35     NO
       350 -> 35     NO
       35A -> 35     NO
    ----------------------------------------------------- */

    const filteredData =
        reportData.filter(function (row) {

            if (!row) {
                return false;
            }

            /*
             * IMPORTANT:
             * Only student_id is checked.
             */

            const studentId =
                String(
                    row.student_id ?? ""
                ).trim();

            return studentId === searchId;

        });


    /* -----------------------------------------------------
       STUDENT FOUND
    ----------------------------------------------------- */

    if (filteredData.length > 0) {

        renderReportTable(
            filteredData
        );

        setReportSearchStatus(
            `✓ Student ID ${searchId} found`,
            "found"
        );

        return;
    }


    /* -----------------------------------------------------
       STUDENT NOT FOUND
    ----------------------------------------------------- */

    const tbody =
        document.getElementById(
            "reportTableBody"
        );

    if (!tbody) {
        return;
    }


    const safeId =
        escapeReportHTML(
            searchId
        );


    tbody.innerHTML = `
        <tr>

            <td
                colspan="8"
                class="report-not-found"
            >

                <div class="report-not-found-icon">
                    !
                </div>

                <div class="report-not-found-title">
                    Student ID Not Found
                </div>

                <div class="report-not-found-text">
                    No attendance record found for
                    Student ID
                    <strong>"${safeId}"</strong>
                </div>

            </td>

        </tr>
    `;


    setReportSearchStatus(
        `✕ Student ID ${searchId} not found`,
        "not-found"
    );
}


/* =========================================================
   LOAD REPORT
   Generate button
========================================================= */

async function loadReport() {

    setDefaultDates();


    const date =
        getValue("reportDate");


    if (!date) {

        reportData = [];

        renderReportTable([]);

        setReportSearchStatus(
            "Please select a date",
            "not-found"
        );

        return;
    }


    try {

        const params =
            new URLSearchParams();


        params.set(
            "date",
            date
        );


        const periodElement =
            document.getElementById(
                "reportHour"
            );


        if (
            periodElement &&
            periodElement.value !== ""
        ) {

            params.set(
                "hour",
                periodElement.value
            );
        }


        /* -------------------------------------------------
           REQUEST REPORT
        ------------------------------------------------- */

        const data =
            await apiFetch(
                `/api/report?${params.toString()}`
            );


        /* -------------------------------------------------
           SAVE COMPLETE REPORT
           
           This remains the MASTER DATA.
        ------------------------------------------------- */

        reportData =
            Array.isArray(data.rows)
                ? data.rows
                : [];


        const summary =
            data.summary || {};


        /* -------------------------------------------------
           KPI
        ------------------------------------------------- */

        setText(
            "reportTotal",
            summary.total ?? 0
        );


        setText(
            "reportPresent",
            summary.present ?? 0
        );


        setText(
            "reportAbsent",
            summary.absent ?? 0
        );


        setText(
            "reportRate",
            `${summary.percentage ?? 0}%`
        );


        /* -------------------------------------------------
           HEADING
        ------------------------------------------------- */

        const reportDate =
            summary.date || date;


        let heading =
            `Attendance Report — ${reportDate}`;


        if (
            summary.hour !== null &&
            summary.hour !== undefined &&
            summary.hour !== ""
        ) {

            heading +=
                ` — ${getPeriodName(
                    summary.hour
                )}`;
        }


        setText(
            "reportHeading",
            heading
        );


        /* -------------------------------------------------
           SHOW COMPLETE REPORT FIRST
        ------------------------------------------------- */

        renderReportTable(
            reportData
        );


        /* -------------------------------------------------
           APPLY STUDENT SEARCH AFTER GENERATE
        ------------------------------------------------- */

        const searchInput =
            document.getElementById(
                "reportStudentSearch"
            );


        if (
            searchInput &&
            String(
                searchInput.value || ""
            ).trim() !== ""
        ) {

            searchReportStudent();

        } else {

            setReportSearchStatus(
                "",
                ""
            );
        }


    } catch (error) {

        console.error(
            "Report load error:",
            error
        );


        reportData = [];


        renderReportTable([]);


        setReportSearchStatus(
            "Unable to load report",
            "not-found"
        );
    }
}


/* =========================================================
   REPORT TABLE
   IMPORTANT:
   Uses the data passed to it.
========================================================= */

function renderReportTable(
    data = reportData
) {

    const tbody =
        document.getElementById(
            "reportTableBody"
        );


    if (!tbody) {

        console.error(
            "reportTableBody element not found"
        );

        return;
    }


    /* -----------------------------------------------------
       NO DATA
    ----------------------------------------------------- */

    if (
        !Array.isArray(data) ||
        data.length === 0
    ) {

        tbody.innerHTML = `
            <tr>

                <td
                    colspan="8"
                    class="report-empty"
                >
                    No attendance records found.
                </td>

            </tr>
        `;

        return;
    }


    /* -----------------------------------------------------
       RENDER ONLY PASSED DATA
    ----------------------------------------------------- */

    tbody.innerHTML =
        data.map(function (row) {

            const status =
                String(
                    row.status ?? ""
                );


            const statusClass =
                status.toLowerCase() === "present"
                    ? "ok"
                    : status.toLowerCase() === "absent"
                        ? "bad"
                        : "wait";


            const periodName =
                row.period_name ||
                (
                    row.hour !== null &&
                    row.hour !== undefined
                )
                    ? (
                        row.period_name ||
                        getPeriodName(row.hour)
                    )
                    : "--";


            return `
                <tr>

                    <td>
                        <b>
                            ${escapeReportHTML(
                                row.student_id
                            )}
                        </b>
                    </td>

                    <td>
                        <b>
                            ${escapeReportHTML(
                                row.name
                            )}
                        </b>
                    </td>

                    <td>
                        ${escapeReportHTML(
                            row.department
                        )}
                    </td>

                    <td>
                        ${escapeReportHTML(
                            row.year
                        )}
                    </td>

                    <td>
                        ${escapeReportHTML(
                            row.section
                        )}
                    </td>

                    <td>

                        <span
                            class="badge ${statusClass}"
                        >
                            ${escapeReportHTML(
                                status
                            )}
                        </span>

                    </td>

                    <td>
                        ${escapeReportHTML(
                            row.time
                        )}
                    </td>

                    <td>
                        ${escapeReportHTML(
                            periodName
                        )}
                    </td>

                </tr>
            `;

        }).join("");
}


/* =========================================================
   REPORT HTML ESCAPE
========================================================= */

function escapeReportHTML(value) {

    if (
        value === null ||
        value === undefined
    ) {
        return "";
    }


    return String(value)
        .replace(
            /&/g,
            "&amp;"
        )
        .replace(
            /</g,
            "&lt;"
        )
        .replace(
            />/g,
            "&gt;"
        )
        .replace(
            /"/g,
            "&quot;"
        )
        .replace(
            /'/g,
            "&#039;"
        );
}

/* =========================================================
   DELETE STUDENT
========================================================= */

async function deleteStudentById(
    encodedId
) {

    const id =
        decodeURIComponent(
            encodedId
        );


    if (!id) {

        alert(
            "Invalid student ID."
        );

        return;
    }


    await deleteStudent(
        id
    );
}


async function deleteStudent(id) {

    if (
        !confirm(
            "Delete this student and attendance history?"
        )
    ) {

        return;
    }


    try {

        const data =
            await apiFetch(
                `/api/students/${encodeURIComponent(
                    id
                )}`,
                {
                    method:
                        "DELETE"
                }
            );


        alert(
            data.message ||
            "Student deleted successfully."
        );


        await loadStudents();

        await updateDashboard();


    } catch (error) {

        console.error(
            "Delete student error:",
            error
        );


        alert(
            error.message ||
            "Delete failed."
        );
    }
}


/* =========================================================
   ADD STUDENT MODAL
========================================================= */

function openAddStudent() {

    const modal =
        $("studentModal");


    if (!modal) {
        return;
    }


    modal.classList.add(
        "show"
    );


    resetCapture();
}


function closeAddStudent() {

    stopCapture();


    const modal =
        $("studentModal");


    if (modal) {

        modal.classList.remove(
            "show"
        );
    }
}


/* =========================================================
   RESET CAPTURE
========================================================= */

function resetCapture() {

    stopCapture();


    capturedBlobs = [];


    setText(
        "captureProgress",
        `0 / ${TOTAL_CAPTURE_FRAMES}`
    );


    const progressBar =
        $("captureProgressBar");


    if (progressBar) {

        progressBar.style.width =
            "0%";
    }


    setText(
        "captureInstruction",
        "Camera not started"
    );


    setDisabled(
        "saveStudentBtn",
        true
    );


    setDisabled(
        "captureBtn",
        false
    );
}


/* =========================================================
   CAMERA CAPTURE
========================================================= */

async function startFaceCapture() {

    const fields = [

        "studentId",

        "studentName",

        "studentDepartment",

        "studentYear",

        "studentSection"

    ];


    const missing =
        fields.some(
            id =>
                !getValue(id)
        );


    if (missing) {

        alert(
            "Please fill all student details first."
        );

        return;
    }


    if (
        !navigator.mediaDevices ||
        !navigator.mediaDevices.getUserMedia
    ) {

        alert(
            "Webcam is not available in this browser."
        );

        return;
    }


    if (captureRunning) {
        return;
    }


    try {

        capturedBlobs = [];


        setText(
            "captureProgress",
            `0 / ${TOTAL_CAPTURE_FRAMES}`
        );


        const progressBar =
            $("captureProgressBar");


        if (progressBar) {

            progressBar.style.width =
                "0%";
        }


        captureStream =
            await navigator.mediaDevices.getUserMedia(
                {
                    video: {

                        width: {
                            ideal: 1280
                        },

                        height: {
                            ideal: 720
                        },

                        facingMode:
                            "user"
                    },

                    audio: false
                }
            );


        const video =
            $("captureVideo");


        if (!video) {

            throw new Error(
                "Capture video element not found."
            );
        }


        video.srcObject =
            captureStream;


        captureRunning =
            true;


        setDisabled(
            "captureBtn",
            true
        );


        setDisabled(
            "saveStudentBtn",
            true
        );


        await waitForVideo(
            video
        );


        await captureStages();


    } catch (error) {

        console.error(
            "Camera capture error:",
            error
        );


        alert(
            error.message ||
            "Camera access failed. Please allow webcam permission."
        );


        stopCapture();
    }
}


/* =========================================================
   WAIT FOR VIDEO
========================================================= */

function waitForVideo(video) {

    return new Promise(
        (
            resolve,
            reject
        ) => {

            if (
                video.readyState >= 2 &&
                video.videoWidth > 0
            ) {

                resolve();

                return;
            }


            const timeout =
                setTimeout(
                    () => {

                        cleanup();


                        reject(
                            new Error(
                                "Camera video could not be started."
                            )
                        );

                    },
                    10000
                );


            function ready() {

                if (
                    video.videoWidth > 0 &&
                    video.videoHeight > 0
                ) {

                    cleanup();

                    resolve();
                }
            }


            function cleanup() {

                clearTimeout(
                    timeout
                );


                video.removeEventListener(
                    "loadedmetadata",
                    ready
                );


                video.removeEventListener(
                    "canplay",
                    ready
                );
            }


            video.addEventListener(
                "loadedmetadata",
                ready
            );


            video.addEventListener(
                "canplay",
                ready
            );
        }
    );
}


/* =========================================================
   SLEEP
========================================================= */

const sleep =
    ms =>
        new Promise(
            resolve =>
                setTimeout(
                    resolve,
                    ms
                )
        );


/* =========================================================
   CAPTURE STAGES
========================================================= */

async function captureStages() {

    const canvas =
        $("captureCanvas");


    const video =
        $("captureVideo");


    if (
        !canvas ||
        !video
    ) {

        throw new Error(
            "Capture elements are missing from HTML."
        );
    }


    const context =
        canvas.getContext(
            "2d"
        );


    if (!context) {

        throw new Error(
            "Canvas is not supported."
        );
    }


    for (
        const [
            instruction,
            count
        ]
        of stages
    ) {

        if (!captureRunning) {
            return;
        }


        setText(
            "captureInstruction",
            instruction
        );


        await sleep(
            1200
        );


        for (
            let i = 0;
            i < count;
            i++
        ) {

            if (!captureRunning) {
                return;
            }


            if (
                video.videoWidth <= 0 ||
                video.videoHeight <= 0
            ) {

                await sleep(
                    200
                );

                continue;
            }


            canvas.width =
                video.videoWidth;


            canvas.height =
                video.videoHeight;


            context.drawImage(
                video,
                0,
                0,
                canvas.width,
                canvas.height
            );


            const blob =
                await new Promise(
                    resolve => {

                        canvas.toBlob(
                            resolve,
                            "image/jpeg",
                            0.92
                        );

                    }
                );


            if (blob) {

                capturedBlobs.push(
                    blob
                );


                const progress =
                    Math.min(
                        100,
                        Math.round(
                            (
                                capturedBlobs.length /
                                TOTAL_CAPTURE_FRAMES
                            ) * 100
                        )
                    );


                setText(
                    "captureProgress",
                    `${capturedBlobs.length} / ${TOTAL_CAPTURE_FRAMES}`
                );


                const progressBar =
                    $("captureProgressBar");


                if (progressBar) {

                    progressBar.style.width =
                        `${progress}%`;
                }
            }


            await sleep(
                350
            );
        }
    }


    if (
        capturedBlobs.length >=
        TOTAL_CAPTURE_FRAMES
    ) {

        setText(
            "captureInstruction",
            "Capture complete ✓"
        );


        setDisabled(
            "saveStudentBtn",
            false
        );

    } else {

        setText(
            "captureInstruction",
            "Capture incomplete"
        );
    }


    stopCaptureStreamOnly();
}


/* =========================================================
   STOP CAMERA ONLY
========================================================= */

function stopCaptureStreamOnly() {

    if (captureStream) {

        captureStream
            .getTracks()
            .forEach(
                track => {

                    try {

                        track.stop();

                    } catch {}
                }
            );


        captureStream =
            null;
    }


    const video =
        $("captureVideo");


    if (video) {

        video.pause();

        video.srcObject =
            null;
    }


    captureRunning =
        false;
}


/* =========================================================
   STOP CAPTURE
========================================================= */

function stopCapture() {

    captureRunning =
        false;


    stopCaptureStreamOnly();
}


/* =========================================================
   SAVE STUDENT
========================================================= */

async function saveStudent() {

    if (
        capturedBlobs.length <
        TOTAL_CAPTURE_FRAMES
    ) {

        alert(
            `Please complete all ${
                TOTAL_CAPTURE_FRAMES
            } face frames.`
        );

        return;
    }


    const studentId =
        getValue(
            "studentId"
        );


    const name =
        getValue(
            "studentName"
        );


    const department =
        getValue(
            "studentDepartment"
        );


    const year =
        getValue(
            "studentYear"
        );


    const section =
        getValue(
            "studentSection"
        );


    if (
        !studentId ||
        !name ||
        !department ||
        !year ||
        !section
    ) {

        alert(
            "Please fill all student details."
        );

        return;
    }


    const formData =
        new FormData();


    formData.append(
        "student_id",
        studentId
    );


    formData.append(
        "name",
        name
    );


    formData.append(
        "department",
        department
    );


    formData.append(
        "year",
        year
    );


    formData.append(
        "section",
        section
    );


    capturedBlobs.forEach(
        (
            blob,
            index
        ) => {

            formData.append(
                "faces[]",
                blob,
                `face_${
                    String(
                        index + 1
                    ).padStart(
                        2,
                        "0"
                    )
                }.jpg`
            );
        }
    );


    setDisabled(
        "saveStudentBtn",
        true
    );


    try {

        const data =
            await apiFetch(
                "/api/students",
                {
                    method:
                        "POST",

                    body:
                        formData
                }
            );


        alert(
            data.message ||
            "Student registered successfully."
        );


        if (data.success) {

            closeAddStudent();


            [
                "studentId",
                "studentName",
                "studentDepartment",
                "studentYear",
                "studentSection"
            ].forEach(
                id =>
                    setValue(
                        id,
                        ""
                    )
            );


            capturedBlobs =
                [];


            await loadStudents();

            await updateDashboard();


        } else {

            setDisabled(
                "saveStudentBtn",
                false
            );
        }


    } catch (error) {

        console.error(
            "Student registration error:",
            error
        );


        setDisabled(
            "saveStudentBtn",
            false
        );


        alert(
            error.message ||
            "Student registration failed."
        );
    }
}


/* =========================================================
   ATTENDANCE
========================================================= */

async function loadAttendance() {

    setDefaultDates();


    const date =
        getValue(
            "attendanceDate"
        );


    if (!date) {
        return;
    }


    try {

        const params =
            new URLSearchParams();


        params.set(
            "date",
            date
        );


        const period =
            $("attendanceHour")?.value;


        if (
            period !== undefined &&
            period !== ""
        ) {

            params.set(
                "hour",
                period
            );
        }


        const data =
            await apiFetch(
                `/api/attendance?${params.toString()}`
            );


        attendanceData =
            Array.isArray(
                data.rows
            )
                ? data.rows
                : [];


        const summary =
            data.summary || {};


        setText(
            "attTotal",
            summary.total ?? 0
        );


        setText(
            "attPresent",
            summary.present ?? 0
        );


        setText(
            "attAbsent",
            summary.absent ?? 0
        );


        setText(
            "attRate",
            `${summary.percentage ?? 0}%`
        );


        renderAttendanceTable();


    } catch (error) {

        console.error(
            "Attendance load error:",
            error
        );


        attendanceData = [];


        renderAttendanceTable();
    }
}


/* =========================================================
   ATTENDANCE TABLE
========================================================= */

function renderAttendanceTable() {

    const tbody =
        $("attendanceTableBody");


    if (!tbody) {
        return;
    }


    tbody.innerHTML =
        attendanceData.map(
            row => {

                const status =
                    String(
                        row.status ?? ""
                    );


                const statusClass =
                    status === "Present"
                        ? "ok"
                        : status === "Absent"
                            ? "bad"
                            : "wait";


                const periodName =
                    row.period_name ||
                    (
                        row.hour !== null &&
                        row.hour !== undefined
                            ? getPeriodName(
                                row.hour
                            )
                            : "--"
                    );


                return `
                    <tr>

                        <td>
                            <b>
                                ${escapeHTML(
                                    row.student_id
                                )}
                            </b>
                        </td>

                        <td>
                            <b>
                                ${escapeHTML(
                                    row.name
                                )}
                            </b>
                        </td>

                        <td>
                            ${escapeHTML(
                                row.department
                            )}
                        </td>

                        <td>
                            ${escapeHTML(
                                row.year
                            )}
                        </td>

                        <td>
                            ${escapeHTML(
                                row.section
                            )}
                        </td>

                        <td>
                            <span class="badge ${statusClass}">
                                ${escapeHTML(
                                    status
                                )}
                            </span>
                        </td>

                        <td>
                            ${escapeHTML(
                                row.time
                            )}
                        </td>

                        <td>
                            ${escapeHTML(
                                periodName
                            )}
                        </td>

                    </tr>
                `;
            }
        ).join("") || `

            <tr>

                <td
                    colspan="8"
                    class="empty"
                >
                    No attendance records
                </td>

            </tr>

        `;
}


/* =========================================================
   REPORT
========================================================= */

async function loadReport() {

    setDefaultDates();


    const date =
        getValue(
            "reportDate"
        );


    if (!date) {
        return;
    }


    try {

        const params =
            new URLSearchParams();


        params.set(
            "date",
            date
        );


        const period =
            $("reportHour")?.value;


        if (
            period !== undefined &&
            period !== ""
        ) {

            params.set(
                "hour",
                period
            );
        }


        const data =
            await apiFetch(
                `/api/report?${params.toString()}`
            );


        reportData =
            Array.isArray(
                data.rows
            )
                ? data.rows
                : [];


        const summary =
            data.summary || {};


        setText(
            "reportTotal",
            summary.total ?? 0
        );


        setText(
            "reportPresent",
            summary.present ?? 0
        );


        setText(
            "reportAbsent",
            summary.absent ?? 0
        );


        setText(
            "reportRate",
            `${summary.percentage ?? 0}%`
        );


        const reportDate =
            summary.date ||
            date;


        let heading =
            `Attendance Report — ${reportDate}`;


        if (
            summary.hour !== null &&
            summary.hour !== undefined &&
            summary.hour !== ""
        ) {

            heading +=
                ` — ${getPeriodName(
                    summary.hour
                )}`;
        }


        setText(
            "reportHeading",
            heading
        );


        renderReportTable();


    } catch (error) {

        console.error(
            "Report load error:",
            error
        );


        reportData = [];


        renderReportTable();
    }
}


/* =========================================================
   REPORT TABLE
========================================================= */
/* =========================================================
   REPORT SEARCH
   EXACT STUDENT ID MATCH
========================================================= */

function setReportSearchStatus(message, type = "") {

    const status =
        document.getElementById("reportSearchStatus");

    if (!status) {
        return;
    }

    status.textContent =
        message || "";

    status.className =
        "search-status";

    if (type) {
        status.classList.add(type);
    }
}


/* =========================================================
   SEARCH STUDENT ID
   EXACT MATCH ONLY
========================================================= */

function searchReportStudent() {

    const input =
        document.getElementById(
            "reportStudentSearch"
        );

    if (!input) {
        return;
    }


    const searchId =
        String(
            input.value || ""
        ).trim();


    /* -----------------------------------------------------
       EMPTY SEARCH
       SHOW COMPLETE REPORT
    ----------------------------------------------------- */

    if (searchId === "") {

        renderReportTable(
            reportData
        );

        setReportSearchStatus(
            "",
            ""
        );

        return;
    }


    /* -----------------------------------------------------
       EXACT STUDENT ID MATCH
       
       35  -> 35   YES
       37  -> 35   NO
       135 -> 35   NO
       350 -> 35   NO
       35A -> 35   NO
    ----------------------------------------------------- */

    const filteredData =
        reportData.filter(
            function (row) {

                if (!row) {
                    return false;
                }


                const studentId =
                    String(
                        row.student_id ?? ""
                    ).trim();


                /*
                 * EXACT MATCH
                 *
                 * This means:
                 *
                 * 35 === 35   -> true
                 * 35 === 37   -> false
                 * 35 === 135  -> false
                 * 35 === 350  -> false
                 */

                return studentId === searchId;
            }
        );


    /* -----------------------------------------------------
       STUDENT FOUND
    ----------------------------------------------------- */

    if (filteredData.length > 0) {

        renderReportTable(
            filteredData
        );


        setReportSearchStatus(
            `✓ Student ID ${searchId} found`,
            "found"
        );


        return;
    }


    /* -----------------------------------------------------
       STUDENT NOT FOUND
    ----------------------------------------------------- */

    const tbody =
        document.getElementById(
            "reportTableBody"
        );


    if (!tbody) {
        return;
    }


    const safeId =
        escapeReportHTML(
            searchId
        );


    tbody.innerHTML = `
        <tr>

            <td
                colspan="8"
                class="report-not-found"
            >

                <div class="report-not-found-icon">
                    !
                </div>

                <div class="report-not-found-title">
                    Student ID Not Found
                </div>

                <div class="report-not-found-text">
                    No attendance record found for
                    Student ID
                    <strong>"${safeId}"</strong>
                </div>

            </td>

        </tr>
    `;


    setReportSearchStatus(
        `✕ Student ID ${searchId} not found`,
        "not-found"
    );
}


/* =========================================================
   LOAD REPORT
   Generate button
========================================================= */

async function loadReport() {

    setDefaultDates();


    const date =
        getValue(
            "reportDate"
        );


    if (!date) {

        reportData = [];


        renderReportTable(
            []
        );


        setReportSearchStatus(
            "Please select a date",
            "not-found"
        );


        return;
    }


    try {

        const params =
            new URLSearchParams();


        params.set(
            "date",
            date
        );


        /* -------------------------------------------------
           SELECTED PERIOD
        ------------------------------------------------- */

        const periodElement =
            document.getElementById(
                "reportHour"
            );


        if (
            periodElement &&
            periodElement.value !== ""
        ) {

            params.set(
                "hour",
                periodElement.value
            );
        }


        /* -------------------------------------------------
           REQUEST REPORT
        ------------------------------------------------- */

        const data =
            await apiFetch(
                `/api/report?${params.toString()}`
            );


        /* -------------------------------------------------
           MASTER REPORT DATA
           
           IMPORTANT:
           Never overwrite this with filtered data.
        ------------------------------------------------- */

        reportData =
            Array.isArray(
                data.rows
            )
                ? data.rows
                : [];


        /* -------------------------------------------------
           SUMMARY
        ------------------------------------------------- */

        const summary =
            data.summary || {};


        setText(
            "reportTotal",
            summary.total ?? 0
        );


        setText(
            "reportPresent",
            summary.present ?? 0
        );


        setText(
            "reportAbsent",
            summary.absent ?? 0
        );


        setText(
            "reportRate",
            `${summary.percentage ?? 0}%`
        );


        /* -------------------------------------------------
           REPORT HEADING
        ------------------------------------------------- */

        const reportDate =
            summary.date ||
            date;


        let heading =
            `Attendance Report — ${reportDate}`;


        if (
            summary.hour !== null &&
            summary.hour !== undefined &&
            summary.hour !== ""
        ) {

            heading +=
                ` — ${getPeriodName(
                    summary.hour
                )}`;
        }


        setText(
            "reportHeading",
            heading
        );


        /* -------------------------------------------------
           FIRST SHOW COMPLETE REPORT
        ------------------------------------------------- */

        renderReportTable(
            reportData
        );


        /* -------------------------------------------------
           APPLY SEARCH IF USER HAS ENTERED STUDENT ID
           
           Because oninput is enabled, this also keeps
           the current search after Generate.
        ------------------------------------------------- */

        const searchInput =
            document.getElementById(
                "reportStudentSearch"
            );


        const searchValue =
            searchInput
                ? String(
                    searchInput.value || ""
                ).trim()
                : "";


        if (searchValue !== "") {

            searchReportStudent();

        } else {

            setReportSearchStatus(
                "",
                ""
            );
        }


    } catch (error) {

        console.error(
            "Report load error:",
            error
        );


        reportData = [];


        renderReportTable(
            []
        );


        setReportSearchStatus(
            "Unable to load report",
            "not-found"
        );
    }
}


/* =========================================================
   REPORT TABLE
   IMPORTANT:
   MUST ACCEPT "data"
========================================================= */

function renderReportTable(
    data = reportData
) {

    const tbody =
        $("reportTableBody");


    if (!tbody) {

        console.error(
            "reportTableBody element not found"
        );

        return;
    }


    /* -----------------------------------------------------
       NO DATA
    ----------------------------------------------------- */

    if (
        !Array.isArray(data) ||
        data.length === 0
    ) {

        tbody.innerHTML = `
            <tr>

                <td
                    colspan="8"
                    class="empty"
                >
                    No report data
                </td>

            </tr>
        `;

        return;
    }


    /* -----------------------------------------------------
       RENDER ONLY THE DATA PASSED TO THIS FUNCTION
       
       VERY IMPORTANT:
       
       data.map(...)
       
       NOT:
       
       reportData.map(...)
    ----------------------------------------------------- */

    tbody.innerHTML =
        data.map(
            function (row) {

                const status =
                    String(
                        row.status ?? ""
                    );


                const statusLower =
                    status.toLowerCase();


                const statusClass =
                    statusLower === "present"
                        ? "ok"
                        : statusLower === "absent"
                            ? "bad"
                            : "wait";


                /* -------------------------------------------------
                   PERIOD NAME
                   
                   Correct parentheses are important.
                ------------------------------------------------- */

                const periodName =
                    row.period_name ||
                    (
                        row.hour !== null &&
                        row.hour !== undefined
                            ? getPeriodName(
                                row.hour
                            )
                            : "--"
                    );


                return `
                    <tr>

                        <td>
                            <b>
                                ${escapeReportHTML(
                                    row.student_id
                                )}
                            </b>
                        </td>


                        <td>
                            <b>
                                ${escapeReportHTML(
                                    row.name
                                )}
                            </b>
                        </td>


                        <td>
                            ${escapeReportHTML(
                                row.department
                            )}
                        </td>


                        <td>
                            ${escapeReportHTML(
                                row.year
                            )}
                        </td>


                        <td>
                            ${escapeReportHTML(
                                row.section
                            )}
                        </td>


                        <td>

                            <span
                                class="badge ${statusClass}"
                            >
                                ${escapeReportHTML(
                                    status
                                )}
                            </span>

                        </td>


                        <td>
                            ${escapeReportHTML(
                                row.time
                            )}
                        </td>


                        <td>
                            ${escapeReportHTML(
                                periodName
                            )}
                        </td>

                    </tr>
                `;
            }
        ).join("");
}


/* =========================================================
   REPORT HTML ESCAPE
========================================================= */

function escapeReportHTML(value) {

    if (
        value === null ||
        value === undefined
    ) {

        return "";
    }


    return String(value)

        .replace(
            /&/g,
            "&amp;"
        )

        .replace(
            /</g,
            "&lt;"
        )

        .replace(
            />/g,
            "&gt;"
        )

        .replace(
            /"/g,
            "&quot;"
        )

        .replace(
            /'/g,
            "&#039;"
        );
}
/* =========================================================
   EXPORT CSV
========================================================= */

function exportReportCSV() {

    if (!reportData.length) {

        alert(
            "No report data available."
        );

        return;
    }


    const headers = [

        "Student ID",

        "Name",

        "Department",

        "Year",

        "Section",

        "Status",

        "Time",

        "Period"

    ];


    const rows = [

        headers,

        ...reportData.map(
            row => [

                row.student_id ?? "",

                row.name ?? "",

                row.department ?? "",

                row.year ?? "",

                row.section ?? "",

                row.status ?? "",

                row.time ?? "",

                row.period_name ||

                (
                    row.hour !== null &&
                    row.hour !== undefined
                        ? getPeriodName(
                            row.hour
                        )
                        : ""
                )

            ]
        )

    ];


    const csv =
        rows
            .map(
                row =>
                    row
                        .map(
                            value =>
                                `"${String(
                                    value ?? ""
                                ).replaceAll(
                                    '"',
                                    '""'
                                )}"`
                        )
                        .join(",")
            )
            .join("\r\n");


    const blob =
        new Blob(
            [
                "\uFEFF" +
                csv
            ],
            {
                type:
                    "text/csv;charset=utf-8;"
            }
        );


    const url =
        URL.createObjectURL(
            blob
        );


    const link =
        document.createElement(
            "a"
        );


    link.href =
        url;


    link.download =
        `attendance_report_${
            getValue(
                "reportDate"
            ) || "report"
        }.csv`;


    document.body.appendChild(
        link
    );


    link.click();

    link.remove();


    setTimeout(
        () =>
            URL.revokeObjectURL(
                url
            ),
        1000
    );
}


/* =========================================================
   PRINT REPORT
========================================================= */

function printReport() {

    const printArea =
        $("reportPrintArea");


    const heading =
        $("reportHeading");


    if (!printArea) {

        alert(
            "Report print area not found."
        );

        return;
    }


    const table =
        printArea.querySelector(
            "table"
        );


    if (!table) {

        alert(
            "No report table available."
        );

        return;
    }


    const printWindow =
        window.open(
            "",
            "_blank",
            "width=1100,height=800"
        );


    if (!printWindow) {

        alert(
            "Please allow popups to print the report."
        );

        return;
    }


    const title =
        escapeHTML(
            heading?.textContent ||
            "Attendance Report"
        );


    printWindow.document.write(`

        <!DOCTYPE html>

        <html>

        <head>

            <meta charset="UTF-8">

            <title>
                Attendance Report
            </title>

            <style>

                * {
                    box-sizing: border-box;
                }

                body {
                    font-family:
                        Arial,
                        Helvetica,
                        sans-serif;

                    padding: 28px;

                    color: #172033;
                }

                h2 {
                    margin:
                        0 0 6px;
                }

                p {
                    margin:
                        0 0 20px;

                    color: #667085;
                }

                table {
                    width: 100%;

                    border-collapse:
                        collapse;

                    margin-top: 20px;
                }

                th,
                td {
                    border:
                        1px solid #d9dee7;

                    padding:
                        9px;

                    text-align:
                        left;

                    font-size:
                        12px;
                }

                th {
                    background:
                        #f2f4f7;

                    font-weight:
                        700;
                }

                @media print {

                    body {
                        padding: 10px;
                    }

                    button {
                        display: none;
                    }
                }

            </style>

        </head>

        <body>

            <h2>
                ${title}
            </h2>

            <p>
                Smart Attendance System
            </p>

            ${table.outerHTML}

        </body>
        

        </html>

    `);


    printWindow.document.close();

    printWindow.focus();


    setTimeout(
        () => {

            printWindow.print();


            setTimeout(
                () =>
                    printWindow.close(),
                500
            );

        },
        300
    );
}


/* =========================================================
   LIVE CLOCK
========================================================= */

function updateClock() {

    const clock =
        $("liveClock");


    if (!clock) {
        return;
    }


    clock.textContent =
        new Date().toLocaleString(
            "en-IN",
            {
                dateStyle:
                    "medium",

                timeStyle:
                    "medium"
            }
        );
}


/* =========================================================
   AUTO REFRESH
   1 SECOND SERVER SYNC
========================================================= */

function startAutoRefresh() {

    if (dashboardTimer) {

        clearInterval(
            dashboardTimer
        );
    }


    dashboardTimer =
        setInterval(
            () => {

                updateClock();

                updateDashboard();

            },
            1000
        );
}


/* =========================================================
   MODAL ESC KEY
========================================================= */

function setupKeyboardEvents() {

    document.addEventListener(
        "keydown",
        event => {

            if (
                event.key === "Escape" &&
                $("studentModal")
                    ?.classList.contains(
                        "show"
                    )
            ) {

                closeAddStudent();
            }

        }
    );
}


/* =========================================================
   MODAL OUTSIDE CLICK
========================================================= */

function setupModalEvents() {

    const modal =
        $("studentModal");


    if (!modal) {
        return;
    }


    modal.addEventListener(
        "click",
        event => {

            if (
                event.target === modal
            ) {

                closeAddStudent();
            }

        }
    );
}


/* =========================================================
   PAGE INITIALIZATION
========================================================= */

async function initializeApp() {

    updateClock();


    setupKeyboardEvents();


    setupModalEvents();


    setupPeriodSelector();


    /*
     * Load Settings periods first.
     */

    await loadPeriods();


    setDefaultDates();


    /*
     * Load project data.
     */

    await Promise.allSettled([

        loadStudents(),

        loadAttendance(),

        loadReport(),

        updateDashboard()

    ]);


    /*
     * Start live server synchronization.
     */

    startAutoRefresh();
}


/* =========================================================
   DOM READY
========================================================= */

document.addEventListener(
    "DOMContentLoaded",
    initializeApp
);


/* =========================================================
   PAGE EXIT CLEANUP
========================================================= */

window.addEventListener(
    "beforeunload",
    () => {

        if (dashboardTimer) {

            clearInterval(
                dashboardTimer
            );
        }


        stopCapture();
    }
);
async function clearAttendanceData() {

    const confirmed = window.confirm(
        "Are you sure you want to clear ALL attendance data?\n\n" +
        "Student records and face registration will NOT be deleted."
    );

    if (!confirmed) {
        return;
    }

    try {

        const response = await fetch(
            "/api/attendance/clear",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                }
            }
        );

        const result = await response.json();

        if (!response.ok || !result.success) {
            throw new Error(
                result.message ||
                "Unable to clear attendance data."
            );
        }

        alert("Attendance data cleared successfully.");

        if (typeof loadAttendance === "function") {
            loadAttendance();
        }

    } catch (error) {

        console.error(
            "Clear attendance error:",
            error
        );

        alert(
            "Failed to clear attendance data.\n\n" +
            error.message
        );
    }
}