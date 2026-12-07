/* Local editor of the shared map and the curricula. Talks to scripts/map_editor.py. */
(function () {
  "use strict";

  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const PALETTE = ["#1e88e5", "#e53935", "#43a047", "#8e24aa", "#fb8c00", "#00897b", "#d81b60", "#6d4c41"];

  let P = {};            // pid -> structure
  let files = {};        // pid -> file name
  let order = [];        // pid order
  let sel = null;        // selected pid
  let positions = {};    // unit id -> [x, y]  (map.yml)
  let model = null, catalog = [], levels = [];
  let dirty = new Set(), mapDirty = false;
  let cy = null, arrowMode = false, arrowFrom = null;
  // Interface language: Bulgarian source, English via a phrase table from the server.
  let TOOL = [];
  function setTool(map) { TOOL = Object.keys(map || {}).sort((a, b) => b.length - a.length).map((k) => [k, map[k]]); translateDom(document.body); }
  function trText(s) { if (!TOOL.length || !s) return s; for (const [k, v] of TOOL) if (s.includes(k)) s = s.split(k).join(v); return s; }
  function translateDom(root) {
    if (!TOOL.length) return;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n; (n = w.nextNode());) { const t = trText(n.nodeValue); if (t !== n.nodeValue) n.nodeValue = t; }
    root.querySelectorAll("[title],[placeholder]").forEach((el) => {
      for (const a of ["title", "placeholder"]) if (el.hasAttribute(a)) el.setAttribute(a, trText(el.getAttribute(a)));
    });
  }
  

  const byId = (id) => catalog.find((u) => u.id === id) || { id, title: id };
  const label = (id) => { const u = byId(id); return u.title + (u.hidden ? " (скрита)" : ""); };
  const status = (t, cls) => { const el = $("#status"); el.textContent = trText(t); el.className = cls || ""; };
  const isDirty = () => dirty.size > 0 || mapDirty;
  const markPath = () => { dirty.add(sel); status("● незапазени промени"); };
  const markMap = () => { mapDirty = true; status("● незапазени промени"); };

  /* ------------------------------------------------------------ server */
  async function load() {
    const d = await (await fetch("/api/data")).json();
    catalog = d.catalog; levels = d.levels;
    window.KITTIE_I18N = d.js_i18n || {};
    window.kt = (k, kw) => { let s = window.KITTIE_I18N[k] || k; for (const a in (kw || {})) s = s.split("{" + a + "}").join(kw[a]); return s; };
    document.documentElement.lang = d.lang || "bg";
    setTool(d.tool_en);
    P = {}; files = {}; order = [];
    d.paths.forEach((p) => {
      order.push(p.id); files[p.id] = p.file;
      const st = p.struct;
      P[p.id] = {
        title: st.title || p.id, description: st.description || "", color: st.color || "",
        level: st.level || "", order: st.order,
        modules: (st.modules || []).map((m) => ({
          title: m.title || "Модул",
          steps: (m.steps || []).map((s) => (typeof s === "object" && s.choose ? { choose: s.choose.slice() } : s)),
          optional: (m.optional || []).slice(),
        })),
        edges: (st.edges || []).map((e) => e.slice()), hide_edges: (st.hide_edges || []).map((e) => e.slice()),
      };
    });
    positions = d.positions || {};
    model = d.model;
    sel = (d.start && P[d.start]) ? d.start : order[0];
    $("#level").innerHTML = '<option value=""></option>' + levels.map((l) => `<option>${esc(l)}</option>`).join("");
    dirty = new Set(); mapDirty = false;
    renderAll(true);
    status("заредено");
  }

  function payload(extra) {
    return Object.assign({ paths: P, positions }, extra || {});
  }

  async function refreshModel() {
    const d = await (await fetch("/api/model", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload()) })).json();
    model = d.model;
    showErrors(d.errors || []);
    renderGraph(false);
  }

  async function save() {
    readFields();
    const r = await fetch("/api/save", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload({ dirty: [...dirty], save_map: mapDirty })) });
    const d = await r.json();
    if (!r.ok) { showErrors(d.errors || [d.error]); status("Не е запазено — вижте грешките", "err"); return; }
    showErrors([]);
    dirty = new Set(); mapDirty = false;
    status("✓ Запазено: " + (d.saved.length ? d.saved.join(", ") : "няма промени"));
    order.forEach((pid) => { files[pid] = files[pid] || `paths/${pid}.yml`; });
    renderPathCard();
  }

  function showErrors(errs) {
    $("#errors").innerHTML = errs.length ? errs.map((e) => `<div class="err">• ${esc(e)}</div>`).join("") : "няма";
  }

  /* ------------------------------------------------------------- graph */
  function capturePositions() {
    if (!cy) return;
    cy.nodes(".unit").forEach((n) => { const p = n.position(); positions[n.id()] = [Math.round(p.x), Math.round(p.y)]; });
  }

  function applyFocus() {
    if (!cy) return;
    const on = $("#focus-only").checked;
    cy.batch(() => {
      cy.nodes(".unit").forEach((n) => n.toggleClass("faded", on && !n.data("paths").includes(sel)));
      cy.edges().forEach((e) => {
        e.toggleClass("faded", on && e.data("path") !== sel);
        e.toggleClass("focused", on && e.data("path") === sel);
      });
    });
    $("#legend").innerHTML = CMap.legendHtml(model, sel);
  }

  function renderGraph(fit) {
    const els = CMap.elements(model);
    if (!cy) {
      cy = cytoscape({
        container: $("#cy"), elements: els,
        style: CMap.style().concat([{ selector: "node.arrow-from", style: { "overlay-color": "#ff6e42", "overlay-opacity": 0.35 } }]),
        layout: { name: "preset" }, wheelSensitivity: 0.25, minZoom: 0.1, maxZoom: 3,
      });
      bindGraph();
    } else {
      const pan = cy.pan(), zoom = cy.zoom();
      cy.elements().remove();
      cy.add(els);
      if (!fit) cy.viewport({ zoom, pan });
    }
    applyFocus();
    if (fit) cy.fit(undefined, 40);
  }

  function bindGraph() {
    cy.on("grab", "node.unit", () => { if (!Object.keys(positions).length) capturePositions(); });
    cy.on("dragfree", "node.unit", () => { capturePositions(); markMap(); });
    cy.on("tap", "node.unit", (ev) => {
      if (!arrowMode) return;
      const id = ev.target.id();
      if (!arrowFrom) { arrowFrom = id; ev.target.addClass("arrow-from"); status("Изберете единицата, към която сочи стрелката"); return; }
      if (arrowFrom !== id) addEdge(arrowFrom, id);
      cy.nodes().removeClass("arrow-from");
      arrowFrom = null;
    });
    cy.on("cxttap", "edge", (ev) => {
      const d = ev.target.data();
      if (d.path !== sel) { status(`Стрелката е от друга програма — изберете „${P[d.path].title}“, за да я промените`, "err"); return; }
      const st = P[sel];
      if (d.kind === "extra") st.edges = st.edges.filter((e) => !(e[0] === d.source && e[1] === d.target));
      else st.hide_edges.push([d.source, d.target]);
      markPath(); renderHiddenEdges(); refreshModel();
    });
  }

  function addEdge(a, b) {
    const st = P[sel];
    const inPath = (id) => pathUnits(st).has(id);
    if (!inPath(a) || !inPath(b)) { status("И двете единици трябва да са в избраната програма", "err"); return; }
    const h = st.hide_edges.findIndex((e) => e[0] === a && e[1] === b);
    if (h >= 0) st.hide_edges.splice(h, 1);
    else if (!st.edges.some((e) => e[0] === a && e[1] === b)) st.edges.push([a, b]);
    markPath(); renderHiddenEdges(); refreshModel();
  }

  /* ------------------------------------------------------------- panel */
  function pathUnits(st) {
    const ids = new Set();
    st.modules.forEach((m) => {
      m.steps.forEach((s) => (typeof s === "object" ? s.choose.forEach((x) => ids.add(x)) : ids.add(s)));
      m.optional.forEach((x) => ids.add(x));
    });
    return ids;
  }

  function renderAll(fit) {
    $("#path-select").innerHTML = order.map((pid) => `<option value="${pid}"${pid === sel ? " selected" : ""}>${esc(P[pid].title)}</option>`).join("");
    renderPathCard();
    renderModules();
    renderHiddenEdges();
    renderGraph(fit);
    translateDom(document.body);
  }

  function renderPathCard() {
    const st = P[sel];
    const col = st.color || PALETTE[order.indexOf(sel) % PALETTE.length];
    $("#title").value = st.title;
    $("#description").value = st.description;
    $("#color").value = col;
    $("#level").value = st.level || "";
    $("#order").value = st.order != null ? st.order : "";
    document.querySelector(".path-card").style.setProperty("--route", col);
    $("#file-name").textContent = files[sel] ? "файл: " + files[sel] : "нов файл: paths/" + sel + ".yml (създава се при запис)";
  }

  function readFields() {
    if (!sel) return;
    const st = P[sel];
    st.title = $("#title").value.trim();
    st.description = $("#description").value.trim();
    st.level = $("#level").value;
    st.order = $("#order").value ? +$("#order").value : null;
  }

  function renderModules() {
    const st = P[sel];
    const opts = () => {
      const used = pathUnits(st);
      return catalog.filter((u) => !used.has(u.id)).map((u) => `<option value="${u.id}">${esc(label(u.id))}</option>`).join("");
    };
    let n = 0;
    $("#modules").innerHTML = st.modules.map((m, mi) => {
      const steps = m.steps.map((s, si) => {
        n += 1;
        const alts = typeof s === "object" ? s.choose : [s];
        const names = alts.map((id, ai) => `<span class="alt">${alts.length > 1 ? "◇ " : ""}${esc(label(id))}` +
          (alts.length > 1 ? ` <button class="mini" data-act="del-alt" data-m="${mi}" data-s="${si}" data-a="${ai}" title="Махни алтернативата">✕</button>` : "") + `</span>`).join("");
        return `<div class="step"><span class="num">${n}.</span><span class="names">${names}
            <select class="alt-add" data-act="add-alt" data-m="${mi}" data-s="${si}"><option value="">＋ алтернатива (по избор)…</option>${opts()}</select></span>
          <button class="mini" data-act="up" data-m="${mi}" data-s="${si}" title="Нагоре">↑</button>
          <button class="mini" data-act="down" data-m="${mi}" data-s="${si}" title="Надолу">↓</button>
          <button class="mini" data-act="to-opt" data-m="${mi}" data-s="${si}" title="Направи допълнителна">◌</button>
          <button class="mini" data-act="del" data-m="${mi}" data-s="${si}" title="Махни от програмата">✕</button></div>`;
      }).join("");
      const opt = m.optional.map((id, oi) => `<div class="step optional"><span class="num">◌</span><span class="names">${esc(label(id))}</span>
          <button class="mini" data-act="opt-to-step" data-m="${mi}" data-o="${oi}" title="Направи стъпка">↥</button>
          <button class="mini" data-act="del-opt" data-m="${mi}" data-o="${oi}" title="Махни">✕</button></div>`).join("");
      return `<div class="module"><div class="module-head">
          <input value="${esc(m.title)}" data-act="rename" data-m="${mi}">
          <button class="mini" data-act="mod-up" data-m="${mi}" title="Модулът нагоре">↑</button>
          <button class="mini" data-act="mod-down" data-m="${mi}" title="Модулът надолу">↓</button>
          <button class="mini" data-act="mod-del" data-m="${mi}" title="Изтрий модула">🗑</button></div>${steps}${opt}</div>`;
    }).join("") || '<p class="hint">Няма модули — добавете първия.</p>';
    setTimeout(() => translateDom($("#panel")), 0);
    $("#target-module").innerHTML = st.modules.map((m, i) => `<option value="${i}">в модул: ${esc(m.title)}</option>`).join("");
    renderUnitSelect();
  }

  function renderUnitSelect() {
    const used = pathUnits(P[sel]);
    const q = $("#unit-filter").value.toLowerCase();
    $("#unit-select").innerHTML = catalog
      .filter((u) => !used.has(u.id) && (!q || (u.title + " " + u.id + " " + u.type).toLowerCase().includes(q)))
      .map((u) => `<option value="${u.id}">[${esc(u.type)}] ${esc(label(u.id))}</option>`).join("");
  }

  function renderHiddenEdges() {
    const st = P[sel], el = $("#hidden-edges");
    el.innerHTML = st.hide_edges.length ? st.hide_edges.map((e, i) =>
      `<div>${esc(label(e[0]))} → ${esc(label(e[1]))} <button class="mini" data-unhide="${i}" title="Покажи отново">↺</button></div>`).join("") : "няма";
  }

  function structureChanged() { markPath(); renderModules(); renderHiddenEdges(); refreshModel(); }

  $("#modules").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-act]");
    if (!b) return;
    const st = P[sel], mi = +b.dataset.m, si = +b.dataset.s, m = st.modules[mi];
    const swap = (arr, i, j) => { if (j < 0 || j >= arr.length) return; [arr[i], arr[j]] = [arr[j], arr[i]]; };
    switch (b.dataset.act) {
      case "up": swap(m.steps, si, si - 1); break;
      case "down": swap(m.steps, si, si + 1); break;
      case "del": m.steps.splice(si, 1); break;
      case "to-opt": { const s = m.steps.splice(si, 1)[0]; (typeof s === "object" ? s.choose : [s]).forEach((x) => m.optional.push(x)); break; }
      case "del-alt": { const s = m.steps[si]; s.choose.splice(+b.dataset.a, 1); if (s.choose.length === 1) m.steps[si] = s.choose[0]; break; }
      case "opt-to-step": m.steps.push(m.optional.splice(+b.dataset.o, 1)[0]); break;
      case "del-opt": m.optional.splice(+b.dataset.o, 1); break;
      case "mod-up": swap(st.modules, mi, mi - 1); break;
      case "mod-down": swap(st.modules, mi, mi + 1); break;
      case "mod-del":
        if (m.steps.length || m.optional.length) { status("Първо махнете единиците от модула", "err"); return; }
        st.modules.splice(mi, 1); break;
      default: return;
    }
    structureChanged();
  });
  $("#modules").addEventListener("change", (e) => {
    const t = e.target, st = P[sel];
    if (t.dataset.act === "rename") { st.modules[+t.dataset.m].title = t.value; markPath(); refreshModel(); }
    if (t.dataset.act === "add-alt" && t.value) {
      const m = st.modules[+t.dataset.m], si = +t.dataset.s, s = m.steps[si];
      m.steps[si] = typeof s === "object" ? { choose: s.choose.concat([t.value]) } : { choose: [s, t.value] };
      structureChanged();
    }
  });

  function addUnit(asOptional) {
    const id = $("#unit-select").value;
    if (!id) { status("Изберете единица от списъка", "err"); return; }
    const st = P[sel];
    if (!st.modules.length) st.modules.push({ title: "Модул 1", steps: [], optional: [] });
    const m = st.modules[+$("#target-module").value || 0];
    (asOptional ? m.optional : m.steps).push(id);
    structureChanged();
  }
  $("#add-step").onclick = () => addUnit(false);
  $("#add-optional").onclick = () => addUnit(true);
  $("#unit-filter").oninput = renderUnitSelect;
  $("#add-module").onclick = () => { P[sel].modules.push({ title: "Модул " + (P[sel].modules.length + 1), steps: [], optional: [] }); structureChanged(); };
  $("#hidden-edges").addEventListener("click", (e) => {
    const b = e.target.closest("[data-unhide]");
    if (!b) return;
    P[sel].hide_edges.splice(+b.dataset.unhide, 1);
    markPath(); renderHiddenEdges(); refreshModel();
  });

  ["#title", "#description", "#level", "#order"].forEach((s) => $(s).addEventListener("input", () => { readFields(); markPath(); }));
  $("#title").addEventListener("change", () => { renderAll(false); refreshModel(); });
  $("#description").addEventListener("change", refreshModel);
  $("#color").addEventListener("input", () => {
    P[sel].color = $("#color").value;
    document.querySelector(".path-card").style.setProperty("--route", P[sel].color);
    markPath();
  });
  $("#color").addEventListener("change", refreshModel);

  $("#path-select").onchange = (e) => { readFields(); sel = e.target.value; renderAll(false); };
  $("#create-path").onclick = () => {
    const id = $("#new-id").value.trim().toLowerCase(), title = $("#new-title").value.trim();
    if (!/^[a-z0-9][a-z0-9-]{1,40}$/.test(id)) { status("Идентификаторът: малки латински букви, цифри и тирета (напр. vision)", "err"); return; }
    if (P[id]) { status("Вече има програма с този идентификатор", "err"); return; }
    if (!title) { status("Въведете заглавие", "err"); return; }
    readFields();
    P[id] = { title, description: "", color: PALETTE[order.length % PALETTE.length], level: "", order: order.length + 1,
      modules: [{ title: "Модул 1", steps: [], optional: [] }], edges: [], hide_edges: [] };
    order.push(id); sel = id; dirty.add(id);
    $("#new-id").value = ""; $("#new-title").value = ""; $("#new-path").open = false;
    status("● нова програма — добавете единици и натиснете „Запази“");
    renderAll(false); refreshModel();
  };

  $("#focus-only").onchange = applyFocus;
  $("#legend").addEventListener("click", (e) => {
    const li = e.target.closest(".cmap-legend__item");
    if (li && !e.target.closest("a")) { readFields(); sel = li.dataset.path; renderAll(false); }
  });
  $("#auto").onclick = async () => {
    positions = {}; markMap();
    await refreshModel();
    cy.fit(undefined, 40);
    status("● подредено по сходство — натиснете „Запази“, за да остане");
  };
  $("#fit").onclick = () => cy.fit(undefined, 40);
  $("#arrow-mode").onclick = () => {
    arrowMode = !arrowMode; arrowFrom = null;
    cy.nodes().removeClass("arrow-from");
    $("#arrow-mode").classList.toggle("active", arrowMode);
    cy.autoungrabify(arrowMode);
    status(arrowMode ? "Режим стрелка (за избраната програма): кликнете единица-начало" : (isDirty() ? "● незапазени промени" : ""));
  };
  $("#save").onclick = save;
  window.addEventListener("keydown", (e) => { if ((e.ctrlKey || e.metaKey) && e.key === "s") { e.preventDefault(); save(); } });
  window.addEventListener("beforeunload", (e) => { if (isDirty()) { e.preventDefault(); e.returnValue = ""; } });

  load();
})();
