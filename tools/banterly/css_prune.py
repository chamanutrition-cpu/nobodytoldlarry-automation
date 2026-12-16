"""Removes dead CSS from app/styles: rules whose selectors can never match anything in the app.
A selector part is dead when it needs a class or id that appears nowhere in the app's HTML/JS
(also not as the start of a class built in code, like 'lvl-'+x), or when it only targets dark mode
(the app always runs in light mode). Rules in @keyframes/@font-face are kept.
Run: python3 tools/banterly/css_prune.py [--write]"""
import os, re, sys, glob
import tinycss2
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
APP = os.path.join(ROOT, 'app')
src = open(os.path.join(APP, 'index.template.html')).read()
src += ''.join(open(p).read() for p in glob.glob(os.path.join(APP, 'scripts', '**', '*.js'), recursive=True))
src += open(os.path.join(ROOT, 'docs', 'english', 'sw.js')).read()
WORDS = set(re.findall(r'[A-Za-z_][\w-]*', src))
DYN = set(m for m in re.findall(r'([A-Za-z_][\w-]*[-_])(?=\$\{|\'\s*\+|"\s*\+)', src))

def name_ok(n):
    if n in WORDS: return True
    return any(n.startswith(p) for p in DYN)

DARK = re.compile(r'data-theme=["\']?dark|\.dark\b')

def selector_alive(sel):
    s = sel.strip()
    if not s: return True
    if DARK.search(s): return False
    for tok in re.findall(r'[.#]([A-Za-z_][\w-]*)', re.sub(r'\[[^\]]*\]|\([^)]*\)|::?[\w-]+', ' ', s)):
        if not name_ok(tok): return False
    return True

def prune_rules(rules, stats, in_dark=False):
    out = []
    for r in rules:
        if r.type in ('whitespace', 'comment'):
            out.append(tinycss2.serialize([r])); continue
        if r.type == 'qualified-rule':
            sels = [x for x in tinycss2.serialize(r.prelude).split(',')]
            alive = [x for x in sels if selector_alive(x)]
            if in_dark or not alive:
                stats['rules'] += 1; continue
            if len(alive) < len(sels):
                stats['selectors'] += len(sels) - len(alive)
                out.append(','.join(alive).strip() + '{' + tinycss2.serialize(r.content) + '}')
            else:
                out.append(tinycss2.serialize([r]))
            continue
        if r.type == 'at-rule':
            kw = r.at_keyword.lower(); pre = tinycss2.serialize(r.prelude)
            if kw == 'media' and re.search(r'prefers-color-scheme\s*:\s*dark', pre):
                stats['rules'] += 1; continue
            if kw in ('media', 'supports', 'container', 'layer') and r.content is not None:
                inner = prune_rules(tinycss2.parse_rule_list(r.content), stats)
                if inner.strip(): out.append('@' + r.at_keyword + pre + '{' + inner + '}')
                else: stats['rules'] += 1
                continue
            out.append(tinycss2.serialize([r])); continue
        out.append(tinycss2.serialize([r]))
    return ''.join(out)

if __name__ == '__main__':
    total = {'before': 0, 'after': 0}
    for p in sorted(glob.glob(os.path.join(APP, 'styles', '*.css'))):
        css = open(p).read(); stats = {'rules': 0, 'selectors': 0}
        new = prune_rules(tinycss2.parse_stylesheet(css), stats)
        total['before'] += len(css); total['after'] += len(new)
        print(f"{os.path.basename(p)}: removed {stats['rules']} rules, {stats['selectors']} selectors ({len(css)} -> {len(new)} bytes)")
        if '--write' in sys.argv: open(p, 'w').write(new)
    print('total', total)

# ---------- pass 2: declarations that a later rule with the same selector always overrides ----------
def norm_sel(s): return re.sub(r'\s+', ' ', s.strip())

RISKY = re.compile(r'light-dark\(|color-mix\(|oklch|\blab\(|lch\(|[dsl]vh\b|[dsl]vw\b')

