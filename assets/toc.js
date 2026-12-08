// The table of contents on the left: every lesson of the course with its sections (h2 and
// h3 headings). While the page scrolls, the section being read
// is highlighted. On wide screens the list is always visible; on narrow ones a "Contents"
// button in the top bar opens it as a drawer.
// After adding or renaming a lesson or a heading, run: python3 -I tools/make_toc.py
(function () {
  var COURSE = {
    en: { home: 'index.html', title: 'SDR, explained with simulators', contents: 'Contents', close: 'Close' },
    uk: { home: 'uk/index.html', title: 'SDR на симуляторах', contents: 'Зміст', close: 'Закрити' }
  };
  // Every lesson with its sections: [file, title, [[level, id, heading], ...]].
  // Generated from the lesson pages by tools/make_toc.py; do not edit by hand.
  // BEGIN LESSONS
  var LESSONS = {
 "en": [
  [
   "lessons/01-radio-and-sdr.html",
   "1. How radio and an SDR work",
   [
    [
     2,
     "sec-1",
     "1. How radio works"
    ],
    [
     2,
     "sec-2",
     "2. Inside an SDR: from antenna to numbers"
    ],
    [
     3,
     "sec-2-1",
     "The mixer and the heterodyne: slowing the station down"
    ],
    [
     3,
     "sec-2-2",
     "Two mixers: I and Q"
    ],
    [
     3,
     "sec-2-3",
     "On the board: crystal, PLL and mixer"
    ],
    [
     3,
     "sec-2-4",
     "Analog and digital: what sits where, and why"
    ],
    [
     3,
     "sec-2-5",
     "The whole chain"
    ],
    [
     3,
     "sec-2-6",
     "Glossary: the terms from this lesson"
    ]
   ]
  ],
  [
   "lessons/02-fft.html",
   "2. From numbers to a spectrum: the FFT",
   [
    [
     2,
     "sec-1",
     "1. Why an FFT is needed at all"
    ],
    [
     2,
     "sec-2",
     "2. One frequency at a time: the tuning dial"
    ],
    [
     2,
     "sec-3",
     "3. Inside the FFT: one sum per frequency"
    ],
    [
     2,
     "sec-4",
     "4. Why it's called “fast”"
    ],
    [
     2,
     "sec-5",
     "5. Under the hood: the code"
    ]
   ]
  ],
  [
   "lessons/03-sdr-specs.html",
   "3. SDR specs, the intuitive way",
   [
    [
     2,
     "sec-1",
     "1. Bandwidth is the frame width"
    ],
    [
     2,
     "sec-2",
     "2. FFT size is the shutter speed"
    ],
    [
     2,
     "sec-3",
     "3. ADC bits and gain: the real difference between good and bad hardware"
    ],
    [
     3,
     "sec-3-1",
     "Gain gotchas"
    ],
    [
     2,
     "sec-4",
     "4. Antenna and filters are the lens"
    ],
    [
     3,
     "sec-4-1",
     "Set-and-forget settings"
    ],
    [
     3,
     "sec-4-2",
     "How to tell crap hardware from decent hardware"
    ]
   ]
  ]
 ],
 "uk": [
  [
   "uk/lessons/01-radio-and-sdr.html",
   "1. Як працюють радіо і SDR",
   [
    [
     2,
     "sec-1",
     "1. Як працює радіо"
    ],
    [
     2,
     "sec-2",
     "2. Усередині SDR: від антени до чисел"
    ],
    [
     3,
     "sec-2-1",
     "Змішувач і гетеродин: сповільнити станцію"
    ],
    [
     3,
     "sec-2-2",
     "Два змішувачі: I і Q"
    ],
    [
     3,
     "sec-2-3",
     "На платі: кварц, PLL і змішувач"
    ],
    [
     3,
     "sec-2-4",
     "Аналоговий і цифровий: що де стоїть і чому"
    ],
    [
     3,
     "sec-2-5",
     "Увесь ланцюжок"
    ],
    [
     3,
     "sec-2-6",
     "Словник: терміни з цього уроку"
    ]
   ]
  ],
  [
   "uk/lessons/02-fft.html",
   "2. Від чисел до спектра: FFT",
   [
    [
     2,
     "sec-1",
     "1. Навіщо взагалі потрібне FFT"
    ],
    [
     2,
     "sec-2",
     "2. По одній частоті: ручка налаштування"
    ],
    [
     2,
     "sec-3",
     "3. Усередині FFT: одна сума на кожну частоту"
    ],
    [
     2,
     "sec-4",
     "4. Чому воно «швидке»"
    ],
    [
     2,
     "sec-5",
     "5. Під капотом: код"
    ]
   ]
  ],
  [
   "uk/lessons/03-sdr-specs.html",
   "3. Параметри SDR на пальцях",
   [
    [
     2,
     "sec-1",
     "1. Смуга — це ширина кадру"
    ],
    [
     2,
     "sec-2",
     "2. Розмір FFT — це витримка"
    ],
    [
     2,
     "sec-3",
     "3. Біти АЦП і підсилення: справжня різниця між добрим і поганим залізом"
    ],
    [
     3,
     "sec-3-1",
     "Пастки з підсиленням"
    ],
    [
     2,
     "sec-4",
     "4. Антена і фільтри — це об’єктив"
    ],
    [
     3,
     "sec-4-1",
     "Налаштування «виставив і забув»"
    ],
    [
     3,
     "sec-4-2",
     "Як відрізнити лайно від нормального заліза"
    ]
   ]
  ]
 ]
};
  // END LESSONS
  var root = new URL('..', document.currentScript.src).href;
  var lang = document.documentElement.lang === 'uk' ? 'uk' : 'en';
  var C = COURSE[lang];
  C.lessons = LESSONS[lang] || [];
  var here = location.href.split('#')[0];
  var reduced = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text) e.textContent = text;
    return e;
  }

  function build() {
    var main = document.querySelector('main');
    if (!main) return;

    // Section ids: sec-2 for the second h2, sec-2-1 for the first h3 under it. The same
    // numbers in both languages, so a link to a section works in either.
    var heads = [].slice.call(main.querySelectorAll('h2, h3'));
    var n2 = 0, n3 = 0;
    heads.forEach(function (h) {
      if (h.tagName === 'H2') { n2++; n3 = 0; } else { n3++; }
      if (!h.id) h.id = h.tagName === 'H2' ? 'sec-' + n2 : 'sec-' + n2 + '-' + n3;
    });

    var aside = el('aside', { class: 'toc', id: 'toc', 'aria-label': C.contents });
    var head = el('div', { class: 'toc-head' });
    head.appendChild(el('a', { class: 'toc-home', href: root + C.home }, C.title));
    var closeBtn = el('button', { type: 'button', class: 'toc-close' }, C.close);
    head.appendChild(closeBtn);
    aside.appendChild(head);

    var list = el('ol', { class: 'toc-lessons' });
    var links = [];
    C.lessons.forEach(function (l) {
      var href = root + l[0];
      var li = el('li', { class: 'toc-lesson' });
      var a = el('a', { href: href }, l[1]);
      li.appendChild(a);
      if (href === here) {
        li.classList.add('is-current');
        a.setAttribute('aria-current', 'page');
      }
      // The current lesson uses its live headings, so the section being read can be highlighted.
      var items = href === here
        ? heads.map(function (h) { return { level: h.tagName === 'H2' ? 2 : 3, href: '#' + h.id, text: h.textContent, head: h }; })
        : (l[2] || []).map(function (x) { return { level: x[0], href: href + '#' + x[1], text: x[2], head: null }; });
      var sub = el('ol', { class: 'toc-sections' }), lastH2 = null;
      items.forEach(function (it) {
        var item = el('li', { class: it.level === 2 ? 'toc-h2' : 'toc-h3' });
        var link = el('a', { href: it.href }, it.text);
        item.appendChild(link);
        var x = { head: it.head, link: link, item: item, parent: null };
        if (it.head) links.push(x);
        if (it.level === 3 && lastH2) {
          if (!lastH2.inner) { lastH2.inner = el('ol'); lastH2.item.appendChild(lastH2.inner); }
          lastH2.inner.appendChild(item);
          x.parent = lastH2;
        } else {
          sub.appendChild(item);
          if (it.level === 2) lastH2 = x;
        }
      });
      if (items.length) li.appendChild(sub);
      list.appendChild(li);
    });
    aside.appendChild(list);
    var skip = document.querySelector('.skip');
    if (skip) skip.insertAdjacentElement('afterend', aside); else document.body.prepend(aside);
    document.body.classList.add('has-toc');

    // Narrow screens: a button in the top bar opens the list as a drawer.
    var nav = main.querySelector('.nav-top');
    var openBtn = el('button', { type: 'button', class: 'toc-open', 'aria-controls': 'toc', 'aria-expanded': 'false' }, C.contents);
    var shade = el('div', { class: 'toc-shade', hidden: '' });
    document.body.appendChild(shade);
    if (nav) nav.insertBefore(openBtn, nav.firstChild);
    function setOpen(open) {
      document.body.classList.toggle('toc-open-now', open);
      openBtn.setAttribute('aria-expanded', String(open));
      if (open) { shade.hidden = false; (aside.querySelector('.is-active a, [aria-current="page"]') || closeBtn).focus(); keepVisible(); }
      else { shade.hidden = true; }
    }
    openBtn.addEventListener('click', function () { setOpen(true); });
    closeBtn.addEventListener('click', function () { setOpen(false); openBtn.focus(); });
    shade.addEventListener('click', function () { setOpen(false); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && document.body.classList.contains('toc-open-now')) { setOpen(false); openBtn.focus(); }
    });

    // A click on a section scrolls there and closes the drawer.
    links.forEach(function (x) {
      x.link.addEventListener('click', function (e) {
        e.preventDefault();
        setOpen(false);
        x.head.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' });
        history.replaceState(null, '', '#' + x.head.id);
        x.head.setAttribute('tabindex', '-1');
        x.head.focus({ preventScroll: true });
      });
    });

    // Highlight the section being read: the last heading that has passed under the top bar.
    var current = null;
    function keepVisible() {
      if (!current) return;
      var a = current.link.getBoundingClientRect(), b = aside.getBoundingClientRect();
      if (a.top < b.top + 60) aside.scrollTop -= b.top + 60 - a.top;
      else if (a.bottom > b.bottom - 24) aside.scrollTop += a.bottom - (b.bottom - 24);
    }
    function spy() {
      var bar = nav ? nav.getBoundingClientRect().bottom : 0;
      var line = bar + Math.min(120, innerHeight * 0.25);
      var found = null;
      for (var i = 0; i < links.length; i++) {
        if (links[i].head.getBoundingClientRect().top <= line) found = links[i]; else break;
      }
      // At the very bottom of the page, the last section counts as read.
      if (links.length && innerHeight + scrollY >= document.documentElement.scrollHeight - 4) found = links[links.length - 1];
      if (found === current) return;
      if (current) {
        current.item.classList.remove('is-active');
        current.link.removeAttribute('aria-current');
        if (current.parent) current.parent.item.classList.remove('is-parent');
      }
      current = found;
      if (current) {
        current.item.classList.add('is-active');
        current.link.setAttribute('aria-current', 'location');
        if (current.parent) current.parent.item.classList.add('is-parent');
        keepVisible();
      }
    }
    var ticking = false;
    window.addEventListener('scroll', function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () { ticking = false; spy(); });
    }, { passive: true });
    window.addEventListener('resize', spy);
    spy();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build);
  else build();
})();
