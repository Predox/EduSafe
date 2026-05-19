const app = document.querySelector("#app");

const state = {
  token: localStorage.getItem("edusafe_token"),
  user: null,
  tab: "dashboard",
};

const tabsByRole = {
  administrador: ["dashboard", "students", "teachers", "courses", "enrollments", "grades", "attendance"],
  secretaria: ["dashboard", "students", "teachers", "courses", "enrollments", "grades", "attendance"],
  professor: ["dashboard", "students", "courses", "grades", "attendance"],
  aluno: ["dashboard", "courses", "grades", "attendance"],
};

const labels = {
  dashboard: "Dashboard",
  students: "Alunos",
  teachers: "Professores",
  courses: "Disciplinas",
  enrollments: "Matriculas",
  grades: "Notas",
  attendance: "Frequencia",
};

async function request(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (state.token) headers.Authorization = `Bearer ${state.token}`;

  const response = await fetch(path, { ...options, headers });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.detail || "Nao foi possivel concluir a operacao");
  }
  return payload;
}

function canManageAcademic() {
  return ["administrador", "secretaria"].includes(state.user?.role);
}

function canLaunchAcademic() {
  return ["administrador", "professor"].includes(state.user?.role);
}

function layout(content) {
  const tabs = tabsByRole[state.user.role] || ["dashboard"];
  app.innerHTML = `
    <section class="app-layout">
      <aside class="sidebar">
        <div class="brand">
          <strong>EduSafe Mock</strong>
          <span>Ambiente ficticio</span>
        </div>
        <div class="user-chip">${state.user.name}<br>${state.user.role}</div>
        <nav class="nav">
          ${tabs
            .map((tab) => `<button class="${state.tab === tab ? "active" : ""}" data-tab="${tab}">${labels[tab]}</button>`)
            .join("")}
        </nav>
        <button class="secondary" id="logout">Sair</button>
      </aside>
      <section class="content">
        <div class="topbar">
          <div class="page-title">
            <h1>${labels[state.tab]}</h1>
            <p>Este sistema é apenas uma simulação. Não insira dados reais.</p>
          </div>
        </div>
        ${content}
      </section>
    </section>
  `;

  document.querySelectorAll("[data-tab]").forEach((button) => {
    button.addEventListener("click", () => {
      state.tab = button.dataset.tab;
      render();
    });
  });
  document.querySelector("#logout").addEventListener("click", () => {
    localStorage.removeItem("edusafe_token");
    state.token = null;
    state.user = null;
    renderLogin();
  });
}

function table(columns, rows) {
  if (!rows.length) return `<div class="empty">Nenhum registro encontrado.</div>`;
  return `
    <div class="table-wrap">
      <table>
        <thead><tr>${columns.map((column) => `<th>${column.label}</th>`).join("")}</tr></thead>
        <tbody>
          ${rows
            .map(
              (row) => `
                <tr>
                  ${columns.map((column) => `<td>${column.render ? column.render(row) : row[column.key] || "-"}</td>`).join("")}
                </tr>
              `,
            )
            .join("")}
        </tbody>
      </table>
    </div>
  `;
}

async function renderDashboard() {
  const data = await request("/api/dashboard");
  const counts = data.counts || {};
  const metricNames = Object.keys(counts);
  const metrics = metricNames
    .map((key) => `<div class="metric"><span>${key}</span><strong>${counts[key]}</strong></div>`)
    .join("");
  const rows = data.grades || data.recent_grades || [];
  layout(`
    <div class="notice">${data.notice}</div>
    <section class="grid">${metrics}</section>
    ${
      data.attendance_rate !== undefined && data.attendance_rate !== null
        ? `<div class="metric"><span>frequencia geral</span><strong>${data.attendance_rate}%</strong></div>`
        : ""
    }
    <section class="panel">
      <div class="panel-header"><h2>Notas recentes</h2></div>
      <div class="panel-body">
        ${table(
          [
            { label: "Aluno", key: "student_name" },
            { label: "Disciplina", key: "course_name" },
            { label: "Periodo", key: "term" },
            { label: "Nota", key: "value" },
          ],
          rows,
        )}
      </div>
    </section>
  `);
}

async function renderStudents() {
  const rows = await request("/api/students");
  const form = canManageAcademic()
    ? `
      <section class="panel">
        <div class="panel-header"><h2>Cadastrar aluno</h2></div>
        <div class="panel-body">
          <form id="student-form" class="form-grid">
            <label>Nome<input name="name" required></label>
            <label>Email<input name="email" type="email" required></label>
            <label>Matricula<input name="registration" required></label>
            <label>Senha inicial<input name="password" placeholder="aluno123"></label>
            <button type="submit">Salvar</button>
          </form>
        </div>
      </section>`
    : "";
  layout(`
    ${form}
    <section class="panel">
      <div class="panel-header"><h2>Alunos</h2></div>
      <div class="panel-body">${table(
        [
          { label: "Nome", key: "name" },
          { label: "Email", key: "email" },
          { label: "Matricula", key: "registration" },
        ],
        rows,
      )}</div>
    </section>
  `);
  bindForm("student-form", "/api/students");
}