def collect(files):
    """List of (file, ctx, selectors, decls[(prop, important)]) for all style rules in cascade order."""
    items = []
    def walk(rules, f, ctx):
        for r in rules:
            if r.type == 'qualified-rule':
                sels = [norm_sel(x) for x in tinycss2.serialize(r.prelude).split(',')]
                decls = [(d.lower_name, d.important, bool(RISKY.search(tinycss2.serialize(d.value)))) for d in tinycss2.parse_declaration_list(r.content, skip_whitespace=True, skip_comments=True) if d.type == 'declaration']
                items.append((f, ctx, sels, decls))
            elif r.type == 'at-rule' and r.at_keyword.lower() in ('media', 'supports') and r.content is not None:
                walk(tinycss2.parse_rule_list(r.content), f, ctx + ('@' + r.at_keyword + tinycss2.serialize(r.prelude).strip(),))
    for f in files: walk(tinycss2.parse_stylesheet(open(f).read()), f, ())
    return items

def dead_decls(items):
    """Return set of (item_index, prop) that are always overridden later."""
    dead = set()
    later = {}  # (ctx, sel, prop) -> best importance seen later ; top-level important also kills other ctx
    top_imp = set()  # (sel, prop) with a later top-level !important
    for i in range(len(items) - 1, -1, -1):
        f, ctx, sels, decls = items[i]
        seen_here = {}
        for k, (p, imp, rk) in enumerate(decls):
            # a later declaration of the same prop in the SAME rule also overrides this one
            if any(q == p and (j > k) and (imp2 or not imp) and not rk2 for j, (q, imp2, rk2) in enumerate(decls)):
                dead.add((i, k)); continue
            ok = True
            for s in sels:
                lv = later.get((ctx, s, p))
                killed = (lv is not None and (lv or not imp)) or (not imp and (s, p) in top_imp)
                if not killed: ok = False; break
            if ok: dead.add((i, k))
        for p, imp, rk in decls:
            if rk: continue
            for s in sels:
                key = (ctx, s, p); later[key] = later.get(key, False) or imp
                if imp and not ctx: top_imp.add((s, p))
    return dead

def rewrite(files, dead, items):
    idx = 0; removed = 0
    def walk(rules, ctxdepth):
        nonlocal idx, removed
        out = []
        for r in rules:
            if r.type == 'qualified-rule':
                i = idx; idx += 1
                ds = [d for d in tinycss2.parse_declaration_list(r.content, skip_whitespace=True, skip_comments=True) if d.type == 'declaration']
                keep = [d for k, d in enumerate(ds) if (i, k) not in dead]
                removed += len(ds) - len(keep)
                if keep:
                    out.append(tinycss2.serialize(r.prelude).strip() + '{' + ';'.join(tinycss2.serialize([d]).strip() for d in keep) + '}')
                elif ds: pass
                else: out.append(tinycss2.serialize([r]))
            elif r.type == 'at-rule' and r.at_keyword.lower() in ('media', 'supports') and r.content is not None:
                inner = walk(tinycss2.parse_rule_list(r.content), ctxdepth + 1)
                if inner.strip(): out.append('@' + r.at_keyword + tinycss2.serialize(r.prelude) + '{' + inner + '}')
            elif r.type in ('whitespace',):
                out.append('\n')
            elif r.type == 'comment':
                continue
            else:
                out.append(tinycss2.serialize([r]))
        return ''.join(out)
    res = {}
    for f in files: res[f] = walk(tinycss2.parse_stylesheet(open(f).read()), 0)
    return res, removed

def styles_in_order():
    t = open(os.path.join(APP, 'index.template.html')).read()
    m = re.search(r'<!--#include-list (styles/[^>]+?)-->', t)
    return [os.path.join(APP, p) for p in m.group(1).split()]

if __name__ == '__main__' and '--override' in sys.argv:
    files = styles_in_order(); items = collect(files); dead = dead_decls(items)
    res, removed = rewrite(files, dead, items)
    before = sum(len(open(f).read()) for f in files); after = sum(len(v) for v in res.values())
    print(f'override pass: {removed} dead declarations, {before} -> {after} bytes')
    if '--write' in sys.argv:
        for f, v in res.items(): open(f, 'w').write(v)
