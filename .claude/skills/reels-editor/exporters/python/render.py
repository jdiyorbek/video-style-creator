"""Python exporter: timeline.json + style.json -> finished mp4.

    python3 render.py <timeline.json> <out.mp4>

Every visual value comes from the style (style.json); every time and position
comes from the timeline (timeline.json). Nothing style-specific is hard-coded here.
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import stylelib as SL

ST = TL = None
W = H = FPS = None
CUR = {}          # current shot (readability values)


def clamp01(x): return max(0.0, min(1.0, x))
def lerp(a, b, t): return a + (b - a) * t
def lerpc(a, b, t): return tuple(int(round(lerp(a[i], b[i], t))) for i in range(len(a)))
def E(name): return SL.ease(ST, name)
def C(ref): return SL.color(ST, ref)
def comp(name): return ST['components'][name]

_fonts = {}
def font(size, weight):
    k = (size, weight)
    if k not in _fonts:
        f = ImageFont.truetype(SL.font_file(ST), size)
        try: f.set_variation_by_name(weight)
        except Exception: pass
        _fonts[k] = f
    return _fonts[k]

# ---------- primitives ----------

def edge():
    """Transparent margin around every element image. A blur or shadow spreads ~3x its radius;
    the margin must hold all of it, otherwise the soft edge is cut into a visible box."""
    if 'edge' not in _fonts:
        cs, cn, cb, cp = comp('subtitle'), comp('number'), comp('badge'), comp('pill')
        r = max(cs['enter']['blur_words']['blur'] + cs['exit']['blur'], cs['exit']['blur'], cn['enter']['blur'] + cn['exit']['blur'],
                ST['readability']['shadow']['radius'], cn['glow_shadow']['radius'], cb['shadow']['radius'], cp['shadow']['radius'])
        _fonts['edge'] = int(math.ceil(3 * r)) + 4
    return _fonts['edge']

def soft_shadow(canvas, im, radius, strength, pos):
    """Shadow of im composited at pos, computed on a grown copy so it is never cut."""
    m = int(math.ceil(3 * radius)) + 2
    g = Image.new('RGBA', (im.width + 2 * m, im.height + 2 * m), (0, 0, 0, 0)); g.alpha_composite(im, (m, m))
    sh = shadow_of(g, radius, strength)
    big = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    big.paste(sh, (pos[0] - m, pos[1] - m))
    canvas.alpha_composite(big)

def text_img(txt, f, color=None, pad=None):
    color = color or C('text')
    pad = edge() if pad is None else pad
    l, t, r, b = f.getbbox(txt)
    im = Image.new('RGBA', (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=f, fill=color)
    return im, (l - pad, t - pad)

def chars_img(txt, f, colors, pad=None):
    pad = edge() if pad is None else pad
    l, t, r, b = f.getbbox(txt)
    im = Image.new('RGBA', (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, ch in enumerate(txt):
        if colors[i] is None: continue
        d.text((pad - l + f.getlength(txt[:i]), pad - t), ch, font=f, fill=colors[i])
    return im, (l - pad, t - pad)

def fx(im, alpha=1.0, blur=0.0):
    if blur > 0.3: im = im.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 0.999:
        a = np.array(im.getchannel('A'), float) * clamp01(alpha)
        im = im.copy(); im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im

def shadow_of(im, radius, strength):
    a = np.array(im.getchannel('A').filter(ImageFilter.GaussianBlur(radius)), float) * strength
    sh = Image.new('RGBA', im.size, C('shadow')[:3] + (0,)); sh.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    return sh

def motion_blur(im, dx, dy, n=8):
    if abs(dx) + abs(dy) < 2: return im, (0, 0)
    pad = int(max(abs(dx), abs(dy))) + 2
    acc = np.zeros((im.height + 2 * pad, im.width + 2 * pad, 4), float)
    src = np.array(im, float)
    pm = src[..., :3] * src[..., 3:4] / 255.0
    for i in range(n):
        ox = int(round(pad + dx * (i / (n - 1) - 1)))
        oy = int(round(pad + dy * (i / (n - 1) - 1)))
        acc[oy:oy + im.height, ox:ox + im.width, :3] += pm
        acc[oy:oy + im.height, ox:ox + im.width, 3] += src[..., 3]
    acc /= n
    a = acc[..., 3:4]
    rgb = np.where(a > 0, acc[..., :3] * 255.0 / np.maximum(a, 1e-6), 0)
    return Image.fromarray(np.clip(np.concatenate([rgb, a], -1), 0, 255).astype(np.uint8)), (-pad, -pad)

def paste(layer, im, pos):
    x, y = pos
    if x < 0: im = im.crop((-x, 0, im.width, im.height)); x = 0
    if y < 0: im = im.crop((0, -y, im.width, im.height)); y = 0
    if x >= layer.width or y >= layer.height: return
    im = im.crop((0, 0, min(im.width, layer.width - x), min(im.height, layer.height - y)))
    layer.alpha_composite(im, (x, y))

_scrims = {}
def scrim(layer, cy, h, alpha):
    """B7 'fonni qoraytiriş': soft dark band behind text on light backgrounds."""
    if alpha <= 0.01: return
    sc = ST['readability']['scrim']
    k = (int(cy), int(h))
    if k not in _scrims:
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).rounded_rectangle((sc['margin_x'], cy - h / 2, W - sc['margin_x'], cy + h / 2), int(h / 2), fill=255)
        _scrims[k] = np.array(m.filter(ImageFilter.GaussianBlur(sc['blur'])), float)
    a = _scrims[k] * alpha
    layer.alpha_composite(Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), a.astype(np.uint8)])))

def text_shadow(layer, im, pos):
    s = CUR.get('shadow', 0)
    if s: paste(layer, shadow_of(im, ST['readability']['shadow']['radius'], s), (pos[0], pos[1] + ST['readability']['shadow']['offset_y']))

def grad_colors(fill, grad):
    f = np.array(fill[:3], float)
    return list(f + (255 - f) * grad / 2), list(f * (1 - grad / 2))

def rounded(size, radius, fill, border, grad):
    w, h = size
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    col = np.zeros((h, w, 3), float) + np.array(fill[:3], float)
    if grad:   # top: fill mixed grad/2 toward white, bottom: fill darkened by grad/2 (a red channel at 255 cannot go brighter)
        top, bot = grad_colors(fill, grad)
        k = np.linspace(0, 1, h)[:, None, None]
        col = np.broadcast_to(np.array(top, float) * (1 - k) + np.array(bot, float) * k, (h, w, 3))
    im = Image.fromarray(np.dstack([np.clip(col, 0, 255), np.array(m)]).astype(np.uint8))
    if border and border['width']:
        ImageDraw.Draw(im).rounded_rectangle((1, 1, w - 2, h - 2), radius, outline=C(border['color']), width=border['width'])
    return im

def shear(im, k):
    w, h = im.size
    return im.transform((w + int(abs(k) * h), h), Image.AFFINE, (1, k, -k * h if k > 0 else 0, 0, 1, 0), Image.BICUBIC)

# ---------- components ----------

def safe_box():
    """Reels Editor 1.2 + 1.3: area inside the safe zones, same margin left and right."""
    sf = ST['layout']['safe']
    return sf['side'], sf['top'], W - sf['side'], H - sf['bottom']

def line_font(words, spec):
    """Line font at the style size, shrunk (never grown) so the line fits between the side safe zones."""
    f = font(spec['size'], spec['weight'])
    x0, _, x1, _ = safe_box()
    txt = ' '.join(w for w, _ in words)
    l, _, r, _ = f.getbbox(txt)
    if r - l > x1 - x0:
        f = font(int(spec['size'] * (x1 - x0) / (r - l)), spec['weight'])
    return f

def sub_spec(key=False):
    """Subtitle line specs: normal (C2/C3) or key mode (C4, user 2026-12-04: big key word + short context)."""
    cs = comp('subtitle')
    return cs['key'] if key and 'key' in cs else cs

def layout_lines(l1, l2, cy, key=False):
    cs = sub_spec(key); out = []
    for words, spec, ln in ((l2, cs['line2'], 2), (l1, cs['line1'], 1)):
        if not words: continue
        words = [(SL.glyphs(ST, w.upper() if spec.get('upper') else w), t) for w, t in words]
        txt = ' '.join(w for w, _ in words)
        y = cy + spec.get('dy', 0)
        size0 = spec['size']
        if ln == 1 and spec.get('match_line2'):
            # C4 key mode (user, 2026-12-04): the big word's ink is as wide as line 2, sitting just above it
            line2 = [it for it in out if it['line'] == 2]
            if line2:
                ink2 = _ink(line2)
                fr = font(100, spec['weight']); l, _, r, _ = fr.getbbox(txt)
                size0 = int(round(100 * (ink2[2] - ink2[0]) / max(1, r - l)))
            size0 = max(spec.get('size_min', size0), min(spec.get('size_max', size0), size0))
        f = line_font(words, dict(spec, size=size0))
        if ln == 1 and 'gap' in spec and any(it['line'] == 2 for it in out):
            # user 2026-12-04: the two lines sit close, like one block (line 1 ink bottom = line 2 ink top - gap)
            _, _, _, b1 = f.getbbox(txt)
            line2 = [it for it in out if it['line'] == 2]
            top2 = _ink(line2)[1] if line2 else cy
            y = top2 - spec.get('gap', 16) - b1
        sp = f.getlength(' ')
        widths = [f.getlength(w) for w, _ in words]
        x = W / 2 - (sum(widths) + sp * (len(words) - 1)) / 2
        for (w, t), ww in zip(words, widths):
            out.append(dict(w=w, t=t, f=f, weight=spec['weight'], size0=size0, fill=spec.get('fill'), grad=spec.get('gradient'), line=ln, x=x, y=y, ww=ww))
            x += ww + sp
    out.sort(key=lambda it: it['line'])
    return out

def _ink(items):
    bs = [(it['x'] + l, it['y'] + t, it['x'] + r, it['y'] + b) for it in items for l, t, r, b in [it['f'].getbbox(it['w'])]]
    return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)

def grad_fill(im, grad):
    """Recolor an RGBA text image with a vertical gradient of two palette colors (top, bottom), keeping its alpha."""
    a = np.array(im.getchannel('A'), float)
    h, w = a.shape
    ys = np.nonzero(a.max(1) > 25)[0]
    y0, y1 = (ys[0], ys[-1]) if len(ys) else (0, h - 1)
    tt = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    top, bot = (np.array(C(c)[:3], float) for c in grad)
    rgb = np.broadcast_to(top * (1 - tt) + bot * tt, (h, w, 3))
    return Image.fromarray(np.dstack([rgb, a]).astype(np.uint8))

def read_deadline(ev):
    """Rule (user, 2026-12-03): the whole phrase must be fully on screen READ_HOLD s before the block leaves,
    otherwise the last words vanish before the viewer reads them. Returns the latest time the text may finish."""
    return ev['end'] - READ_HOLD

def typewriter_pace(ev, items):
    """Typewriter with pace "chunk": the whole phrase types out evenly from the phrase start (t0),
    finishing as the last word is spoken, instead of each word waiting for its own spoken time.
    It never finishes later than read_deadline (types faster, up to pace_max_rate).
    Sets it['t'] per word and returns the letters-per-second rate."""
    tw = comp('subtitle')['enter']['typewriter']; rate = tw['rate_chars_per_s']
    total = comp('subtitle').get('enter_total')
    if total and items:
        # user 2026-12-05: fixed entry time, independent of how fast the speaker talks
        n = sum(len(it['w']) for it in items) + len(items) - 1
        rate = n / max(0.1, min(total, read_deadline(ev) - ev['t0']))
        c = 0
        for it in items:
            it['t'] = ev['t0'] + c / rate; c += len(it['w']) + 1
        return rate
    if tw.get('pace') != 'chunk' or not items: return rate
    n = sum(len(it['w']) for it in items) + len(items) - 1          # one letter of pause between words
    finish = min(items[-1]['t'] + tw.get('pace_tail', 0.35), read_deadline(ev))
    span = max(finish - ev['t0'], 0.1)
    rate = max(tw.get('pace_min_rate', 6), min(tw.get('pace_max_rate', rate), n / span))
    c = 0
    for it in items:
        it['t'] = ev['t0'] + c / rate; c += len(it['w']) + 1
    return rate

def subtitle_pace(ev, items):
    """Rule (user, 2026-12-03): a phrase (chunk) starts showing as soon as the phrase starts; words do not
    wait for their own spoken time. typewriter: even typing over the phrase. blur_words: words cascade
    from t0 with a fixed stagger, tightened so the last word is in by read_deadline. Returns the typewriter rate (or None)."""
    if ev['enter'] == 'typewriter': return typewriter_pace(ev, items)
    b = comp('subtitle')['enter'][ev['enter']]
    total = comp('subtitle').get('enter_total')
    if total and items:
        # user 2026-12-05: the whole phrase is in after `enter_total` s, whatever the speech speed
        total = max(0.2, min(total, read_deadline(ev) - ev['t0']))
        dur = min(b['duration'], total * 0.6)
        st = (total - dur) / (len(items) - 1) if len(items) > 1 else 0
        for i, it in enumerate(items): it['t'] = ev['t0'] + i * st; it['dur'] = dur
        return None
    if b.get('pace') == 'chunk' and items:
        st = b['stagger']
        if len(items) > 1:
            room = read_deadline(ev) - b['duration'] * b.get('read_at', 1) - ev['t0']
            st = max(b.get('stagger_min', 0.04), min(st, room / (len(items) - 1)))
        for i, it in enumerate(items): it['t'] = ev['t0'] + i * st
    return None

def text_shown_at(ev, items):
    """Time when the whole phrase is fully on screen (after subtitle_pace)."""
    if ev['enter'] == 'typewriter':
        rate = ev.get('_rate') or comp('subtitle')['enter']['typewriter']['rate_chars_per_s']
        return items[-1]['t'] + len(items[-1]['w']) / rate
    b = comp('subtitle')['enter'][ev['enter']]
    return items[-1]['t'] + items[-1].get('dur', b['duration']) * b.get('read_at', 1)

def word_blur_in(it, t, alpha_mul, extra_blur):
    b = comp('subtitle')['enter']['blur_words']
    dt = t - it['t']
    p = clamp01(dt / b['duration']); e = E(b['ease'])(p)
    im, off = text_img(it['w'], it['f'])
    im = fx(im, min(1, p * b['opacity_speed']) * alpha_mul, (1 - e) * b['blur'] + extra_blur)
    return im, (int(it['x'] + (1 - e) * it['ww'] * b['offset_x_rel'] + off[0]), int(it['y'] + off[1]))

def gather_pos(items, t):
    """C2 C-uslub (user reference, 2026-12-05): each word slides in from the right (offset_x, blur, fade);
    while it arrives the earlier words of its line move left so the visible line stays centred.
    Returns {id(item): (x, e)} for words already started at time t (e = eased progress 0..1)."""
    g = comp('subtitle')['enter']['gather']; ease = E(g['ease']); out = {}
    for ln in (1, 2):
        ws = [it for it in items if it['line'] == ln and t >= it['t']]
        if not ws: continue
        sp = ws[0]['f'].getlength(' ')
        es = [ease(clamp01((t - it['t']) / it.get('dur', g['duration']))) for it in ws]
        L = sum((it['ww'] + sp) * e for it, e in zip(ws, es)) - sp * es[-1]
        x = W / 2 - L / 2
        for it, e in zip(ws, es):
            out[id(it)] = (x + (1 - e) * g['offset_x'], e)
            x += (it['ww'] + sp) * e
    return out

def word_gather_in(it, t, gp, alpha_mul, extra_blur):
    g = comp('subtitle')['enter']['gather']
    x, e = gp[id(it)]
    im, off = text_img(it['w'], it['f'])
    im = fx(im, clamp01((t - it['t']) / g['opacity_duration']) * alpha_mul, (1 - e) * g['blur'] + extra_blur)
    return im, (int(x + off[0]), int(it['y'] + off[1]))

def draw_subtitle(layer, ev, t):
    cs = comp('subtitle'); ex = cs['exit']
    end = ev['end']
    if t < ev['t0'] - 0.01 or t > end + ex['duration'] + 0.05: return
    out_p = clamp01((t - end) / ex['duration']) if t > end else 0
    if '_lay' not in ev:
        ev['_lay'] = layout_lines(ev.get('line1', []), ev.get('line2', []), ev['cy'], ev.get('key'))
        ev['_rate'] = subtitle_pace(ev, ev['_lay'])
    items = ev['_lay']
    sc = ST['readability']['scrim']
    vis = clamp01((t - ev['t0']) / 0.2) * (1 - out_p)
    scrim(layer, ev['cy'] + sc['dy'], sc['height_two_lines'] if ev.get('line2') else sc['height_one_line'], CUR.get('scrim', 0) * vis)
    gp = gather_pos(items, t) if ev['enter'] == 'gather' else None
    for it in items:
        dt = t - it['t']
        if dt < 0: continue
        if ev['enter'] == 'typewriter':
            tw = cs['enter']['typewriter']; rate = ev.get('_rate', tw['rate_chars_per_s'])
            n = len(it['w']); shown = min(n, int(dt * rate) + 1)
            c0, c1 = C(tw['color_from']), C(tw['color_to'])
            cols = []
            for i in range(n):
                if i >= shown: cols.append(None); continue
                k = clamp01((t - it['t'] - i / rate - tw['color_delay']) / tw['color_duration'])
                cols.append(lerpc(c0, c1, E(tw['color_ease'])(k)))
            im, off = chars_img(it['w'], it['f'], cols)
            im = fx(im, 1 - out_p, ex['blur'] * out_p)
            pos = (int(it['x'] + off[0]), int(it['y'] + off[1]))
        elif ev['enter'] == 'gather':
            im, pos = word_gather_in(it, t, gp, 1 - out_p, ex['blur'] * out_p)
        else:
            im, pos = word_blur_in(it, t, 1 - out_p, ex['blur'] * out_p)
        if it.get('fill') == 'gradient': im = grad_fill(im, it['grad'])
        text_shadow(layer, im, pos)
        paste(layer, im, pos)

def number_img(txt):
    cn = comp('number')
    f = font(cn['size'], cn['weight'])
    mask_im, off = text_img(txt, f, (255, 255, 255, 255))
    a = np.array(mask_im.getchannel('A'), float) / 255.0
    h, w = a.shape
    ys = np.nonzero(a.max(1) > 0.1)[0]
    y0, y1 = (ys[0], ys[-1]) if len(ys) else (0, h - 1)
    tt = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    top, bot = (np.array(C(c)[:3], float) for c in cn['gradient'])
    rgb = np.broadcast_to(top * (1 - tt) + bot * tt, (h, w, 3)).copy()
    rim = cn['rim']
    er = np.array(mask_im.getchannel('A').filter(ImageFilter.MinFilter(rim['width'])), float) / 255.0
    rm = np.clip(a - er, 0, 1)[..., None]
    rgb = rgb * (1 - rim['strength'] * rm) + np.array(C(rim['color'])[:3], float) * rim['strength'] * rm
    img = Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8))
    g = cn['glow_shadow']
    base = Image.new('RGBA', img.size, (0, 0, 0, 0))
    base.alpha_composite(shadow_of(img, g['radius'], g['strength']), (0, g['offset_y'])); base.alpha_composite(img)
    return base

def fmt_num(v):
    return f'{int(round(v)):,}'.replace(',', comp('number')['format']['thousands'])

def number_scale(ev, t):
    """C5 entry scale at time t: 0 -> 1 with one elastic overshoot (user 2026-12-05), or the old eased scale."""
    en = comp('number')['enter']; first = ev['counts'][0]
    if en['scale_ease'] == 'elastic':
        el = en['scale_elastic']
        return en['scale_from'] + (1 - en['scale_from']) * elastic((t - first['t']) / el['duration'], el['damping'], el['freq'])
    return lerp(en['scale_from'], 1.0, E(en['scale_ease'])(clamp01((t - first['t']) / first['dur'])))

def draw_number(layer, ev, t):
    cn = comp('number'); ex = cn['exit']; en = cn['enter']
    t0, end = ev['t0'], ev['end']
    if t < t0 or t > end + ex['duration'] + 0.05: return
    out_p = clamp01((t - end) / ex['duration']) if t > end else 0
    cur = None
    for s in ev['counts']:
        if t >= s['t']: cur = s
    if cur is None: return
    first = cur is ev['counts'][0]
    p = clamp01((t - cur['t']) / cur['dur'])
    val = lerp(cur['from'], cur['to'], E(en['count_ease'] if first else cn['recount']['count_ease'])(p))
    im = number_img(fmt_num(val) + SL.glyphs(ST, ev.get('suffix', '')))
    scale = number_scale(ev, t) if first else 1.0
    if abs(scale - 1) > 0.001:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    speed = 1 - p
    if first:
        im = fx(im, min(1, p * en['opacity_speed']) * (1 - out_p), en['blur'] * speed + ex['blur'] * out_p)
    else:
        if speed > 0.05: im, _ = motion_blur(im, cn['recount']['motion_blur'] * speed, 0)
        im = fx(im, 1 - out_p, ex['blur'] * out_p)
    cy = ev['cy']; sc = ST['readability']['scrim']
    scrim(layer, cy + sc['number_dy'], sc['number_height'], CUR.get('scrim', 0) * clamp01((t - t0) / 0.2) * (1 - out_p))
    pos = (int(W / 2 - im.width / 2), int(cy - im.height / 2))
    if CUR.get('shadow', 0): paste(layer, shadow_of(im, 26, CUR['shadow']), (pos[0], pos[1] + 6))
    paste(layer, im, pos)
    for cap in ev.get('captions', []):
        if t < cap['t0'] or t > cap['end'] + ex['duration']: continue
        sp = clamp01((t - cap['end']) / ex['duration']) if t > cap['end'] else 0
        lay = cap.setdefault('_lay', layout_lines([], cap['words'], cy + cn['caption']['dy'] - comp('subtitle')['line2']['dy']))
        for it in lay:
            if t < it['t']: continue
            wim, wpos = word_blur_in(it, t, (1 - sp) * (1 - out_p), ex['blur'] * sp)
            text_shadow(layer, wim, wpos)
            paste(layer, wim, wpos)

def badge_img(num, label):
    cb = comp('badge'); tl, lb = cb['tile'], cb['label']
    fill = C(cb['fill'])
    nim, _ = text_img(num, font(tl['num_size'] if len(num) < 3 else tl['num_size_long'], tl['num_weight']), pad=0)
    tw = max(tl['size'], nim.width + 56)
    tile = rounded((tw, tl['size']), tl['radius'], fill, cb['border'], cb['gradient_strength'])
    soft_shadow(tile, nim, 6, 0.35, ((tw - nim.width) // 2, (tl['size'] - nim.height) // 2 + 3))
    tile.alpha_composite(nim, ((tw - nim.width) // 2, (tl['size'] - nim.height) // 2))
    lim, _ = text_img(SL.glyphs(ST, label), font(lb['size'], lb['weight']), pad=0)
    lim = shear(lim, lb['italic_shear'])
    pw = lim.width + lb['pad_left'] + lb['pad_right']
    pill = rounded((pw, lb['height']), lb['radius'], fill, cb['border'], cb['gradient_strength'])
    pill.alpha_composite(lim, (lb['pad_left'], (lb['height'] - lim.height) // 2 - 4))
    sh = cb['shadow']
    m = edge()
    out = Image.new('RGBA', (tw - lb['overlap'] + pw + 2 * m, tl['size'] + 2 * m), (0, 0, 0, 0))
    body = Image.new('RGBA', out.size, (0, 0, 0, 0))
    body.alpha_composite(pill, (m + tw - lb['overlap'], m + (tl['size'] - lb['height']) // 2))
    body.alpha_composite(tile, (m, m))
    out.alpha_composite(shadow_of(body, sh['radius'], sh['strength']), (0, sh['offset_y'])); out.alpha_composite(body)
    return out

def pill_img(label):
    cp = comp('pill'); tx = cp['text']
    lim, _ = text_img(SL.glyphs(ST, label), font(tx['size'], tx['weight']), pad=0)
    ph = int(tx['size'] * cp['height_mul']); pw = lim.width + 2 * cp['pad_x']
    p = rounded((pw, ph), cp['radius'], C(cp['fill']), cp['border'], cp['gradient_strength'])
    soft_shadow(p, lim, 4, 0.3, ((pw - lim.width) // 2, (ph - lim.height) // 2 + 2))
    p.alpha_composite(lim, ((pw - lim.width) // 2, (ph - lim.height) // 2 - 2))
    sh = cp['shadow']
    m = edge()
    out = Image.new('RGBA', (pw + 2 * m, ph + 2 * m), (0, 0, 0, 0))
    out.alpha_composite(shadow_of(p, sh['radius'], sh['strength']), (m, m + sh['offset_y'])); out.alpha_composite(p, (m, m))
    return out

def elastic(p, damping, freq):
    """Damped spring 0 -> 1: overshoots past 1, settles with a soft wobble (user 2026-12-05, C6)."""
    if p <= 0: return 0.0
    if p >= 1: return 1.0
    return 1 - math.exp(-damping * p) * math.cos(2 * math.pi * freq * p)

def elastic_state(ev, t):
    """Badge elastic entry at time t: (dy px, scale, opacity)."""
    el = comp('badge')['enter_badge']
    e = elastic((t - ev['t0']) / el['duration'], el['damping'], el['freq'])
    return el['dy'] * (1 - e), el['scale_from'] + (1 - el['scale_from']) * e, clamp01((t - ev['t0']) / el['opacity_duration'])

def draw_flyer(layer, ev, t):
    cb = comp('badge'); en, ex = cb['enter'], cb['exit']
    t0, end = ev['t0'], ev['end']
    if t < t0 or t > end + ex['duration'] + 0.03: return
    im = ev.setdefault('_img', badge_img(ev['num'], ev['label']) if ev['type'] == 'badge' else pill_img(ev['label']))
    cx, cy = ev.get('cx', W / 2), ev['cy']
    if ev['type'] == 'badge' and cb.get('enter_badge', {}).get('type') == 'elastic':
        el = cb['enter_badge']
        dy, sc, op = elastic_state(ev, t)
        img = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC) if abs(sc - 1) > 0.002 else im
        if (t - t0) < el['duration']:
            mb, moff = motion_blur(img, 0, dy - elastic_state(ev, t - 1 / FPS)[0], el['motion_blur_samples'])
        else:
            mb, moff = img, (0, 0)
        out_p = clamp01((t - end) / ex['duration']) if t > end else 0
        paste(layer, fx(mb, op * (1 - out_p)), (int(cx - img.width / 2 + moff[0]), int(cy - img.height / 2 + dy + moff[1])))
        return
    fr = en['from'][ev.get('from', 'right')]
    e = E(en['ease'])(clamp01((t - t0) / en['duration']))
    pe = E(en['ease'])(clamp01((t - t0 - 1 / FPS) / en['duration']))
    dx, dy = fr['dx'] * (1 - e), fr['dy'] * (1 - e)
    rot = 0
    if fr['rot']:
        q = clamp01((t - t0) / en['rotate_settle'])
        rot = fr['rot'] * (1 - q) + en['overshoot_deg'] * math.sin(q * math.pi) * (q > 0.55)
    img = im.rotate(-rot, resample=Image.BICUBIC, expand=True) if abs(rot) > 0.2 else im
    if (t - t0) < en['duration']:
        mb, moff = motion_blur(img, dx - fr['dx'] * (1 - pe), dy - fr['dy'] * (1 - pe), en['motion_blur_samples'])
    else:
        mb, moff = img, (0, 0)
    out_p = clamp01((t - end) / ex['duration']) if t > end else 0
    paste(layer, fx(mb, 1 - out_p), (int(cx - img.width / 2 + dx + moff[0]), int(cy - img.height / 2 + dy + moff[1])))

# ---------- hook card (user reference, 2026-12-03) ----------

def hook_lines(ev):
    ch = comp('hook_card')
    return [SL.glyphs(ST, l.upper() if ch['text']['uppercase'] else l) for l in ev['lines']]

def hook_card_layout(ev):
    """Font (shrunk to fit the safe width), per-line baselines and the plate size, in plate px."""
    ch = comp('hook_card'); tx, pl = ch['text'], ch['plate']
    lines = hook_lines(ev)
    x0, _, x1, _ = safe_box()
    size = tx['size']
    while size > 40:
        f = font(size, tx['weight'])
        if max(f.getlength(l) for l in lines) + 2 * pl['pad_x'] <= x1 - x0: break
        size -= 2
    f = font(size, tx['weight'])
    asc_cap = -f.getbbox('H', anchor='ls')[1]                     # cap height
    step = size * tx['line_gap']
    tw = max(f.getlength(l) for l in lines)
    pw = int(round(tw + 2 * pl['pad_x'])); ph = int(round(asc_cap + step * (len(lines) - 1) + 2 * pl['pad_y']))
    bases = [pl['pad_y'] + asc_cap + i * step for i in range(len(lines))]
    return f, lines, pw, ph, bases

def hook_text_img(line, f, grad):
    l, t, r, b = f.getbbox(line, anchor='ls')
    m = Image.new('L', (int(r - l) + 4, int(b - t) + 4), 0)
    ImageDraw.Draw(m).text((2 - l, 2 - t), line, font=f, fill=255, anchor='ls')
    h = m.height; k = np.linspace(0, 1, h)[:, None, None]
    top, bot = (np.array(C(c)[:3], float) for c in grad)
    rgb = np.broadcast_to(top * (1 - k) + bot * k, (h, m.width, 3))
    return Image.fromarray(np.dstack([rgb, np.array(m)]).astype(np.uint8)), (l - 2, t - 2)

def hook_card_img(ev):
    ch = comp('hook_card'); tx, pl = ch['text'], ch['plate']
    f, lines, pw, ph, bases = hook_card_layout(ev)
    plate = rounded((pw, ph), pl['radius'], C(pl['fill']), pl['border'], pl['gradient_strength'])
    if pl['opacity'] < 1: plate = fx(plate, pl['opacity'])
    for line, by in zip(lines, bases):
        im, (ox, oy) = hook_text_img(line, f, tx['gradient'])
        x = int(round(pw / 2 - f.getlength(line) / 2 + ox)); y = int(round(by + oy))
        sh = tx['shadow']
        plate.alpha_composite(shadow_of(im, sh['radius'], sh['strength']), (x, y + sh['offset_y']))
        plate.alpha_composite(im, (x, y))
    m = edge(); sh = ch['shadow']
    out = Image.new('RGBA', (pw + 2 * m, ph + 2 * m), (0, 0, 0, 0))
    out.alpha_composite(shadow_of(plate, sh['radius'], sh['strength']), (m, m + sh['offset_y']))
    out.alpha_composite(plate, (m, m))
    return out

def hook_motion(ev, t):
    """Rise from below while fading in from 0, then a slow levitation; gone at the cut (end)."""
    ch = comp('hook_card'); en, fl = ch['enter'], ch['float']
    dt = t - ev['t0']
    a = clamp01(dt / en['opacity_duration'])
    rise = en['dy'] * (1 - E(en['ease'])(clamp01(dt / en['duration'])))
    lev = -fl['amp'] * math.sin(2 * math.pi * max(0.0, dt - en['duration']) / fl['period'])
    return a, rise + lev

def draw_hook_card(layer, ev, t):
    if t < ev['t0'] or t >= ev['end']: return            # exit: hard cut with the shot
    if '_img' not in ev: ev['_img'] = hook_card_img(ev)
    im = ev['_img']; a, dy = hook_motion(ev, t)
    paste(layer, fx(im, a), (int(W / 2 - im.width / 2), int(ev['cy'] + dy - im.height / 2)))

DRAW = {'subtitle': draw_subtitle, 'number': draw_number, 'badge': draw_flyer, 'pill': draw_flyer, 'hook_card': draw_hook_card}

# ---------- transitions (frame curves defined at style ref_fps) ----------

def warm_leak(alpha):
    xs = np.linspace(0, 1, W)[None, :]; ys = np.linspace(0, 1, H)[:, None]
    g = np.clip(xs * 0.9 + (1 - ys) * 0.3, 0, 1)
    return g[..., None] * np.array(C('leak')[:3], float), g[..., None] * alpha

def apply_transition(frame, tr, t):
    TR = ST['transitions']; d = (t - tr['t']) * TR['ref_fps']
    f = frame.astype(float); white = np.array(C('flash')[:3], float)
    if tr['type'] == 'flash':
        s = TR['flash']; post = s['post_white']
        if -s['pre_frames'] <= d < 0:
            a = (d + s['pre_frames'] + 1) / (s['pre_frames'] + 1)
            f = f + (255 - f) * (a ** s['pre_power'])
        elif 0 <= d < s['hold_frames']:
            f[:] = white
        elif s['hold_frames'] <= d < s['hold_frames'] + len(post):
            a = post[int(d - s['hold_frames'])]
            leak, la = warm_leak(s['post_leak'] * a / post[0])
            f = f * (1 - la) + leak * la
            f = f + (255 - f) * a
    elif tr['type'] == 'pixel':
        s = TR['pixel']; post = s['post']; b = s['block']; k = s['tint_strength']
        def pix(img):
            sm = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W // b, H // b), Image.BILINEAR)
            return np.array(sm.resize((W, H), Image.NEAREST), float)
        g = np.linspace(0, 1, H)[:, None, None]
        tint = np.array(C('pixel_tint_top')[:3], float) * (1 - g) + np.array(C('pixel_tint_bottom')[:3], float) * g
        if -s['pre_frames'] <= d < 0:
            a = (d + s['pre_frames'] + 1) / (s['pre_frames'] + 1)
            if d >= s['pre_pixel_from']: f = pix(f)
            f = f * (1 - k * a) + tint * k * a
            f = f + (255 - f) * (a ** 2) * s['pre_white']
        elif 0 <= d < s['hold_frames']:
            f[:] = white
        elif s['hold_frames'] <= d < s['hold_frames'] + len(post):
            i = int(d - s['hold_frames']); a = post[i]
            if i < s['post_pixel_frames']: f = pix(f)
            f = f * (1 - k * a) + tint * k * a
            f = f + (255 - f) * (a ** 2) * s['post_white']
    elif tr['type'] == 'mosaic_cut':
        sm = TR['mosaic_cut']; c = mosaic_seam(sm, d); p = diag_proj()
        r = np.abs(p - c) / sm['half_width']
        out = f.copy(); nl = len(sm['blocks'])
        for i, (b, op) in enumerate(zip(sm['blocks'], sm['opacity'])):
            m = (r < 1 - i / nl)[..., None]
            small = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((max(1, W // b), max(1, H // b)), Image.BOX)
            mos = np.array(small.resize((W, H), Image.NEAREST), float)
            out = np.where(m, out * (1 - op) + mos * op, out)
        wa = mosaic_white(sm, d)
        if wa > 0:
            m = (r < 1)[..., None]
            out = np.where(m, out * (1 - wa) + np.array(C(sm['white']['color'])[:3], float) * wa, out)
        if mosaic_full(sm, d):
            for x0, y0, x1, y1 in mosaic_cubes(sm):
                out[int(y0):int(y1), int(x0):int(x1)] = np.array(C(sm['cubes']['color'])[:3], float)
        f = out
    elif tr['type'] == 'diag':
        e_lead, e_tail = diag_edges(TR['diag'], d)
        p = diag_proj()
        m = ((p < e_lead) & (p >= e_tail))[..., None]          # sharp edges, no blur
        f = np.where(m, np.array(C(TR['diag']['color'])[:3], float), f)
    return np.clip(f, 0, 255).astype(np.uint8)

def diag_edges(s, d):
    """Diagonal cut (user, 2026-12-03): a solid band comes in from the bottom-right corner at 45 degrees,
    covers the frame at the cut, and leaves through the top-left, uncovering the new shot. Returns the
    leading and trailing edge as 0..1 along the bottom-right -> top-left diagonal, for frame offset d."""
    pre, hold, post = s['pre_frames'], s['hold_frames'], s['post_frames']
    if d < -pre: return 0.0, 0.0
    if d < 0: return ((d + pre + 1) / (pre + 1)) ** s['ease_in_power'], 0.0
    if d < hold: return 1.01, 0.0
    if d < hold + post:
        k = (d - hold + 1) / (post + 1)
        return 1.01, 1 - (1 - k) ** s['ease_out_power']
    return 1.01, 1.01

def mosaic_seam(s, d):
    """Mosaic cut (user, 2026-12-03): a pixelated band at 45 degrees crosses from the bottom-right corner to
    the top-left; its centre line is the seam (new shot behind it, old shot ahead). Blocks are small and
    see-through at the band edges, large in the middle. Returns the seam position along the diagonal
    (0 = bottom-right corner, 1 = top-left) for frame offset d; it reaches 0.5 at the cut."""
    n = s['pre_frames'] + s['post_frames']
    k = min(max((d + s['pre_frames']) / n, 0), 1)
    u = 2 * k - 1                                    # fast in, slows down while the mosaic fills the screen, fast out
    e = 0.5 + 0.5 * np.sign(u) * abs(u) ** s['mid_power']
    w = s['half_width']
    return -w + e * (1 + 2 * w)

def mosaic_cubes(s):
    """Fixed random cells of the mosaic grid of level cubes.level, filled with the main colour (user,
    2026-12-03). They show only inside the inner band. Returns comp-px rects."""
    cu = s['cubes']; b = s['blocks'][cu['level']]
    nx, ny = max(1, W // b), max(1, H // b); bw, bh = W / nx, H / ny
    rng = np.random.default_rng(cu['seed'])
    cells = rng.choice(nx * ny, int(nx * ny * cu['share']), replace=False)
    out = []
    for c in sorted(cells):            # horizontal runs of 1..run_max cells, as in the sample frame
        x, y = c % nx, c // nx; n = int(rng.integers(1, cu.get('run_max', 1) + 1)); x1 = min(nx, x + n)
        out.append((x * bw, y * bh, x1 * bw, (y + 1) * bh))
    return out

def mosaic_full(s, d):
    """True while the band's outer strip covers the whole frame."""
    c = mosaic_seam(s, d); w = s['half_width']
    return c - w <= 0 and c + w >= 1