async function renderTeachers() {
  const rows = await request("/api/teachers");
  const form = canManageAcademic()
    ? `
      <section class="panel">
        <div class="panel-header"><h2>Cadastrar professor</h2></div>
        <div class="panel-body">
          <form id="teacher-form" class="form-grid">
            <label>Nome<input name="name" required></label>
            <label>Email<input name="email" type="email" required></label>
            <label>Area<input name="specialty" required></label>
            <label>Senha inicial<input name="password" placeholder="professor123"></label>
            <button type="submit">Salvar</button>
          </form>
        </div>
      </section>`
    : "";
  layout(`
    ${form}
    <section class="panel">
      <div class="panel-header"><h2>Professores</h2></div>
      <div class="panel-body">${table(
        [
          { label: "Nome", key: "name" },
          { label: "Email", key: "email" },
          { label: "Area", key: "specialty" },
        ],
        rows,
      )}</div>
    </section>
  `);
  bindForm("teacher-form", "/api/teachers");
}

async function renderCourses() {
  const [courses, teachers] = await Promise.all([
    request("/api/courses"),
    canManageAcademic() ? request("/api/teachers") : Promise.resolve([]),
  ]);
  const teacherOptions = teachers.map((teacher) => `<option value="${teacher.id}">${teacher.name}</option>`).join("");
  const form = canManageAcademic()
    ? `
      <section class="panel">
        <div class="panel-header"><h2>Criar disciplina</h2></div>
        <div class="panel-body">
          <form id="course-form" class="form-grid">
            <label>Nome<input name="name" required></label>
            <label>Codigo<input name="code" required></label>
            <label>Professor<select name="teacher_id"><option value="">Sem professor</option>${teacherOptions}</select></label>
            <button type="submit">Salvar</button>
          </form>
        </div>
      </section>`
    : "";
  layout(`
    ${form}
    <section class="panel">
      <div class="panel-header"><h2>Disciplinas</h2></div>
      <div class="panel-body">${table(
        [
          { label: "Codigo", key: "code" },
          { label: "Nome", key: "name" },
          { label: "Professor", key: "teacher_name" },
        ],
        courses,
      )}</div>
    </section>
  `);
  bindForm("course-form", "/api/courses");
}

async function renderEnrollments() {
  const [enrollments, students, courses] = await Promise.all([
    request("/api/enrollments"),
    request("/api/students"),
    request("/api/courses"),
  ]);
  const form = canManageAcademic()
    ? `
      <section class="panel">
        <div class="panel-header"><h2>Matricular aluno</h2></div>
        <div class="panel-body">
          <form id="enrollment-form" class="form-grid">
            <label>Aluno<select name="student_id" required>${students.map((student) => `<option value="${student.id}">${student.name}</option>`).join("")}</select></label>
            <label>Disciplina<select name="course_id" required>${courses.map((course) => `<option value="${course.id}">${course.code} - ${course.name}</option>`).join("")}</select></label>
            <button type="submit">Salvar</button>
          </form>
        </div>
      </section>`
    : "";
  layout(`
    ${form}
    <section class="panel">
      <div class="panel-header"><h2>Matriculas</h2></div>
      <div class="panel-body">${table(
        [
          { label: "Aluno", key: "student_name" },
          { label: "Disciplina", key: "course_name" },
          { label: "Codigo", key: "course_code" },
        ],
        enrollments,
      )}</div>
    </section>
  `);
  bindForm("enrollment-form", "/api/enrollments");
}

async function renderGrades() {
  const [grades, students, courses] = await Promise.all([
    request("/api/grades"),
    request("/api/students"),
    request("/api/courses"),
  ]);
  const form = canLaunchAcademic()
    ? `
      <section class="panel">
        <div class="panel-header"><h2>Lancar nota</h2></div>
        <div class="panel-body">
          <form id="grade-form" class="form-grid">
            <label>Aluno<select name="student_id" required>${students.map((student) => `<option value="${student.id}">${student.name}</option>`).join("")}</select></label>
            <label>Disciplina<select name="course_id" required>${courses.map((course) => `<option value="${course.id}">${course.code} - ${course.name}</option>`).join("")}</select></label>
            <label>Periodo<input name="term" value="1o bimestre" required></label>
            <label>Nota<input name="value" type="number" min="0" max="10" step="0.1" required></label>
            <button type="submit">Salvar</button>
          </form>
        </div>
      </section>`
    : "";
  layout(`
    ${form}
    <section class="panel">
      <div class="panel-header"><h2>Notas</h2></div>
      <div class="panel-body">${table(
        [
          { label: "Aluno", key: "student_name" },
          { label: "Disciplina", key: "course_name" },
          { label: "Periodo", key: "term" },
          { label: "Nota", key: "value" },
        ],
        grades,
      )}</div>
    </section>
  `);
  bindForm("grade-form", "/api/grades", { numeric: ["value"] });
}

