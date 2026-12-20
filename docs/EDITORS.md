# Plank in your editor

`plank lsp` speaks the Language Server Protocol on standard input and output, so any editor that does can use it. It marks every mistake as you type, under the word it is about, and does hover, completion, go to definition, the outline and formatting. It needs Plank 7 or newer on your path. It never downloads anything: a package import it has not seen asks you to run the program once.

## VS Code

Take `plank-vscode-VERSION.vsix` from the [latest release](https://github.com/nulljosh/plank/releases/latest), then:

```
code --install-extension plank-vscode-7.0.0.vsix
```

It adds colours, format on save and a Run button. If `plank` is not where VS Code looks, set `plank.path`. The source is in `editors/vscode`.

## Neovim 0.11 or newer

```lua
vim.filetype.add({ extension = { pk = "plank" } })
vim.lsp.config("plank", { cmd = { "plank", "lsp" }, filetypes = { "plank" }, root_markers = { ".git" } })
vim.lsp.enable("plank")
```

## Helix

In `languages.toml`:

```toml
[language-server.plank]
command = "plank"
args = ["lsp"]

[[language]]
name = "plank"
scope = "source.plank"
file-types = ["pk"]
comment-token = "#"
indent = { tab-width = 2, unit = "  " }
language-servers = ["plank"]
auto-format = true
```
