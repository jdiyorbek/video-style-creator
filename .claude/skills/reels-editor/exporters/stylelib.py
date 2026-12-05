"""Shared loader for every exporter (Python render, After Effects, ...).

style.json   = the style (tool-independent law)
timeline.json = one video's montage plan, refers to a style by id
Both are validated against ../schema/*.schema.json.
"""
import copy, json, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))      # .claude/skills/reels-editor
STYLES = os.path.join(ROOT, 'styles')
SCHEMA = os.path.join(ROOT, 'schema')


def deep_merge(base, over):
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def validate(obj, schema_name):
    try:
        import jsonschema
    except ImportError:
        return
    schema = json.load(open(os.path.join(SCHEMA, schema_name)))
    jsonschema.validate(obj, schema)


def load_style(style_id_or_path):
    p = style_id_or_path
    if not p.endswith('.json'):
        p = os.path.join(STYLES, p, 'style.json')
    st = json.load(open(p))
    validate(st, 'style.schema.json')
    st['_dir'] = os.path.dirname(os.path.abspath(p))
    return st


def load(timeline_path):
    tl = json.load(open(timeline_path))
    validate(tl, 'timeline.schema.json')
    tl['_dir'] = os.path.dirname(os.path.abspath(timeline_path))
    st = load_style(tl['style'])
    st = apply_brand(st, tl.get('brand', {}))
    st = deep_merge(st, tl.get('style_overrides', {}))
    resolve_colors(st)
    return st, tl


def source_path(tl, name):
    p = tl['sources'][name]['path']
    return p if os.path.isabs(p) else os.path.normpath(os.path.join(tl['_dir'], p))


# ---------- colors ----------

def hex_rgba(h):
    h = h.lstrip('#')
    if len(h) == 6: h += 'FF'
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4, 6))


def color(st, ref):
    """ref is a color name from style.colors or a literal #hex."""
    return hex_rgba(ref if ref.startswith('#') else st['colors'][ref])


def resolve_colors(st):
    """User rule (2026-12-04): a style has only 3 base colors (palette: text, asosiy, fon).
    Every color token is "palette:<name>" optionally followed by "+lighten:k" / "+darken:k" / "+alpha:AA",
    i.e. a shade of one of the three. Literal #hex is allowed only for technical colors (shadow)."""
    pal = st.get('palette', {})
    for name, rule in list(st['colors'].items()):
        if not rule.startswith('palette:'): continue
        base, *mods = rule[len('palette:'):].split('+')
        c = hex_rgba(pal[base])
        for m in mods:
            op, k = m.split(':')
            if op == 'lighten': c = lighten(c, float(k))
            elif op == 'darken': c = tuple(int(v * (1 - float(k))) for v in c[:3]) + (c[3],)
            elif op == 'alpha': c = c[:3] + (int(k, 16),)
        st['colors'][name] = '#%02X%02X%02X%02X' % c


def lighten(rgba, k):
    return tuple(int(c + (255 - c) * k) for c in rgba[:3]) + (rgba[3],)


def apply_brand(st, brand):
    st = copy.deepcopy(st)
    acc = brand.get('accent_color')
    if acc:
        slot = st.get('brand_slots', {}).get('accent_color', {})
        if 'palette' in st: st['palette']['asosiy'] = acc
        for name in slot.get('replaces', []):
            st['colors'][name] = acc
        for name, rule in slot.get('derive', {}).items():
            if rule.startswith('lighten:'):
                c = lighten(hex_rgba(acc), float(rule.split(':')[1]))
                st['colors'][name] = '#%02X%02X%02X' % c[:3]
    if brand.get('font_file'):
        st['fonts']['display']['file'] = brand['font_file']
    return st


# ---------- text ----------

def glyphs(st, s):
    for a, b in st['fonts'].get('glyph_map', {}).items():
        s = s.replace(a, b)
    return s


def font_file(st, role='display'):
    f = st['fonts'][role]['file']
    return f if os.path.isabs(f) else os.path.join(st['_dir'], f)


# ---------- easing: cubic-bezier, same numbers go to After Effects ----------

def bezier(p1x, p1y, p2x, p2y):
    def sample(t, a1, a2):
        return 3 * a1 * t * (1 - t) ** 2 + 3 * a2 * t ** 2 * (1 - t) + t ** 3

    def f(x):
        x = max(0.0, min(1.0, x))
        if x in (0.0, 1.0): return x
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            if sample(mid, p1x, p2x) < x: lo = mid
            else: hi = mid
        return sample((lo + hi) / 2, p1y, p2y)
    return f


_ease_cache = {}
def ease(st, name):
    k = (id(st), name)
    if k not in _ease_cache:
        _ease_cache[k] = bezier(*st['easing'][name])
    return _ease_cache[k]
