const vscode = require("vscode");

function runSceneCommand(subcmd, extraArgs = []) {
  const editor = vscode.window.activeTextEditor;
  if (!editor) {
    vscode.window.showErrorMessage("Open a .scene file before running physics-engine.");
    return;
  }
  const filePath = editor.document.uri.fsPath;
  const term = vscode.window.createTerminal("Physics Engine");
  term.show();
  const quoted = JSON.stringify(filePath);
  const args = [subcmd, quoted, ...extraArgs].join(" ");
  term.sendText(`world ${args}`);
}

function activate(context) {
  context.subscriptions.push(
    vscode.commands.registerCommand("scene.check", () => runSceneCommand("check")),
    vscode.commands.registerCommand("scene.run", () => runSceneCommand("run")),
    vscode.commands.registerCommand("scene.exec", () => runSceneCommand("exec")),
    vscode.commands.registerCommand("scene.phase", () => runSceneCommand("phase"))
  );
}

function deactivate() {}

module.exports = { activate, deactivate };
