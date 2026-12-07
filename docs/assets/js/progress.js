/* "Готово ✓" tracking — stored only in this browser (localStorage). */
(function () {
  const kt = (k, kw) => (window.kt ? window.kt(k, kw) : k);
  // one key per course site (several courses can live on the same github.io domain)
  const SITE = (location.pathname.split("/").filter(Boolean)[0] || "site").toLowerCase();
  const KEY = SITE + ":done";
  const CTX = SITE + ":context";

  const ANN = (window.ANN = window.ANN || {});
  ANN.done = function () {
    try { return new Set(JSON.parse(localStorage.getItem(KEY) || "[]")); }
    catch (e) { return new Set(); }
  };
  ANN.setDone = function (id, on) {
    const s = ANN.done();
    on ? s.add(id) : s.delete(id);
    localStorage.setItem(KEY, JSON.stringify([...s]));
    document.dispatchEvent(new CustomEvent("ann:done-changed", { detail: { id, on } }));
  };
  ANN.context = () => localStorage.getItem(CTX);
  ANN.setContext = (c) => c && localStorage.setItem(CTX, c);

  function esc(s) {
    return String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  }

  function refresh() {
    const done = ANN.done();
    document.querySelectorAll(".done-checkbox").forEach((cb) => (cb.checked = done.has(cb.dataset.unit)));
    document.querySelectorAll(".unit-ref, .unit-card").forEach((el) =>
      el.classList.toggle("is-done", done.has(el.dataset.unit)));
    document.querySelectorAll(".path-progress").forEach((pp) => {
      const ids = (pp.dataset.units || "").split(",").filter(Boolean);
      const n = ids.filter((i) => done.has(i)).length;
      const pct = ids.length ? Math.round((100 * n) / ids.length) : 0;
      pp.querySelector(".path-progress__bar span").style.width = pct + "%";
      pp.querySelector(".path-progress__label").textContent =
        ids.length ? kt("done_n", { n, t: ids.length, p: pct }) : kt("none_unlocked");
    });
  }

  function refLinks(list) {
    return list.map((r) => r.locked
      ? `<span class="unit-locked">🔒 ${esc(r.title)}</span>`
      : `<a href="${esc(r.url)}"${r.external ? ' target="_blank" rel="noopener"' : ""}>${esc(r.title)}</a>`
    ).join(` <em>${kt("or")}</em> `);
  }

  function pathNav() {
    const box = document.querySelector(".unit-box");
    const nav = document.querySelector(".unit-pathnav");
    if (!box) return;
    let ctxs = {};
    try { ctxs = JSON.parse(box.querySelector(".unit-contexts").textContent || "{}"); } catch (e) {}
    const keys = Object.keys(ctxs);
    if (!keys.length) { if (nav) nav.hidden = true; return; }
    const pref = ANN.context();
    let key = keys.includes(pref) ? pref : keys[0];

    function render() {
      const c = ctxs[key];
      const sel = keys.length > 1
        ? `<select class="ctx-select">${keys.map((k) => `<option value="${k}"${k === key ? " selected" : ""}>${esc(ctxs[k].title)}</option>`).join("")}</select>`
        : `<a href="${esc(c.url)}">${esc(c.title)}</a>`;
      box.querySelector(".unit-box__context").innerHTML =
        `<span class="ctx-label">${kt("step_in", { s: c.step, t: c.steps })}</span> ${sel}`;
      const s = box.querySelector(".ctx-select");
      if (s) s.onchange = () => { key = s.value; ANN.setContext(key); render(); };
      if (nav) {
        nav.innerHTML =
          `<div class="unit-pathnav__prev">${c.prev.length ? kt("prev") + refLinks(c.prev) : ""}</div>` +
          `<div class="unit-pathnav__up"><a href="${esc(c.url)}">${esc(c.title)}</a></div>` +
          `<div class="unit-pathnav__next">${c.next.length ? kt("next") + refLinks(c.next) + " →" : kt("end")}</div>`;
      }
    }
    render();
  }

  document.addEventListener("change", (e) => {
    if (e.target.classList && e.target.classList.contains("done-checkbox")) {
      ANN.setDone(e.target.dataset.unit, e.target.checked);
    }
  });
  document.addEventListener("ann:done-changed", refresh);

  document$.subscribe(() => {
    const ctxEl = document.querySelector(".path-list[data-context], .cmap[data-context]:not(.cmap--mini)");
    if (ctxEl && document.querySelector(".path-list")) ANN.setContext(ctxEl.dataset.context);
    refresh();
    pathNav();
  });
})();
