// Keeps the reading position when switching language.
// Both language versions of a page have the same blocks in the same order, so the
// language link carries "#at=<block index>-<how far into it, in thousandths>", and the
// other page scrolls to the same block. Widgets above may still be resizing while they
// load, so the position is re-applied until the layout settles or the reader scrolls.
(function () {
  function blocks() {
    var m = document.querySelector('main');
    if (!m) return [];
    return [].filter.call(m.children, function (e) { return !e.classList.contains('nav-top'); });
  }
  function navHeight() {
    var n = document.querySelector('.nav-top');
    return n ? n.getBoundingClientRect().height : 0;
  }
  function where() {
    var b = blocks(), top = navHeight();
    for (var i = 0; i < b.length; i++) {
      var r = b[i].getBoundingClientRect();
      if (r.bottom > top + 1) {
        var f = r.height ? Math.max(0, Math.min(1, (top - r.top) / r.height)) : 0;
        return i + '-' + Math.round(f * 1000);
      }
    }
    return '';
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[hreflang]');
    if (!a || window.scrollY < 10) return;
    var at = where();
    if (at) a.href = a.href.split('#')[0] + '#at=' + at;
  }, true);

  var m = /^#at=(\d+)-(\d+)$/.exec(location.hash);
  if (!m) return;
  var idx = +m[1], frac = +m[2] / 1000, done = false;
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
  history.replaceState(null, '', location.pathname + location.search);
  function go() {
    if (done) return;
    var el = blocks()[idx];
    if (!el) return;
    var r = el.getBoundingClientRect();
    window.scrollTo(0, window.scrollY + r.top + frac * r.height - navHeight());
  }
  function stop() { done = true; }
  ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (t) {
    window.addEventListener(t, stop, { passive: true, once: true });
  });
  function start() {
    go();
    if (window.ResizeObserver) {
      var ro = new ResizeObserver(go);
      ro.observe(document.querySelector('main') || document.body);
      setTimeout(function () { ro.disconnect(); }, 4000);
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
  window.addEventListener('load', go);
})();
