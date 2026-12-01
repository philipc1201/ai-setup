/* Runs inside the headless browser after fonts load.
   1. Shrinks every [data-fit] element until its text fits its box (down to data-fit-min, default 0.6).
   2. Writes a JSON QA report into a hidden pre#qa-report (read by render.py via --dump-dom). */
(function () {
  // Canvas size comes from the body attributes: in --dump-dom mode the window viewport
  // is smaller than --window-size, while the page itself is fixed-size.
  var b = document.body;
  var W = parseFloat(b.getAttribute('data-w')) || window.innerWidth;
  var H = parseFloat(b.getAttribute('data-h')) || window.innerHeight;
  var mode = b.getAttribute('data-safe-mode') || 'none';
  var safeTop = parseFloat(b.getAttribute('data-safe-top') || '0');
  var safeBottom = parseFloat(b.getAttribute('data-safe-bottom') || '0');
  var report = { viewport: [W, H], safe: { mode: mode, top: safeTop, bottom: safeBottom },
                 fonts: [], fitted: [], boxes: [], warnings: [] };

  function label(el) { return el.getAttribute('data-qa') || el.className || el.tagName; }

  function textRect(el) {
    var r = document.createRange();
    r.selectNodeContents(el);
    var rect = r.getBoundingClientRect();
    if (rect.width === 0 && rect.height === 0) rect = el.getBoundingClientRect();
    return rect;
  }

  function fit() {
    var els = document.querySelectorAll('[data-fit]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      var fs = parseFloat(getComputedStyle(el).fontSize), start = fs;
      var min = start * parseFloat(el.getAttribute('data-fit-min') || '0.6');
      var guard = 0;
      while (el.scrollWidth > el.clientWidth + 1 && fs > min && guard < 400) {
        fs -= 1; el.style.fontSize = fs + 'px'; guard++;
      }
      if (fs !== start) report.fitted.push({ el: label(el), from: start, to: fs });
      if (el.scrollWidth > el.clientWidth + 1)
        report.warnings.push('overflow: "' + label(el) + '" still wider than its box at ' + fs + 'px');
    }
  }

  function check() {
    document.fonts.forEach(function (f) {
      report.fonts.push({ family: f.family.replace(/"/g, ''), weight: f.weight, status: f.status });
      if (f.status === 'error')
        report.warnings.push('font failed to load: ' + f.family + ' (fallback font used)');
    });

    var imgs = document.querySelectorAll('img');
    for (var i = 0; i < imgs.length; i++) {
      if (!imgs[i].complete || imgs[i].naturalWidth === 0)
        report.warnings.push('image failed to load: ' + (imgs[i].getAttribute('data-qa') || imgs[i].src));
    }

    var items = document.querySelectorAll('[data-qa]');
    var boxes = [];
    for (var j = 0; j < items.length; j++) {
      var el = items[j];
      if (el.classList.contains('bg')) continue;
      var isImg = el.tagName === 'IMG';
      // r = ink-ish text extent (font content area), used for canvas and safe-area checks.
      // Overlap uses the text's horizontal extent with the element's line-height extent,
      // because tight display line-height (1.3) makes content areas of stacked lines touch.
      var r = isImg ? el.getBoundingClientRect() : textRect(el);
      if (r.width === 0 || r.height === 0) continue;
      var eb = el.getBoundingClientRect();
      var box = { el: label(el), x: Math.round(r.left), y: Math.round(r.top),
                  w: Math.round(r.width), h: Math.round(r.height), text: !isImg,
                  ly: Math.round(isImg ? r.top : Math.max(r.top, eb.top)),
                  lh: Math.round(isImg ? r.height : Math.min(r.bottom, eb.bottom) - Math.max(r.top, eb.top)) };
      boxes.push(box);
      if (r.left < -0.5 || r.top < -0.5 || r.right > W + 0.5 || r.bottom > H + 0.5)
        report.warnings.push('clipped by canvas edge: ' + box.el);
      if (!isImg && mode === 'story' && (r.top < safeTop - 0.5 || r.bottom > H - safeBottom + 0.5))
        report.warnings.push('text outside story safe area: ' + box.el + ' (y ' + box.y + ' to ' + (box.y + box.h) + ')');
    }
    // Overlap between separate text or logo boxes (nested elements are skipped).
    for (var a = 0; a < boxes.length; a++) {
      for (var c = a + 1; c < boxes.length; c++) {
        var p = boxes[a], q = boxes[c];
        var ox = Math.min(p.x + p.w, q.x + q.w) - Math.max(p.x, q.x);
        var oy = Math.min(p.ly + p.lh, q.ly + q.lh) - Math.max(p.ly, q.ly);
        if (ox > 2 && oy > 2) report.warnings.push('overlap: ' + p.el + ' and ' + q.el);
      }
    }
    report.boxes = boxes;
  }

  function done() {
    var pre = document.getElementById('qa-report') || document.createElement('pre');
    pre.id = 'qa-report';
    pre.textContent = JSON.stringify(report);
    if (!pre.parentNode) document.body.appendChild(pre);
    document.documentElement.setAttribute('data-qa-done', '1');
  }

  function run() {
    try { fit(); check(); } catch (e) { report.warnings.push('qa script error: ' + e); }
    done();
  }

  // window load = images done; force a layout so every used face starts loading; then wait for fonts.
  function start() {
    void document.body.offsetHeight;
    document.fonts.ready.then(run);
  }
  if (document.readyState === 'complete') start();
  else window.addEventListener('load', start);
})();
