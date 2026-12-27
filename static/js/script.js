const page = document.body.dataset.page;
const $ = id => document.getElementById(id);

async function api(url, body) {
  const options = body
    ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }
    : {};
  const response = await fetch(url, options);
  if (response.status === 401) location.href = "/login";
  const data = await response.json();
  if (!response.ok) throw new Error(data.error);
  return data;
}

function add(parent, tag, text = "", className = "") {
  const element = document.createElement(tag);
  element.textContent = text;
  element.className = className;
  parent.appendChild(element);
  return element;
}

function onSubmit(id, handler) {
  $(id).addEventListener("submit", async event => {
    event.preventDefault();
    try {
      await handler(Object.fromEntries(new FormData(event.target)));
    } catch (error) {
      alert(error.message);
    }
  });
}

function describe(item) {
  if (page === "attendance") {
    const percent = item.total ? Math.round(100 * item.attended / item.total) : 0;
    return `${item.subject}: ${item.attended}/${item.total} (${percent}%)`;
  }
  if (page === "assignments") return `${item.title} (${item.subject}), due ${item.due}`;
  return `${item.day} ${item.time}: ${item.subject} ${item.room}`;
}

async function loadList() {
  const items = await api(`/api/${page}`);
  const days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
  if (page === "timetable") items.sort((a, b) => days.indexOf(a.day) - days.indexOf(b.day));
  $("list").replaceChildren();
  items.forEach(item => {
    const row = add($("list"), "section", "", "row");
    add(row, "span", describe(item), item.done ? "done" : "");
    const actions = { attendance: ["present", "absent"], assignments: ["toggle"], timetable: [] }[page];
    [...actions, "delete"].forEach(action => {
      const label = action === "toggle" ? (item.done ? "Mark pending" : "Mark done") : action;
      add(row, "button", label).onclick = async () => {
        await api(`/api/${page}/${item.id}`, { action });
        loadList();
      };
    });
  });
  if (!items.length) add($("list"), "p", "Abhi kuch add nahi hai.");
}

async function loadDashboard() {
  const [me, subjects, tasks, classes] = await Promise.all(
    ["me", "attendance", "assignments", "timetable"].map(name => api("/api/" + name)));
  const percent = s => s.total ? Math.round(100 * s.attended / s.total) : 0;
  const total = subjects.reduce((sum, s) => sum + s.total, 0);
  const attended = subjects.reduce((sum, s) => sum + s.attended, 0);
  const pending = tasks.filter(t => !t.done);
  const today = new Date().toLocaleDateString("en-US", { weekday: "long" });

  $("welcome").textContent = "Welcome, " + me.name;
  $("summary").textContent =
    `Overall attendance: ${percent({ attended, total })}% | Pending: ${pending.length}`;
  classes.filter(c => c.day === today)
    .forEach(c => add($("classes"), "p", `${c.time}: ${c.subject} ${c.room}`));
  pending.slice(0, 5).forEach(t => add($("pending"), "p", `${t.title}, due ${t.due}`));

  new Chart($("attendanceChart"), {
    type: "bar",
    data: {
      labels: subjects.map(s => s.subject),
      datasets: [{ label: "Attendance %", data: subjects.map(percent), backgroundColor: "#0f5c4d" }]
    },
    options: { scales: { y: { beginAtZero: true, max: 100 } } }
  });
  new Chart($("taskChart"), {
    type: "doughnut",
    data: {
      labels: ["Completed", "Pending"],
      datasets: [{ data: [tasks.length - pending.length, pending.length],
                   backgroundColor: ["#0f5c4d", "#f2b632"] }]
    }
  });
}

if (page === "auth") {
  const register = location.pathname === "/register";
  $("name").hidden = !register;
  $("name").required = register;
  if (register) {
    $("title").textContent = $("submit").textContent = "Register";
    $("switch").textContent = "Already account hai? Login";
    $("switch").href = "/login";
  }
  onSubmit("authForm", async data => {
    await api(register ? "/api/register" : "/api/login", data);
    location.href = register ? "/login" : "/";
  });
} else {
  const nav = document.createElement("nav");
  [["/", "Dashboard"], ["/attendance", "Attendance"], ["/assignments", "Assignments"],
   ["/timetable", "Timetable"], ["/assistant", "Study Assistant"]]
    .forEach(([href, text]) => add(nav, "a", text).href = href);
  add(nav, "button", "Logout").onclick = async () => {
    await api("/api/logout", {});
    location.href = "/login";
  };
  document.body.prepend(nav);

  if (page === "dashboard") loadDashboard();
  else if (page === "assistant") {
    onSubmit("askForm", async data => {
      const result = await api("/api/assistant?q=" + encodeURIComponent(data.q));
      $("answer").textContent = result.answer;
    });
  } else {
    onSubmit("addForm", async data => {
      await api(`/api/${page}`, data);
      $("addForm").reset();
      loadList();
    });
    loadList();
  }
}