"""The Plank book: book/*.md plus docs/SPEC.md as the appendix, to site/book/index.html, with every program in it
checked. The appendix is read from docs/ at build time, so the book and the docs cannot drift.

Markdown it knows beyond paragraphs, headings and lists: ```plank and ```output blocks, `> **Note**` and
`> **Try it yourself**` boxes, `![caption](art/name.svg)` figures (inlined so they take the page's colours, numbered
Figure <chapter>-<n>) and `|` tables. Three more, for chapters that build something:

- ```plank log.pk names the file a listing lives in. Later programs in the chapter can import it, and the check writes it
  to disk first.
- ```session is a terminal: lines starting `$ ` are commands, the rest is what they print. The check runs them in order in
  one shell, in a folder holding the chapter's named files.
- <!-- index: closures; lists > sorting; GC => garbage collector --> puts entries in the index at the back. `>` files one
  under another, `=>` is a "see". The marker sits by the text it is about, so it moves when the text does.

`python3 tools/gen-book.py` writes the page. `--pdf` also prints site/book/plank-book.pdf with headless Chrome
(gitignored, release.sh makes it before deploying). It prints twice: once to learn which page everything landed on, once
with those numbers in the contents and the index. `--check` compiles every ```plank block that has a fn main, runs it,
diffs it against the ```output block right under it, checks it is laid out the way plank fmt would, and fails if
site/book/index.html is stale. test.py runs the check, so a page and the compiler can never disagree.
"""
import glob, html, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CHAPTERS = sorted(glob.glob("book/*.md"))
OUT = "site/book/index.html"
PDF = "site/book/plank-book.pdf"
APPENDICES = [("docs/SPEC.md", "A", "The language reference")]
# chapter openers: details of the hero print (site/art/sawyers.webp), as zoom, x and y in percent
ART = [(230, 47, 22), (300, 22, 66), (250, 100, 62), (330, 60, 34), (280, 14, 96), (300, 78, 22), (320, 36, 88), (260, 92, 92), (340, 4, 72), (300, 60, 92)]

KW = r"\b(fn|tool|let|var|if|else|while|for|in|return|break|continue|true|false|and|or|not|struct|enum|match|nil|import|as|try|catch|throw|extern|self|own(?= struct| [A-Z])|unsafe(?= \{)|requires(?= \{)|ensures(?= \{)|uses(?= \{)|invariant(?= \{)|decreases(?= \{))\b"
TY = r"\b(int|float|bool|str|Result|Json|Set)\b|\b[A-Z]\w*\b"


def blocks(text):
    """(lang, file name or "", body) for every fenced block, in order."""
    return [(m.group(1), m.group(2).strip(), m.group(3)) for m in re.finditer(r"^```(\w*)([^\n`]*)\n(.*?)^```$", text, re.M | re.S)]


def programs():
    """(chapter, index, kind, file name, body, files written before it, expected output or None) for every block that can run."""
    found = []
    for path in CHAPTERS:
        files, bs = {}, blocks(open(path).read())
        for i, (lang, name, body) in enumerate(bs):
            if lang == "plank" and name:
                files[name] = body
            if lang == "plank" and re.search(r"^fn main\(\)", body, re.M):
                want = bs[i + 1][2] if i + 1 < len(bs) and bs[i + 1][0] == "output" else None
                # a named program with no output under it is run by a session further down, so here it is only laid out
                found.append((path, i, "listing" if name and want is None else "program", name or "prog.pk", body, dict(files), want))
            elif lang == "session":
                found.append((path, i, "session", "", body, files, None))  # every file in the chapter, so it can open on the finished tool
    return found


def run_session(body, d):
    """Run the `$ ` lines of a session in one shell and lay it out again with what they really printed."""
    commands = [l[2:] for l in body.splitlines() if l.startswith("$ ")]
    mark = "<<<next>>>"
    script = "".join(f"{c}\nprintf '%s' '{mark}'\n" for c in commands)
    env = {**os.environ, "PATH": ROOT + os.pathsep + os.environ["PATH"]}
    got = subprocess.run(["sh", "-c", "exec 2>&1\n" + script], capture_output=True, text=True, cwd=d, env=env, stdin=subprocess.DEVNULL)
    return "".join(f"$ {c}\n{out}" for c, out in zip(commands, got.stdout.split(mark)))


