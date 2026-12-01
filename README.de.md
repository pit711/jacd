# JACD: Just Another Claude Deslopper

English: [README.md](README.md) · [SKILL.md](SKILL.md)

Skill für Claude Code. Entfernt Werbefloskeln aus Website- und App-Texten (Android, iOS, Windows) und prüft, dass kein Code geändert wurde.

![Website-Text vorher und nachher](docs/web.png)

![App-Ansichten vorher und nachher](docs/app.png)

![Ausgabe von check.py und verify.py](docs/term.png)

| Vorher | Nachher |
|---|---|
| Ein Board. Mehr nicht. | Empfänger |
| Three steps. Then drive. | Setup |
| How it works | Setup |
| What you need | Hardware |
| Oops! Etwas ist schiefgelaufen. | Keine Verbindung zum Empfänger. Bluetooth einschalten. |
| Bug fixes and performance improvements | Fehler behoben: Karte blieb nach dem Drehen leer. |

## Installieren

```sh
git clone https://github.com/pit711/jacd ~/.claude/skills/deslopper
```

## Benutzen

In Claude Code: `/deslopper <was geprüft werden soll>` oder „desloppe das“ schreiben.

## Dateien

| Datei | Inhalt |
|---|---|
| `SKILL.md` | Muster, Ersatzregeln, Fundorte der Texte, Vorgehen, Grenzen. Englisch; diese Datei lädt Claude Code. |
| `SKILL.de.md` | Deutsche Fassung von `SKILL.md`. |
| `check.py` | Listet Überschriften auf und meldet Floskeln, Slogans und Doppeltes mit Datei und Zeile. Liest nur. |
| `patterns.txt` | Die Floskel-Muster: Englisch, Deutsch, Französisch, Spanisch, Italienisch, Niederländisch, Portugiesisch. |
| `verify.py` | Vergleicht vorher und nachher: Nur Text darf sich geändert haben. |
| `.jacdignore.example` | Vorlage für die Ausnahmeliste. |
| `docs/` | Bilder dieser Readme und ihre HTML-Quellen. |
| `CONTRIBUTING.md`, `CHANGELOG.md` | Muster und Formate ergänzen; Versionen. Beide englisch. |
| `tests/` | Beispieldateien je Format und `run.py`. |

## check.py

```sh
python3 check.py https://example.com/          # Webseite
python3 check.py app/src/main/res/values/      # Android strings.xml
python3 check.py MyApp/Localizable.xcstrings   # iOS
python3 check.py fastlane/metadata/            # Store-Texte
python3 check.py --json site/ > hits.json      # maschinenlesbar
```

Ausgabe für `tests/samples/page.html`:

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

| Treffer | Bedeutung |
|---|---|
| `FILLER` | Floskel aus `patterns.txt`. |
| `SLOGAN` | Zwei bis vier Kurzsätze in einer Überschrift, einem Knopf oder einem String, dessen Schlüssel `title`, `button`, `cta` oder Ähnliches enthält. |
| `DUP` | Derselbe Satz (ab 6 Wörtern) zweimal in einer HTML- oder Markdown-Seite. |

- Eingabe: Dateien, Ordner, Adressen.
- Websites: HTML, Markdown, Text, `.json`.
- iOS: `.strings`, `.xcstrings`, `Info.plist`, UI-Aufrufe in `.swift`.
- Android: `strings.xml`, UI-Aufrufe in `.kt`.
- Windows: `.resw`, `.resx`, Text-Attribute in `.xaml`, `MessageBox.Show` und Text-Eigenschaften in `.cs`.
- Flutter: `.arb`, UI-Aufrufe in `.dart`.
- Rückgabewert: 1 bei Treffern, sonst 0. Als Pre-Commit-Hook oder CI-Schritt nutzbar.
- Ausnahmeliste: `.jacdignore` im aktuellen Ordner oder `--ignore DATEI`. Ein Eintrag je Zeile; Text, der einen Eintrag enthält, wird übersprungen. Vorlage: `.jacdignore.example`.
- Eigene Muster: `--patterns DATEI` ersetzt `patterns.txt`.
- Version: `python3 check.py --version`.
- Braucht Python 3 und `curl`.
- Überspringt Bau-Ordner und Ordner, die mit einem Punkt beginnen.
- Grenzen: vergleicht mit einer festen Musterliste und findet Floskeln außerhalb der Liste nicht. Texte werden nicht über Dateien hinweg verglichen. Im Quelltext sieht es nur Zeichenketten in bekannten UI-Aufrufen.
- An fünf öffentlichen Projekten erprobt (Android, iOS, Flutter, Windows): kein Absturz, höchstens 3 Sekunden je Projekt.

### Pre-Commit-Hook

```sh
cat > .git/hooks/pre-commit <<'EOF'
#!/bin/sh
python3 ~/.claude/skills/deslopper/check.py $(git diff --cached --name-only --diff-filter=ACM) || {
  echo "JACD: Floskeln gefunden. Beheben oder den Text in .jacdignore eintragen."; exit 1; }
EOF
chmod +x .git/hooks/pre-commit
```
- Die Ausgabe ist englisch.

## verify.py

```sh
python3 verify.py --git              # Arbeitsstand gegen den letzten Commit
python3 verify.py --git main         # gegen einen anderen Stand
python3 verify.py alt/ neu/          # zwei Ordner oder zwei Dateien
```

| Dateityp | Prüfung |
|---|---|
| String-Ressourcen (`.strings`, `.xcstrings`, `strings.xml`, `.resx`, `.resw`, `.plist`, `.arb`, `.json`) | Datei lesbar. Gleiche Schlüssel. Gleiche Platzhalter (`%@`, `%1$s`, `{name}`, `{0}`, `${x}`, `\(x)`) und Tags je Schlüssel. |
| HTML, XAML | Gleiche Tags und Attribute in gleicher Reihenfolge. Skripte, Stile und Bindungen unverändert. |
| Quelltext (`.swift`, `.kt`, `.dart`, `.cs`, `.js`, `.ts`, `.py`, `.java`, C-Familie) | Alles außerhalb von Zeichenketten identisch. Gleiche Anzahl Zeichenketten. Gleiche Platzhalter je Zeichenkette. Schlüsselartige Zeichenketten unverändert. |
| Sonstiges | Wird als `NOT CHECKED` gemeldet. |

- Rückgabewert: 1, wenn eine Datei `BROKEN` oder `NOT CHECKED` ist, sonst 0.
- Grenzen: vergleicht die Struktur, übersetzt aber nichts. Nach der Änderung die App bauen und testen. Ein entferntes Element oder ein entfernter String wird als `BROKEN` gemeldet und braucht eine Prüfung von Hand.

## Tests

```sh
python3 tests/run.py
```

## Mitmachen

Siehe `CONTRIBUTING.md` (englisch).

## Lizenz

MIT, siehe `LICENSE`.
