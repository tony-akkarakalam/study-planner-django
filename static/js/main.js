function getCookie(name) {
    const match = document.cookie.match(new RegExp("(^| )" + name + "=([^;]+)"));
    if (match) return match[2];
    return "";
}

function showToast(message, type = "primary") {
    const container = document.querySelector(".toast-container");
    if (!container) return;

    const el = document.createElement("div");
    el.className = `toast text-bg-${type} border-0`;
    el.setAttribute("role", "alert");
    el.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    container.appendChild(el);
    const toast = new bootstrap.Toast(el, { delay: 2800 });
    toast.show();
    el.addEventListener("hidden.bs.toast", () => el.remove());
}

function initMessages() {
    document.querySelectorAll(".toast").forEach((el) => {
        const toast = new bootstrap.Toast(el);
        toast.show();
    });
}

function initSplashAndLoader() {
    const splash = document.getElementById("splash-screen");
    const loader = document.getElementById("app-loader");

    setTimeout(() => {
        if (splash) splash.classList.add("hidden");
    }, 850);

    window.addEventListener("beforeunload", () => {
        if (loader) loader.classList.remove("hidden");
    });
}

function initThemeToggle() {
    const btn = document.getElementById("theme-toggle-btn");
    if (!btn) return;

    btn.addEventListener("click", async () => {
        const endpoint = btn.dataset.themeEndpoint;
        try {
            const res = await fetch(endpoint, {
                method: "POST",
                headers: {
                    "X-CSRFToken": getCookie("csrftoken"),
                    "X-Requested-With": "XMLHttpRequest",
                },
            });
            const data = await res.json();
            if (!res.ok || !data.ok) throw new Error("Theme update failed");
            document.documentElement.setAttribute("data-bs-theme", data.dark_mode_enabled ? "dark" : "light");
            showToast("Theme updated", "success");
        } catch (e) {
            showToast("Unable to update theme", "danger");
        }
    });
}

function initAsyncToggles() {
    document.querySelectorAll(".js-async-toggle").forEach((btn) => {
        btn.addEventListener("click", async () => {
            const endpoint = btn.dataset.endpoint;
            try {
                const res = await fetch(endpoint, {
                    method: "POST",
                    headers: {
                        "X-CSRFToken": getCookie("csrftoken"),
                        "X-Requested-With": "XMLHttpRequest",
                    },
                });
                const data = await res.json();
                if (!res.ok || !data.ok) throw new Error("toggle failed");
                showToast("Updated", "success");
                window.setTimeout(() => window.location.reload(), 350);
            } catch (e) {
                showToast("Could not update", "danger");
            }
        });
    });
}

function initPomodoro() {
    const root = document.getElementById("pomodoro");
    if (!root) return;

    const display = root.querySelector(".pomodoro-time");
    const startBtn = root.querySelector("[data-action='start']");
    const pauseBtn = root.querySelector("[data-action='pause']");
    const resetBtn = root.querySelector("[data-action='reset']");

    const initialSeconds = (parseInt(root.dataset.minutes || "25", 10) || 25) * 60;
    let seconds = initialSeconds;
    let timer = null;

    const render = () => {
        const m = String(Math.floor(seconds / 60)).padStart(2, "0");
        const s = String(seconds % 60).padStart(2, "0");
        display.textContent = `${m}:${s}`;
    };

    const start = () => {
        if (timer) return;
        timer = setInterval(() => {
            seconds -= 1;
            if (seconds <= 0) {
                clearInterval(timer);
                timer = null;
                seconds = 0;
                showToast("Pomodoro complete", "success");
            }
            render();
        }, 1000);
    };

    const pause = () => {
        if (timer) {
            clearInterval(timer);
            timer = null;
        }
    };

    const reset = () => {
        pause();
        seconds = initialSeconds;
        render();
    };

    startBtn?.addEventListener("click", start);
    pauseBtn?.addEventListener("click", pause);
    resetBtn?.addEventListener("click", reset);
    render();
}

function initRefreshAnalytics() {
    const btn = document.getElementById("refresh-summary");
    if (!btn) return;

    btn.addEventListener("click", async () => {
        try {
            const res = await fetch(btn.dataset.endpoint);
            const data = await res.json();
            if (!res.ok) throw new Error("failed");
            const container = document.getElementById("analytics-summary");
            if (container) {
                container.innerHTML = `
                    <div class="col-md-4"><div class="metric-card"><h6>Total Study Hours</h6><p>${data.total_study_hours}</p></div></div>
                    <div class="col-md-4"><div class="metric-card"><h6>Completion</h6><p>${data.completion_percentage}%</p></div></div>
                    <div class="col-md-4"><div class="metric-card"><h6>Productivity Score</h6><p>${data.productivity_score}</p></div></div>
                `;
            }
            showToast("Analytics refreshed", "success");
        } catch (e) {
            showToast("Unable to refresh", "danger");
        }
    });
}

window.addEventListener("load", () => {
    initMessages();
    initSplashAndLoader();
    initThemeToggle();
    initAsyncToggles();
    initPomodoro();
    initRefreshAnalytics();
});