def check_one(job):
    path, i, kind, name, body, files, want = job
    # a scratch folder per program, so files it writes vanish; lib/ is linked in so `import "lib/ai.pk"` resolves
    d = tempfile.mkdtemp()
    plank = os.path.abspath(os.environ.get("PLANK") or os.path.join(ROOT, "plank"))  # tasks need the one compiler/ makes
    where = f"{path} block {i + 1}"
    try:
        os.symlink(os.path.join(ROOT, "lib"), os.path.join(d, "lib"))
        for f, text in files.items():
            os.makedirs(os.path.dirname(os.path.join(d, f)) or d, exist_ok=True)
            open(os.path.join(d, f), "w").write(text)
        if kind == "session":
            got = run_session(body, d)
            return None if got == body else f"{where}: the session went\n{got}but the book says\n{body}"
        open(os.path.join(d, name), "w").write(body)
        got = None if kind == "listing" else subprocess.run([plank, "run", name], capture_output=True, text=True, cwd=d, stdin=subprocess.DEVNULL)
        fmt = subprocess.run([plank, "fmt", "--check", *files, name], capture_output=True, text=True, cwd=d)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    if got and got.returncode != 0:
        return f"{where}: did not run\n{body}\n{got.stderr}"
    if got and want is not None and got.stdout != want:
        return f"{where}: printed\n{got.stdout}but the book says\n{want}"
    if fmt.returncode != 0:
        return f"{where}: not laid out the way plank fmt would\n{fmt.stdout}{fmt.stderr}"
    return None


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", lambda m: "<code>" + m.group(1) + "</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    return s


def highlight(code):
    """Plank source to HTML: comments, strings (with their \\( ) holes), keywords, types and numbers."""
    out, i = [], 0
    tok = re.compile(r"(?P<c>#[^\n]*)|(?P<s>\"(?:\\.|[^\"\\])*\")|(?P<k>" + KW + ")|(?P<t>" + TY + r")|(?P<n>\b\d+(?:\.\d+)?(?:e\d+)?\b)")
    for m in tok.finditer(code):
        out.append(html.escape(code[i:m.start()], quote=False))
        t = html.escape(m.group(0), quote=False)
        out.append(f'<span class="{m.lastgroup}">{t}</span>')
        i = m.end()
    out.append(html.escape(code[i:], quote=False))
    return "".join(out)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def figure(caption, src, fig):
    svg = open(os.path.join("book", src)).read().strip()
    moves = " moves" if re.search(r'class="(step|only|gone|draw)\b', svg) else ""
    return f'<figure class="fig{moves}"><div class="fig-art">{svg}</div><figcaption><b>Figure {fig}:</b> {inline(caption)}</figcaption></figure>'


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows if not re.match(r"^\|[\s:|-]+\|$", r.strip())]
    head, body = cells[0], cells[1:]
    th = "".join(f"<th>{inline(c)}</th>" for c in head)
    tb = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
    return f'<div class="table"><table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>'


def render(text, chapter_id, label=None, plain="shell", figs=None):
    """One chapter to HTML. `label` overrides the opener ("Appendix A"); `plain` is how an unlabelled ``` block is
    shown, so the docs' examples get highlighted like the book's. Returns (title, number label, html)."""
    lines, out, i = text.split("\n"), [], 0
    para, title, number = [], None, label
    figs = figs if figs is not None else [0]

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush()
            mark = re.match("`+", line).group()  # four when there is a block of three inside
            lang, _, name = (line[len(mark):].strip() or plain).partition(" ")
            j = i + 1
            while not lines[j].startswith(mark):
                j += 1
            body = "\n".join(lines[i + 1:j])
            if lang == "plank":
                file = f' data-file="{html.escape(name)}"' if name else ""
                out.append(f'<pre class="code"{file}><code>{highlight(body)}</code></pre>')
            elif lang == "session":
                typed = "\n".join(f'<b>{html.escape(l, quote=False)}</b>' if l.startswith("$ ") else html.escape(l, quote=False) for l in body.split("\n"))
                out.append(f'<pre class="shell session"><code>{typed}</code></pre>')
            elif lang == "output":
                out.append(f'<pre class="output" aria-label="Output"><code>{html.escape(body, quote=False)}</code></pre>')
            else:
                out.append(f'<pre class="shell"><code>{html.escape(body, quote=False)}</code></pre>')
            i = j + 1
            continue
        m = re.match(r"^(#{1,3}) (.*)", line)
        f = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", line)
        ix = re.match(r"^<!-- index: (.*) -->$", line)
        if m:
            flush()
            level, words = len(m.group(1)), m.group(2)
            if level == 1:
                n = re.match(r"^(\d+)\. (.*)", words)
                if n and not label:
                    number, words = "Chapter " + n.group(1), n.group(2)
                    figs[0] = int(n.group(1))
                title = words
                out.append(f'<h1 id="{chapter_id}">{inline(words)}</h1>')
            else:
                out.append(f'<h{level} id="{chapter_id}-{slug(words)}">{inline(words)}</h{level}>')
        elif f:
            flush()
            figs.append(None)
            out.append(figure(f.group(1), f.group(2), f"{figs[0] or chapter_id[-1].upper()}-{len(figs) - 1}"))
        elif ix:
            flush()
            out.append(f'<a class="ix" data-ix="{html.escape(ix.group(1))}"></a>')
        elif line.startswith(">"):
            flush()
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(lines[i][1:].removeprefix(" "))
                i += 1
            head = re.match(r"^\*\*([^*]+)\*\*\s*", quote[0])
            kind = head.group(1) if head else "Note"
            if head:
                quote[0] = quote[0][head.end():]
            _, _, inner = render("\n".join(quote), chapter_id, label="box", plain=plain, figs=figs)
            out.append(f'<aside class="box {slug(kind).split("-")[0]}"><p class="box-h">{inline(kind)}</p>{inner}</aside>')
            continue
        elif line.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append(table(rows))
            continue
        elif re.match(r"^(- |\d+\. )", line):
            flush()
            ordered = not line.startswith("- ")
            items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join("<li>" + inline(x) + "</li>" for x in items) + f"</{tag}>")
            continue
        elif not line.strip():
            flush()
        else:
            para.append(line.strip())
        i += 1
    flush()
    return title, number, "\n".join(out)


