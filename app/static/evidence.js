export const evidence = [
  [
    "Generative AI",
    "Northline Supply",
    "I defined sales questions and role-based access for a fictional retailer. The assistant ranks permitted passages with embeddings and sends evidence to Groq.",
    "/projects/northline",
    "rag|retrieval augmented generation|generative ai|llm|llms|embeddings|vector search|groq|cosine similarity|role based access|access control|ai applications|codex",
  ],
  [
    "Cloud deployment",
    "SQL Learning Assistant",
    "I deployed a Python assistant on DigitalOcean and verified that the same 30 source passages survived a restart and repeat import.",
    "/projects/sql-assistant",
    "cloud|cloud deployment|digitalocean|python|sql|sqlite|openai|rag|postgresql|ai deployment|deploy|deploying|cloud technologies",
  ],
  [
    "Service reliability",
    "VibeShift",
    "I built a Python recovery service, a Node.js gateway and RabbitMQ queue tools. My team verified registration and login during a partial outage.",
    "/projects/vibeshift",
    "distributed systems|linux|ubuntu|python|rabbitmq|node.js|nodejs|reliability|fault tolerance|service recovery|load balancing|messaging|troubleshooting|resilience",
  ],
  [
    "Testing and delivery",
    "Full-Stack Task Manager",
    "I packaged React and FastAPI with Docker Compose. GitHub Actions runs five API tests and frontend linting before image publication.",
    "/projects/task-manager",
    "docker|docker compose|github actions|ci/cd|continuous integration|react|fastapi|rest|api|apis|restful|testing|pytest|javascript|full stack|software development lifecycle|sdlc",
  ],
  [
    "User feedback",
    "Safety Locator",
    "I coordinated peer testing and stakeholder updates. Feedback led our team to shorten the default alert timer from 60 minutes to 10.",
    "/projects/safety-locator",
    "user research|customer feedback|user feedback|usability|stakeholders|stakeholder|user testing|communication|end users|teamwork|collaboration",
  ],
  [
    "Operations leadership",
    "Amazon",
    "I advanced to Area Manager II, co-managed a shift of 500+ people and built an Excel dashboard to support delivery accuracy reviews.",
    "/#experience",
    "amazon|leadership|operations|analytics|dashboard|excel|process improvement|data analysis|operations management|problem solving|management",
  ],
  [
    "Software adoption",
    "Inventory management",
    "I moved inventory records from paper to Fishbowl in two weeks and trained staff across departments. Discrepancies fell by 11%.",
    "/#experience",
    "inventory|training|change management|software adoption|business requirements|business context|software implementation|customer facing|process improvement|fishbowl",
  ],
  [
    "Monitoring and delivery",
    "Portfolio operations",
    "I ran DigitalOcean deployments and checked the results. The site has scheduled recovery checks, dependency audits and independent monitoring.",
    "/projects/operations",
    "monitoring|git|github|security|backups|observability|devops|automation|cloud operations|deployment|production|system administration",
  ],
  [
    "Coursework",
    "Computing foundations",
    "My coursework covers data structures, algorithms, object-oriented programming, networking and database design. This is academic experience.",
    "/#courses",
    "java|c++|data structures|algorithms|object oriented|networking|database design|php|mysql|computer science|information technology",
  ],
  [
    "Learning systems",
    "Lecture to Learning",
    "I proposed source filters, version tracking and renewed review when source material changes.",
    "/projects/lecture-to-learning",
    "team project|versioning|citations|learning systems|requirements|search|review workflow",
  ],
];
export function tile(item, extra) {
  const [area, title, detail, link] = item;
  const el = document.createElement("article");
  el.className = "tile";
  for (const [tag, txt] of [
    ["small", area],
    ["h3", title],
    ["p", detail],
    ["strong", extra],
    ["a", "View evidence →"],
  ]) {
    if (!txt) continue;
    const child = document.createElement(tag);
    child.textContent = txt;
    if (tag === "a") child.href = link;
    el.append(child);
  }
  return el;
}
