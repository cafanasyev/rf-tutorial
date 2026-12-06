// Loaded by lesson pages. Resizes each <iframe class="widget"> to the height its widget reports.
window.addEventListener('message', function (e) {
  var d = e.data;
  if (!d || d.type !== 'sdr-widget-height' || typeof d.height !== 'number') return;
  var frames = document.querySelectorAll('iframe.widget');
  for (var i = 0; i < frames.length; i++) {
    if (frames[i].contentWindow === e.source) frames[i].style.height = d.height + 'px';
  }
});
