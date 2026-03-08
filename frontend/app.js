const API_BASE = "http://localhost:8000/api";
let TOKEN = localStorage.getItem("token");
let USER = JSON.parse(localStorage.getItem("user") || "{}");

// Elements
const loginSection = document.getElementById("login-section");
const dashboardSection = document.getElementById("dashboard-section");
const loginForm = document.getElementById("login-form");
const viewContainer = document.getElementById("view-container");
const navLinks = document.querySelectorAll(".nav-links li");

// ─── AUTH ───
async function login(email, password) {
    const errEl = document.getElementById("login-error");
    errEl.textContent = "";
    try {
        const formData = new FormData();
        formData.append("username", email);
        formData.append("password", password);
        const response = await fetch(`${API_BASE}/auth/login`, { method: "POST", body: formData });
        if (!response.ok) throw new Error("Invalid email or password");
        const data = await response.json();
        TOKEN = data.access_token;
        USER = { name: data.name, isAdmin: data.is_admin };
        localStorage.setItem("token", TOKEN);
        localStorage.setItem("user", JSON.stringify(USER));
        showDashboard();
    } catch (err) {
        errEl.textContent = err.message;
    }
}

function authHeaders() {
    return { "Authorization": `Bearer ${TOKEN}`, "Content-Type": "application/json" };
}

function logout() {
    localStorage.clear();
    location.reload();
}

// ─── NAVIGATION ───
function showDashboard() {
    loginSection.classList.remove("active");
    dashboardSection.classList.add("active");
    document.getElementById("user-name").textContent = USER.name;
    document.getElementById("user-role").textContent = USER.isAdmin ? "ADMIN" : "TEACHER";
    if (!USER.isAdmin) {
        document.getElementById("nav-teachers").style.display = "none";
        document.getElementById("nav-settings").style.display = "none";
    }
    loadView("overview");
}

async function loadView(view) {
    navLinks.forEach(l => l.classList.remove("active"));
    const activeLink = document.querySelector(`[data-view="${view}"]`);
    if (activeLink) activeLink.classList.add("active");
    document.getElementById("view-title").textContent = view.charAt(0).toUpperCase() + view.slice(1);
    switch (view) {
        case "overview": renderOverview(); break;
        case "attendance": renderAttendance(); break;
        case "students": renderStudents(); break;
        case "teachers": renderTeachers(); break;
        case "settings": renderSettings(); break;
    }
}

// ─── OVERVIEW ───
async function renderOverview() {
    viewContainer.innerHTML = `
    <div class="glass-card">
        <h3 style="margin-bottom:24px">System Overview</h3>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:20px">
            <div class="glass" style="padding:24px;text-align:center">
                <p style="color:var(--text-secondary);margin-bottom:8px">Today's Attendance</p>
                <h2 id="today-count" style="font-size:2.5rem;color:var(--accent)">--</h2>
            </div>
            <div class="glass" style="padding:24px;text-align:center">
                <p style="color:var(--text-secondary);margin-bottom:8px">Total Students</p>
                <h2 id="total-students" style="font-size:2.5rem;color:var(--accent)">--</h2>
            </div>
            <div class="glass" style="padding:24px;text-align:center">
                <p style="color:var(--text-secondary);margin-bottom:8px">Total Teachers</p>
                <h2 id="total-teachers" style="font-size:2.5rem;color:var(--accent)">--</h2>
            </div>
        </div>
    </div>`;
    try {
        const [dailyRes, studentsRes, teachersRes] = await Promise.all([
            fetch(`${API_BASE}/attendance/report/daily`, { headers: authHeaders() }),
            fetch(`${API_BASE}/teacher/students`, { headers: authHeaders() }),
            fetch(`${API_BASE}/admin/teachers`, { headers: authHeaders() }),
        ]);
        const daily = await dailyRes.json();
        const students = await studentsRes.json();
        const teachers = await teachersRes.json();
        document.getElementById("today-count").textContent = daily.count ?? "--";
        document.getElementById("total-students").textContent = students.length ?? "--";
        document.getElementById("total-teachers").textContent = teachers.length ?? "--";
    } catch (e) { console.error(e); }
}