async function renderAttendance() {
  const [attendance, students, courses] = await Promise.all([
    request("/api/attendance"),
    request("/api/students"),
    request("/api/courses"),
  ]);
  const form = canLaunchAcademic()
    ? `
      <section class="panel">
        <div class="panel-header"><h2>Lancar frequencia</h2></div>
        <div class="panel-body">
          <form id="attendance-form" class="form-grid">
            <label>Aluno<select name="student_id" required>${students.map((student) => `<option value="${student.id}">${student.name}</option>`).join("")}</select></label>
            <label>Disciplina<select name="course_id" required>${courses.map((course) => `<option value="${course.id}">${course.code} - ${course.name}</option>`).join("")}</select></label>
            <label>Data<input name="date" type="date" required></label>
            <label>Presenca<select name="present"><option value="true">Presente</option><option value="false">Ausente</option></select></label>
            <button type="submit">Salvar</button>
          </form>
        </div>
      </section>`
    : "";
  layout(`
    ${form}
    <section class="panel">
      <div class="panel-header"><h2>Frequencia</h2></div>
      <div class="panel-body">${table(
        [
          { label: "Aluno", key: "student_name" },
          { label: "Disciplina", key: "course_name" },
          { label: "Data", key: "date" },
          {
            label: "Status",
            render: (row) => `<span class="${row.present ? "status-ok" : "status-no"}">${row.present ? "Presente" : "Ausente"}</span>`,
          },
        ],
        attendance,
      )}</div>
    </section>
  `);
  bindForm("attendance-form", "/api/attendance", { boolean: ["present"] });
}

function bindForm(id, path, coercions = {}) {
  const form = document.querySelector(`#${id}`);
  if (!form) return;
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(form).entries());
    for (const key of coercions.numeric || []) data[key] = Number(data[key]);
    for (const key of coercions.boolean || []) data[key] = data[key] === "true";
    Object.keys(data).forEach((key) => {
      if (data[key] === "") delete data[key];
    });
    try {
      await request(path, { method: "POST", body: JSON.stringify(data) });
      await render();
    } catch (error) {
      alert(error.message);
    }
  });
}

async function render() {
  try {
    if (!state.user) {
      const me = await request("/api/me");
      state.user = me.user;
    }
    const availableTabs = tabsByRole[state.user.role] || ["dashboard"];
    if (!availableTabs.includes(state.tab)) state.tab = "dashboard";

    if (state.tab === "dashboard") await renderDashboard();
    if (state.tab === "students") await renderStudents();
    if (state.tab === "teachers") await renderTeachers();
    if (state.tab === "courses") await renderCourses();
    if (state.tab === "enrollments") await renderEnrollments();
    if (state.tab === "grades") await renderGrades();
    if (state.tab === "attendance") await renderAttendance();
  } catch (error) {
    localStorage.removeItem("edusafe_token");
    state.token = null;
    state.user = null;
    renderLogin(error.message);
  }
}

function renderLogin(message = "") {
  app.innerHTML = `
    <section class="login-panel" aria-labelledby="login-title">
      <div>
        <p class="eyebrow">EduSafe Mock</p>
        <h1 id="login-title">Acesso acadêmico</h1>
        <p class="notice">Este sistema é apenas uma simulação. Não insira dados reais.</p>
      </div>
      <form id="login-form" class="form">
        <label>Email<input name="email" type="email" value="admin@edusafe.local" required></label>
        <label>Senha<input name="password" type="password" value="admin123" required></label>
        <button type="submit">Entrar</button>
        <p id="login-error" class="error" role="alert">${message}</p>
      </form>
    </section>
  `;
  document.querySelector("#login-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const error = document.querySelector("#login-error");
    error.textContent = "";
    try {
      const payload = Object.fromEntries(new FormData(form).entries());
      const response = await request("/api/auth/login", { method: "POST", body: JSON.stringify(payload) });
      state.token = response.access_token;
      state.user = response.user;
      localStorage.setItem("edusafe_token", state.token);
      await render();
    } catch (err) {
      error.textContent = err.message;
    }
  });
}

if (state.token) {
  render();
} else {
  renderLogin();
}
