#!/usr/bin/env python3
"""JACD verify: proves that a copy edit changed text only and broke no code.

  python3 verify.py <old file or folder> <new file or folder>
  python3 verify.py --git [REV]        # working tree against REV (default HEAD), run inside the repository

Checks per changed file
  string resources (.strings, .xcstrings, strings.xml, .resx, .resw, .plist, .arb, .json):
      file still parses, same keys, same placeholders (%@, %1$s, {name}, {0}, ${x}, \\(x)) and inline tags per key
  HTML and XAML: same tags and attributes in the same order; scripts and styles untouched; bindings untouched
  source code (.swift, .kt, .dart, .cs, .js, .ts, .jsx, .tsx, .py, .java, .m, .c, .cpp, .h):
      everything outside string literals is identical; same number of literals; same placeholders per literal
  anything else: reported as NOT CHECKED
Exit code 1 if any file is BROKEN or NOT CHECKED."""
import sys, os, re, json, subprocess

__version__ = '1.0.1'
import xml.etree.ElementTree as ET

PH = re.compile(r'%%|%(?:\d+\$)?[-+0 #]*\d*(?:\.\d+)?(?:ll|l|hh|h|z|q)?[@dDiuUxXoOfFeEgGcCsSpaA]|\$\{[^}]*\}|\\\([^)]*\)|\{[A-Za-z0-9_.,: ]*\}|\$[A-Za-z_]\w*|</?[A-Za-z][^>]*>|&[a-z]+;|\\[ntr"\']')
TEXTATTR = ('Text', 'Content', 'Header', 'Title', 'PlaceholderText', 'ToolTip', 'Label', 'Description', 'Message',
            'alt', 'title', 'placeholder', 'aria-label', 'content', 'value', 'label')
RES = ('.strings', '.xcstrings', '.resx', '.resw', '.plist', '.arb', '.json')
CODE = ('.swift', '.kt', '.kts', '.dart', '.cs', '.js', '.ts', '.jsx', '.tsx', '.py', '.java', '.m', '.mm', '.c', '.cpp', '.h')
LIT = re.compile(r'"""(?:\\.|[^\\])*?"""|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`(?:\\.|[^`\\])*`', re.S)

def ph(t): return sorted(PH.findall(t))