def mosaic_white(s, d):
    """White wash over the mosaic around the cut: rises to near white, then reverses (user, 2026-12-03)."""
    k = s['white']['keys']
    if d <= k[0][0] or d >= k[-1][0]: return 0.0
    for (d0, a0), (d1, a1) in zip(k, k[1:]):
        if d0 <= d <= d1: return a0 + (a1 - a0) * (d - d0) / (d1 - d0)
    return 0.0

def diag_proj():
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    return ((W - 1 - xx) + (H - 1 - yy)) / (W + H - 2)

def transition_window(tr, t):
    TR = ST['transitions']; s = TR[tr['type']]
    d = (t - tr['t']) * TR['ref_fps']
    post = s['post_frames'] if 'post_frames' in s else len(s.get('post', s.get('post_white', [])))
    return -s['pre_frames'] <= d < s.get('hold_frames', 0) + post

# ---------- footage ----------

def crop_frame(src, shot):
    sh, sw = src.shape[:2]
    cr = shot.get('crop', {})
    if cr.get('mode') == 'wide_blur':
        wb = ST['footage']['wide_blur_bg']
        im = Image.fromarray(src)
        bg = im.crop((sw / 2 - sh * 9 / 32, 0, sw / 2 + sh * 9 / 32, sh)).resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(wb['blur'])).resize((W, H), Image.BICUBIC)
        bg = Image.fromarray((np.array(bg, float) * wb['dim']).astype(np.uint8))
        fg = im.resize((W, int(W * sh / sw)), Image.BICUBIC)
        bg.paste(fg, (0, int(cr.get('fgy', 900) - fg.height / 2)))
        return np.array(bg)
    z = cr.get('zoom', 1.0)
    ch = sh / z; cw = ch * W / H
    if cw > sw: cw = sw / z; ch = cw * H / W
    cx = cr.get('cx', sw / 2); fy = cr.get('fy', 0.40 * ch)
    top = min(max(fy - 0.40 * ch, 0), sh - ch)
    left = min(max(cx - cw / 2, 0), sw - cw)
    im = Image.fromarray(src).crop((int(left), int(top), int(left + cw), int(top + ch)))
    return np.array(im.resize((W, H), Image.BICUBIC))

