#!/usr/bin/env python3
"""JACD check: finds marketing filler in websites and app copy.

  python3 check.py [--json] [--ignore FILE] [--patterns FILE] <file | folder | https://url> ...
  python3 check.py --version

Reads HTML (also from URLs), Markdown/text, iOS (.strings, .xcstrings, Info.plist, .swift), Android (strings.xml, .kt),
Windows (.resx, .resw, .xaml, .cs), Flutter/web (.arb, .json, .dart). In source code it reads only the text of UI calls
such as Text("…"), Button("…") or Content="…". It never changes a file.
Reports  FILLER  phrase from patterns.txt (English, German, French, Spanish, Italian, Dutch, Portuguese)
         SLOGAN  two to four short sentences in a heading, button or title string
         DUP     the same sentence twice in one page (HTML, Markdown)
Ignore list: .jacdignore in the current folder or --ignore FILE; one entry per line, text that contains an entry is skipped.
Exit code 1 when there are hits. It only knows known patterns; new filler has to be read."""
import sys, os, re, html, json, subprocess

__version__ = '1.0.1'
HERE = os.path.dirname(os.path.abspath(__file__))

def load_patterns(path=None):
    """Regular expressions from patterns.txt (next to this script) or from another file."""
    out = []
    for n, x in enumerate(open(path or os.path.join(HERE, 'patterns.txt'), encoding='utf-8'), 1):
        x = x.strip()
        if not x or x.startswith('#'): continue
        try: out.append(re.compile(x, re.I))
        except re.error as e: sys.exit('patterns.txt line %d: %s' % (n, e))
    return out

RX = load_patterns()
TWO = re.compile(r'^[A-ZÄÖÜ][^.!?]{2,28}\.(\s+[A-ZÄÖÜ][^.!?]{2,28}\.){1,3}$')   # "One board. That's all." / "One pin. One question. One brand."
TITLEKEY = re.compile(r'title|head|btn|button|cta|slogan|tagline|claim', re.I)   # string keys that hold headings or buttons
EXT = ('.html', '.htm', '.md', '.txt', '.strings', '.xcstrings', '.xml', '.arb', '.json', '.plist', '.swift', '.kt', '.dart', '.resx', '.resw', '.xaml', '.cs')
# UI calls whose first string argument is visible copy (Swift/SwiftUI, Kotlin/Compose, Dart/Flutter)
HEADCALL = r'navigationTitle|navigationBarTitle|Button|TextButton|ElevatedButton|OutlinedButton|FilledButton|Label|Section|Tab|title|setTitle|AppBar|TopAppBar|alert|confirmationDialog|Alert'
TEXTCALL = r'Text|Toggle|TextField|SecureField|Picker|Link|Menu|ProgressView|ContentUnavailableView|String\(localized:|NSLocalizedString|LocalizedStringKey|Snackbar|Toast\.makeText|SnackBar|Tooltip|setMessage|message|placeholder|hint|label|subtitle|description|footer|header'
CALL = re.compile(r'(?<![A-Za-z0-9_])(?P<fn>' + HEADCALL + '|' + TEXTCALL + r')\s*(?:\(|:)\s*(?:[A-Za-z_]+\s*[:=]\s*)?(?:context\s*,\s*)?(?P<q>"|\')(?P<t>(?:\\.|(?!(?P=q)).)*)(?P=q)')
HEADFN = re.compile(r'^(' + HEADCALL + r')$')
SKIP = ('node_modules', 'build', 'Pods', 'DerivedData', 'bin', 'obj', 'dist', 'vendor', 'Carthage')   # plus every folder that starts with a dot
CODEISH = re.compile(r'[{}=<>;\\@|`]|\w\(|://')                                  # text that looks like code, markup or a URL
DUPMIN = 40                                                                  # shortest text reported as duplicate

def clean(t): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()
def line(s, pos): return s.count('\n', 0, pos) + 1

