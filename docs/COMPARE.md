# Plank next to Python, Ruby and Swift

The goal: write the programs you would write in Python, Ruby or Swift, in Plank, and get a native binary. This page is the scorecard. Each row is something people reach for every day. A row turns to yes when it works, has an example in `examples/`, and is in `docs/SPEC.md`. The version in brackets is when it landed.

| Feature | Python 3.14 | Ruby 3.4 | Swift 6 | Plank |
|---|---|---|---|---|
| Native binary | no | no | yes | yes |
| Static types, inferred | hints only | no | yes | yes |
| Functions, recursion | yes | yes | yes | yes |
| if, while, for, break, continue | yes | yes | yes | yes |
| Compound assignment `+=` | yes | yes | yes | yes (0.2) |
| String join, compare, length | yes | yes | yes | yes (0.2) |
| String interpolation | f-strings | `#{}` | `\()` | yes, `\()` (0.2) |
| Read input, parse numbers | yes | yes | yes | yes (0.2) |
| Math library | yes | yes | yes | yes (0.2) |
| Lists, indexing, append | yes | yes | yes | yes (0.3) |
| for-in over a collection | yes | yes | yes | yes (0.3) |
| Structs or classes with methods | yes | yes | yes | yes (0.4) |
| Default and named arguments | yes | yes | yes | yes (0.4) |
| Dicts | yes | yes | yes | yes (0.5) |
| Enums and pattern matching | `match` | `case/in` | `switch` | yes (0.6) |
| Optionals or nil | None | nil | `?` | yes (0.7) |
| Closures, first-class functions | yes | blocks | yes | yes (0.8) |
| map, filter, reduce, sort | yes | yes | yes | yes (0.8) |
| String methods: split, join, contains, slices | yes | yes | yes | yes (0.9) |
| Errors you can catch | try | rescue | try | yes (1.0) |
| Multiple files, imports | yes | yes | yes | yes (0.10) |
| Files and command-line args | yes | yes | yes | yes (0.10) |
| Memory reclaimed | GC | GC | ARC | yes, GC (1.1) |
| Run a shell command | yes | yes | yes | yes (1.2) |
| JSON in and out | yes | yes | yes | yes (1.2) |
| HTTP requests | yes | yes | yes | yes (1.2) |
| Generic functions | duck typing | duck typing | yes | yes (1.3) |
| `if` as an expression | yes | yes | yes | yes (1.3) |
| Generic types, `Stack<T>` | duck typing | duck typing | yes | yes (1.4) |
| `match` as an expression | yes | yes | yes | yes (1.5) |
| Index or key in a `for` | enumerate, items | each_with_index | enumerated | yes (1.5) |
| `while let` | walrus | no | yes | yes (1.5) |
| A REPL | yes | irb | yes | yes (1.6) |
| One-line install | yes | yes | Xcode | `brew install` (1.6) |
| A formatter | black | rubocop | swift-format | `plank fmt` (1.7) |
| Tuples and multiple return values | yes | yes | yes | yes (1.8) |
| Regular expressions | re | built in | Regex | POSIX, on str (1.8) |
| sleep | yes | yes | yes | yes (1.8) |
| Call C directly | ctypes | fiddle | yes | `extern fn` (1.9) |
| Optional chaining `?.` | no | `&.` | yes | yes (1.9) |
| items, enumerate, zip | yes | yes | yes | yes (1.9) |
| Files and folders: list, exists, mkdir | os | Dir, File | FileManager | yes (2.1) |
| The clock as text | datetime | Time | Date | `clock(fmt)` (2.1) |
| URL encoding | urllib | CGI | yes | yes (2.1) |
| `==` that looks inside collections | yes | yes | Equatable | yes (2.2) |
| Modules with a name of their own | import x | require | import | `import as` (2.3) |
| Sets | set | Set | Set | `Set<T>` (2.4) |
| Dates: parse, format, add days | datetime | Time | Date | `parse_time`, `clock(fmt, at)` (2.5) |
| A binary to copy anywhere | PyInstaller | no | yes | `build --static` on Linux (2.6) |
| Errors in the type, `Result` and `?` | no | no | `throws`, `try?` | `Result<T>`, `?` (3.1) |
| Generic enums | no | no | yes | yes (3.1) |
| Packages from the internet | pip | gem | SwiftPM | `import "github.com/..."` (3.2) |
| A lockfile for packages | uv, poetry | Bundler | SwiftPM | `plank lock` (9.0) |
| Help from the tool itself | help() | ri | Quick Help | `plank doc` (3.3) |
| Functions in plain English | no | no | no | `plank write` (10.0) |
| Functions in another language, translated and compared | no | no | no | a ```` ```c ```` block (70.0) |
| A Markdown file is a program | with a notebook | no | no | `plank run notes.md` (70.0) |
| Shared behaviour a generic can ask for | Protocol, ABC | modules | protocols | `trait`, `impl`, `<T: Shape>` (12.0) |
| Scripting a language model | anthropic SDK | anthropic gem | none | `import "lib/ai.pk"`: model, prompt, ask (4.1) |
| Tools from a signature | pydantic / decorators | none | none | `tool fn` (4.2) |
| Local models with tools | openai SDK + base_url | ruby-openai | none | `ai.local` + `ai.agent`, any OpenAI-compatible server (4.3) |
| Bounded agent memory | manual | manual | none | `keep` on `ai.agent` (4.5) |
| Structured answers | instructor / pydantic | none | Codable | `m.ask_json` with fence stripping and a retry (4.6) |
| Agents that call tools | LangChain | langchainrb | none | `ai.agent` with `ai.tool` and file memory (4.1) |
| Contracts on a function | no | no | `precondition` | `requires`, `ensures`, `old` (4.13) |
| Random tests from a signature | hypothesis | prop_check | none | `plank check` (4.13) |
| A proof that a contract holds | CrossHair looks for a break | no | no | `plank prove`, ints and bools (14.0), how long lists are (80.0) |
| A proof that a loop is right, and ends | no | no | no | `invariant`, `decreases` (18.0) |
| Code from a model, kept only if it is proved | no | no | no | `plank write` (25.0) |
| A signature that limits files, network and shell | no | no | no | `uses { files }` (16.0) |
| Constants for a whole file | by habit | `NAME = ` | `let` | `let` at the top, checked (50.0) |
| Index checks proved away | no | no | no | `build --proved` (60.0) |
| Characters by number | `chr`, `ord` | `chr`, `ord` | `Unicode.Scalar` | `char`, `code` (50.0) |
| One owner per value, freed at the brace | no | no | `~Copyable` | `own struct`, checked, `drop()` (40.0) |
| Runs with no OS and no runtime | MicroPython brings its own | mruby brings its own | Embedded Swift | `build --bare`, `u8` to `i32`, `unsafe` (30.0) |
| Runs in a web page | Pyodide | ruby.wasm | SwiftWasm | `build -o x.wasm`, compiler included (20.0) |
| Work on every core | multiprocessing | Ractor | async, actors | `parallel`, `spawn`, `Channel` (8.0) |
| Any value as a dict key | if frozen | yes | Hashable | yes (8.0) |
| Tests in the language | unittest | minitest | XCTest | `assert` + `plank test` (1.3) |

Out of scope, on purpose: async functions, a package registry, a JIT. Each is a project the size of Plank itself.

## Score

79 of 79. Every row is a yes. The next rows are on [the roadmap](ROADMAP.md); when one lands it joins the table.
