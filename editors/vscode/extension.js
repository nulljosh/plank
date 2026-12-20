// Plank for VS Code. Everything clever is in `plank lsp` (compiler/lsp.pk); this starts it and adds a Run button.
const vscode = require('vscode');
const { LanguageClient } = require('vscode-languageclient/node');

let client;
const plank = () => vscode.workspace.getConfiguration('plank').get('path') || 'plank';

async function start() {
  const run = { command: plank(), args: ['lsp'] };
  client = new LanguageClient('plank', 'Plank', run, { documentSelector: [{ scheme: 'file', language: 'plank' }] });
  try {
    await client.start();
  } catch (err) {
    client = undefined;
    const pick = await vscode.window.showErrorMessage(`Plank 7 or newer did not start from "${run.command}".`, 'How to install', 'Set the path');
    if (pick === 'How to install') vscode.env.openExternal(vscode.Uri.parse('https://plank.jaybulb.com/#install'));
    if (pick === 'Set the path') vscode.commands.executeCommand('workbench.action.openSettings', 'plank.path');
  }
}

async function stop() {
  const old = client;
  client = undefined;
  if (old) await old.stop().catch(() => {});
}

async function runFile() {
  const doc = vscode.window.activeTextEditor && vscode.window.activeTextEditor.document;
  if (!doc || doc.languageId !== 'plank') return;
  await doc.save();
  // as a task, so the file name goes to plank as one argument whatever is in it
  const job = new vscode.Task({ type: 'process' }, vscode.TaskScope.Workspace, 'run', 'plank', new vscode.ProcessExecution(plank(), ['run', doc.uri.fsPath]));
  job.presentationOptions = { reveal: vscode.TaskRevealKind.Always, clear: true };
  await vscode.tasks.executeTask(job);
}

exports.activate = async (context) => {
  context.subscriptions.push(
    vscode.commands.registerCommand('plank.run', runFile),
    vscode.commands.registerCommand('plank.restart', async () => { await stop(); await start(); }),
    vscode.workspace.onDidChangeConfiguration(async (e) => { if (e.affectsConfiguration('plank.path')) { await stop(); await start(); } }),
  );
  await start();
};

exports.deactivate = stop;