def texts(name, s):
    """Returns (kind, location, text, line). kind: 'head' (heading/button/title), 'text', 'meta'."""
    n = name.lower(); out = []
    if n.endswith('.strings'):
        for m in re.finditer(r'"((?:[^"\\]|\\.)*)"\s*=\s*"((?:[^"\\]|\\.)*)"\s*;', s):
            out.append(('head' if TITLEKEY.search(m.group(1)) else 'text', m.group(1), m.group(2), line(s, m.start())))
    elif n.endswith('.xcstrings'):
        for key, v in json.loads(s).get('strings', {}).items():
            ln = line(s, max(0, s.find(json.dumps(key, ensure_ascii=False))))
            kind = 'head' if TITLEKEY.search(key) else 'text'
            locs = v.get('localizations') or {}
            for lang, loc in locs.items():
                val = loc.get('stringUnit', {}).get('value')
                if val: out.append((kind, key + ' [' + lang + ']', val, ln))
            if not locs: out.append((kind, key, key, ln))
    elif n.endswith('.xml') and '<resources' in s:
        for m in re.finditer(r'<string[^>]*name="([^"]+)"[^>]*>(.*?)</string>', s, re.S):
            out.append(('head' if TITLEKEY.search(m.group(1)) else 'text', m.group(1), clean(m.group(2)), line(s, m.start())))
    elif n.endswith(('.arb', '.json')):
        def walk(o, path):
            if isinstance(o, dict):
                for k, v in o.items():
                    if not str(k).startswith('@'): walk(v, path + [str(k)])
            elif isinstance(o, list):
                for i, v in enumerate(o): walk(v, path + [str(i)])
            elif isinstance(o, str) and o.strip() and (n.endswith('.arb') or ' ' in o.strip()):       # plain .json: skip tags, ids, enum values
                key = '.'.join(path)
                out.append(('head' if TITLEKEY.search(key) else 'text', key, o, line(s, max(0, s.find(json.dumps(o, ensure_ascii=False))))))
        try: walk(json.loads(s), [])
        except ValueError: pass
    elif n.endswith(('.resx', '.resw')):
        for m in re.finditer(r'<data\s+name="([^"]+)"[^>]*>\s*<value>(.*?)</value>', s, re.S):
            out.append(('head' if TITLEKEY.search(m.group(1)) or m.group(1).endswith(('.Content', '.Header', '.Title')) else 'text', m.group(1), clean(m.group(2)), line(s, m.start())))
    elif n.endswith('.xaml'):
        for m in re.finditer(r'\b(Text|Content|Header|Title|PlaceholderText|ToolTip|Label|Description|Message)="([^"{][^"]*)"', s):
            out.append(('head' if m.group(1) in ('Content', 'Header', 'Title', 'Label') else 'text', m.group(1), html.unescape(m.group(2)), line(s, m.start())))
    elif n.endswith('.cs'):
        code = re.sub(r'//[^\n]*|/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), s, flags=re.S)
        for m in re.finditer(r'\b(Text|Content|Title|Header|ToolTip|PlaceholderText|Message|MessageBox\.Show|ShowAsync)\s*(?:=|\()\s*\$?"((?:\\.|[^"\\])*)"', code):
            if re.search(r'[A-Za-zÄÖÜäöü]{3}', m.group(2)): out.append(('head' if m.group(1) in ('Content', 'Title', 'Header') else 'text', m.group(1), m.group(2), line(s, m.start())))
    elif n.endswith(('.swift', '.kt', '.dart')):
        code = re.sub(r'//[^\n]*|/\*.*?\*/', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), s, flags=re.S)     # comments are not copy
        for m in CALL.finditer(code):
            t = m.group('t')
            if len(t) < 3 or not re.search(r'[A-Za-zÄÖÜäöü]{3}', t) or re.fullmatch(r'[a-z0-9_.]+', t): continue   # keys, ids, format strings
            fn = m.group('fn').rstrip('(:')
            out.append(('head' if HEADFN.match(fn) else 'text', fn, t, line(s, m.start())))
    elif n.endswith('.plist') or (n.endswith('.xml') and '<plist' in s):
        for m in re.finditer(r'<key>([^<]*(?:UsageDescription|DisplayName|Title)[^<]*)</key>\s*<string>(.*?)</string>', s, re.S):
            out.append(('head' if 'Title' in m.group(1) or 'Name' in m.group(1) else 'text', m.group(1), clean(m.group(2)), line(s, m.start())))
    elif n.endswith(('.md', '.txt')):
        for i, x in enumerate(s.split('\n')):
            if x.strip(): out.append(('head' if x.lstrip().startswith('#') else 'text', 'line', x.strip('# ').strip(), i + 1))
    else:   # HTML: blank out scripts, styles and comments but keep the line numbers
        s = re.sub(r'<(script|style)[^>]*>.*?</\1>|<!--.*?-->', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), s, flags=re.S | re.I)
        spans = []
        for m in re.finditer(r'<(h[1-4]|button|title)\b[^>]*>(.*?)</\1>', s, re.S | re.I):
            t = clean(m.group(2))
            if t: out.append(('head', m.group(1).lower(), t, line(s, m.start()))); spans.append((m.start(), m.end()))
        for m in re.finditer(r'>([^<>]{3,})<', s):
            t = clean(m.group(1))
            if t and not any(a <= m.start() < b for a, b in spans): out.append(('text', 'text', t, line(s, m.start(1))))
        for m in re.finditer(r'<meta[^>]+content="([^"]{12,})"', s):
            out.append(('meta', 'meta', html.unescape(m.group(1)), line(s, m.start())))
    return out

