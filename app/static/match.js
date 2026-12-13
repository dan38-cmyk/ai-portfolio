import { evidence, tile } from "./evidence.js?v=1";
const $ = (id) => document.getElementById(id);
const input = $("description");
const normalize = (s) =>
  " " +
  s
    .toLowerCase()
    .replace(/node\.js/g, "nodejs")
    .replace(/ci\s*\/\s*cd/g, "ci/cd")
    .replace(/[^a-z0-9+#/]+/g, " ")
    .replace(/\s+/g, " ")
    .trim() +
  " ";
const terms = (s) =>
  normalize(s)
    .trim()
    .split(" ")
    .filter((w) => w.length > 1);
const corpus = evidence.map((row) =>
  terms(row.slice(0, 3).join(" ") + " " + row[4]),
);
const vocabulary = [...new Set(corpus.flat())];
const weight = vocabulary.map(
  (t) =>
    1 +
    Math.log(
      (corpus.length + 1) /
        (1 + corpus.filter((doc) => doc.includes(t)).length),
    ),
);
function vector(tokens) {
  const v = Object.create(null);
  for (const token of tokens) v[token] = (v[token] || 0) + 1;
  const row = vocabulary.map((t, i) => weight[i] * Math.log1p(v[t] || 0));
  const norm = Math.hypot(...row) || 1;
  return row.map((n) => n / norm);
}
const documents = corpus.map(vector);
const unknown = [
  "AWS",
  "EC2",
  "S3",
  "Lambda",
  "Bedrock",
  "SageMaker",
  "CloudWatch",
  "Azure",
  "GCP",
  "Kubernetes",
  "Terraform",
  "Go",
  "Rust",
  "C#",
  "TypeScript",
  "Spark",
  "Kafka",
  "TensorFlow",
  "PyTorch",
  "Tableau",
  "Power BI",
  "Salesforce",
  "Golang",
  "Travel",
  "Clearance",
];
function compare() {
  const text = normalize(input.value.replace(/Amazon Web Services/gi, "AWS"));
  const query = vector(terms(text));
  const contains = (t) => text.includes(normalize(t));
  const matches = documents
    .map((doc, i) => {
      const labels = evidence[i][4].split("|").filter(contains);
      return {
        score: doc.reduce((sum, v, j) => sum + v * query[j], 0),
        i,
        labels,
      };
    })
    .filter((r) => r.labels.length && r.score > 0)
    .sort((a, b) => b.score - a.score);
  const gaps = unknown.filter(contains);
  const pane = $("matched");
  pane.replaceChildren();
  $("match-count").textContent = !input.value.trim()
    ? "Enter a job description or try the sample."
    : matches.length
      ? matches.length + " relevant examples, ranked by text similarity."
      : "No direct match found in these public examples.";
  if (gaps.length) {
    const note = document.createElement("p");
    note.className = "gap-note";
    note.textContent =
      "No direct evidence in this index for " +
      gaps.join(", ") +
      ". Verify separately.";
    pane.append(note);
  }
  for (const r of matches)
    pane.append(tile(evidence[r.i], r.labels.slice(0, 5).join(" · ")));
}
function erase() {
  input.value = "";
  $("matched").replaceChildren();
  $("match-count").textContent = "";
}
$("sample").onclick = () => {
  input.value =
    "Build and deploy generative AI applications with Python and retrieval augmented generation. Understand business requirements, incorporate customer feedback and test distributed systems. Experience with AWS, CI/CD and Docker preferred.";
  compare();
};
$("compare").onclick = compare;
$("erase").onclick = () => {
  erase();
  input.focus();
};
input.oninput = () => {
  $("matched").replaceChildren();
  $("match-count").textContent = "";
};
window.addEventListener("pagehide", erase);
