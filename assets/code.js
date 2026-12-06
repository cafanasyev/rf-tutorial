// Code blocks (built by tools/build.py). Adds a button that copies the code. Lights up every
// use of the name under the pointer in the same block, the way a code editor shows it; on a
// touch screen, a tap on a name does the same.
(function () {
  var T = document.documentElement.lang === 'uk'
    ? { copy: 'Копіювати', copied: 'Скопійовано', failed: 'Не вдалося скопіювати' }
    : { copy: 'Copy', copied: 'Copied', failed: 'Could not copy' };
  // The classes of names: functions, variables, modules, constants.
  var NAMES = '.fn, .var, .mod, .const';

  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    // Where the clipboard API is missing, copy through a hidden text field.
    return new Promise(function (resolve, reject) {
      var area = document.createElement('textarea');
      area.value = text;
      area.setAttribute('readonly', '');
      area.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
      document.body.appendChild(area);
      area.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
      document.body.removeChild(area);
      if (ok) resolve(); else reject();
    });
  }

  function setUp(block) {
    var pre = block.querySelector('pre'), head = block.querySelector('.code-head');
    if (!pre || !head) return;

    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'code-copy';
    button.textContent = T.copy;
    // Screen readers hear the result here; the button's own text changes only for the eye.
    var status = document.createElement('span');
    status.className = 'sr-only';
    status.setAttribute('role', 'status');
    head.appendChild(button);
    head.appendChild(status);
    var timer = 0;
    function report(text) {
      button.textContent = text;
      status.textContent = text;
      clearTimeout(timer);
      timer = setTimeout(function () { button.textContent = T.copy; status.textContent = ''; }, 1600);
    }
    button.addEventListener('click', function () {
      copy(pre.textContent).then(function () { report(T.copied); }, function () { report(T.failed); });
    });

    var names = [].slice.call(pre.querySelectorAll(NAMES)), lit = [], current = null;
    function light(word) {
      if (word === current) return;
      current = word;
      lit.forEach(function (s) { s.classList.remove('same'); });
      lit = word ? names.filter(function (s) { return s.textContent === word; }) : [];
      lit.forEach(function (s) { s.classList.add('same'); });
    }
    function wordAt(target) {
      var s = target.closest ? target.closest(NAMES) : null;
      return s && pre.contains(s) ? s.textContent : null;
    }
    pre.addEventListener('mouseover', function (e) { light(wordAt(e.target)); });
    pre.addEventListener('mouseleave', function () { light(null); });
    pre.addEventListener('click', function (e) { light(wordAt(e.target)); });
  }

  [].forEach.call(document.querySelectorAll('.code-block'), setUp);
})();