// ─── TEACHERS ───
async function renderTeachers() {
    viewContainer.innerHTML = `
    <div class="glass-card">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px">
            <h3>Manage Teachers</h3>
            <button class="btn-primary" style="width:auto;padding:10px 20px" onclick="showAddTeacherForm()">+ Add Teacher</button>
        </div>
        <div id="add-teacher-form-area"></div>
        <table style="width:100%;border-collapse:collapse" id="teachers-table">
            <thead>
                <tr style="text-align:left;border-bottom:1px solid var(--glass-border)">
                    <th style="padding:12px">Name</th>
                    <th style="padding:12px">Email</th>
                    <th style="padding:12px">Class Assigned</th>
                    <th style="padding:12px">Role</th>
                </tr>
            </thead>
            <tbody id="teachers-tbody"><tr><td colspan="4" style="padding:20px;text-align:center;color:var(--text-secondary)">Loading…</td></tr></tbody>
        </table>
    </div>`;
    await loadTeachers();
}

async function loadTeachers() {
    try {
        const res = await fetch(`${API_BASE}/admin/teachers`, { headers: authHeaders() });
        if (!res.ok) throw new Error("Failed to load teachers");
        const teachers = await res.json();
        const tbody = document.getElementById("teachers-tbody");
        if (!teachers.length) {
            tbody.innerHTML = `<tr><td colspan="4" style="padding:30px;text-align:center;color:var(--text-secondary)">No teachers yet. Click <strong>+ Add Teacher</strong> to get started.</td></tr>`;
            return;
        }
        tbody.innerHTML = teachers.map(t => `
            <tr style="border-bottom:1px solid rgba(255,255,255,0.05)">
                <td style="padding:12px"><strong>${t.name}</strong></td>
                <td style="padding:12px;color:var(--text-secondary)">${t.email}</td>
                <td style="padding:12px">${t.class_assigned}</td>
                <td style="padding:12px">
                    <span style="padding:4px 10px;border-radius:6px;font-size:0.75rem;font-weight:600;
                        background:${t.is_admin ? 'rgba(108,92,231,0.15)' : 'rgba(46,213,115,0.1)'};
                        color:${t.is_admin ? 'var(--accent)' : 'var(--success)'}">
                        ${t.is_admin ? 'Admin' : 'Teacher'}
                    </span>
                </td>
            </tr>`).join("");
    } catch (e) {
        const tbody = document.getElementById("teachers-tbody");
        if (tbody) tbody.innerHTML = `<tr><td colspan="4" style="padding:20px;text-align:center;color:var(--error)">${e.message}</td></tr>`;
    }
}

function showAddTeacherForm() {
    const area = document.getElementById("add-teacher-form-area");
    if (!area) return;
    area.innerHTML = `
    <div class="glass" style="padding:24px;margin-bottom:24px;border:1px solid var(--accent-glow)">
        <h4 style="margin-bottom:20px;color:var(--accent)">New Teacher Details</h4>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px">
            <div>
                <label style="display:block;font-size:0.82rem;color:var(--text-secondary);margin-bottom:6px">Full Name *</label>
                <input id="new-teacher-name" type="text" placeholder="e.g. Dr. Priya Sharma" style="${inputStyle}">
            </div>
            <div>
                <label style="display:block;font-size:0.82rem;color:var(--text-secondary);margin-bottom:6px">Email Address *</label>
                <input id="new-teacher-email" type="email" placeholder="teacher@college.com" style="${inputStyle}">
            </div>
            <div>
                <label style="display:block;font-size:0.82rem;color:var(--text-secondary);margin-bottom:6px">Password *</label>
                <input id="new-teacher-password" type="password" placeholder="Min. 6 characters" style="${inputStyle}">
            </div>
            <div>
                <label style="display:block;font-size:0.82rem;color:var(--text-secondary);margin-bottom:6px">Class Assigned *</label>
                <input id="new-teacher-class" type="text" placeholder="e.g. CSA, MCA-B" style="${inputStyle}">
            </div>
        </div>
        <p id="teacher-form-msg" style="margin-top:12px;font-size:0.85rem;min-height:20px"></p>
        <div style="display:flex;gap:12px;margin-top:16px">
            <button onclick="cancelAddTeacher()" style="flex:1;padding:12px;background:rgba(255,255,255,0.05);border:1px solid var(--glass-border);border-radius:10px;color:white;cursor:pointer;font-weight:500">Cancel</button>
            <button onclick="submitAddTeacher()" style="flex:2;padding:12px;background:var(--accent);border:none;border-radius:10px;color:white;cursor:pointer;font-weight:600" id="save-teacher-btn">Save Teacher</button>
        </div>
    </div>`;
}

function cancelAddTeacher() {
    const area = document.getElementById("add-teacher-form-area");
    if (area) area.innerHTML = "";
}