def grade_filter():
    g = ST['footage']['grade']
    return f"eq=contrast={g['contrast']}:saturation={g['saturation']}:brightness={g['brightness']},unsharp=5:5:{g['sharpen']}"

def shot_at(t):
    return [s for s in TL['shots'] if s['t'] <= t + 1e-6][-1]

def compose(srcf, t):
    shot = shot_at(t)
    CUR.clear(); CUR.update(shot.get('readability', {}))
    frame = crop_frame(srcf, shot)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for ev in TL['events']:
        DRAW[ev['type']](layer, ev, t)
    base = Image.fromarray(frame).convert('RGBA'); base.alpha_composite(layer)
    frame = np.array(base.convert('RGB'))
    for tr in TL['transitions']:
        if transition_window(tr, t): frame = apply_transition(frame, tr, t)
    return frame

def probe_size(path):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    return int(o[0]), int(o[1])

# ---------- Reels Editor rules, enforced in code (SKILL.md 1.2, 1.3, 1.4, 1.5) ----------

def _alpha_box(im, x, y, thr=128):
    b = im.getchannel('A').point(lambda v: 255 if v >= thr else 0).getbbox()
    return (x + b[0], y + b[1], x + b[2], y + b[3]) if b else None

def _union(boxes):
    boxes = [b for b in boxes if b]
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)) if boxes else None