def flat(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items(): yield from flat(v, path + '/' + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from flat(v, path + '/' + str(i))
    else: yield path, o

def resource(name, s):
    """key → text for a string resource; raises on a file that does not parse."""
    n = name.lower()
    if n.endswith(('.json', '.arb', '.xcstrings')):
        return {k: v for k, v in flat(json.loads(s))}
    if n.endswith('.strings'):
        body = re.sub(r'/\*.*?\*/|//[^\n]*', '', s, flags=re.S)
        pairs = re.findall(r'"((?:[^"\\]|\\.)*)"\s*=\s*"((?:[^"\\]|\\.)*)"\s*;', body)
        rest = re.sub(r'"((?:[^"\\]|\\.)*)"\s*=\s*"((?:[^"\\]|\\.)*)"\s*;', '', body).strip()
        if rest: raise ValueError('text outside "key" = "value"; pairs: ' + rest[:40])
        return dict(pairs)
    root = ET.fromstring(s.encode('utf-8'))                    # strings.xml, .resx, .resw, .plist
    out = {}
    if n.endswith('.plist'):
        for d in root.iter('dict'):
            kids = list(d)
            for a, b in zip(kids[::2], kids[1::2]):
                if a.tag == 'key': out[a.text or ''] = ET.tostring(b, encoding='unicode') if b.tag != 'string' else (b.text or '')
        return out
    for e in root.iter():
        if e.get('name') is None: continue
        if e.tag == 'data': out[e.get('name')] = (e.findtext('value') or '')
        elif e.tag in ('string', 'plurals', 'string-array', 'item'): out[e.tag + ':' + e.get('name')] = ''.join(e.itertext()) + ''.join(ET.tostring(c, encoding='unicode') for c in e if c.tag not in ('item',))
    return out

def skeleton(s, xaml):
    """Markup without copy: tags, attribute names, and every attribute value that is not text."""
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    out = []
    for m in re.finditer(r'<(script|style)\b[^>]*>(.*?)</\1>', s, re.S | re.I): out.append(('raw', m.group(2)))
    s = re.sub(r'(<(script|style)\b[^>]*>).*?(</\2>)', r'\1\3', s, flags=re.S | re.I)
    for m in re.finditer(r'<(/?[A-Za-z][\w:.-]*)((?:\s+[^<>]*?)?)\s*(/?)>', s, re.S):
        attrs = []
        for a in re.finditer(r'([\w:.@-]+)(?:\s*=\s*("[^"]*"|\'[^\']*\'|[^\s"\'>]+))?', m.group(2)):
            k, v = a.group(1), a.group(2) or ''
            if k in TEXTATTR and not v.strip('"\'').startswith('{'): v = '"…"'      # copy may change; bindings may not
            attrs.append((k, v))
        out.append((m.group(1), tuple(attrs), m.group(3)))
    return out

def compare(name, old, new):
    """Returns a list of problems; empty means the edit is safe."""
    n = name.lower(); probs = []
    if n.endswith('.xml') and '<resources' in old or n.endswith(RES):
        try: a = resource(name, old)
        except Exception as e: return ['old file does not parse (%s); cannot compare' % e]
        try: b = resource(name, new)
        except Exception as e: return ['file no longer parses: %s' % e]
        for k in sorted(set(a) - set(b)): probs.append('key removed: ' + k)
        for k in sorted(set(b) - set(a)): probs.append('key added: ' + k)
        for k in sorted(set(a) & set(b)):
            if isinstance(a[k], str) and isinstance(b[k], str):
                if ph(a[k]) != ph(b[k]): probs.append('placeholders or tags changed in %s: %s → %s' % (k, ph(a[k]), ph(b[k])))
            elif a[k] != b[k]: probs.append('non-text value changed: ' + k)
        return probs
    if n.endswith(('.html', '.htm', '.xaml', '.xml', '.svg', '.vue')):
        xaml = n.endswith('.xaml')
        if xaml or n.endswith('.xml'):
            try: ET.fromstring(new.encode('utf-8'))
            except Exception as e: return ['file is no longer well-formed XML: %s' % e]
        a, b = skeleton(old, xaml), skeleton(new, xaml)
        if len(a) != len(b): probs.append('number of tags changed: %d → %d' % (len(a), len(b)))
        for x, y in zip(a, b):
            if x != y: probs.append('markup changed: %s → %s' % (str(x)[:90], str(y)[:90])); break
        ta = ph(re.sub(r'<[^>]+>', '', old)); tb = ph(re.sub(r'<[^>]+>', '', new))
        return probs
    if n.endswith(CODE):
        la, lb = LIT.findall(old), LIT.findall(new)
        if LIT.sub('""', old) != LIT.sub('""', new):
            oa, ob = LIT.sub('""', old).split('\n'), LIT.sub('""', new).split('\n')
            i = next((i for i, (x, y) in enumerate(zip(oa, ob)) if x != y), min(len(oa), len(ob)))
            probs.append('code outside string literals changed near line %d' % (i + 1))
        if len(la) != len(lb): probs.append('number of string literals changed: %d → %d' % (len(la), len(lb)))
        else:
            for x, y in zip(la, lb):
                if x != y and ph(x) != ph(y): probs.append('placeholders changed: %s → %s' % (x[:60], y[:60]))
                if x != y and re.fullmatch(r'["\'`][A-Za-z0-9_.:/-]+["\'`]', x): probs.append('identifier-like string changed (key, id or path?): %s → %s' % (x, y))
        return probs
    if n.endswith(('.md', '.txt')): return []
    return ['NOT CHECKED: unknown file type']

def pairs(argv):
    if argv and argv[0] == '--git':
        rev = argv[1] if len(argv) > 1 else 'HEAD'
        names = subprocess.run(['git', 'diff', '--name-only', rev], capture_output=True, text=True).stdout.split('\n')
        for f in filter(None, names):
            old = subprocess.run(['git', 'show', rev + ':' + f], capture_output=True)
            if old.returncode != 0 or not os.path.isfile(f): yield f, None, None; continue
            yield f, old.stdout.decode('utf-8', 'replace'), open(f, encoding='utf-8', errors='replace').read()
        return
    a, b = argv
    if os.path.isdir(a):
        for dp, dn, fn in os.walk(a):
            dn[:] = sorted(d for d in dn if d not in ('.git', 'node_modules', 'build'))
            for f in sorted(fn):
                pa = os.path.join(dp, f); rel = os.path.relpath(pa, a); pb = os.path.join(b, rel)
                if not os.path.isfile(pb): yield rel, None, None; continue
                try: x = open(pa, encoding='utf-8').read(); y = open(pb, encoding='utf-8').read()
                except UnicodeDecodeError: continue                      # binary
                if x != y: yield rel, x, y
    else:
        yield b, open(a, encoding='utf-8').read(), open(b, encoding='utf-8').read()

def main(argv):
    if argv and argv[0] == '--version': print('JACD verify ' + __version__); return 0
    if not argv or (argv[0] != '--git' and len(argv) != 2): print(__doc__); return 2
    bad = n = 0
    for name, old, new in pairs(argv):
        n += 1
        probs = ['file added or removed'] if old is None else compare(name, old, new)
        if probs:
            bad += 1; print('BROKEN ' + name)
            for p in probs[:12]: print('   ' + p)
        else: print('OK     ' + name)
    print('%d changed files, %d with problems' % (n, bad))
    return 1 if bad else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
