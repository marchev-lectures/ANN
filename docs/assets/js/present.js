/* Presentation mode: turns any page into slides split at H1/H2 headings.
 *
 *   Shift+P or T   toggle presentation mode (also the header button)
 *   → / PageDown / Space   next slide        ← / PageUp   previous slide
 *   Home / End     first / last slide         F   full screen
 *   Esc            leave presentation mode
 *
 * Works for Markdown pages and Jupyter notebooks (cells are grouped).
 * Nothing in the page is moved; elements are only shown / hidden.
 */
(function () {
  "use strict";
  const kt = (k, kw) => (window.kt ? window.kt(k, kw) : k);


  let active = false, slides = [], idx = 0, counter = null;

  function article() {
    return document.querySelector(".md-content__inner");
  }

  function blocks(root) {
    // Notebook: group cells; otherwise: direct children of the article.
    const nb = root.querySelector(".jupyter-wrapper");
    if (nb) {
      const cells = nb.querySelectorAll(".jp-Cell");
      if (cells.length) return [...cells];
    }
    return [...root.children].filter((el) =>
      !el.matches(".unit-box, .unit-pathnav, .md-source-file, script, .md-content__button, aside.md-source-file"));
  }

  function isBreak(el) {
    return el.matches("h1, h2") || !!el.querySelector(":scope > h1, :scope > h2, .jp-RenderedMarkdown h1, .jp-RenderedMarkdown h2");
  }

  function build() {
    const root = article();
    if (!root) return [];
    const out = [];
    let cur = [];
    blocks(root).forEach((el) => {
      if (isBreak(el) && cur.length) { out.push(cur); cur = []; }
      cur.push(el);
    });
    if (cur.length) out.push(cur);
    return out;
  }

  function show(i) {
    idx = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach((group, gi) => group.forEach((el) => el.classList.toggle("pres-hidden", gi !== idx)));
    if (counter) counter.textContent = `${idx + 1} / ${slides.length}`;
    window.scrollTo(0, 0);
    const first = slides[idx] && slides[idx][0];
    if (first) first.scrollIntoView({ block: "start" });
  }

  function enter() {
    slides = build();
    if (!slides.length) return;
    active = true;
    document.body.classList.add("presenting");
    counter = document.createElement("div");
    counter.className = "pres-counter";
    counter.title = kt("pres.counter");
    document.body.appendChild(counter);
    show(0);
  }

  function exit() {
    active = false;
    document.body.classList.remove("presenting");
    document.querySelectorAll(".pres-hidden").forEach((el) => el.classList.remove("pres-hidden"));
    if (counter) counter.remove();
    counter = null;
    if (document.fullscreenElement) document.exitFullscreen();
  }

  function toggle() { active ? exit() : enter(); }

  function typing(e) {
    const t = e.target;
    return t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
  }

  window.addEventListener("keydown", (e) => {
    if (typing(e) || e.ctrlKey || e.metaKey || e.altKey) return;
    if ((e.key === "P" && e.shiftKey) || e.key === "t" || e.key === "T") {
      e.preventDefault(); e.stopImmediatePropagation(); toggle(); return;
    }
    if (!active) return;
    const keys = {
      ArrowRight: () => show(idx + 1), PageDown: () => show(idx + 1), " ": () => show(idx + 1),
      ArrowLeft: () => show(idx - 1), PageUp: () => show(idx - 1),
      Home: () => show(0), End: () => show(slides.length - 1),
      Escape: exit,
      f: () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()),
    };
    if (keys[e.key]) { e.preventDefault(); e.stopImmediatePropagation(); keys[e.key](); return; }
    // block Material's own shortcuts (p/n = previous/next page, s/f = search)
    if (["p", "n", ",", ".", "s", "/"].includes(e.key)) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);

  function addButton() {
    if (document.querySelector(".pres-button")) return;
    const header = document.querySelector(".md-header__inner");
    const search = header && header.querySelector(".md-search");
    if (!header) return;
    const b = document.createElement("button");
    b.type = "button";
    b.className = "md-header__button pres-button";
    b.title = kt("pres.title");
    b.setAttribute("aria-label", b.title);
    b.innerHTML = '<svg viewBox="0 0 24 24" width="24" height="24"><path fill="currentColor" d="M2 3h20v2h-1v11h-6l1.5 4.5-1.9.6L12.9 16h-1.8l-1.7 5.1-1.9-.6L9 16H3V5H2V3m3 2v9h14V5H5Z"/></svg>';
    b.addEventListener("click", toggle);
    header.insertBefore(b, search || null);
  }

  if (typeof document$ !== "undefined") {
    document$.subscribe(() => { if (active) exit(); addButton(); });
  }
})();
