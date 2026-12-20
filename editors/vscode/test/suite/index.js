const vscode = require('vscode'), assert = require('assert'), path = require('path');

const soon = async (what, get) => {
  for (let i = 0; i < 100; i++) {
    const got = await get();
    if (got) { console.log('ok   ' + what); return got; }
    await new Promise((r) => setTimeout(r, 200));
  }
  throw new Error('never happened: ' + what);
};

exports.run = async () => {
  const folder = vscode.workspace.workspaceFolders[0].uri.fsPath;
  const doc = await vscode.workspace.openTextDocument(path.join(folder, 'shop.pk'));
  const editor = await vscode.window.showTextDocument(doc);
  assert.equal(doc.languageId, 'plank');
  const ask = (how, line, ch) => vscode.commands.executeCommand('vscode.execute' + how, doc.uri, new vscode.Position(line, ch));
  const found = await soon('four mistakes', () => { const d = vscode.languages.getDiagnostics(doc.uri); return d.length === 4 && d; });
  assert.deepEqual(found.map((d) => d.range.start.line + 1), [9, 11, 16, 17]);
  assert.equal(doc.getText(found[0].range), 'cost');
  await soon('hover says the type', async () => JSON.stringify((await ask('HoverProvider', 15, 25)).map((h) => h.contents.map((c) => c.value))).includes('cart: [Item]'));
  await soon('definition', async () => { const d = await ask('DefinitionProvider', 14, 15); return d.length && (d[0].range || d[0].targetRange).start.line === 0; });
  await soon('outline', async () => { const s = await vscode.commands.executeCommand('vscode.executeDocumentSymbolProvider', doc.uri); return s && s.map((x) => x.name).join() === 'Item,total,main'; });
  await editor.edit((e) => e.replace(doc.lineAt(16).range, '    cart[0].'));
  await soon('completion offers the fields', async () => { const c = await ask('CompletionItemProvider', 16, 12); return c.items.some((i) => i.label === 'price') && c.items.some((i) => i.label === 'name'); });
  await editor.edit((e) => e.replace(new vscode.Range(0, 0, doc.lineCount, 0), 'fn main(){\n print( 1)\n}\n'));
  await soon('no mistakes once fixed', () => vscode.languages.getDiagnostics(doc.uri).length === 0);
  await vscode.commands.executeCommand('editor.action.formatDocument');
  await soon('format', () => doc.getText() === 'fn main() {\n  print(1)\n}\n');
  const done = new Promise((r) => vscode.tasks.onDidEndTaskProcess((e) => r(e.exitCode)));
  await vscode.commands.executeCommand('plank.run');
  assert.equal(await done, 0);
  console.log('ok   run');
};
