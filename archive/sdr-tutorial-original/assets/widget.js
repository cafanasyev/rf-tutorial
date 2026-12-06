// Loaded by every page in widgets/. Tells the parent lesson page how tall the widget is,
// so its <iframe> can grow to fit (works from file:// too, because it uses postMessage).
// When a widget page is opened on its own, it adds a "standalone" class for nicer padding.
(function () {
  var embedded = window.parent && window.parent !== window;
  if (!embedded) document.documentElement.classList.add('standalone');
  var last = 0;
  function post() {
    if (!embedded) return;
    var h = Math.ceil(document.documentElement.getBoundingClientRect().height);
    if (h && h !== last) {
      last = h;
      window.parent.postMessage({ type: 'sdr-widget-height', height: h }, '*');
    }
  }
  window.addEventListener('load', post);
  if (window.ResizeObserver) new ResizeObserver(post).observe(document.documentElement);
  setTimeout(post, 300);
})();
