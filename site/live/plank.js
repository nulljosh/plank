// Runs a .wasm that `plank build x.pk -o x.wasm` made, here or in Node. The C runtime is runtime.wasm (tools/gen-live.py
// makes it); this is the little it wants from a computer: a clock, a place to print, and files, which live in a Map.
//
//   import { run } from "https://plank.jaybulb.com/live/plank.js"
//   await run(runtimeBytes, programBytes, { out: (fd, bytes) => ... })      // gives back the exit code
const ready = new WeakMap()  // the runtime and the compiler are compiled once, however many programs use them
const module = bytes => { if (!ready.has(bytes)) ready.set(bytes, WebAssembly.compile(bytes)); return ready.get(bytes) }

export async function run(runtime, program, { args = ["main"], files = new Map(), out = () => {}, stdin = new Uint8Array() } = {}) {
  const enc = new TextEncoder(), dec = new TextDecoder()
  const thrown = new WebAssembly.Tag({ parameters: ["i32", "i32"] })
  class Exit { constructor(code) { this.code = code } }
  const OK = 0, BADF = 8, EXIST = 20, NOENT = 44, NOTEMPTY = 55, NOTSUP = 58, SPIPE = 70
  const dirs = new Set(["", "tmp"]), open = new Map([[0, {}], [1, {}], [2, {}], [3, { dir: "" }]])
  let memory, nextFd = 4, stdinAt = 0
  const view = () => new DataView(memory.buffer), bytes = () => new Uint8Array(memory.buffer)
  const path = (at, n) => {
    const to = []
    for (const p of dec.decode(bytes().slice(at, at + n)).split("/")) if (p === "..") to.pop(); else if (p && p !== ".") to.push(p)
    return to.join("/")
  }
  const inside = dir => { const front = dir ? dir + "/" : ""; return [...files.keys(), ...dirs].filter(n => n && n.startsWith(front) && !n.slice(front.length).includes("/")).map(n => n.slice(front.length)) }
  const each = (iov, n, f) => { let sum = 0; for (let i = 0; i < n; i++) sum += f(view().getUint32(iov + 8 * i, true), view().getUint32(iov + 8 * i + 4, true)); return sum }
  const big = (at, n) => view().setBigUint64(at, BigInt(n), true), word = (at, n) => view().setUint32(at, n, true)
  const now = id => (id ? performance.now() : Date.now()) * 1e6
  const wasi = {
    environ_sizes_get(n, size) { word(n, 0); word(size, 0); return OK },
    environ_get: () => OK,
    clock_time_get(id, _precision, at) { big(at, Math.round(now(id))); return OK },
    proc_exit(code) { throw new Exit(code) },
    poll_oneoff(ask, _events, _n, done) {  // only sleep asks, and a worker has nobody to keep waiting
      const id = view().getUint32(ask + 16, true), until = Number(view().getBigUint64(ask + 24, true)) + (view().getUint16(ask + 40, true) & 1 ? 0 : now(id))
      while (now(id) < until);
      word(done, 1); return OK
    },
    fd_prestat_get(fd, at) { if (fd !== 3) return BADF; word(at, 0); word(at + 4, 1); return OK },
    fd_prestat_dir_name(_fd, at) { bytes()[at] = 47; return OK },
    fd_fdstat_get(fd, at) {
      if (!open.has(fd)) return BADF
      bytes().fill(0, at, at + 24); view().setUint8(at, fd < 3 ? 2 : open.get(fd).dir !== undefined ? 3 : 4); view().setBigUint64(at + 8, ~0n, true); view().setBigUint64(at + 16, ~0n, true); return OK
    },
    fd_fdstat_set_flags: () => OK,
    fd_close(fd) { return open.delete(fd) ? OK : BADF },
    fd_write(fd, iov, n, done) {
      const f = open.get(fd)
      if (!f) return BADF
      word(done, each(iov, n, (at, size) => {
        const part = bytes().slice(at, at + size)
        if (fd < 3) { if (size) out(fd, part); return size }
        if (f.at + size > f.file.room.length) { const room = new Uint8Array(2 * (f.at + size)); room.set(f.file.room); f.file.room = room }
        f.file.room.set(part, f.at); f.at += size; f.file.size = Math.max(f.file.size, f.at)
        files.set(f.name, f.file.room.subarray(0, f.file.size)); return size
      })); return OK
    },
    fd_read(fd, iov, n, done) {
      const f = open.get(fd)
      if (!f) return BADF
      word(done, each(iov, n, (at, size) => {
        const part = fd ? files.get(f.name).subarray(f.at, f.at + size) : stdin.subarray(stdinAt, stdinAt + size)
        bytes().set(part, at)
        if (fd) f.at += part.length; else stdinAt += part.length
        return part.length
      })); return OK
    },
    fd_seek(fd, by, from, at) {
      const f = open.get(fd)
      if (fd < 3 || !f || f.dir !== undefined) return SPIPE
      f.at = Number(by) + [0, f.at, files.get(f.name).length][from]; big(at, f.at); return OK
    },
    fd_readdir(fd, buf, room, cookie, used) {
      const dir = open.get(fd).dir, list = [], names = inside(dir)
      names.slice(Number(cookie)).forEach((name, i) => {
        const text = enc.encode(name), entry = new Uint8Array(24 + text.length), v = new DataView(entry.buffer)
        v.setBigUint64(0, cookie + BigInt(i + 1), true); v.setBigUint64(8, BigInt(i + 1), true); v.setUint32(16, text.length, true)
        v.setUint8(20, dirs.has((dir ? dir + "/" : "") + name) ? 3 : 4); entry.set(text, 24); list.push(...entry)
      })
      bytes().set(list.slice(0, room), buf); word(used, Math.min(room, list.length)); return OK
    },
    path_open(_fd, _follow, at, n, how, _rights, _more, flags, fd) {
      const name = path(at, n)
      if (dirs.has(name)) { open.set(nextFd, { dir: name }); word(fd, nextFd++); return OK }
      if (!files.has(name) && !(how & 1)) return NOENT
      if (!files.has(name) && !dirs.has(name.split("/").slice(0, -1).join("/"))) return NOENT
      if (!files.has(name) || how & 8) files.set(name, new Uint8Array())
      const size = files.get(name).length
      open.set(nextFd, { name, at: flags & 1 ? size : 0, file: { room: files.get(name).slice(), size } }); word(fd, nextFd++); return OK
    },
    path_filestat_get(_fd, _follow, at, n, to) {
      const name = path(at, n)
      if (!files.has(name) && !dirs.has(name)) return NOENT
      bytes().fill(0, to, to + 64); view().setUint8(to + 16, dirs.has(name) ? 3 : 4); big(to + 32, dirs.has(name) ? 0 : files.get(name).length); return OK
    },
    path_create_directory(_fd, at, n) { const name = path(at, n); if (dirs.has(name) || files.has(name)) return EXIST; dirs.add(name); return OK },
    path_remove_directory(_fd, at, n) { const name = path(at, n); if (!dirs.has(name)) return NOENT; if (inside(name).length) return NOTEMPTY; dirs.delete(name); return OK },
    path_unlink_file(_fd, at, n) { return files.delete(path(at, n)) ? OK : NOENT },
  }
  for (const f of files.keys()) f.split("/").slice(0, -1).forEach((_, i, all) => dirs.add(all.slice(0, i + 1).join("/")))
  const plank = { longjmp(to, value) { throw new WebAssembly.Exception(thrown, [to, value]) } }
  const rt = (await WebAssembly.instantiate(await module(runtime), { wasi_snapshot_preview1: new Proxy(wasi, { get: (all, name) => all[name] || (() => NOTSUP) }), plank })).exports
  memory = rt.memory
  rt._initialize()

  // the program shares the runtime's memory, stack and table: room for its constants, and for the functions it points at
  const made = await module(program)
  const [size, count] = dec.decode(WebAssembly.Module.customSections(made, "room")[0]).slice(1).split(" ").map(Number)
  const table = rt.__indirect_function_table, fixed = value => new WebAssembly.Global({ value: "i32" }, value)
  const imports = { ...rt, table, tag: thrown, stack: rt.__stack_pointer, data: fixed((rt.malloc(size + 16) + 15) & ~15), seats: fixed(table.grow(count)) }
  const { exports } = await WebAssembly.instantiate(made, { plank: imports })
  const text = args.map(a => enc.encode(a + "\0")), argv = rt.malloc(4 * args.length + 4)
  text.forEach((t, i) => { const at = rt.malloc(t.length); bytes().set(t, at); word(argv + 4 * i, at) })
  word(argv + 4 * args.length, 0)
  try {
    const code = exports.main(args.length, argv)
    rt.c_fflush(0n)
    return code
  } catch (err) {
    if (err instanceof Exit) return err.code
    rt.c_fflush(0n)
    throw err instanceof RangeError ? new Error("a function called itself too many times for a browser") : err
  }
}

// Plank source to a program, with the compiler, which is a Plank program too. what is "build" or "emit"
export async function compile(runtime, compiler, files, main = "main.pk", what = "build") {
  const all = new Map(files), said = []
  const code = await run(runtime, compiler, { args: what === "build" ? ["plank", "build", main, "-o", "main.wasm"] : ["plank", what, main], files: all, out: (fd, part) => said.push(part) })
  const text = await new Blob(said).text()
  return code ? { errors: text } : { program: all.get("main.wasm"), text }
}
