// The pill under the buttons: names a real program, then types the first line it really printed (demo.js).
// It waits while the tab or the hero is out of sight. Reduced motion gets one finished line.
(function () {
  var D = window.PLANK_DEMO, cmd = document.getElementById('rCmd'), said = document.getElementById('rSaid');
  if (!D || !cmd) return;
  var runs = D.examples.concat(D.apps).filter(function (e) { var l = (e.out || '').split('\n')[0]; return l.length > 3 && l.length < 44; });
  if (!runs.length) return;
  var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
  var first = function (e) { return e.out.split('\n')[0]; };
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { cmd.textContent = 'plank ' + runs[0].name + '.pk'; said.textContent = first(runs[0]); return; }
  var seen = true;
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; }).observe(cmd.parentNode);
  var awake = function () { return document.hidden || !seen ? wait(500).then(awake) : Promise.resolve(); };
  (function next(i) {
    var e = runs[i % runs.length], line = first(e), n = 0;
    cmd.textContent = 'plank ' + e.name + '.pk'; said.textContent = '';
    awake().then(function () { return wait(500); }).then(function type() {
      said.textContent = line.slice(0, ++n);
      return n < line.length ? wait(28).then(type) : wait(2600);
    }).then(function () { next(i + 1); });
  })(0);
})();