def _words_box(items):
    out = []
    for it in items:
        l, t, r, b = it['f'].getbbox(it['w'])
        out.append((it['x'] + l, it['y'] + t, it['x'] + r, it['y'] + b))
    return _union(out)

def event_box(ev):
    """Ink box of an event in its resting state, canvas px."""
    if ev['type'] == 'subtitle':
        return _words_box(layout_lines(ev.get('line1', []), ev.get('line2', []), ev['cy'], ev.get('key')))
    if ev['type'] == 'number':
        cn = comp('number')
        im = number_img(fmt_num(max(c['to'] for c in ev['counts'])) + SL.glyphs(ST, ev.get('suffix', '')))
        boxes = [_alpha_box(im, W / 2 - im.width / 2, ev['cy'] - im.height / 2)]
        for cap in ev.get('captions', []):
            boxes.append(_words_box(layout_lines([], cap['words'], ev['cy'] + cn['caption']['dy'] - comp('subtitle')['line2']['dy'])))
        return _union(boxes)
    if ev['type'] == 'hook_card':
        im = hook_card_img(ev)
        return _alpha_box(im, W / 2 - im.width / 2, ev['cy'] - im.height / 2)
    im = badge_img(ev['num'], ev['label']) if ev['type'] == 'badge' else pill_img(ev['label'])
    cx = ev.get('cx', W / 2)
    return _alpha_box(im, cx - im.width / 2, ev['cy'] - im.height / 2)