def section(cid, number, title, body, n):
    """A chapter opener in the No Starch way: a big number, the title, a halftone plate; then the text."""
    big = number.split()[-1] if number else ""
    z, x, y = ART[n % len(ART)]
    head = f'<header class="opener"><div class="plate" style="--z: {z}%; --x: {x}%; --y: {y}%" aria-hidden="true"></div>'
    head += f'<p class="chap-no"><span>{number or ""}</span><b>{big}</b></p></header>' if number else "</header>"
    edit = f'<a class="edit" href="https://github.com/nulljosh/plank/edit/main/{cid}">Edit this page</a>'
    return f'<section class="chapter" data-src="{cid}">\n{head}\n{body}\n{edit}\n</section>'


def index(parts, pages):
    """The index at the back, from the markers in the text. Gives every marker an id and returns (parts, html). On the web
    a locator is the chapter; in the PDF, where `pages` says where each marker landed, it is the page number."""
    entries, see, count = {}, {}, 0

    def take(where):
        def one(m):
            nonlocal count
            count += 1
            for term in html.unescape(m.group(1)).split(";"):
                name, arrow, target = (t.strip() for t in term.partition("=>"))
                if arrow:
                    see[name] = target
                    continue
                main, _, sub = (t.strip() for t in name.partition(" > "))
                entries.setdefault(main, {}).setdefault(sub, []).append((f"ix-{count}", where))
            return f'<a class="ix" id="ix-{count}"></a>'
        return one

    parts = [re.sub(r'<a class="ix" data-ix="([^"]*)"></a>', take(where), part) for where, part in parts]
    for name, target in see.items():
        if target not in entries or name in entries:
            sys.exit(f"index: {name} points at {target}, which is not an entry of its own")

    def locators(places):
        out, seen = [], set()
        for anchor, where in places:
            at = str(pages.get(anchor, "?")) if pages else where
            if at not in seen:
                seen.add(at)
                out.append(f'<a href="#{anchor}"' + ("" if pages else f' aria-label="{"appendix" if where.isalpha() else "chapter"} {where}"') + f">{at}</a>")
        return ", ".join(out)

    key = lambda t: (re.sub(r"[^a-z0-9 ]", "", t.lower()).strip() or "", t.lower())
    groups = {}
    for name in sorted([*entries, *see], key=key):
        first = key(name)[0][:1]
        groups.setdefault(first.upper() if first.isalpha() else "Symbols", []).append(name)
    out = []
    for letter, names in groups.items():
        rows = []
        for name in names:
            if name in see:
                rows.append(f"<li>{inline(name)}, <em>see</em> {inline(see[name])}</li>")
                continue
            subs = entries[name]
            own = " " + locators(subs[""]) if "" in subs else ""
            nested = "".join(f"<li>{inline(s)} {locators(subs[s])}</li>" for s in sorted(subs, key=key) if s)
            rows.append(f"<li>{inline(name)}{own}" + (f"<ul>{nested}</ul>" if nested else "") + "</li>")
        out.append(f'<div class="ix-group"><h2>{letter}</h2><ul>{"".join(rows)}</ul></div>')
    return parts, '<section class="chapter index">\n<h1 id="index">Index</h1>\n<p class="ix-how">' + \
        ("Numbers are pages." if pages else "Numbers are chapters, and each one takes you to the spot.") + \
        f'</p>\n<div class="ix-list">\n{"".join(out)}\n</div>\n</section>'


