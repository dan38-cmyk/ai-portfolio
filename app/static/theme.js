(function () {
  const root = document.documentElement;
  let saved;
  try {
    saved = localStorage.getItem("dn-theme");
  } catch {}
  root.dataset.theme =
    saved === "dark" || saved === "light"
      ? saved
      : matchMedia("(prefers-color-scheme: dark)").matches
        ? "dark"
        : "light";
  document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.getElementById("theme");
    function sync() {
      const dark = root.dataset.theme === "dark";
      toggle.setAttribute("aria-pressed", String(dark));
      toggle.title = dark ? "Use light mode" : "Use dark mode";
      toggle.textContent = dark ? "☀" : "☾";
    }
    toggle.onclick = () => {
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      try {
        localStorage.setItem("dn-theme", root.dataset.theme);
      } catch {}
      sync();
    };
    sync();
  });
})();