RULES = []   # what enforce_rules changed or found, printed by every exporter
READ_HOLD = 1.0   # SKILL.md 1.4: subtitle stays at least this long after its last word starts

def TL_duration():
    return sum(c['out'] - c['in'] for c in TL['clips'])

OBJ_GAP = 16          # px kept between text and a protected object
FACE_WEIGHT = 10      # covering a face is worse than covering a hand

def objects_during(t0, t1):
    """Protected boxes per moment: objects.json samples (detect.py) + static shot.protect."""
    out = []
    cuts = [sh['t'] for sh in TL['shots']]
    for smp in OBJECTS:
        # frames right at a cut are under the transition and the sample can belong to either shot
        if any(abs(smp['t'] - c) < 0.15 for c in cuts): continue
        if t0 - 0.1 <= smp['t'] <= t1:
            out.append(smp['objects'] + shot_at(smp['t']).get('protect', []))
    if not out:
        out = [shot_at(t0).get('protect', [])]
    return out

def overlap_cost(ev, b, dy):
    """(weighted cost, share of moments hit, object names) for the element box b moved by dy."""
    moments = objects_during(ev['t0'], ev['end'] + comp('subtitle')['exit']['duration'])
    cost, hits, names = 0, 0, set()
    for objs in moments:
        hit = 0
        for o in objs:
            p = o['box']
            if b[0] < p[2] + OBJ_GAP and p[0] - OBJ_GAP < b[2] and b[1] + dy < p[3] + OBJ_GAP and p[1] - OBJ_GAP < b[3] + dy:
                hit = max(hit, FACE_WEIGHT if o.get('name') == 'yuz' else 1); names.add(o.get('name', 'obyekt'))
        cost += hit; hits += hit > 0
    return cost, (100 * hits) // max(1, len(moments)), ', '.join(sorted(names))

