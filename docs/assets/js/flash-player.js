/* Flash (.swf) playback with Ruffle — a Flash Player emulator written in Rust
 * (WebAssembly). Ruffle is loaded only on pages that contain a .swf unit.
 * Markup from hooks/catalog.py: <div class="swf-player" data-src="x.swf" data-ruffle="…/ruffle.js">
 */
(function () {
  "use strict";
  let loading = null;
  const kt = (k, kw) => (window.kt ? window.kt(k, kw) : k);

  function loadRuffle(url) {
    if (window.RufflePlayer && window.RufflePlayer.newest) return Promise.resolve();
    if (!loading) {
      window.RufflePlayer = window.RufflePlayer || {};
      window.RufflePlayer.config = Object.assign({
        autoplay: "on", unmuteOverlay: "visible", letterbox: "on",
        warnOnUnsupportedContent: false, contextMenu: "on", splashScreen: true,
      }, window.RufflePlayer.config || {});
      loading = new Promise((resolve, reject) => {
        const s = document.createElement("script");
        s.src = new URL(url, location.href).href;
        s.onload = resolve;
        s.onerror = () => reject(new Error("Ruffle не може да бъде зареден"));
        document.head.appendChild(s);
      });
    }
    return loading;
  }

  async function mount(el) {
    if (el.dataset.ready) return;
    el.dataset.ready = "1";
    try {
      await loadRuffle(el.dataset.ruffle);
      const player = window.RufflePlayer.newest().createPlayer();
      player.style.width = "100%";
      player.style.height = "100%";
      el.innerHTML = "";
      el.appendChild(player);
      await player.ruffle().load(new URL(el.dataset.src, location.href).href);
    } catch (e) {
      console.error("flash", e);
      el.innerHTML = `<div class="swf-player__placeholder">${kt("flash.error")}</div>`;
    }
  }

  function mountAll() { document.querySelectorAll(".swf-player[data-src]").forEach(mount); }
  if (typeof document$ !== "undefined") document$.subscribe(mountAll);
  else document.addEventListener("DOMContentLoaded", mountAll);
})();

/* Click an image in a lesson to see it full size (useful for slides with many pictures). */
(function () {
  "use strict";
  let box = null;
  function close() { if (box) { box.remove(); box = null; } }
  document.addEventListener("click", (e) => {
    const img = e.target.closest && e.target.closest(".md-content article img, .md-content .md-typeset img");
    if (img && (img.closest("a") || img.closest(".unit-box") || img.closest(".cmap"))) return;
    if (box && (e.target === box || e.target.closest(".zoom-box"))) { close(); return; }
    if (!img || document.body.classList.contains("presenting")) return;
    box = document.createElement("div");
    box.className = "zoom-box";
    box.title = window.kt ? window.kt("zoom.close") : "";
    box.innerHTML = `<img src="${img.currentSrc || img.src}" alt="${img.alt || ""}">`;
    document.body.appendChild(box);
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });
})();