const inputStyle = "width:100%;padding:12px 14px;background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);border-radius:10px;color:white;font-size:0.9rem;outline:none";

async function submitAddTeacher() {
    const name = document.getElementById("new-teacher-name").value.trim();
    const email = document.getElementById("new-teacher-email").value.trim();
    const password = document.getElementById("new-teacher-password").value;
    const class_assigned = document.getElementById("new-teacher-class").value.trim();
    const msgEl = document.getElementById("teacher-form-msg");
    const btn = document.getElementById("save-teacher-btn");

    if (!name || !email || !password || !class_assigned) {
        msgEl.style.color = "var(--error)";
        msgEl.textContent = "All fields are required.";
        return;
    }
    if (password.length < 6) {
        msgEl.style.color = "var(--error)";
        msgEl.textContent = "Password must be at least 6 characters.";
        return;
    }

    btn.textContent = "Saving…";
    btn.disabled = true;
    msgEl.textContent = "";

    try {
        const res = await fetch(`${API_BASE}/admin/teachers`, {
            method: "POST",
            headers: authHeaders(),
            body: JSON.stringify({ name, email, password, class_assigned })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Failed to create teacher");
        msgEl.style.color = "var(--success)";
        msgEl.textContent = `✓ Teacher "${data.name}" created! Share their login: ${email}`;
        btn.textContent = "Save Teacher";
        btn.disabled = false;
        // Reload teacher list
        await loadTeachers();
    } catch (e) {
        msgEl.style.color = "var(--error)";
        msgEl.textContent = e.message;
        btn.textContent = "Save Teacher";
        btn.disabled = false;
    }
}

// ─── STUDENTS ───
async function renderStudents() {
    viewContainer.innerHTML = `
    <div class="glass-card">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px">
            <h3>All Enrolled Students</h3>
        </div>
        <table style="width:100%;border-collapse:collapse">
            <thead>
                <tr style="text-align:left;border-bottom:1px solid var(--glass-border)">
                    <th style="padding:12px">Roll Number</th>
                    <th style="padding:12px">Name</th>
                    <th style="padding:12px">Class</th>
                    <th style="padding:12px">Face Photo</th>
                </tr>
            </thead>
            <tbody id="students-table-body"><tr><td colspan="4" style="padding:20px;text-align:center;color:var(--text-secondary)">Loading…</td></tr></tbody>
        </table>
    </div>`;
    try {
        const res = await fetch(`${API_BASE}/teacher/students`, { headers: authHeaders() });
        const students = await res.json();
        const tbody = document.getElementById("students-table-body");
        if (!students.length) {
            tbody.innerHTML = `<tr><td colspan="4" style="padding:30px;text-align:center;color:var(--text-secondary)">No students enrolled yet.</td></tr>`;
            return;
        }
        tbody.innerHTML = students.map(s => `
            <tr style="border-bottom:1px solid rgba(255,255,255,0.05)">
                <td style="padding:12px">${s.roll_number}</td>
                <td style="padding:12px"><strong>${s.name}</strong></td>
                <td style="padding:12px">${s.class_name}</td>
                <td style="padding:12px">
                    <span style="padding:4px 10px;border-radius:6px;font-size:0.75rem;font-weight:600;
                        background:${s.has_face ? 'rgba(46,213,115,0.1)' : 'rgba(255,165,2,0.1)'};
                        color:${s.has_face ? 'var(--success)' : '#ffa502'}">
                        ${s.has_face ? '✓ Enrolled' : '⚠ No Photo'}
                    </span>
                </td>
            </tr>`).join("");
    } catch (e) {
        document.getElementById("students-table-body").innerHTML = `<tr><td colspan="4" style="color:var(--error);text-align:center;padding:20px">Failed to load students.</td></tr>`;
    }
}

// ─── ATTENDANCE ───
async function renderAttendance() {
    viewContainer.innerHTML = `
    <div class="glass-card">
        <h3 style="margin-bottom:24px">Attendance Records</h3>
        <table style="width:100%;border-collapse:collapse">
            <thead>
                <tr style="text-align:left;border-bottom:1px solid var(--glass-border)">
                    <th style="padding:12px">Student</th>
                    <th style="padding:12px">Roll Number</th>
                    <th style="padding:12px">Class</th>
                    <th style="padding:12px">Date</th>
                    <th style="padding:12px">Time</th>
                    <th style="padding:12px">Status</th>
                </tr>
            </thead>
            <tbody id="attendance-tbody"><tr><td colspan="6" style="padding:20px;text-align:center;color:var(--text-secondary)">Loading…</td></tr></tbody>
        </table>
    </div>`;
    try {
        const res = await fetch(`${API_BASE}/teacher/attendance`, { headers: authHeaders() });
        const records = await res.json();
        const tbody = document.getElementById("attendance-tbody");
        if (!records.length) {
            tbody.innerHTML = `<tr><td colspan="6" style="padding:30px;text-align:center;color:var(--text-secondary)">No attendance records yet.</td></tr>`;
            return;
        }
        tbody.innerHTML = records.map(r => `
            <tr style="border-bottom:1px solid rgba(255,255,255,0.05)">
                <td style="padding:12px"><strong>${r.student_name}</strong></td>
                <td style="padding:12px;color:var(--text-secondary)">${r.roll_number}</td>
                <td style="padding:12px">${r.class_name || "—"}</td>
                <td style="padding:12px">${r.date}</td>
                <td style="padding:12px">${r.time}</td>
                <td style="padding:12px"><span style="padding:4px 10px;border-radius:6px;font-size:0.75rem;font-weight:600;background:rgba(46,213,115,0.1);color:var(--success)">Present</span></td>
            </tr>`).join("");
    } catch (e) {
        document.getElementById("attendance-tbody").innerHTML = `<tr><td colspan="6" style="color:var(--error);text-align:center;padding:20px">Failed to load records.</td></tr>`;
    }
}

// ─── SETTINGS ───
async function renderSettings() {
    viewContainer.innerHTML = `
    <div class="glass-card">
        <h3 style="margin-bottom:8px">System Settings</h3>
        <p style="color:var(--text-secondary);margin-bottom:28px;font-size:0.9rem">Configure the attendance window. Students can only be marked during this period.</p>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;max-width:500px">
            <div>
                <label style="display:block;font-size:0.82rem;color:var(--text-secondary);margin-bottom:8px">Start Time</label>
                <input id="start-time" type="time" style="${inputStyle}">
            </div>
            <div>
                <label style="display:block;font-size:0.82rem;color:var(--text-secondary);margin-bottom:8px">End Time</label>
                <input id="end-time" type="time" style="${inputStyle}">
            </div>
        </div>
        <p id="settings-msg" style="margin-top:16px;font-size:0.85rem;min-height:20px"></p>
        <button onclick="saveSettings()" style="margin-top:16px;padding:12px 28px;background:var(--accent);border:none;border-radius:10px;color:white;cursor:pointer;font-weight:600" id="save-settings-btn">Save Settings</button>
    </div>`;

    // Load current config
    try {
        const res = await fetch(`${API_BASE}/admin/config`, { headers: authHeaders() });
        const cfg = await res.json();
        document.getElementById("start-time").value = cfg.start_time || "09:00";
        document.getElementById("end-time").value = cfg.end_time || "10:00";
    } catch (e) { console.error(e); }
}

async function saveSettings() {
    const start_time = document.getElementById("start-time").value;
    const end_time = document.getElementById("end-time").value;
    const msgEl = document.getElementById("settings-msg");
    const btn = document.getElementById("save-settings-btn");

    if (!start_time || !end_time) {
        msgEl.style.color = "var(--error)";
        msgEl.textContent = "Both times are required.";
        return;
    }
    if (start_time >= end_time) {
        msgEl.style.color = "var(--error)";
        msgEl.textContent = "End time must be after start time.";
        return;
    }

    btn.textContent = "Saving…";
    btn.disabled = true;
    try {
        const res = await fetch(`${API_BASE}/admin/config`, {
            method: "POST",
            headers: authHeaders(),
            body: JSON.stringify({ start_time, end_time })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Failed to save");
        msgEl.style.color = "var(--success)";
        msgEl.textContent = `✓ Settings saved. Window: ${start_time} – ${end_time}`;
    } catch (e) {
        msgEl.style.color = "var(--error)";
        msgEl.textContent = e.message;
    } finally {
        btn.textContent = "Save Settings";
        btn.disabled = false;
    }
}

// ─── INIT ───
if (TOKEN) {
    showDashboard();
}

loginForm.addEventListener("submit", (e) => {
    e.preventDefault();
    login(document.getElementById("email").value, document.getElementById("password").value);
});

navLinks.forEach(link => {
    link.addEventListener("click", () => loadView(link.dataset.view));
});

document.getElementById("logout-btn").addEventListener("click", logout);
