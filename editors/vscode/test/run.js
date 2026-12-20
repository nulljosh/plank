// A real VS Code, with this extension and nothing else, on a folder of one broken program. PLANK says which plank.
const path = require('path'), fs = require('fs'), os = require('os');
const { runTests } = require('@vscode/test-electron');

(async () => {
  const root = path.resolve(__dirname, '..');
  const work = fs.mkdtempSync(path.join(os.tmpdir(), 'plank-vscode-'));
  fs.mkdirSync(path.join(work, '.vscode'));
  fs.writeFileSync(path.join(work, '.vscode', 'settings.json'), '{}');
  fs.copyFileSync(path.join(__dirname, 'shop.pk'), path.join(work, 'shop.pk'));
  const home = fs.mkdtempSync(path.join(os.tmpdir(), 'pv-'));  // short: VS Code puts a socket in it
  fs.mkdirSync(path.join(home, 'User'), { recursive: true });
  fs.writeFileSync(path.join(home, 'User', 'settings.json'), JSON.stringify({ 'plank.path': path.resolve(process.env.PLANK || 'plank') }));
  await runTests({
    extensionDevelopmentPath: root,
    extensionTestsPath: path.join(__dirname, 'suite'),
    launchArgs: [work, '--disable-extensions', '--disable-workspace-trust', '--user-data-dir', home],
  });
})().catch((err) => { console.error(String(err)); process.exit(1); });
