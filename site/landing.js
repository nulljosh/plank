// The wall, the demo and the copy button. Everything shown comes from demo.js, which the compiler writes.
(function () {
  var D = window.PLANK_DEMO; if (!D) return;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (id) { return document.getElementById(id); };
  $('ver').textContent = 'v' + D.version;

  var KW = /(#[^\n]*)|("(?:\\.|[^"\\])*")|\b(fn|let|var|if|else|while|for|in|return|break|continue|true|false|and|or|not|struct|enum|match|nil|import|as|try|catch|throw|self|tool|extern|test|own(?= struct| [A-Z])|unsafe(?= {)|requires(?= {)|ensures(?= {)|uses(?= {)|invariant(?= {)|decreases(?= {))\b/g;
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

  // the demo: what each program printed when this page was made, until you press Run. Then the compiler itself comes
  // down (live/), and what is in the box is compiled and run here
  var cur = 0, timer = null, stop = null, tabs = $('tabs'), term = $('term'), box = $('code'), run = $('m-run');
  function draw() { $('src').innerHTML = paint(box.value) + '\n'; follow(); }
  function follow() { $('src').scrollTop = box.scrollTop; $('src').scrollLeft = box.scrollLeft; }
  box.oninput = draw; box.onscroll = follow;
  box.onkeydown = function (e) {
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); live('build'); }
  };
  function halt() { clearTimeout(timer); if (stop) { stop(); stop = null; } run.textContent = 'Run'; }
  function show(i) {
    halt(); cur = i; var ex = D.examples[i];
    tabs.querySelectorAll('button').forEach(function (b, j) { b.setAttribute('aria-selected', j === i); });
    box.value = ex.src; box.scrollTop = 0; draw();
    var lines = ex.out.replace(/\n$/, '').split('\n'), n = 0, cmd = '$ plank ' + ex.name + '.pk';
    term.className = 'cursor'; term.scrollTop = 0;
    if (still) { term.textContent = cmd + '\n' + lines.join('\n') + '\n$ '; return; }
    term.textContent = cmd;
    (function tick() {
      term.textContent += '\n' + (n < lines.length ? lines[n] : '$ ');
      if (n++ < lines.length) timer = setTimeout(tick, 70);
    })();
  }
  function live(what) {
    halt();
    var name = D.examples[cur].name + '.pk', files = D.files.concat([[name, box.value]]);
    term.className = ''; term.scrollTop = 0; term.textContent = '$ plank ' + (what === 'emit' ? 'emit ' : '') + name + '\n';
    run.textContent = 'Stop';
    stop = window.plankLive(files, name, what, function (text, code) {
      term.append(text);
      if (code === undefined) return;
      stop = null; run.textContent = 'Run'; term.className = 'cursor';
      term.append((/\n$/.test(term.textContent) ? '' : '\n') + '$ ');
    });
  }
  D.examples.forEach(function (ex, i) {
    var b = tabs.appendChild(document.createElement('button')); b.type = 'button'; b.setAttribute('role', 'tab'); b.textContent = ex.name;
    b.onclick = function () { show(i); };
  });
  run.onclick = function () { if (stop) halt(); else live('build'); };
  $('m-emit').onclick = function () { live('emit'); };
  show(Math.max(0, D.examples.findIndex(function (e) { return e.name === 'enums'; })));

  $('copy').onclick = function () {
    var b = this;
    navigator.clipboard.writeText('brew install nulljosh/tap/plank-lang').then(function () { b.textContent = 'Copied'; }, function () { b.textContent = 'Press Cmd C'; })
      .then(function () { setTimeout(function () { b.textContent = 'Copy'; }, 1600); });
  };
})();
