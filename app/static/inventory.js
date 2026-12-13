const $ = (id) => document.getElementById(id);
const items = [
  [
    "Packing tape",
    62,
    [12, 13, 11, 14, 15, 12, 16, 15, 16, 17, 15, 16, 18, 19],
  ],
  ["Mailers", 195, [19, 20, 21, 18, 22, 20, 21, 23, 54, 22, 20, 23, 21, 25]],
  [
    "Shipping labels",
    485,
    [31, 27, 29, 28, 31, 30, 28, 29, 28, 26, 27, 26, 28, 26],
  ],
  [
    "Small cartons",
    97,
    [10, 12, 14, 13, 12, 15, 16, 17, 14, 18, 19, 17, 21, 22],
  ],
  ["Bubble wrap", 132, [5, 6, 7, 6, 5, 6, 7, 6, 7, 5, 7, 8, 7, 8]],
  ["Storage bins", 38, [2, 3, 2, 3, 2, 4, 2, 3, 2, 4, 3, 3, 2, 4]],
];
const sum = (xs) => xs.reduce((a, b) => a + b, 0);
const words = (s) => s.toLowerCase().match(/[a-z]+/g) || [];
const training = {
  risk: "risk run low out shortage shortages next week soon stock stockout days left empty products at risk sell out need attention",
  order:
    "buy replenish reorder order order purchase quantities units how much restock recommend recommended replenishment",
  unusual:
    "unusual outliers anomalies anomaly spike spikes find spot weird orders abnormal unexpected unusual",
  trend:
    "growth growth increase fastest rising increase demand trend trends forecast demand expanding growing",
};
const vocab = new Set(words(Object.values(training).join(" ")));
function classify(q) {
  const tokens = words(q).filter((w) => vocab.has(w));
  if (!tokens.length) return null;
  const scores = Object.entries(training).map(([name, s]) => {
    const samples = words(s);
    return [
      name,
      sum(
        tokens.map((t) =>
          Math.log(
            (1 + samples.filter((w) => w === t).length) /
              (samples.length + vocab.size),
          ),
        ),
      ),
    ];
  });
  return scores.sort((a, b) => b[1] - a[1])[0][0];
}
let stock,
  day,
  rows,
  question = $("prompt").value;