def sources(args):
    for a in args:
        if a.startswith(('http://', 'https://')):
            r = subprocess.run(['curl', '-sL', '--max-time', '25', '-A', 'Mozilla/5.0 (JACD check)', a], capture_output=True)
            yield a, a + '.html', r.stdout.decode('utf-8', 'replace')
        elif os.path.isdir(a):
            for dp, dn, fn in os.walk(a):
                dn[:] = sorted(d for d in dn if d not in SKIP and not d.startswith('.') and not d.lower().startswith('build'))
                for f in sorted(fn):
                    if f.lower().endswith(EXT):
                        p = os.path.join(dp, f); yield p, f, open(p, encoding='utf-8', errors='replace').read()
        else:
            yield a, a, open(a, encoding='utf-8', errors='replace').read()

def check(label, name, s, ignore=()):
    """Returns (headings, hits); a hit is a dict with file, line, kind, where, text."""
    heads, hits, seen, first = [], [], set(), {}
    dup_ok = name.lower().endswith(('.html', '.htm', '.md'))      # pages only: in resources and code the same text in two places is normal
    for kind, where, t, ln in texts(name, s):
        if any(i in t.lower() for i in ignore): continue
        if kind == 'head' and where in ('h1', 'h2', 'h3', 'h4'): heads.append((where, t, ln))
        if dup_ok and kind != 'meta' and len(t) >= DUPMIN and len(t.split()) >= 6 and not CODEISH.search(t):
            if t in first and first[t] != ln and ('DUP', t) not in seen:
                seen.add(('DUP', t)); hits.append(dict(file=label, line=ln, kind='DUP', where='also line %d' % first[t], text=t))
            first.setdefault(t, ln)
        if (where, t) in seen: continue
        seen.add((where, t))
        if any(r.search(t) for r in RX): hits.append(dict(file=label, line=ln, kind='FILLER', where=where, text=t))
        elif kind == 'head' and TWO.match(t): hits.append(dict(file=label, line=ln, kind='SLOGAN', where=where, text=t))
    return heads, hits

def load_ignore(path):
    if not path or not os.path.isfile(path): return ()
    return tuple(x.strip().lower() for x in open(path, encoding='utf-8') if x.strip() and not x.startswith('#'))

def main(argv):
    global RX
    if '--version' in argv: print('JACD check ' + __version__); return 0
    as_json = '--json' in argv; argv = [a for a in argv if a != '--json']
    if '--patterns' in argv:
        i = argv.index('--patterns'); RX = load_patterns(argv[i + 1]); del argv[i:i + 2]
    ign = '.jacdignore'
    if '--ignore' in argv:
        i = argv.index('--ignore'); ign = argv[i + 1]; del argv[i:i + 2]
    if not argv: print(__doc__); return 2
    ignore = load_ignore(ign); allhits = []
    for label, name, s in sources(argv):
        heads, hits = check(label, name, s, ignore); allhits += hits
        if as_json or not (heads or hits): continue
        print('==', label)
        for w, t, ln in heads: print('  %s (line %d): %s' % (w, ln, t[:110]))
        for h in hits: print('  %s %s:%d %s: %s' % (h['kind'], h['file'], h['line'], h['where'], h['text'][:140]))
    if as_json: print(json.dumps(allhits, ensure_ascii=False, indent=1))
    else: print('%d hits' % len(allhits))
    return 1 if allhits else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
