# Easy Code untuk VS Code

Syntax highlighting untuk file `.ec` dan `.ecid`.

## Pasang (tanpa Marketplace)

Salin folder ini ke folder ekstensi VS Code lalu restart VS Code:

```bash
# Linux / macOS
cp -r editors/vscode ~/.vscode/extensions/easy-code
# Windows (PowerShell)
Copy-Item -Recurse editors\vscode $env:USERPROFILE\.vscode\extensions\easy-code
```

Atau bungkus jadi `.vsix`: `npx @vscode/vsce package` lalu *Extensions → … → Install from VSIX*.

## Memperbarui grammar

Grammar dihasilkan otomatis dari `ec/keywords.py`:

```bash
python tools/gen_grammar.py
```