def page(pages=None):
    """The whole page. `pages` maps an anchor to its page in the PDF; without it this is the web page."""
    parts, toc = [], []

    def entry(cid, mark, title):
        at = f'<span>{pages.get(cid, "")}</span>' if pages else ""
        toc.append(f'<li><a href="#{cid}"><small>{mark}</small>{title}{at}</a></li>')

    for n, path in enumerate(CHAPTERS):
        cid = slug(os.path.basename(path)[:-3])
        title, number, body = render(open(path).read(), cid)
        mark = (number or "").removeprefix("Chapter ")
        entry(cid, mark, inline(title))
        parts.append((mark or "P", section(path, number, title, body, n)))
    for n, (path, letter, name) in enumerate(APPENDICES):
        cid = "appendix-" + letter.lower()
        text = re.sub(r"^# .*", "# " + name, open(path).read(), count=1)
        title, number, body = render(text, cid, label="Appendix " + letter, plain="plank")
        entry(cid, letter, inline(title))
        parts.append((letter, section(path, number, title, body, n + len(CHAPTERS))))
    entry("index", "", "Index")
    chapters, back = index(parts, pages)
    version = re.search(r'^VERSION = "([^"]+)"', open("plank.py").read(), re.M).group(1)
    tpl = open("book/page.html").read()
    return tpl.replace("{{toc}}", "\n".join(toc)).replace("{{chapters}}", "\n".join([*chapters, back])).replace("{{version}}", version)


# where every linked anchor landed, read out of a printed PDF; pypdf comes from uv, which plank needs anyway
PAGES = """
import json, sys
from pypdf import PdfReader
r = PdfReader(sys.argv[1])
print(json.dumps({k.lstrip("/"): r.get_destination_page_number(d) + 1 for k, d in r.named_destinations.items()}))
"""


def pdf():
    """Print the page to a PDF the way a reader's browser would, with the print styles in book.css."""
    chrome = os.environ.get("CHROME") or next((c for c in ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "google-chrome", "chromium"]
                                              if os.path.exists(c) or subprocess.run(["which", c], capture_output=True).returncode == 0), None)
    if not chrome:
        sys.exit("no Chrome found for --pdf; set CHROME=/path/to/chrome")
    # served over http, not file://: Chrome refuses CSS masks from file URLs
    import functools, http.server, threading
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory="site"))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    draft = "site/book/print.html"
    pages = {}
    try:
        for _ in range(2):  # the first pass finds the pages, the second prints their numbers
            open(draft, "w").write(page(pages or {"": 0}))
            # its own profile each time: a second Chrome on the same one quits, and that left the first pass, all question marks, as the book
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                ask = [chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=4000", f"--user-data-dir={profile}",
                       f"--print-to-pdf={os.path.join(ROOT, PDF)}", f"http://127.0.0.1:{srv.server_port}/book/print.html"]
                if all(subprocess.run(ask, capture_output=True).returncode for _ in range(3)):  # it quits now and then on a busy machine
                    sys.exit("Chrome would not print the book")
            if not pages:
                got = subprocess.run(["uv", "run", "-q", "--no-project", "--with", "pypdf", "python", "-c", PAGES, PDF], check=True, capture_output=True, text=True)
                pages = json.loads(got.stdout)
    finally:
        srv.shutdown()
        if os.path.exists(draft):
            os.remove(draft)
    print(f"wrote {PDF}, {os.path.getsize(PDF) // 1024} KB, {len(pages)} places numbered")


if __name__ == "__main__":
    if "--check" in sys.argv:
        progs = programs()
        with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
            fails = [f for f in pool.map(check_one, progs) if f]
        for f in fails:
            print("FAIL", f)
        stale = not os.path.exists(OUT) or open(OUT).read() != page()
        if stale:
            print(f"FAIL {OUT} is stale, run python3 tools/gen-book.py")
        print(f"{len(progs)} programs in the book, {len(fails)} wrong")
        sys.exit(1 if fails or stale else 0)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write(page())
    print(f"wrote {OUT}, {len(CHAPTERS)} chapters, {len(APPENDICES)} appendices, {len(programs())} programs")
    if "--pdf" in sys.argv:
        pdf()
