/* Inline PDF preview with PDF.js (works on phones and inside presentation mode).
 * Markup produced by hooks/catalog.py:  <div class="pdf-viewer" data-src="file.pdf"></div>
 * Pages are rendered lazily as they scroll into view.
 */
(function () {
  "use strict";
  const kt = (k, kw) => (window.kt ? window.kt(k, kw) : k);

  const VENDOR = new URL("../vendor/", document.currentScript.src).href;
  let lib = null;

  async function pdfjs() {
    if (!lib) {
      lib = await import(VENDOR + "pdf.min.js");
      lib.GlobalWorkerOptions.workerSrc = VENDOR + "pdf.worker.min.js";
    }
    return lib;
  }

  async function mount(el) {
    if (el.dataset.ready) return;
    el.dataset.ready = "1";
    const src = new URL(el.dataset.src, location.href).href;
    el.innerHTML =
      '<div class="pdf-viewer__bar">' +
      `<button type="button" data-z="-1" title="${kt("pdf.zoomout")}">－</button>` +
      `<button type="button" data-z="0" title="${kt("pdf.fit")}">⇔</button>` +
      `<button type="button" data-z="1" title="${kt("pdf.zoomin")}">＋</button>` +
      `<button type="button" data-full>${kt("pdf.full")}</button>` +
      `<span class="pdf-viewer__info">${kt("pdf.loading")}</span></div>` +
      '<div class="pdf-viewer__pages"></div>';
    const info = el.querySelector(".pdf-viewer__info");
    const pagesEl = el.querySelector(".pdf-viewer__pages");
    let doc;
    try {
      doc = await (await pdfjs()).getDocument(src).promise;
    } catch (e) {
      info.textContent = kt("pdf.error");
      console.error("pdf preview", e);
      return;
    }
    let zoom = 1; // relative to fit-width
    const first = await doc.getPage(1);
    const base = first.getViewport({ scale: 1 });
    const slots = [];

    function scale() { return ((pagesEl.clientWidth - 2) / base.width) * zoom; }

    function layout() {
      const s = scale();
      slots.forEach((slot) => {
        slot.style.width = Math.floor(base.width * s) + "px";
        slot.style.height = Math.floor(base.height * s) + "px";
        slot.dataset.rendered = "";
        slot.innerHTML = "";
      });
      slots.forEach((slot) => io.unobserve(slot));
      slots.forEach((slot) => io.observe(slot));
    }

    async function render(slot) {
      if (slot.dataset.rendered) return;
      slot.dataset.rendered = "1";
      const page = await doc.getPage(+slot.dataset.page);
      const vp = page.getViewport({ scale: scale() });
      const ratio = window.devicePixelRatio || 1;
      const canvas = document.createElement("canvas");
      canvas.width = Math.floor(vp.width * ratio);
      canvas.height = Math.floor(vp.height * ratio);
      canvas.style.width = Math.floor(vp.width) + "px";
      canvas.style.height = Math.floor(vp.height) + "px";
      slot.innerHTML = "";
      slot.appendChild(canvas);
      await page.render({ canvasContext: canvas.getContext("2d"), viewport: vp,
        transform: ratio !== 1 ? [ratio, 0, 0, ratio, 0, 0] : null }).promise;
    }

    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) {
          render(en.target);
          info.textContent = kt("pdf.page", { n: en.target.dataset.page, t: doc.numPages });
        }
      });
    }, { root: null, rootMargin: "400px 0px" });

    for (let i = 1; i <= doc.numPages; i++) {
      const slot = document.createElement("div");
      slot.className = "pdf-viewer__page";
      slot.dataset.page = i;
      pagesEl.appendChild(slot);
      slots.push(slot);
    }
    info.textContent = kt("pdf.pages", { t: doc.numPages });
    layout();

    el.querySelector(".pdf-viewer__bar").addEventListener("click", (e) => {
      if (e.target.dataset && "full" in e.target.dataset) {
        if (document.fullscreenElement) document.exitFullscreen();
        else el.requestFullscreen && el.requestFullscreen();
        return;
      }
      const z = e.target.dataset && e.target.dataset.z;
      if (z === undefined) return;
      zoom = z === "0" ? 1 : Math.max(0.4, Math.min(3, zoom * (z === "1" ? 1.25 : 0.8)));
      layout();
    });
    el.addEventListener("fullscreenchange", () => setTimeout(layout, 100));
    let t = null;
    window.addEventListener("resize", () => { clearTimeout(t); t = setTimeout(layout, 250); });
  }

  function mountAll() { document.querySelectorAll(".pdf-viewer[data-src]").forEach(mount); }
  if (typeof document$ !== "undefined") document$.subscribe(mountAll);
  else document.addEventListener("DOMContentLoaded", mountAll);
})();
