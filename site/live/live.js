// window.plankLive(files, main, what, said) runs a program in a worker and calls said(text, code) as it prints; code
// comes with the last one. Gives back a function that stops it. The worker is kept warm between runs.
(function () {
  var here = document.currentScript.src, warm = null
  function start() { return new Worker(new URL("worker.js", here), { type: "module" }) }
  window.plankLive = function (files, main, what, said) {
    var w = warm || start(), over = false
    warm = null
    function end(text, code) { if (over) return; over = true; said(text, code) }
    w.onmessage = function (e) { if (over) return; if (e.data.code === undefined) said(e.data.text); else { if (warm) warm.terminate(); warm = w; end(e.data.text, e.data.code) } }
    w.onerror = function () { w.terminate(); end("this browser could not start Plank\n", 1) }
    w.postMessage({ files: files, main: main, what: what })
    return function () { if (!over) { w.terminate(); end("stopped\n", 130) } }
  }
})()
