// The wall, the demo and the copy button. Everything shown comes from demo.js, which the compiler writes.
(function () {
  var D = window.PLANK_DEMO; if (!D) return;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (id) { return document.getElementById(id); };
  $('ver').textContent = 'v' + D.version;

  var KW = /(#[^\n]*)|("(?:\\.|[^"\\])*")|\b(fn|let|var|if|else|while|for|in|return|break|continue|true|false|and|or|not|struct|enum|match|nil|import|as|try|catch|throw|self|tool|extern|test|requires(?= {)|ensures(?= {)|uses(?= {)|invariant(?= {)|decreases(?= {))\b/g;
  var esc = function (s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;'); };
  var paint = function (s) {
    return esc(s).replace(KW, function (m, c, q) { return '<span class="' + (c ? 'c' : q ? 's' : 'k') + '">' + m + '</span>'; });
  };
  document.querySelectorAll('[data-code]').forEach(function (p) { p.innerHTML = paint(p.textContent); });

  // the program with mistakes: one row a line, so the wrong ones can be marked
  var bad = $('badSrc'), marks = bad.dataset.bad.split(' ');
  bad.innerHTML = bad.textContent.split('\n').map(function (l, i) {
    return '<span class="ln' + (marks.indexOf(String(i + 1)) < 0 ? '' : ' bad') + '" data-n="' + (i + 1) + '">' + (paint(l) || ' ') + '</span>';
  }).join('');

  // one tile per app: name, what it is, the start of its real output, each on its own ink from the print
  var INK = { agent: '#0c1f47', calc: '#85480f', todo: '#1c4a3a', wordfreq: '#1d5b8f', maze: '#16181d', ledger: '#0c1f47', life: '#85480f' };
  var WIDE = { agent: 'wide first', ledger: 'wide' }, MAP = { maze: 1, life: 1 };
  var order = Object.keys(INK);
  D.apps.slice().sort(function (a, b) { return (order.indexOf(a.name) + 1 || 99) - (order.indexOf(b.name) + 1 || 99); }).forEach(function (a) {
    var t = $('wall').appendChild(document.createElement('a'));
    t.className = 'out ' + (WIDE[a.name] || '') + (MAP[a.name] ? ' map' : ''); t.style.setProperty('--ink', INK[a.name] || '#0c1f47');
    t.href = 'https://github.com/nulljosh/plank/blob/main/apps/' + a.name + '.pk';
    t.appendChild(document.createElement('pre')).textContent = a.out.split('\n').slice(0, 9).join('\n');
    var s = t.appendChild(document.createElement('span'));
    s.appendChild(document.createElement('b')).textContent = a.name + '.pk';
    s.appendChild(document.createElement('em')).textContent = a.about.split(/[:,.]| (?:on|with) /)[0];
  });

  var cur = 0, mode = 'run', timer = null, asked = false, tabs = $('tabs'), term = $('term');
  function show(i) {
    cur = i; var ex = D.examples[i];
    tabs.querySelectorAll('button').forEach(function (b, j) { b.setAttribute('aria-selected', j === i); });
    $('src').innerHTML = paint(ex.src); $('src').scrollTop = 0;
    if (mode === 'emit' && !window.PLANK_IR) {  // most of the demo's weight, so it comes when asked for
      clearTimeout(timer); term.className = ''; term.textContent = '$ plank emit ' + ex.name + '.pk';
      if (asked) return;
      asked = true;
      var more = document.body.appendChild(document.createElement('script')); more.src = 'demo-ir.js';
      more.onload = function () { show(cur); };
      more.onerror = function () { asked = false; more.remove(); if (mode === 'emit') term.textContent += '\ncould not load it, try again'; };
      return;
    }
    var lines = (mode === 'emit' ? window.PLANK_IR[ex.name] : ex.out).replace(/\n$/, '').split('\n'), n = 0;
    var cmd = '$ plank ' + (mode === 'emit' ? 'emit ' : '') + ex.name + '.pk';
    clearTimeout(timer); term.className = 'cursor'; term.scrollTop = 0;
    if (still) { term.textContent = cmd + '\n' + lines.join('\n') + '\n$ '; return; }
    term.textContent = cmd;
    (function tick() {
      var step = mode === 'emit' ? 4 : 1;
      term.textContent += '\n' + (n < lines.length ? lines.slice(n, n + step).join('\n') : '$ ');
      if (n < lines.length) { n += step; timer = setTimeout(tick, mode === 'emit' ? 40 : 70); }
    })();
  }
  D.examples.forEach(function (ex, i) {
    var b = tabs.appendChild(document.createElement('button')); b.type = 'button'; b.setAttribute('role', 'tab'); b.textContent = ex.name;
    b.onclick = function () { show(i); };
  });
  $('m-run').onclick = $('m-emit').onclick = function () {
    mode = this.id === 'm-emit' ? 'emit' : 'run';
    $('m-run').setAttribute('aria-pressed', mode === 'run'); $('m-emit').setAttribute('aria-pressed', mode === 'emit');
    show(cur);
  };
  show(Math.max(0, D.examples.findIndex(function (e) { return e.name === 'enums'; })));

  $('copy').onclick = function () {
    var b = this;
    navigator.clipboard.writeText('brew install nulljosh/tap/plank-lang').then(function () { b.textContent = 'Copied'; }, function () { b.textContent = 'Press Cmd C'; })
      .then(function () { setTimeout(function () { b.textContent = 'Copy'; }, 1600); });
  };
})();