ZONES = ('stil', 'past', 'tepa')   # every element of one shot sits in the same zone (no jumping)

def zone_dy(zone, b, y0, y1):
    if zone == 'past': return y1 - b[3]
    if zone == 'tepa': return y0 - b[1]
    return max(y0 - b[1], min(y1 - b[3], 0))      # style position, clamped into the safe zone

def check_edges():
    """Style Creator J / Reels Editor 1.4: no blur, shadow or glow may be cut into a box.
    Renders each element at its strongest blur and checks that the image border stays transparent."""
    cs, cn = comp('subtitle'), comp('number')
    f1 = font(cs['line1']['size'], cs['line1']['weight'])
    worst = cs['enter']['blur_words']['blur'] + cs['exit']['blur']
    tests = {
        'subtitr blur': fx(text_img('Bank', f1)[0], 1, worst),
        'subtitr soyasi': shadow_of(text_img('Bank', f1)[0], ST['readability']['shadow']['radius'], 1),
        'raqam blur': fx(number_img('200'), 1, cn['enter']['blur'] + cn['exit']['blur']),
        'beyj': badge_img('1', 'Bank'), 'plaşka': pill_img('Bank'),
    }
    for name, im in tests.items():
        a = np.array(im.getchannel('A'))
        border = max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())
        if border > 3:
            RULES.append('XATO %s: blur/soya rasm çetida kesiladi (to\'rtburçak körinadi), çet alfa %d' % (name, border))

