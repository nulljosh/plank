"""Talk to `plank lsp` the way an editor does. `python3 tests/lsp.py path/to/plank`; test.py runs it on the plank it builds."""
import json, os, subprocess, sys, tempfile

SHOP = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../editors/vscode/test/shop.pk")).read()


class Editor:
    def __init__(self, plank):
        self.err = tempfile.TemporaryFile()
        self.p = subprocess.Popen([plank, "lsp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.err)
        self.n, self.marks, self.last = 0, {}, b""

    def stopped(self):
        """Why it died: how it exited, what it said, and what it was last sent."""
        self.err.seek(0)
        return f"plank lsp stopped: exit {self.p.wait()}\n{self.err.read().decode(errors='replace')[-800:]}\nlast sent: {self.last.decode(errors='replace')[-1200:]}"

    def send(self, message):
        body = json.dumps({**message, "jsonrpc": "2.0"}, ensure_ascii=False).encode()
        self.last = body
        self.p.stdin.write(b"Content-Length: %d\r\n\r\n" % len(body) + body)
        self.p.stdin.flush()

    def read(self):
        size = 0
        while (line := self.p.stdout.readline()) != b"\r\n":
            assert line, self.stopped()
            size = int(line.split(b":")[1])
        return json.loads(self.p.stdout.read(size))

    def ask(self, method, **params):
        self.n += 1
        self.send({"id": self.n, "method": method, "params": params})
        reply = self.read()
        assert reply["id"] == self.n, reply
        return reply.get("result", reply.get("error"))

    def write(self, uri, text):
        """Open or change a file, and what is marked wrong in it: (line from 1, marked text, message)."""
        doc = {"uri": uri, "languageId": "plank", "version": 1}
        if uri in self.marks:
            self.send({"method": "textDocument/didChange", "params": {"textDocument": doc, "contentChanges": [{"text": text}]}})
        else:
            self.send({"method": "textDocument/didOpen", "params": {"textDocument": {**doc, "text": text}}})
        said = self.read()["params"]
        assert said["uri"] == uri, said
        lines = text.split("\n")
        self.marks[uri] = [(d["range"]["start"]["line"] + 1, utf16(lines[d["range"]["start"]["line"]], d["range"]["start"]["character"], d["range"]["end"]["character"]), d["message"])
                           for d in said["diagnostics"]]
        return self.marks[uri]

    def at(self, what, uri, text, mark="|"):
        """Ask about the place where | stands in text."""
        before, after = text.split(mark)
        self.write(uri, before + after)
        place = {"line": before.count("\n"), "character": len(before.split("\n")[-1].encode("utf-16-le")) // 2}
        return self.ask("textDocument/" + what, textDocument={"uri": uri}, position=place)


def utf16(line, a, b):
    return line.encode("utf-16-le")[a * 2:b * 2].decode("utf-16-le")


def main(plank):
    box = os.path.realpath(tempfile.mkdtemp())
    uri = lambda name: "file://" + box.replace(" ", "%20") + "/" + name
    e = Editor(plank)
    can = e.ask("initialize", capabilities={})["capabilities"]
    assert can["hoverProvider"] and can["completionProvider"]["triggerCharacters"] == ["."]
    e.send({"method": "initialized", "params": {}})

    shop = uri("my%20shop.pk")
    assert e.write(shop, SHOP) == [(9, "cost", "Item has no field 'cost', it has name, price"), (11, "return sum * 1.12", "int * float: types must match, use int() or float()"),
                                   (16, 'print("items: " + len(cart))', "str + int: types must match, use str()"), (17, "totl", "unknown function 'totl'")], e.marks
    assert e.write(uri("part.pk"), "fn twice(x: int) -> int {\n  return x * 2\n}\n") == []  # a file made to be imported needs no main
    assert e.write(uri("emoji.pk"), 'fn main() {\n  print("😀é", nope)\n}\n') == [(2, "nope", "unknown variable 'nope'")]
    assert "cannot import" in e.write(uri("lost.pk"), 'import "gone.pk"\nfn main() {\n}\n')[0][2]
    assert "run the program once" in e.write(uri("pkg.pk"), 'import "github.com/nobody/nothing@v0/x.pk"\nfn main() {\n}\n')[0][2]  # no fetching while typing

    hover = lambda text: (e.at("hover", shop, text) or {"contents": {"value": ""}})["contents"]["value"]
    tidy = "struct P {\n  x: int\n  # doubles it\n  fn twice() -> int {\n    return self.x * 2\n  }\n}\n\n# makes one\nfn make(n: int) -> P {\n  return P(n)\n}\n\nfn main() {\n  let some = [make(1)]\n  USE\n}\n"
    use = lambda text: tidy.replace("USE", text)
    assert "some: [P]" in hover(use("print(so|me)"))
    assert "fn make(n: int) -> P" in hover(use("print(ma|ke(2).x)")) and "makes one" in hover(use("print(ma|ke(2).x)"))
    assert "fn twice() -> int" in hover(use("print(some[0].twi|ce())")) and "doubles it" in hover(use("print(some[0].twi|ce())"))
    assert "sleep(seconds" in hover(use("sle|ep(1.0)")) and "map(" in hover(use("print(some.ma|p(fn(p) => p.x))"))
    assert hover(use("# so|me")) == ""

    goes = lambda text: e.at("definition", shop, text)["range"]["start"]
    assert goes(use("print(ma|ke(2))")) == {"line": 9, "character": 3} and goes(use("print(so|me)")) == {"line": 14, "character": 6}
    assert goes(use("print(some[0].twi|ce())")) == {"line": 3, "character": 5}

    offers = lambda text: {x["label"] for x in e.at("completion", shop, text)}
    assert offers(use("some[0].|")) == {"x", "twice"} and offers(use("print(some[0].|)")) == {"x", "twice"}
    assert {"append", "map"} <= offers(use("some.|")) and {"some", "make", "P", "print", "while"} <= offers(use("let z = |"))
    assert offers(use("let c = Channel<int>()\n  c.|")) == {"send", "receive", "close"} and offers(use("let t = spawn(fn() => 1)\n  t.|")) == {"wait", "ignore"}
    assert "spawn(fn() => ...) -> Task<T>" in hover(use("spa|wn(fn() => 1)"))
    assert offers(use("let z = 0..|")) == set() and "twice" in offers(tidy.replace("self.x", "self.|").replace("USE", "print(1)"))

    # nothing is offered that the compiler does not have
    for made in ('"a"', "[1]", '["a"]', '["a": 1]'):
        for name in sorted(offers(use(f"let v = {made}\n  v.|"))):
            tries = [e.write(shop, use(f"let v = {made}\n  v.{name}({args})")) for args in ("", "1", '"a"', "1, 1")]  # the wrong count reads as no such method
            assert any(not any(f"no method {name}()" in said or "not a dict method" in said for _, _, said in t) for t in tries), (made, name, tries)

    e.write(shop, tidy.replace("USE", "print(1)"))
    outline = e.ask("textDocument/documentSymbol", textDocument={"uri": shop})
    assert [(x["name"], [m["name"] for m in x["children"]]) for x in outline] == [("P", ["x", "twice"]), ("make", []), ("main", [])], outline
    e.write(shop, "fn main(){\n print( 1)\n}\n")
    tidied = lambda: e.ask("textDocument/formatting", textDocument={"uri": shop}, options={})
    assert [x["newText"] for x in tidied()] == ["fn main() {\n  print(1)\n}\n"]
    e.write(shop, "fn main( {\n")
    assert tidied() == []
    assert e.ask("no/such")["code"] == -32601

    # an unsaved change in one file shows in another that imports it, once it is saved
    e.write(uri("lib.pk"), "fn one() -> int {\n  return 1\n}\n")
    assert e.write(uri("uses.pk"), 'import "lib.pk"\nfn main() {\n  print(one() + 1)\n}\n') == []
    e.write(uri("lib.pk"), 'fn one() -> str {\n  return "1"\n}\n')
    e.send({"method": "textDocument/didSave", "params": {"textDocument": {"uri": uri("lib.pk")}}})
    after = {m["params"]["uri"]: m["params"]["diagnostics"] for m in (e.read() for _ in e.marks)}
    assert [d["message"] for d in after[uri("uses.pk")]] == ["str + int: types must match, use str()"], after[uri("uses.pk")]

    # cut off anywhere, a program gets an answer
    for cut in range(0, len(tidy), 7):
        e.at("completion", shop, tidy[:cut] + "|")
    assert e.ask("shutdown") is None
    e.send({"method": "exit"})
    assert e.p.wait(10) == 0


if __name__ == "__main__":
    main(sys.argv[1])
    print("ok")
