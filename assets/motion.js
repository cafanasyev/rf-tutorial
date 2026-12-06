// Loaded in the <head> of every widget, before the widget's own script.
// 1. Animation stops while the widget is off screen, so a long lesson page doesn't keep
//    every simulator drawing in the background.
// 2. Widgets that animate on their own (<body data-autoplay>) get a pause button, and start
//    paused when the system asks for reduced motion.
// 3. The explanation text under a widget (#st) is announced to screen readers, but not
//    while an animation rewrites it many times per second.
// It works by holding back requestAnimationFrame callbacks while paused, so the widgets
// themselves need no changes.
// Canvas colours come from the --scope-* variables in theme.css: scope('probe') and so on.
window.scope = (function () {
  var cache = {};
  return function (n) {
    if (!(n in cache)) cache[n] = getComputedStyle(document.documentElement).getPropertyValue('--scope-' + n).trim();
    return cache[n];
  };
})();
(function () {
  var raf0 = window.requestAnimationFrame.bind(window);
  var caf0 = window.cancelAnimationFrame.bind(window);
  var held = new Map(), nextId = 1e9;
  var visible = true, paused = false, primed = false;
  var uk = document.documentElement.lang === 'uk';
  var reduced = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  function running() { return !primed || (visible && !paused); }
  window.requestAnimationFrame = function (cb) {
    if (running()) return raf0(cb);
    var id = nextId++;
    held.set(id, cb);
    return id;
  };
  window.cancelAnimationFrame = function (id) {
    if (held.has(id)) held.delete(id); else caf0(id);
  };
  // Run every held callback once. A paused widget still redraws after a slider move or a resize.
  function release() {
    var cbs = Array.from(held.values());
    held.clear();
    cbs.forEach(function (cb) { raf0(cb); });
  }
  function update() { if (running()) release(); }

  // The first few frames always run, so every widget draws its first picture.
  var n = 0;
  (function prime() { if (++n < 6) raf0(prime); else { primed = true; } })();

  document.addEventListener('input', function () { if (!running()) release(); }, true);
  window.addEventListener('resize', function () { if (!running()) release(); });

  function setup() {
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) {
        visible = es[es.length - 1].isIntersecting;
        update();
      }).observe(document.body);
    }

    if (document.body.hasAttribute('data-autoplay')) {
      paused = reduced;
      var b = document.createElement('button');
      var label = function () {
        b.textContent = paused ? (uk ? 'Запустити анімацію' : 'Play the animation')
                               : (uk ? 'Зупинити анімацію' : 'Pause the animation');
        b.setAttribute('aria-pressed', String(paused));
      };
      b.type = 'button';
      b.style.marginTop = '8px';
      b.addEventListener('click', function () { paused = !paused; label(); update(); });
      label();
      var cv = document.getElementById('cv');
      if (cv) cv.insertAdjacentElement('afterend', b); else document.body.prepend(b);
    }

    var st = document.getElementById('st');
    if (st) {
      st.setAttribute('aria-live', 'polite');
      var d = Object.getOwnPropertyDescriptor(Node.prototype, 'textContent');
      var times = [];
      Object.defineProperty(st, 'textContent', {
        get: function () { return d.get.call(this); },
        set: function (v) {
          if (d.get.call(this) === String(v)) return;
          var now = Date.now();
          times = times.filter(function (t) { return now - t < 1000; });
          times.push(now);
          // More than 3 changes a second means an animation is running: stay quiet.
          st.setAttribute('aria-live', times.length > 3 ? 'off' : 'polite');
          d.set.call(this, v);
        }
      });
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', setup);
  else setup();
})();