def enforce_rules():
    """Safe zones and symmetric margins cannot be broken: lines are shrunk to fit (layout_lines),
    elements are moved inside the safe area. Reading time and covered objects are reported."""
    RULES.clear()
    check_edges()
    x0, y0, x1, y1 = safe_box()
    evs = sorted(TL['events'], key=lambda e: e['t0'])
    for i, ev in enumerate(evs):
        name = '%s %.2fs' % (ev['type'], ev['t0'])
        b = event_box(ev)
        if not b: continue
        if ev['type'] in ('badge', 'pill') and 'cx' in ev:      # symmetric: centred unless the style says otherwise
            if b[0] < x0: ev['cx'] += x0 - b[0]
            elif b[2] > x1: ev['cx'] -= b[2] - x1
            b = event_box(ev)
        if b[2] - b[0] > x1 - x0 + 1:
            RULES.append('XATO %s: kengligi %d px, xavfsiz zona %d px' % (name, b[2] - b[0], x1 - x0))
        if b[3] - b[1] > y1 - y0:
            RULES.append('XATO %s: balandligi xavfsiz zonaga sığmaydi' % name)
        ev['_box'] = b
        if ev['type'] == 'subtitle':
            for it in layout_lines(ev.get('line1', []), ev.get('line2', []), ev['cy'], ev.get('key')):
                if it['f'].size < it['size0']:
                    RULES.append('%s: "%s" qatori sığişi uçun şrift %d -> %d px' % (name, it['w'], it['size0'], it['f'].size)); break
            # 1.4: hold READ_HOLD s after the last word, but never overlap the next text (one block at a time)
            last = max(t for w, t in ev.get('line1', []) + ev.get('line2', []))
            nxt = evs[i + 1]['t0'] - comp('subtitle')['exit']['duration'] if i + 1 < len(evs) else TL_duration()
            want = last + READ_HOLD
            if ev['end'] < want and nxt > ev['end'] + 0.01:
                new = round(min(want, nxt), 3)
                RULES.append('%s: öqiş uçun oxiri %.2f -> %.2f s' % (name, ev['end'], new)); ev['end'] = new
            if ev['end'] > nxt + 0.01 and nxt > ev['t0']:      # one text block at a time: exit ends before the next starts
                RULES.append('%s: keyingi yozuv bilan ustma-ust tuşmasligi uçun oxiri %.2f -> %.2f s' % (name, ev['end'], nxt)); ev['end'] = round(nxt, 3)
            items = layout_lines(ev.get('line1', []), ev.get('line2', []), ev['cy'], ev.get('key'))
            ev['_rate'] = subtitle_pace(ev, items)
            hold = ev['end'] - text_shown_at(ev, items)
            if hold < READ_HOLD - 0.03:
                RULES.append('XATO %s: töliq gap faqat %.2f s turadi (kamida %.1f s kerak) - bu gap uzun, qisqartir yoki böl' % (name, hold, READ_HOLD))
            ev.pop('_rate', None)


