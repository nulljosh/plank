// node tests/live.mjs COMPILER.wasm < {"name": [source, files]}: compile and run each the way a page does, print what came of it
import fs from "fs"
import { run, compile } from "../site/live/plank.js"

const runtime = fs.readFileSync(new URL("../site/live/runtime.wasm", import.meta.url)), compiler = fs.readFileSync(process.argv[2])
const enc = new TextEncoder(), said = {}
for (const [name, files] of Object.entries(JSON.parse(fs.readFileSync(0, "utf8")))) {
  const main = Object.keys(files)[0], parts = []
  try {
    const made = await compile(runtime, compiler, Object.entries(files).map(([path, text]) => [path, enc.encode(text)]), main)
    const code = made.errors ? 1 : await run(runtime, made.program, { out: (_fd, part) => parts.push(part) })
    said[name] = [code, made.errors || Buffer.concat(parts).toString()]
  } catch (err) { said[name] = [-1, Buffer.concat(parts).toString() + String(err)] }
}
console.log(JSON.stringify(said))
