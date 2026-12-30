/* Notes site behaviour: menus, cards, TOC resize, math, search, review register. */
(function () {
  'use strict';

  /* ---------------------------------------------------------------- menus */
  var menus = Array.prototype.slice.call(document.querySelectorAll('.menu'));
  function closeAll(except) {
    menus.forEach(function (m) {
      if (m !== except) {
        m.classList.remove('open');
        var b = m.querySelector('.menu-btn');
        if (b) b.setAttribute('aria-expanded', 'false');
      }
    });
  }
  menus.forEach(function (m) {
    var btn = m.querySelector('.menu-btn');
    if (!btn) return;
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      closeAll(m);
      var open = m.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });
  document.addEventListener('click', function () { closeAll(null); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeAll(null); });

  /* ------------------------------------------------------- card previews */
  var touchOnly = window.matchMedia && window.matchMedia('(hover: none)').matches;
  if (touchOnly) {
    document.querySelectorAll('a.card').forEach(function (card) {
      card.addEventListener('click', function (e) {
        if (!card.classList.contains('show-preview')) {
          e.preventDefault();
          document.querySelectorAll('a.card.show-preview').forEach(function (c) {
            c.classList.remove('show-preview');
          });
          card.classList.add('show-preview');
        }
      });
    });
  }

  /* ---------------------------------------------------- resizable note width */
  (function () {
    var bar = document.querySelector('.toc-resizer');
    var doc = document.querySelector('.document');
    if (!bar || !doc) return;
    var KEY = 'noteWidth';
    function limits() { return [420, Math.max(420, window.innerWidth - 230 - 80)]; }
    function clamp(w) { var l = limits(); return Math.min(l[1], Math.max(l[0], w)); }
    function apply(w) { document.documentElement.style.setProperty('--doc-w', clamp(w) + 'px'); }
    try {
      var saved = parseInt(localStorage.getItem(KEY), 10);
      if (saved) apply(saved);
    } catch (e) {}
    var startX = 0, startW = 0, dragging = false;
    bar.addEventListener('pointerdown', function (e) {
      dragging = true;
      startX = e.clientX;
      startW = doc.getBoundingClientRect().width;
      bar.setPointerCapture(e.pointerId);
      document.body.classList.add('resizing');
      e.preventDefault();
    });
    bar.addEventListener('pointermove', function (e) {
      if (dragging) apply(startW + 2 * (e.clientX - startX));
    });
    function end() {
      if (!dragging) return;
      dragging = false;
      document.body.classList.remove('resizing');
      try {
        localStorage.setItem(KEY, String(Math.round(doc.getBoundingClientRect().width)));
      } catch (e) {}
    }
    bar.addEventListener('pointerup', end);
    bar.addEventListener('pointercancel', end);
    bar.addEventListener('dblclick', function () {
      document.documentElement.style.removeProperty('--doc-w');
      try { localStorage.removeItem(KEY); } catch (e) {}
    });
  })();

  /* --------------------------------------------------------------- math */
  window.notesMath = function () {
    var root = document.querySelector('.document');
    if (!root || !window.katex || !window.renderMathInElement) return;
    var skip = 'CODE, PRE, SCRIPT, STYLE, TEXTAREA, .katex';

    // LaTeX commands written without $ delimiters.
    var group = '(?:\\{[^{}]*(?:\\{[^{}]*\\}[^{}]*)*\\})';
    var bare = new RegExp(
      '(?:O\\((?:[^()]|\\([^()]*\\))*\\\\[a-zA-Z]+(?:[^()]|\\([^()]*\\))*\\))' +
      '|(?:\\b[A-Za-z0-9]+\\s*\\\\(?:xrightarrow|to)\\b' + group + '?\\s*[A-Za-z0-9]+\\b)' +
      '|(?:\\\\[a-zA-Z]+' + group + '*(?:\\((?:[^()]|\\([^()]*\\))*\\))?)', 'g');
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        if (n.parentNode.closest(skip)) return NodeFilter.FILTER_REJECT;
        return n.nodeValue.indexOf('\\') > -1 && n.nodeValue.indexOf('$') === -1
          ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    var nodes = [], n;
    while ((n = walker.nextNode())) nodes.push(n);
    nodes.forEach(function (node) {
      var text = node.nodeValue;
      bare.lastIndex = 0;
      if (!bare.test(text)) return;
      bare.lastIndex = 0;
      var frag = document.createDocumentFragment(), last = 0, m;
      while ((m = bare.exec(text))) {
        frag.appendChild(document.createTextNode(text.slice(last, m.index)));
        var span = document.createElement('span');
        try { katex.render(m[0], span, { throwOnError: true }); }
        catch (e) { span.textContent = m[0]; }
        frag.appendChild(span);
        last = m.index + m[0].length;
      }
      frag.appendChild(document.createTextNode(text.slice(last)));
      node.parentNode.replaceChild(frag, node);
    });

    renderMathInElement(root, {
      delimiters: [
        { left: '$$', right: '$$', display: true },
        { left: '\\[', right: '\\]', display: true },
        { left: '\\(', right: '\\)', display: false },
        { left: '$', right: '$', display: false }
      ],
      ignoredTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'],
      throwOnError: false
    });
  };
  if (window.renderMathInElement) window.notesMath();

  /* ------------------------------------------------------------- search */
  (function () {
    var input = document.getElementById('search-input');
    var box = document.getElementById('search-results');
    if (!input || !box) return;
    var index = null, loading = false, sel = -1, hits = [];

    function load() {
      if (index || loading) return;
      loading = true;
      fetch((window.SITE_BASE || '') + '/search.json').then(function (r) { return r.json(); }).then(function (data) {
        index = data.map(function (d) {
          d._t = d.t.toLowerCase();
          d._x = (d.x || '').toLowerCase();
          return d;
        });
        loading = false;
        if (input.value.trim()) run();
      }).catch(function () { loading = false; });
    }

    function run() {
      var q = input.value.trim().toLowerCase();
      if (!q || !index) { hide(); return; }
      var words = q.split(/\s+/).filter(Boolean);
      hits = index.filter(function (d) {
        return words.every(function (w) { return d._t.indexOf(w) > -1 || d._x.indexOf(w) > -1; });
      }).sort(function (a, b) {
        var at = a._t.indexOf(q) > -1 ? 0 : 1, bt = b._t.indexOf(q) > -1 ? 0 : 1;
        if (at !== bt) return at - bt;
        return a.t.localeCompare(b.t);
      }).slice(0, 12);
      render();
    }

    function render() {
      box.innerHTML = '';
      if (!hits.length) {
        box.hidden = false;
        box.innerHTML = '<div class="sr-none">No note matches that.</div>';
        return;
      }
      hits.forEach(function (d, i) {
        var a = document.createElement('a');
        a.href = d.u;
        a.textContent = d.t;
        var s = document.createElement('span');
        s.className = 'sr-sub';
        s.textContent = [d.s, d.g].filter(Boolean).join(' \u203a ');
        a.appendChild(s);
        if (i === sel) a.className = 'sel';
        box.appendChild(a);
      });
      box.hidden = false;
    }

    function hide() { box.hidden = true; sel = -1; }

    input.addEventListener('focus', load);
    input.addEventListener('input', function () { sel = -1; load(); if (index) run(); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { input.blur(); hide(); return; }
      if (!hits.length) return;
      if (e.key === 'ArrowDown') { sel = (sel + 1) % hits.length; e.preventDefault(); render(); }
      else if (e.key === 'ArrowUp') { sel = (sel - 1 + hits.length) % hits.length; e.preventDefault(); render(); }
      else if (e.key === 'Enter') { location.href = (hits[sel < 0 ? 0 : sel]).u; }
    });
    document.addEventListener('click', function (e) {
      if (!box.contains(e.target) && e.target !== input) hide();
    });
  })();

  /* --------------------------------------------------- review register */
  (function () {
    var boxes = document.querySelectorAll('.register-box');
    if (!boxes.length) return;
    var KEY = 'reviewRegister.v1';
    var state = {};
    try { state = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { state = {}; }
    var out = document.getElementById('register-progress');

    function save() {
      try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
    }
    function progress() {
      var done = 0;
      boxes.forEach(function (b) { if (b.checked) done++; });
      if (out) out.textContent = done + ' of ' + boxes.length + ' notes ticked off.';
    }
    boxes.forEach(function (b) {
      b.checked = !!state[b.dataset.key];
      b.addEventListener('change', function () {
        if (b.checked) state[b.dataset.key] = 1; else delete state[b.dataset.key];
        save();
        progress();
      });
    });
    progress();
  })();
})();
