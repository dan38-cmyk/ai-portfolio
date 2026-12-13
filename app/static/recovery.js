const $ = (id) => document.getElementById(id);
let now, total, lost, cursor, recovery, clock, nodes;
function record(text) {
  const li = document.createElement("li");
  li.textContent = now + "s · " + text;
  $("events").prepend(li);
  if ($("events").children.length > 12) $("events").lastChild.remove();
  $("status-line").textContent = text;
}
function play(on) {
  clearInterval(clock);
  clock = on ? setInterval(tick, 1000) : null;
  $("play").textContent = on ? "Pause" : "Run";
}
function fail(i) {
  const node = nodes[i];
  if (!node || node.down !== null) return;
  node.down = now;
  record("Node " + (i + 1) + " stopped responding. Detection pending.");
  render();
  play(true);
}
function tick() {
  now++;
  const pool = nodes.filter((n) => n.ready === null);
  nodes.forEach((n) => {
    n.load = 0;
  });
  for (let i = 0; i < 10; i++) {
    const n = pool.length ? pool[cursor++ % pool.length] : null;
    total++;
    if (!n || n.down !== null) lost++;
    else n.load++;
  }
  nodes.forEach((n, i) => {
    if (n.ready === now) {
      recovery = now - n.down;
      n.down = null;
      n.ready = null;
      record("Node " + (i + 1) + " rejoined after " + recovery + "s.");
    } else if (now % 10 === 0 && n.down !== null && n.ready === null) {
      n.ready = now + Number($("delay").value);
      record(
        "Node " + (i + 1) + " removed. Restart scheduled for " + n.ready + "s.",
      );
    }
  });
  render();
  if (now >= 180) {
    play(false);
    record("Three-minute simulation complete. Reset to run again.");
  }
}
function render() {
  $("stats").innerHTML = [
    ["Simulated time", now + "s"],
    ["Served", total - lost],
    ["Failed requests", lost],
    ["Last recovery", recovery === null ? "—" : recovery + "s"],
  ]
    .map(
      ([k, v]) => "<div><span>" + k + "</span><strong>" + v + "</strong></div>",
    )
    .join("");
  nodes.forEach((n, i) => {
    const btn = $("pool").children[i];
    const label =
      n.down === null ? "Healthy" : n.ready === null ? "Offline" : "Restarting";
    btn.className = label;
    btn.setAttribute(
      "aria-label",
      "Node " +
        (i + 1) +
        " · " +
        label +
        (label === "Healthy" ? " · Click to fail" : ""),
    );
    btn.setAttribute("aria-disabled", String(n.down !== null || now >= 180));
    btn.innerHTML =
      "<strong>Node 0" +
      (i + 1) +
      "</strong><span>" +
      label +
      "</span><small>" +
      (n.ready !== null ? n.ready - now + "s remaining" : n.load + " served") +
      "</small>";
  });
  $("fail").disabled = now >= 180 || nodes.every((n) => n.down !== null);
  $("play").disabled = $("step").disabled = now >= 180;
}
function reset() {
  play(false);
  now = total = lost = cursor = 0;
  recovery = null;
  nodes = Array.from({ length: 5 }, () => ({
    down: null,
    ready: null,
    load: 0,
  }));
  $("events").replaceChildren();
  record("All five nodes available.");
  render();
}
for (let i = 0; i < 5; i++) {
  const b = document.createElement("button");
  b.onclick = () => {
    if (now < 180) fail(i);
  };
  $("pool").append(b);
}
$("clear").onclick = reset;
$("step").onclick = () => {
  play(false);
  tick();
};
$("play").onclick = () => play(!clock);
$("fail").onclick = () => fail(nodes.findIndex((n) => n.down === null));
document.addEventListener("visibilitychange", () => {
  if (document.hidden) play(false);
});
reset();
