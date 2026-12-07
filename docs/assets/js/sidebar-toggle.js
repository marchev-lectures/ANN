/* Hide / show the side panels (menu on the left, contents on the right).
 * Header button or key "H". The choice is remembered in this browser.
 */
(function () {
  "use strict";
  const kt = (k, kw) => (window.kt ? window.kt(k, kw) : k);

  const KEY = "ann-hide-sidebars";
  const apply = (on) => document.body.classList.toggle("hide-sidebars", on);
  const isOn = () => localStorage.getItem(KEY) === "1";

  function toggle() {
    const on = !document.body.classList.contains("hide-sidebars");
    localStorage.setItem(KEY, on ? "1" : "0");
    apply(on);
    setTimeout(() => window.dispatchEvent(new Event("resize")), 50); // let maps / PDFs re-fit
  }

  function addButton() {
    apply(isOn());
    if (document.querySelector(".sidebar-button")) return;
    const header = document.querySelector(".md-header__inner");
    if (!header) return;
    const b = document.createElement("button");
    b.type = "button";
    b.className = "md-header__button sidebar-button";
    b.title = kt("side.title");
    b.setAttribute("aria-label", b.title);
    b.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24"><path fill="currentColor" d="M3 4h18v16H3V4m2 2v12h3V6H5m5 0v12h4V6h-4m6 0v12h3V6h-3Z"/></svg>';
    b.addEventListener("click", toggle);
    const anchor = header.querySelector(".pres-button") || header.querySelector(".md-search");
    header.insertBefore(b, anchor || null);
  }

  window.addEventListener("keydown", (e) => {
    const t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    if (e.ctrlKey || e.metaKey || e.altKey || document.body.classList.contains("presenting")) return;
    if (e.key === "h" || e.key === "H") { e.preventDefault(); toggle(); }
  });

  if (typeof document$ !== "undefined") document$.subscribe(addButton);
})();
