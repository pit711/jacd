# JACD: Just Another Claude Deslopper

Deutsch: [README.de.md](README.de.md) · [SKILL.de.md](SKILL.de.md)

Claude Code skill. Removes marketing filler from website and app copy (Android, iOS, Windows) and checks that no code changed.

![Website copy before and after](docs/web.png)

![App screens before and after](docs/app.png)

![Output of check.py and verify.py](docs/term.png)

| Before | After |
|---|---|
| One board. That's all. | Receiver |
| Three steps. Then drive. | Setup |
| How it works | Setup |
| What you need | Hardware |
| Oops! Something went wrong. | No connection to the receiver. Turn on Bluetooth. |
| Bug fixes and performance improvements | Fixed: the map stayed blank after rotating. |

## Install

```sh
git clone https://github.com/pit711/jacd ~/.claude/skills/deslopper
```

## Use

In Claude Code: `/deslopper <what to check>`, or write "deslop this".

## Files

| File | Content |
|---|---|
| `SKILL.md` | Patterns, replacement rules, file locations, procedure, limits. English; Claude Code loads this file. |
| `SKILL.de.md` | German version of `SKILL.md`. |
| `check.py` | Lists headings and reports filler, slogans and duplicates with file and line. Reads only. |
| `patterns.txt` | The filler patterns: English, German, French, Spanish, Italian, Dutch, Portuguese. |
| `verify.py` | Compares before and after: only text may have changed. |
| `.jacdignore.example` | Template for the ignore list. |
| `docs/` | Images of this README and their HTML sources. |
| `CONTRIBUTING.md`, `CHANGELOG.md` | How to add patterns and formats; versions. |
| `tests/` | Sample files per format and `run.py`. |

## check.py

```sh
python3 check.py https://example.com/          # web page
python3 check.py app/src/main/res/values/      # Android strings.xml
python3 check.py MyApp/Localizable.xcstrings   # iOS
python3 check.py fastlane/metadata/            # store copy
python3 check.py --json site/ > hits.json      # machine-readable
```

Output for `tests/samples/page.html`:

```
== tests/samples/page.html
  h1 (line 5): One board. That's all.
  h2 (line 6): How it works
  h2 (line 8): Setup
  SLOGAN tests/samples/page.html:5 h1: One board. That's all.
  FILLER tests/samples/page.html:6 h2: How it works
  FILLER tests/samples/page.html:11 button: Learn more
  DUP tests/samples/page.html:10 also line 9: The receiver needs firmware 2.2.6 or newer and a USB cable that carries data.
4 hits
```

| Hit | Meaning |
|---|---|
| `FILLER` | Phrase from `patterns.txt`. |
| `SLOGAN` | Two to four short sentences in a heading, a button or a string whose key contains `title`, `button`, `cta` or similar. |
| `DUP` | The same sentence (6 words or more) twice in one HTML or Markdown page. |

- Input: files, folders, URLs.
- Websites: HTML, Markdown, text, `.json`.
- iOS: `.strings`, `.xcstrings`, `Info.plist`, UI calls in `.swift`.
- Android: `strings.xml`, UI calls in `.kt`.
- Windows: `.resw`, `.resx`, text attributes in `.xaml`, `MessageBox.Show` and text properties in `.cs`.
- Flutter: `.arb`, UI calls in `.dart`.
- Exit code: 1 with hits, 0 without. Usable as a pre-commit hook or CI step.
- Ignore list: `.jacdignore` in the current folder or `--ignore FILE`. One entry per line; text that contains an entry is skipped. Template: `.jacdignore.example`.
- Own patterns: `--patterns FILE` replaces `patterns.txt`.
- Version: `python3 check.py --version`.
- Requires Python 3 and `curl`.
- Skips build folders and folders that start with a dot.
- Limits: matches a fixed pattern list and misses filler that is not on it. It does not compare text across files. In source code it sees only string literals in known UI calls.
- Tried on five public projects (Android, iOS, Flutter, Windows): no crash, up to 3 seconds per project.

### Pre-commit hook

```sh
cat > .git/hooks/pre-commit <<'EOF'
#!/bin/sh
python3 ~/.claude/skills/deslopper/check.py $(git diff --cached --name-only --diff-filter=ACM) || {
  echo "JACD: filler found. Fix it or add the text to .jacdignore."; exit 1; }
EOF
chmod +x .git/hooks/pre-commit
```

## verify.py

```sh
python3 verify.py --git              # working tree against the last commit
python3 verify.py --git main         # against another revision
python3 verify.py old/ new/          # two folders or two files
```

| File type | Check |
|---|---|
| String resources (`.strings`, `.xcstrings`, `strings.xml`, `.resx`, `.resw`, `.plist`, `.arb`, `.json`) | File parses. Same keys. Same placeholders (`%@`, `%1$s`, `{name}`, `{0}`, `${x}`, `\(x)`) and inline tags per key. |
| HTML, XAML | Same tags and attributes in the same order. Scripts, styles and bindings unchanged. |
| Source code (`.swift`, `.kt`, `.dart`, `.cs`, `.js`, `.ts`, `.py`, `.java`, C family) | Everything outside string literals identical. Same number of literals. Same placeholders per literal. Key-like strings unchanged. |
| Other | Reported as `NOT CHECKED`. |

- Exit code: 1 if a file is `BROKEN` or `NOT CHECKED`, else 0.
- Limits: it compares structure, it does not compile. Build and test the app after the edit. Removing an element or a string is reported as `BROKEN` and needs a manual check.

## Tests

```sh
python3 tests/run.py
```

## Contributing

See `CONTRIBUTING.md`.

## License

MIT, see `LICENSE`.