function model([name, onHand, h], index) {
  const mean = sum(h) / 14;
  const slope = sum(h.map((y, i) => (i - 6.5) * (y - mean))) / 227.5;
  const fit = (i) => mean + (i - 6.5) * slope;
  const residuals = h.map((v, i) => v - fit(i));
  const deviation = Math.sqrt(sum(residuals.map((r) => r * r)) / 14);
  const flags = h.filter((_, i) => Math.abs(residuals[i]) > 2.5 * deviation);
  const predict = Array.from({ length: 31 }, (_, i) =>
    Math.max(0, Math.round(fit(i + 14) * Number($("scenario").value))),
  );
  const lead = Number($("lead").value);
  const days = predict.findIndex(
    (_, i) => sum(predict.slice(0, i + 1)) >= onHand,
  );
  const order = Math.max(0, sum(predict.slice(0, lead + 9)) - onHand);
  const week = sum(predict.slice(0, 7));
  const label =
    days >= 0 && days < lead ? "Expedite" : order ? "Order" : "Covered";
  return {
    name,
    onHand,
    h,
    index,
    slope,
    flags,
    predict,
    days,
    order,
    week,
    label,
  };
}
function respond() {
  const q = question.toLowerCase();
  const named = rows.filter((r) =>
    words(r.name).some((t) => words(q).includes(t)),
  );
  const selected = named.length ? named : rows;
  const list = (test, format) => selected.filter(test).map(format).join(", ");
  let result;
  switch (classify(q)) {
    case "risk":
      result = list(
        (r) => r.week >= r.onHand,
        (r) =>
          r.name + " (" + (r.onHand ? "day " + (r.days + 1) : "empty") + ")",
      );
      result = result
        ? "Could run out within seven days: " + result + "."
        : "Enough inventory for the next seven days.";
      break;
    case "order":
      result = list(
        (r) => r.order,
        (r) => r.name + " " + r.order,
      );
      result = result
        ? "Suggested units: " + result + "."
        : "No order needed for this horizon.";
      break;
    case "unusual":
      result = list(
        (r) => r.flags.length,
        (r) => r.name + " (" + r.flags.join(", ") + " units)",
      );
      result = result
        ? "Unusual daily demand: " +
          result +
          ". Check the order history before adjusting stock."
        : "No unusual days in this window.";
      break;
    case "trend": {
      const top = selected.slice().sort((a, b) => b.slope - a.slope)[0];
      result =
        top.name +
        " has a daily trend of " +
        top.slope.toFixed(2) +
        " units per day. Forecast for the next week: " +
        top.week +
        " units.";
      break;
    }
    default:
      result =
        "Try asking about reorder quantities, stock risk, anomalies or demand growth.";
  }
  $("insight").textContent = result;
}
function chart() {
  const r = rows[Number($("item").value)],
    data = r.h.concat(r.predict.slice(0, 7));
  const ceiling = Math.max(5, Math.ceil(Math.max(...data) / 5) * 5);
  const x = (i) => 40 + 25.5 * i,
    y = (v) => 216 - (184 * v) / ceiling;
  const svg = $("chart");
  svg.replaceChildren();
  function draw(type, attrs, txt) {
    const el = document.createElementNS(svg.namespaceURI, type);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, v);
    if (txt !== undefined) el.textContent = txt;
    svg.append(el);
  }
  draw("rect", {
    x: x(13),
    y: 20,
    width: 180,
    height: 196,
    rx: 5,
    fill: "currentColor",
    opacity: ".045",
  });
  for (let i = 0; i <= 5; i++) {
    const v = (ceiling * i) / 5;
    draw("line", {
      x1: 40,
      x2: 550,
      y1: y(v),
      y2: y(v),
      stroke: "currentColor",
      opacity: ".15",
    });
    draw("text", { x: 30, y: y(v) + 5, "text-anchor": "end" }, v);
  }
  for (const [a, b, tone] of [
    [0, 14, "actual"],
    [13, 21, "forecast"],
  ]) {
    const points = data
      .slice(a, b)
      .map((v, i) => x(a + i) + "," + y(v))
      .join(" ");
    draw("polyline", {
      points,
      fill: "none",
      class: tone,
      "stroke-width": 3.3,
      "stroke-linejoin": "round",
    });
  }
  data.forEach((v, i) =>
    draw("circle", {
      cx: x(i),
      cy: y(v),
      r: 3.6,
      class: i < 14 ? "observed" : "predicted",
    }),
  );
  for (const [i, t] of [
    [0, "−13d"],
    [7, "−6d"],
    [13, "Today"],
    [20, "+7d"],
  ])
    draw("text", { x: x(i), y: 244, "text-anchor": "middle" }, t);
  $("analysis").textContent =
    r.name +
    " · " +
    r.week +
    " units forecast next week. " +
    r.onHand +
    " on hand. " +
    (r.order
      ? "Suggested order: " + r.order + " units."
      : "No new order needed.");
  $("values").textContent =
    "Last 14 days: " +
    r.h.join(", ") +
    ". Next 7 days: " +
    r.predict.slice(0, 7).join(", ") +
    ".";
}
function render() {
  rows = stock.map(model);
  $("day").textContent = "Day " + (day + 1);
  $("totals").innerHTML = [
    ["Units on hand", sum(rows.map((r) => r.onHand))],
    ["7-day demand", sum(rows.map((r) => r.week))],
    [
      "At risk in 7 days",
      rows.filter((r) => r.week >= r.onHand).length + " of 6",
    ],
    ["Units to order", sum(rows.map((r) => r.order))],
  ]
    .map(
      ([label, val]) =>
        "<div><span>" + label + "</span><strong>" + val + "</strong></div>",
    )
    .join("");
  $("products").innerHTML = rows
    .map(
      (r) =>
        '<tr><th><button class="plain" data-index="' +
        r.index +
        '">' +
        r.name +
        "</button></th><td>" +
        r.onHand +
        "</td><td>" +
        r.week +
        "</td><td>" +
        (r.days < 0 ? "31+" : r.days) +
        "</td><td>" +
        r.order +
        '</td><td><span class="flag ' +
        r.label +
        '">' +
        r.label +
        "</span></td></tr>",
    )
    .join("");
  $("advance").disabled = day >= 14;
  chart();
  respond();
}
$("products").onclick = (e) => {
  if (e.target.dataset.index !== undefined) {
    $("item").value = e.target.dataset.index;
    chart();
    $("item").focus();
  }
};
$("query").onsubmit = (e) => {
  e.preventDefault();
  question = $("prompt").value;
  respond();
};
$("examples").onclick = (e) => {
  if (e.target.tagName === "BUTTON") {
    question = $("prompt").value = e.target.textContent;
    respond();
  }
};
$("advance").onclick = () => {
  stock = rows.map((r) => {
    const next = Math.max(0, r.predict[0] + ((day + r.index) % 3) - 1);
    return [r.name, Math.max(0, r.onHand - next), r.h.slice(1).concat(next)];
  });
  day++;
  render();
};
$("scenario").onchange = $("lead").onchange = render;
$("item").onchange = chart;
items.forEach(([name], i) => $("item").add(new Option(name, i)));
function reset() {
  day = 0;
  stock = items;
  $("item").value = "0";
  $("lead").value = "4";
  $("scenario").value = "1";
  question = $("prompt").value = $("prompt").defaultValue;
  render();
}
$("reset").onclick = reset;
reset();