OBJECTS = []

def place_by_shot():
    """1.2 + 1.5: per shot choose the zone where its elements cover faces/hands least."""
    x0, y0, x1, y1 = safe_box()
    groups = {}
    for ev in TL['events']:
        if '_box' in ev: groups.setdefault(id(shot_at(ev['t0'])), []).append(ev)
    for evs in groups.values():
        def total(z): return sum(overlap_cost(ev, ev['_box'], zone_dy(z, ev['_box'], y0, y1))[0] for ev in evs)
        zone = min(ZONES, key=lambda z: (total(z), ZONES.index(z)))
        for ev in evs:
            b = ev.pop('_box'); dy = zone_dy(zone, b, y0, y1)
            name = '%s %.2fs' % (ev['type'], ev['t0'])
            if abs(dy) >= 1:
                ev['cy'] += dy
                RULES.append('%s: zona "%s", %+d px (cy %d)' % (name, zone, dy, ev['cy']))
            c, pct, names = overlap_cost(ev, b, dy)
            if pct:
                RULES.append('XATO %s: %s ni %d%% vaqt yopadi (bu kadrda böş zona yöq: kadrni boşqaça crop qiliş kerak)' % (name, names, pct))

def setup(timeline_path, rules=True):
    global ST, TL, W, H, FPS
    ST, TL = SL.load(timeline_path)
    W, H, FPS = TL['canvas']['width'], TL['canvas']['height'], TL['canvas']['fps']
    _fonts.clear(); _scrims.clear(); OBJECTS.clear()
    op = TL.get('objects')
    if op:
        op = op if os.path.isabs(op) else os.path.join(TL['_dir'], op)
        if os.path.exists(op): OBJECTS.extend(json.load(open(op, encoding='utf-8'))['samples'])
        else: print('[qoida] objects fayli yöq:', op, '(detect.py bilan yasang)')
    if rules:
        enforce_rules()
        place_by_shot()
        for r in RULES: print('[qoida]', r)

def decode_filter(src_name):
    vf = grade_filter()
    if TL['sources'][src_name].get('hflip'): vf = 'hflip,' + vf
    return vf

def main(timeline_path, out_path, crf=18):
    setup(timeline_path)
    clips = TL['clips']
    total = sum(c['out'] - c['in'] for c in clips)
    nfr = int(round(total * FPS))
    aud = TL.get('audio', {})
    apath = SL.source_path(TL, aud['source']) if aud.get('source') else SL.source_path(TL, clips[0]['source'])
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-ss', str(aud.get('in', 0)), '-i', apath, '-map', '0:v', '-map', '1:a:0', '-c:v', 'libx264', '-preset', 'medium',
                            '-crf', str(crf), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out_path],
                           stdin=subprocess.PIPE)
    fi = 0
    for c in clips:
        path = SL.source_path(TL, c['source']); sw, sh = probe_size(path)
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(c['in']), '-i', path, '-t', str(c['out'] - c['in']),
                                '-vf', decode_filter(c['source']), '-r', str(FPS), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                               stdout=subprocess.PIPE)
        fsz = sw * sh * 3
        while fi < nfr:
            buf = dec.stdout.read(fsz)
            if len(buf) < fsz: break
            enc.stdin.write(compose(np.frombuffer(buf, np.uint8).reshape(sh, sw, 3), fi / FPS).tobytes())
            fi += 1
            if fi % 100 == 0: print(f'{fi}/{nfr}', flush=True)
        dec.stdout.close(); dec.wait()
    enc.stdin.close(); enc.wait()

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
