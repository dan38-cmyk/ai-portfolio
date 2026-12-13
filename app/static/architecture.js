const projects = [
  [
    "VibeShift",
    "vibeshift",
    [
      [
        "Gateway",
        "Node.js",
        "Distribute requests between service instances in round-robin order.",
        "Routing and health checks run separately. A request can reach an unhealthy instance before detection.",
      ],
      [
        "Service pool",
        "Ubuntu",
        "Five virtual machines host components of the playlist app. MySQL and RabbitMQ support data and messaging.",
        "During a team test, both services went offline on one machine.",
      ],
      [
        "Health checks",
        "Python",
        "Check services every 10 seconds and compare available capacity with the minimum required.",
        "The interval bounds the wait until a scheduled check, not the time it takes to restore service.",
      ],
      [
        "Recovery",
        "Cluster tools",
        "Attempt restarts when too few instances are healthy. Queue migration tools help move RabbitMQ workloads.",
        "Registration and login continued in the tested outage. The lab models recovery time separately.",
      ],
    ],
  ],
  [
    "Northline Supply",
    "northline",
    [
      [
        "Account role",
        "Permissions",
        "Determine which fictional sales records a signed-in role may use.",
        "Compare a staff view of totals with a CEO view of individual results.",
      ],
      [
        "Passage store",
        "SQLite",
        "Store source-linked passages and 384-dimensional embeddings.",
        "Restrict the search set before ranking, including employee-level records.",
      ],
      [
        "Retrieval",
        "Cosine similarity",
        "Rank eligible passages against an embedded question.",
        "The most-popular-product question ranked the sales summary first with vector search.",
      ],
      [
        "Cited answer",
        "Groq",
        "Send retrieved evidence to the model and let users inspect the dashboard.",
        "Notebook led the sample data at 352 units. Profit margin cannot be determined from the dataset.",
      ],
    ],
  ],
  [
    "SQL Learning Assistant",
    "sql-assistant",
    [
      [
        "Tutorial",
        "PostgreSQL",
        "Split the aggregate tutorial into paragraphs and code examples.",
        "Each passage includes an identifier tied to its source.",
      ],
      [
        "Local index",
        "SQLite",
        "Persist 30 passages with stable IDs on DigitalOcean.",
        "I verified that restarting and reimporting preserved the IDs without duplicates.",
      ],
      [
        "Ranking",
        "Python",
        "Find passages that share keywords with the learner’s question.",
        "Keyword overlap is easy to inspect but can miss paraphrases.",
      ],
      [
        "Explanation",
        "GPT-4.1 mini",
        "Generate an explanation from retrieved passages and cite their IDs.",
        "I compared the explanation of WHERE and HAVING with the tutorial.",
      ],
    ],
  ],
  [
    "Portfolio assistant",
    "portfolio",
    [
      [
        "Question",
        "FastAPI",
        "Accept a short question from the portfolio. Route common contact requests locally.",
        "The assistant does not index the private resume or account database.",
      ],
      [
        "Public index",
        "SQLite",
        "Collect selected public coursework, achievements and case studies.",
        "The course search accepts spaced and compact course codes.",
      ],
      [
        "Selection",
        "Keyword ranking",
        "Choose up to four matching passages.",
        "Open the citations to check whether a match supports the answer.",
      ],
      [
        "Answer",
        "Groq",
        "Return an answer only when it refers to a retrieved source.",
        "Citation checks cannot establish factual accuracy. The evaluation page shows an example.",
      ],
    ],
  ],
  [
    "Full-Stack Task Manager",
    "task-manager",
    [
      [
        "Task form",
        "React",
        "Capture a task edit and send it to a REST endpoint.",
        "The UI and backend run in separate containers.",
      ],
      [
        "Validation",
        "FastAPI",
        "Validate the payload with Pydantic.",
        "A unique ID identifies each task for updates and deletion.",
      ],
      [
        "Task store",
        "Python",
        "Store tasks in an in-memory dictionary.",
        "A process restart clears the data. A persistent store is a future improvement.",
      ],
      [
        "Delivery checks",
        "GitHub Actions",
        "Run five backend tests and frontend lint checks before publishing images.",
        "These checks run at delivery time, outside the request path.",
      ],
    ],
  ],
];
const $ = (id) => document.getElementById(id);
const icons = [
  "M5 7h20v16H5z M5 12h20 M9 16h6 M9 20h10",
  "M4 7Q15 0 26 7V23Q15 30 4 23Z M4 7Q15 14 26 7 M4 15Q15 22 26 15",
  "M3 15h6l4-10 5 20 4-10h5",
  "M24 10a11 11 0 1 0 1 8 M24 3v8h-8 M10 15l4 4 6-7",
];
function render() {
  const [, slug, steps] = projects[$("system").value];
  $("study").href = "/projects/" + slug;
  $("nodes").replaceChildren();
  steps.forEach(([title, tool, text, test], i) => {
    const btn = document.createElement("button");
    btn.innerHTML =
      '<svg width="32" height="32" viewBox="0 0 30 30" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linejoin="round" aria-hidden="true"><path d="' +
      icons[i] +
      '"/></svg><b>' +
      title +
      "</b><small>" +
      tool +
      "</small>";
    btn.onclick = () => {
      for (const other of $("nodes").children)
        other.setAttribute("aria-pressed", String(other === btn));
      $("kind").textContent = "Step 0" + (i + 1) + " · " + tool;
      $("component").textContent = title;
      $("explain").textContent = text;
      $("check").textContent = test;
    };
    $("nodes").append(btn);
  });
  $("nodes").firstChild.click();
}
projects.forEach(([name, slug], i) => {
  $("system").add(new Option(name, i));
  if (location.hash === "#" + slug) $("system").value = i;
});
$("system").onchange = render;
render();
