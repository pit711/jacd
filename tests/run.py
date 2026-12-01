#!/usr/bin/env python3
"""Tests for check.py:  python3 tests/run.py"""
import os, sys, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import check
def hits(f, ignore=()):
    p = os.path.join(HERE, 'samples', f)
    return sorted((h['kind'], h['line'], h['text']) for h in check.check(f, f, open(p, encoding='utf-8').read(), ignore)[1])
EXPECT = {
    'page.html': [('DUP', 10, 'The receiver needs firmware 2.2.6 or newer and a USB cable that carries data.'), ('FILLER', 6, 'How it works'),
                  ('FILLER', 11, 'Learn more'), ('SLOGAN', 5, "One board. That's all."), ('SLOGAN', 12, 'One pin. One question. One brand.')],
    'clean.html': [],                                           # two factual sentences in body text are no slogan
    'Localizable.strings': [('FILLER', 2, 'Welcome to the app'), ('FILLER', 4, 'Oops! Something went wrong.')],
    'Localizable.xcstrings': [('FILLER', 3, 'Bug fixes and performance improvements'), ('SLOGAN', 2, 'Nothing here. Yet.')],
    'strings.xml': [('FILLER', 3, 'Was du brauchst')],          # follow_hint is no title key
    'app_en.arb': [('FILLER', 1, "Let's go"), ('FILLER', 1, 'Seamless pairing over Bluetooth')],
    'notes.md': [('FILLER', 1, 'Built for the road')],
    # source code: only the text of UI calls, no comments, no keys
    'ContentView.swift': [('FILLER', 6, 'Welcome to the app'), ('FILLER', 8, "Let's go"), ('SLOGAN', 12, 'Built for you. Made to last.')],
    'MainScreen.kt': [('FILLER', 4, 'Oops! Etwas ist schiefgelaufen.'), ('FILLER', 7, 'Mehr erfahren')],
    'home.dart': [('FILLER', 3, 'Discover your traffic lights')],
    'Info.plist': [('FILLER', 3, 'We need your location to unleash the full experience.')],
    'Resources.resw': [('FILLER', 3, "Let's get started")],
    'MainWindow.xaml': [('FILLER', 3, 'Welcome to the transmitter'), ('SLOGAN', 1, 'Powerful. Simple.')],
    'Dialog.cs': [('FILLER', 4, 'Oops! Something went wrong.')],
    # French, Spanish, Dutch, Italian, Portuguese
    'accueil.html': [('FILLER', 3, 'Comment ça marche'), ('FILLER', 5, 'En savoir plus'), ('FILLER', 6, 'Cómo funciona'), ('FILLER', 8, 'Hoe het werkt'),
                     ('FILLER', 9, 'Come funziona'), ('FILLER', 10, 'Saiba mais')]       # 'learn more' inside a sentence is no hit,
}
bad = 0
for f, want in EXPECT.items():
    got = hits(f)
    if got != sorted(want): bad += 1; print('FAIL', f, '\n  got ', got, '\n  want', sorted(want))
# scripts and comments are not copy; the ignore list removes a line
src = open(os.path.join(HERE, 'samples', 'page.html'), encoding='utf-8').read()
all_text = [t for _, _, t, _ in check.texts('page.html', src)]
if any('var x' in t for t in all_text): bad += 1; print('FAIL script text was read')
with_ign = [t for _, _, t, _ in check.texts('page.html', src) if not any(i in t.lower() for i in check.load_ignore(os.path.join(HERE, 'samples', 'ignore.txt')))]
if any('Search ingredients' in t for t in with_ign) or not any('Search ingredients' in t for t in all_text): bad += 1; print('FAIL ignore list')
with contextlib.redirect_stdout(io.StringIO()): rc = check.main(['--json', os.path.join(HERE, 'samples', 'clean.html')])
if rc != 0: bad += 1; print('FAIL exit code for a clean file')
# verify.py: 0 = text-only edit, 1 = something else changed
import verify
V = [('a.swift', 'Text("Welcome to \\(name)")\nlet k = "id_key"', 'Text("Hello \\(name)")\nlet k = "id_key"', 0),
     ('a.swift', 'Text("Welcome to \\(name)")', 'Text("Hello")', 1),                       # interpolation lost
     ('a.swift', 'Button("Let\'s go") { start() }', 'Button("Start") { begin() }', 1),      # code changed
     ('a.swift', 'let k = "id_key"', 'let k = "idkey"', 1),                                  # key-like string changed
     ('a.kt', 'Text("Oops $count files")', 'Text("$count files failed")', 0),
     ('strings.xml', '<resources><string name="a">Hi %1$s, <b>go</b></string></resources>', '<resources><string name="a">%1$s: <b>start</b></string></resources>', 0),
     ('strings.xml', '<resources><string name="a">Hi %1$s</string></resources>', '<resources><string name="a">Hi</string></resources>', 1),
     ('strings.xml', '<resources><string name="a">Hi</string></resources>', '<resources><string name="a">Hi</resources>', 1),
     ('L.strings', '"a" = "Open %@";\n"b" = "x";', '"a" = "%@ öffnen";\n"b" = "y";', 0),
     ('L.strings', '"a" = "Open %@";', '"a" = "Open %@"', 1),                                # semicolon lost
     ('x.arb', '{"a":"Hi {name}","@a":{"description":"d"}}', '{"a":"{name}: hi","@a":{"description":"d"}}', 0),
     ('x.arb', '{"a":"Hi {name}"}', '{"b":"Hi {name}"}', 1),                                 # key renamed
     ('p.html', '<h2 class="x" id="how">How it works</h2><script>var a=1</script>', '<h2 class="x" id="how">Setup</h2><script>var a=1</script>', 0),
     ('p.html', '<h2 class="x" id="how">How it works</h2>', '<h2 class="x" id="setup">Setup</h2>', 1),   # anchor id changed
     ('p.html', '<p>a</p><script>var a=1</script>', '<p>a</p><script>var a=2</script>', 1),
     ('w.xaml', '<W><Button Content="Let\'s go" Click="On"/><T Text="{Binding S}"/></W>', '<W><Button Content="Start" Click="On"/><T Text="{Binding S}"/></W>', 0),
     ('w.xaml', '<W><T Text="{Binding S}"/></W>', '<W><T Text="{Binding T}"/></W>', 1),      # binding changed
     ('r.resw', '<root><data name="a.Content"><value>Go {0}</value></data></root>', '<root><data name="a.Content"><value>{0} starten</value></data></root>', 0),
     ('r.resw', '<root><data name="a.Content"><value>Go {0}</value></data></root>', '<root><data name="a.Content"><value>Go</value></data></root>', 1)]
for n, a, b, want in V:
    got = 1 if verify.compare(n, a, b) else 0
    if got != want: bad += 1; print('FAIL verify', n, a[:50], '→', b[:50], verify.compare(n, a, b))
total = len(EXPECT) + 3 + len(V)
print('%d of %d checks failed' % (bad, total) if bad else 'all %d checks passed' % total)
sys.exit(1 if bad else 0)
