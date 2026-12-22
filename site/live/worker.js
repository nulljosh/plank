// Compiles and runs one program off the page's own thread, so a loop with no end is stopped by ending the worker.
import { run, compile } from "./plank.js"
const load = name => fetch(new URL(name, import.meta.url)).then(r => { if (!r.ok) throw new Error("could not load " + name); return r.arrayBuffer() })
const parts = Promise.all([load("runtime.wasm"), load("compiler.wasm")])
parts.catch(() => {})
onmessage = async ({ data: { files, main, what } }) => {
  const enc = new TextEncoder(), dec = new TextDecoder()
  let held = "", sent = performance.now(), size = 0
  const send = () => { if (held) postMessage({ text: held }); held = ""; sent = performance.now() }
  try {
    const [runtime, compiler] = await parts
    if (files.some(([, text]) => /^import ".*lib\/ai\.pk"/m.test(text))) files.push(["lib/ai.pk", dec.decode(await load("ai.pk"))])
    const made = await compile(runtime, compiler, files.map(([name, text]) => [name, enc.encode(text)]), main, what)
    if (made.errors) return postMessage({ text: made.errors, code: 1 })
    if (what === "emit") return postMessage({ text: made.text, code: 0 })
    const code = await run(runtime, made.program, {
      out(fd, part) {
        held += dec.decode(part, { stream: true }); size += part.length
        if (size > 1e6) throw new Error("that is a million letters, which is enough for a page")
        if (performance.now() - sent > 30) send()
      },
    })
    send(); postMessage({ text: "", code })
  } catch (err) { send(); postMessage({ text: String(err.message || err) + "\n", code: 1 }) }
}
