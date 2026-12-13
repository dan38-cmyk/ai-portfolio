import { evidence, tile } from "./evidence.js?v=1";
const input = document.querySelector("#skill-search");
const results = document.querySelector("#skills-found");
function filter() {
  const q = input.value.toLowerCase().trim();
  results.replaceChildren();
  if (!q) return;
  const match = evidence.filter((row) => {
    const text = row.join(" ").toLowerCase();
    return q.length <= 3
      ? text.split(/[^a-z0-9+#]+/).includes(q)
      : text.includes(q);
  });
  for (const item of match) results.append(tile(item));
  if (!match.length)
    results.textContent =
      "No matching public example. Try Python, testing, training or SQL.";
}
input.addEventListener("input", filter);
for (const b of document.querySelectorAll("#skill-filter button")) {
  b.addEventListener("click", () => {
    input.value = b.dataset.skill;
    filter();
    input.focus();
  });
}
for (const b of document.querySelectorAll("[data-career]")) {
  b.addEventListener("click", () => {
    for (const tab of document.querySelectorAll("[data-career]"))
      tab.setAttribute("aria-pressed", String(tab === b));
    for (const item of document.querySelectorAll(".journey details"))
      item.hidden =
        !!b.dataset.career && item.dataset.group !== b.dataset.career;
  });
}
