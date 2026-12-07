/* The shared curriculum map ("metro map") rendered with Cytoscape.js.
 *
 * One space with all methodological units, placed by similarity; every
 * curriculum is a coloured route through it. The legend below the map shows
 * each route's colour, title and description; clicking it highlights the
 * route. Units that are the next step (according to the learner's
 * "Готово ✓" marks) glow.
 *
 * Model: hooks/annlib.py:global_model(), embedded as
 * <script type="application/json" class="cmap-data">. Reused by the editor.
 */
(function () {
  "use strict";

  function css(name, fallback) {
    const v = getComputedStyle(document.body || document.documentElement).getPropertyValue(name).trim();
    return v || fallback;
  }
  function palette() {
    return {
      fg: css("--md-default-fg-color", "#222"),
      fgLight: css("--md-default-fg-color--light", "#777"),
      bg: css("--md-default-bg-color", "#fff"),
      accent: css("--md-accent-fg-color", "#ff6e42"),
    };
  }
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const kt = (k, kw) => (window.kt ? window.kt(k, kw) : k);
  const SHAPE = { "ellipse": "●", "round-rectangle": "■", "rectangle": "■", "diamond": "◆", "hexagon": "⬢",
    "triangle": "▲", "barrel": "▮", "star": "★", "octagon": "⯃", "vee": "▼" };
  const doneSet = () => (window.ANN && ANN.done ? ANN.done() : new Set());

  /* ------------------------------------------------------------ elements */
  function elements(model) {
    const els = [];
    model.nodes.forEach((n) => {
      const cls = ["unit"];
      if (n.locked) cls.push("locked");
      if (n.paths.length > 1) cls.push("shared");
      els.push({ group: "nodes", data: Object.assign({}, n, { label: (n.locked ? "🔒 " : "") + n.title }),
        classes: cls.join(" "), position: { x: n.x, y: n.y } });
    });
    model.edges.forEach((e, i) => {
      els.push({ group: "edges", classes: "route edge-" + e.kind,
        data: { id: "e" + i, source: e.source, target: e.target, kind: e.kind, path: e.path, color: e.color } });
    });
    return els;
  }

  function style() {
    const c = palette();
    return [
      { selector: "node.unit", style: {
        "shape": "data(shape)", "width": 44, "height": 44,
        "background-color": c.bg, "border-width": 5, "border-color": "data(color)",
        "label": "data(label)", "color": c.fg, "font-size": 13, "font-family": "Roboto, sans-serif",
        "text-valign": "bottom", "text-margin-y": 6, "text-wrap": "wrap", "text-max-width": 160,
        "text-background-color": c.bg, "text-background-opacity": 0.85, "text-background-padding": 2,
      } },
      { selector: "node.unit.done", style: { "background-color": "#43a047" } },
      { selector: "node.unit.locked", style: { "background-color": "#c9c9c9", "border-color": "#9e9e9e", "opacity": 0.75, "color": c.fgLight } },
      { selector: "node.unit.next", style: {
        "underlay-color": c.accent, "underlay-opacity": 0.45, "underlay-padding": 10, "underlay-shape": "ellipse",
        "font-weight": "bold",
      } },
      { selector: "edge.route", style: {
        "width": 4, "curve-style": "bezier", "control-point-step-size": 14,
        "line-color": "data(color)", "target-arrow-color": "data(color)",
        "target-arrow-shape": "triangle", "arrow-scale": 0.9, "opacity": 0.85,
      } },
      { selector: "edge.edge-opt", style: { "line-style": "dashed", "width": 2.5 } },
      { selector: "edge.edge-extra", style: { "line-style": "dotted", "width": 3 } },
      { selector: ".faded", style: { "opacity": 0.12 } },
      { selector: "edge.focused", style: { "width": 6, "opacity": 1, "z-index": 10 } },
      { selector: "node.unit:selected", style: { "overlay-color": c.accent, "overlay-opacity": 0.2 } },
    ];
  }

  /* ----------------------------------------------------- "what is next" */
  function nextUnits(model, focus) {
    const done = doneSet();
    const locked = new Set(model.nodes.filter((n) => n.locked).map((n) => n.id));
    const out = new Set();
    model.paths.forEach((p) => {
      if (focus && p.id !== focus) return;
      const st = p.steps.find((units) => !units.some((u) => done.has(u)));
      if (st) st.forEach((u) => { if (!locked.has(u)) out.add(u); });
    });
    return out;
  }

  /* ---------------------------------------------------------------- legend */
  function legendHtml(model, focus) {
    const done = doneSet();
    const items = model.paths.map((p) => {
      const all = p.steps.length;
      const fin = p.steps.filter((units) => units.some((u) => done.has(u))).length;
      return `<li class="cmap-legend__item${p.id === focus ? " is-focus" : ""}" data-path="${esc(p.id)}" style="--route:${esc(p.color)}" tabindex="0">
        <span class="cmap-legend__swatch"></span>
        <div class="cmap-legend__body">
          <div class="cmap-legend__title">${esc(p.title)}</div>
          ${p.description ? `<div class="cmap-legend__desc">${esc(p.description)}</div>` : ""}
          <div class="cmap-legend__meta">${kt("map.steps", { n: all })}${fin ? " · " + kt("map.done", { n: fin }) : ""}${p.href ? ` · <a href="${esc(p.href)}">${kt("map.goto")}</a>` : ""}</div>
        </div></li>`;
    }).join("");
    return `<div class="cmap-legend__head"><strong>${kt("map.curricula")}</strong>
      <button type="button" class="cmap-legend__all"${focus ? "" : " hidden"}>${kt("map.showall")}</button>
      <span class="cmap-legend__hint">${kt("map.hint")}</span></div>
      <ul class="cmap-legend__list">${items}</ul>`;
  }

  /* ---------------------------------------------------------------- viewer */
  function mount(container, model) {
    if (typeof cytoscape === "undefined") return;
    let focus = model.focus || null;
    container.innerHTML = "";
    const bar = document.createElement("div");
    bar.className = "cmap__bar";
    bar.innerHTML =
      (model.runTitle ? `<strong class="cmap__run">${esc(model.runTitle)}</strong>` : "") +
      `<button type="button" data-act="in" title="${kt("map.zoomin")}">＋</button>` +
      `<button type="button" data-act="out" title="${kt("map.zoomout")}">－</button>` +
      `<button type="button" data-act="fit" title="${kt("map.fit")}">⤢</button>` +
      `<button type="button" data-act="full" title="${kt("map.full")}">⛶</button>` +
      `<span class="cmap__legend">${(model.types || []).filter((tp) => model.nodes.some((n) => n.type === tp.name)).map((tp) => `${SHAPE[tp.shape] || "●"} ${esc(tp.name)}`).join(" ")} · ${kt("map.border")}</span>`;
    const canvas = document.createElement("div");
    canvas.className = "cmap__canvas";
    const tip = document.createElement("div");
    tip.className = "cmap__tip";
    tip.hidden = true;
    const legend = document.createElement("div");
    legend.className = "cmap-legend";
    container.append(bar, canvas, tip, legend);

    const cy = cytoscape({
      container: canvas, elements: elements(model), style: style(),
      layout: { name: "preset", fit: true, padding: 40 },
      userZoomingEnabled: false, boxSelectionEnabled: false, autoungrabify: true,
      minZoom: 0.1, maxZoom: 3,
    });

    function fitView() {
      const target = focus ? cy.nodes().filter((n) => n.data("paths").includes(focus)) : cy.nodes();
      cy.fit(target.length ? target : undefined, 40);
      if (cy.zoom() > 1.3) { cy.zoom(1.3); cy.center(target); }
    }
    function autoHeight() {
      if (document.fullscreenElement || !canvas.clientWidth) return;
      const bb = cy.nodes().boundingBox();
      const h = Math.max(340, Math.min(window.innerHeight * 0.75, (canvas.clientWidth * bb.h) / Math.max(bb.w, 1) + 80));
      canvas.style.height = h + "px";
      cy.resize();
      fitView();
    }

    function refresh() {
      const done = doneSet();
      const next = nextUnits(model, focus);
      cy.batch(() => {
        cy.nodes(".unit").forEach((n) => {
          n.toggleClass("done", done.has(n.id()) && !n.hasClass("locked"));
          n.toggleClass("next", next.has(n.id()));
          n.toggleClass("faded", !!focus && !n.data("paths").includes(focus));
        });
        cy.edges().forEach((e) => {
          e.toggleClass("faded", !!focus && e.data("path") !== focus);
          e.toggleClass("focused", !!focus && e.data("path") === focus);
        });
      });
      legend.innerHTML = legendHtml(model, focus);
    }
    function setFocus(pid) {
      focus = focus === pid ? null : pid;
      refresh();
      fitView();
    }

    legend.addEventListener("click", (e) => {
      if (e.target.closest("a")) return;
      if (e.target.closest(".cmap-legend__all")) { focus = null; refresh(); fitView(); return; }
      const li = e.target.closest(".cmap-legend__item");
      if (li) setFocus(li.dataset.path);
    });
    legend.addEventListener("keydown", (e) => {
      const li = e.target.closest(".cmap-legend__item");
      if (li && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); setFocus(li.dataset.path); }
    });

    cy.on("mouseover", "node.unit", (ev) => {
      const d = ev.target.data();
      canvas.style.cursor = d.url ? "pointer" : "default";
      const routes = d.paths.map((pid) => {
        const p = model.paths.find((x) => x.id === pid);
        const st = d.steps[pid];
        return `<span style="color:${esc(p.color)}">●</span> ${esc(p.title.split(" — ")[0])}${st ? " — " + kt("map.step", { n: st }) : " — " + kt("map.optional")}`;
      }).join("<br>");
      tip.innerHTML = `<strong>${esc(d.title)}</strong><br>${esc(d.icon)} ${esc(d.type)} · <span style="color:${esc(d.color)}">${esc(d.levelLabel)}</span>` +
        (d.time ? ` · ⏱ ${esc(d.time)}` : "") + `<br>${routes}` +
        (d.locked ? "<br>" + kt("map.locked") : (d.external ? "<br>" + kt("map.external") : ""));
      tip.hidden = false;
      const p = ev.renderedPosition;
      tip.style.left = Math.min(p.x + 16, canvas.clientWidth - 260) + "px";
      tip.style.top = p.y + 16 + bar.offsetHeight + "px";
    });
    cy.on("mouseout", "node.unit", () => { tip.hidden = true; canvas.style.cursor = ""; });
    cy.on("tap", "node.unit", (ev) => {
      const d = ev.target.data();
      if (!d.url) return;
      if (d.external) window.open(d.url, "_blank", "noopener");
      else window.location.href = d.url;
    });

    bar.addEventListener("click", (e) => {
      const act = e.target.dataset && e.target.dataset.act;
      const mid = { x: cy.width() / 2, y: cy.height() / 2 };
      if (act === "in") cy.zoom({ level: cy.zoom() * 1.25, renderedPosition: mid });
      if (act === "out") cy.zoom({ level: cy.zoom() / 1.25, renderedPosition: mid });
      if (act === "fit") fitView();
      if (act === "full") {
        if (document.fullscreenElement) document.exitFullscreen();
        else if (container.requestFullscreen) container.requestFullscreen();
      }
    });
    container.addEventListener("fullscreenchange", () => setTimeout(() => { cy.resize(); fitView(); }, 100));
    document.addEventListener("ann:done-changed", refresh);

    refresh();
    autoHeight();
    container._cy = cy;
    container._restyle = () => cy.style().fromJson(style()).update();
    return cy;
  }

  // Draw maps when they first become visible.
  const io = new IntersectionObserver((entries) => {
    entries.forEach((en) => {
      if (!en.isIntersecting || en.target._cy) return;
      io.unobserve(en.target);
      const data = en.target.nextElementSibling;
      if (!data || !data.classList.contains("cmap-data")) return;
      try { mount(en.target, JSON.parse(data.textContent)); }
      catch (e) { console.error("curriculum map", e); }
    });
  });
  function mountAll() {
    document.querySelectorAll(".cmap").forEach((el) => { if (!el._cy) io.observe(el); });
  }

  new MutationObserver(() => {
    document.querySelectorAll(".cmap").forEach((el) => el._restyle && el._restyle());
  }).observe(document.body, { attributes: true, attributeFilter: ["data-md-color-scheme"] });

  window.CMap = { elements, style, nextUnits, legendHtml, mount };
  if (typeof document$ !== "undefined") document$.subscribe(mountAll);
  else document.addEventListener("DOMContentLoaded", mountAll);
})();
