import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'styles', 'mars', 'fonts', 'Manrope.ttf')

CORAL = (240, 80, 40)
WHITE = (255, 255, 255)
ACCENT = (240, 64, 20)
NUM_TOP = np.array([255, 79, 33], float)
NUM_BOT = np.array([250, 152, 104], float)

_fonts = {}
def font(size, weight='Bold'):
    k = (size, weight)
    if k not in _fonts:
        f = ImageFont.truetype(FONT, size)
        f.set_variation_by_name(weight)
        _fonts[k] = f
    return _fonts[k]

def clamp01(x): return max(0.0, min(1.0, x))
def ease_out(p): return 1 - (1 - clamp01(p)) ** 3
def ease_out_expo(p):
    p = clamp01(p)
    return 1.0 if p >= 1 else 1 - 2 ** (-10 * p)
def lerp(a, b, t): return a + (b - a) * t
def lerpc(a, b, t): return tuple(int(round(lerp(a[i], b[i], t))) for i in range(3))

# ---------- primitive renderers (RGBA PIL images) ----------

def text_img(txt, f, color=WHITE, pad=30):
    l, t, r, b = f.getbbox(txt)
    im = Image.new('RGBA', (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=f, fill=color + (255,))
    return im, (l - pad, t - pad)

def chars_img(txt, f, colors, pad=30):
    """Word drawn char by char with per-char RGBA colors, keeping advance widths."""
    l, t, r, b = f.getbbox(txt)
    im = Image.new('RGBA', (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, ch in enumerate(txt):
        c = colors[i]
        if c is None: continue
        x = f.getlength(txt[:i])
        d.text((pad - l + x, pad - t), ch, font=f, fill=c)
    return im, (l - pad, t - pad)

def fx(im, alpha=1.0, blur=0.0):
    if blur > 0.3: im = im.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 0.999:
        a = np.array(im.getchannel('A'), float) * clamp01(alpha)
        im = im.copy(); im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im

def shadow_of(im, radius=16, strength=0.55):
    a = np.array(im.getchannel('A').filter(ImageFilter.GaussianBlur(radius)), float) * strength
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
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
    out = np.concatenate([rgb, a], -1)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), (-pad, -pad)

def number_img(txt, size):
    f = font(size, 'Bold')
    mask_im, off = text_img(txt, f, WHITE, pad=24)
    a = np.array(mask_im.getchannel('A'), float) / 255.0
    h, w = a.shape
    ys = np.nonzero(a.max(1) > 0.1)[0]
    y0, y1 = (ys[0], ys[-1]) if len(ys) else (0, h - 1)
    tt = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None]
    rgb = NUM_TOP[None, None, :] * (1 - tt[..., None]) + NUM_BOT[None, None, :] * tt[..., None]
    rgb = np.broadcast_to(rgb, (h, w, 3)).copy()
    er = np.array(mask_im.getchannel('A').filter(ImageFilter.MinFilter(5)), float) / 255.0
    rim = np.clip(a - er, 0, 1)[..., None]
    rgb = rgb * (1 - 0.55 * rim) + np.array([255, 228, 214], float) * 0.55 * rim
    img = Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8))
    sh = shadow_of(img, 10, 0.45)
    base = Image.new('RGBA', img.size, (0, 0, 0, 0)); base.alpha_composite(sh, (0, 4)); base.alpha_composite(img)
    return base, off

def rounded(size, radius, fill, border=3, border_rgba=(255, 255, 255, 170), grad=True):
    w, h = size
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    col = np.zeros((h, w, 3), float) + np.array(fill, float)
    if grad:
        t = np.linspace(0, 1, h)[:, None, None]
        col = col * (1.06 - 0.12 * t)
    im = Image.fromarray(np.dstack([np.clip(col, 0, 255), np.array(m)]).astype(np.uint8))
    if border:
        ImageDraw.Draw(im).rounded_rectangle((1, 1, w - 2, h - 2), radius, outline=border_rgba, width=border)
    return im

def shear(im, k=0.2):
    w, h = im.size
    nw = w + int(abs(k) * h)
    return im.transform((nw, h), Image.AFFINE, (1, k, -k * h if k > 0 else 0, 0, 1, 0), Image.BICUBIC)

def badge_img(num, label):
    tile = 168
    nim, _ = text_img(num, font(118 if len(num) < 3 else 92, 'ExtraBold'), WHITE, pad=0)
    tw = max(tile, nim.width + 56)
    t = rounded((tw, tile), 34, ACCENT)
    sh = shadow_of(nim, 6, 0.35)
    t.alpha_composite(sh, ((tw - nim.width) // 2, (tile - nim.height) // 2 + 3))
    t.alpha_composite(nim, ((tw - nim.width) // 2, (tile - nim.height) // 2))
    lim, _ = text_img(label, font(64, 'SemiBold'), WHITE, pad=0)
    lim = shear(lim, 0.2)
    ph = 116; pw = lim.width + 70 + 40
    pill = rounded((pw, ph), 26, ACCENT)
    pill.alpha_composite(lim, (70, (ph - lim.height) // 2 - 4))
    out = Image.new('RGBA', (tw - 40 + pw + 20, tile + 30), (0, 0, 0, 0))
    body = Image.new('RGBA', out.size, (0, 0, 0, 0))
    body.alpha_composite(pill, (tw - 40, (tile - ph) // 2))
    body.alpha_composite(t, (0, 0))
    out.alpha_composite(shadow_of(body, 14, 0.4), (0, 8)); out.alpha_composite(body)
    return out

def pill_img(label, size=78):
    lim, _ = text_img(label, font(size, 'Bold'), WHITE, pad=0)
    ph = int(size * 1.5); pw = lim.width + 64
    p = rounded((pw, ph), 22, ACCENT)
    p.alpha_composite(shadow_of(lim, 4, 0.3), ((pw - lim.width) // 2, (ph - lim.height) // 2 + 2))
    p.alpha_composite(lim, ((pw - lim.width) // 2, (ph - lim.height) // 2 - 2))
    out = Image.new('RGBA', (pw + 30, ph + 30), (0, 0, 0, 0))
    out.alpha_composite(shadow_of(p, 12, 0.4), (15, 21)); out.alpha_composite(p, (15, 15))
    return out

# ---------- layout ----------

L1, L2 = 108, 66
L2W = 'Medium'
def layout_lines(l1, l2, cy):
    """returns list of (word, font, x, y_baseline_top, line)"""
    out = []
    lines = [(l1, font(L1, 'Bold'), 1), (l2, font(L2, L2W), 2)]
    asc1 = font(L1, 'Bold').getbbox('Hd')[1]
    ys = {1: cy - 110, 2: cy + 28}
    for words, f, ln in lines:
        if not words: continue
        sp = f.getlength(' ')
        widths = [f.getlength(w) for w, _ in words]
        tot = sum(widths) + sp * (len(words) - 1)
        x = W / 2 - tot / 2
        for (w, t), ww in zip(words, widths):
            out.append(dict(w=w, t=t, f=f, x=x, y=ys[ln], ww=ww, ln=ln))
            x += ww + sp
    return out

# ---------- events ----------

def draw_lines(layer, ev, t, shadow):
    end = ev['end']
    if t < ev['t0'] - 0.01 or t > end + 0.25: return
    out_p = clamp01((t - end) / 0.2) if t > end else 0
    out_alpha, out_blur = 1 - out_p, 10 * out_p
    items = ev.setdefault('_lay', layout_lines(ev['l1'], ev['l2'], ev.get('cy', 1340)))
    vis = clamp01((t - ev['t0']) / 0.2) * (1 - out_p)
    scrim(layer, ev.get('cy', 1340) - 40, 300 if ev['l2'] else 200, CUR.get('scrim', 0) * vis)
    for it in items:
        dt = t - it['t']
        if dt < 0: continue
        if ev['mode'] == 'type':
            rate = ev.get('rate', 26.0)
            n = len(it['w'])
            shown = min(n, int(dt * rate) + 1)
            cols = []
            for i in range(n):
                if i >= shown: cols.append(None); continue
                ti = it['t'] + i / rate
                k = clamp01((t - ti - 0.12) / 0.28)
                cols.append(lerpc(CORAL, WHITE, ease_out(k)) + (255,))
            im, off = chars_img(it['w'], it['f'], cols)
            im = fx(im, out_alpha, out_blur)
            x, y = it['x'], it['y']
        else:
            p = clamp01(dt / 0.23)
            e = ease_out(p)
            im, off = text_img(it['w'], it['f'])
            im = fx(im, min(1, p * 1.6) * out_alpha, (1 - e) * 14 + out_blur)
            x = it['x'] + (1 - e) * it['ww'] * 0.25
            y = it['y']
        pos = (int(x + off[0]), int(y + off[1]))
        if shadow: paste(layer, shadow_of(im, 18, shadow), (pos[0], pos[1] + 4))
        paste(layer, im, pos)

CUR = {}
_scrims = {}
def scrim(layer, cy, h, alpha):
    """Soft dark band behind text on light backgrounds (B7 'fonni qoraytiriş')."""
    if alpha <= 0.01: return
    k = (int(cy), int(h))
    if k not in _scrims:
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).rounded_rectangle((90, cy - h / 2, W - 90, cy + h / 2), int(h / 2), fill=255)
        _scrims[k] = m.filter(ImageFilter.GaussianBlur(70))
    a = np.array(_scrims[k], float) * alpha
    band = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), a.astype(np.uint8)]))
    layer.alpha_composite(band)

def paste(layer, im, pos):
    x, y = pos
    if x < 0:
        im = im.crop((-x, 0, im.width, im.height)); x = 0
    if y < 0:
        im = im.crop((0, -y, im.width, im.height)); y = 0
    if x >= layer.width or y >= layer.height: return
    im = im.crop((0, 0, min(im.width, layer.width - x), min(im.height, layer.height - y)))
    layer.alpha_composite(im, (x, y))

def fmt(v, sep):
    s = f'{int(round(v)):,}'
    return s.replace(',', sep)

def draw_counter(layer, ev, t, shadow):
    t0, end = ev['t0'], ev['end']
    if t < t0 or t > end + 0.25: return
    out_p = clamp01((t - end) / 0.2) if t > end else 0
    segs = ev['counts']  # list of [t_start, from, to, dur, size]
    cur = None
    for s in segs:
        if t >= s[0]: cur = s
    ts, a, b, dur, size = cur
    p = clamp01((t - ts) / dur)
    val = lerp(a, b, ease_out_expo(p))
    first = cur is segs[0]
    scale = (0.3 + 0.7 * ease_out(p)) if first else 1.0
    txt = fmt(val, ev.get('sep', ','))
    im, off = number_img(txt + ev.get('suffix', ''), size)
    if scale < 0.999:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    speed = (1 - p)
    if first:
        im = fx(im, min(1, p * 4) * (1 - out_p), 9 * speed + 10 * out_p)
    else:
        im, _o = motion_blur(im, 70 * speed, 0) if speed > 0.05 else (im, (0, 0))
        im = fx(im, 1 - out_p, 10 * out_p)
    cy = ev.get('cy', 1290)
    scrim(layer, cy + 40, 380, CUR.get('scrim', 0) * clamp01((t - t0) / 0.2) * (1 - out_p))
    pos = (int(W / 2 - im.width / 2), int(cy - im.height / 2))
    if shadow: paste(layer, shadow_of(im, 26, shadow), (pos[0], pos[1] + 6))
    paste(layer, im, pos)
    # previous number dissolve during recount
    for sub in ev.get('subs', []):
        st, sen = sub['t0'], sub['end']
        if t < st or t > sen + 0.2: continue
        sp = clamp01((t - sen) / 0.2) if t > sen else 0
        lay = sub.setdefault('_lay', layout_lines([], sub['words'], cy + 92))
        for it in lay:
            dt = t - it['t']
            if dt < 0: continue
            pp = clamp01(dt / 0.23); e = ease_out(pp)
            wim, off2 = text_img(it['w'], it['f'])
            wim = fx(wim, min(1, pp * 1.6) * (1 - sp) * (1 - out_p), (1 - e) * 14 + 10 * sp)
            x = it['x'] + (1 - e) * it['ww'] * 0.25
            if shadow: paste(layer, shadow_of(wim, 18, shadow), (int(x + off2[0]), int(it['y'] + off2[1] + 4)))
            paste(layer, wim, (int(x + off2[0]), int(it['y'] + off2[1])))

def draw_badge(layer, ev, t, shadow):
    t0, end = ev['t0'], ev['end']
    if t < t0 or t > end + 0.2: return
    im = ev.setdefault('_img', badge_img(ev['num'], ev['label']) if ev['kind'] == 'badge' else pill_img(ev['label']))
    cx, cy = ev.get('cx', W / 2), ev.get('cy', 1340)
    p = clamp01((t - t0) / 0.2); e = ease_out(p)
    frm = ev.get('from', 'right')
    if frm == 'right': sx, sy, rot0 = 900, 0, 0
    elif frm == 'bottom': sx, sy, rot0 = 0, 420, 0
    else: sx, sy, rot0 = -700, 420, -9
    dx, dy = sx * (1 - e), sy * (1 - e)
    pe = clamp01((t - t0 - 1 / FPS) / 0.2); pe = ease_out(pe)
    pdx, pdy = sx * (1 - pe), sy * (1 - pe)
    rot = 0
    if rot0:
        q = clamp01((t - t0) / 0.33)
        rot = rot0 * (1 - q) + 2.5 * math.sin(q * math.pi) * (q > 0.55)
    img = im.rotate(-rot, resample=Image.BICUBIC, expand=True) if abs(rot) > 0.2 else im
    mb, moff = motion_blur(img, dx - pdx, dy - pdy, 10) if p < 1 else (img, (0, 0))
    out_p = clamp01((t - end) / 0.17) if t > end else 0
    mb = fx(mb, (1 - out_p), 0)
    pos = (int(cx - img.width / 2 + dx + moff[0]), int(cy - img.height / 2 + dy + moff[1]))
    paste(layer, mb, pos)

DRAW = {'lines': draw_lines, 'counter': draw_counter, 'badge': draw_badge, 'pill': draw_badge}

# ---------- transitions ----------

def warm_leak(alpha, side='right'):
    xs = np.linspace(0, 1, W)[None, :] if side == 'right' else np.linspace(1, 0, W)[None, :]
    ys = np.linspace(0, 1, H)[:, None]
    g = np.clip(xs * 0.9 + (1 - ys) * 0.3, 0, 1)
    col = np.array([255, 214, 120], float)
    return g[..., None] * col, g[..., None] * alpha

def apply_transition(frame, tr, t):
    kind, tc = tr['kind'], tr['t']
    d = (t - tc) * FPS  # frames from cut (0 = first frame of new shot)
    f = frame.astype(float)
    if kind == 'flash':
        if -4 <= d < 0:
            a = (d + 5) / 5.0
            f = f + (255 - f) * (a ** 1.4)
        elif 0 <= d < 2:
            f[:] = [255, 253, 248]
        elif 2 <= d < 5:
            a = [0.55, 0.25, 0.08][int(d) - 2]
            leak, la = warm_leak(0.5 * a / 0.55)
            f = f * (1 - la) + leak * la
            f = f + (255 - f) * a
    elif kind == 'pixel':
        def pix(img, b):
            sm = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W // b, H // b), Image.BILINEAR)
            return np.array(sm.resize((W, H), Image.NEAREST), float)
        grad = np.linspace(0, 1, H)[:, None, None]
        tint = np.array([255, 190, 60], float) * (1 - grad) + np.array([250, 70, 40], float) * grad
        if -5 <= d < 0:
            a = (d + 6) / 6.0
            f = pix(f, 54) if d >= -3 else f
            f = f * (1 - 0.75 * a) + tint * 0.75 * a
            f = f + (255 - f) * (a ** 2) * 0.6
        elif 0 <= d < 2:
            f[:] = [255, 253, 248]
        elif 2 <= d < 7:
            a = [0.85, 0.6, 0.38, 0.2, 0.08][int(d) - 2]
            f = pix(f, 54) if d < 5 else f
            f = f * (1 - 0.75 * a) + tint * 0.75 * a
            f = f + (255 - f) * (a ** 2) * 0.35
    return np.clip(f, 0, 255).astype(np.uint8)

# ---------- base video ----------

def crop_frame(src, shot):
    sh, sw = src.shape[:2]
    if shot.get('wide'):
        im = Image.fromarray(src)
        bg = im.crop((sw / 2 - sh * 9 / 32, 0, sw / 2 + sh * 9 / 32, sh)).resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BICUBIC)
        bg = Image.fromarray((np.array(bg, float) * 0.55).astype(np.uint8))
        fg = im.resize((W, int(W * sh / sw)), Image.BICUBIC)
        bg.paste(fg, (0, int(shot.get('fgy', 900) - fg.height / 2)))
        return np.array(bg)
    z = shot.get('zoom', 1.0)
    ch = sh / z; cw = ch * 9 / 16
    if cw > sw: cw = sw / z * 1.0; ch = cw * 16 / 9
    cx = shot.get('cx', sw / 2); fy = shot.get('fy', 0.40 * ch)
    top = min(max(fy - 0.40 * ch, 0), sh - ch)
    left = min(max(cx - cw / 2, 0), sw - cw)
    im = Image.fromarray(src).crop((int(left), int(top), int(left + cw), int(top + ch)))
    return np.array(im.resize((W, H), Image.BICUBIC))

def probe_size(path):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                        '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    return int(o[0]), int(o[1])

def main(cfg_path, out_path):
    global FPS
    cfg = json.load(open(cfg_path))
    FPS = cfg.get('fps', FPS)
    global L2W; L2W = cfg.get('l2_weight', L2W)
    sw, sh = probe_size(cfg['src'])
    src = cfg['src']; ranges = cfg['ranges']  # source [s0,s1] list, concatenated
    shots = cfg['shots']; events = cfg['events']; trans = cfg['transitions']
    total = sum(b - a for a, b in ranges)
    nfr = int(total * FPS)
    # source frames stream for each range
    vf = cfg.get('grade', 'eq=contrast=1.06:saturation=1.2:brightness=0.005,unsharp=5:5:0.5')
    if cfg.get('hflip'): vf = 'hflip,' + vf
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-i', cfg.get('audio', src), '-map', '0:v', '-map', '1:a:0', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out_path], stdin=subprocess.PIPE)
    fi = 0
    for (a, b) in ranges:
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(a), '-i', src, '-t', str(b - a), '-vf', vf, '-r', str(FPS),
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        fsz = sw * sh * 3
        while fi < nfr:
            buf = dec.stdout.read(fsz)
            if len(buf) < fsz: break
            t = fi / FPS
            srcf = np.frombuffer(buf, np.uint8).reshape(sh, sw, 3)
            shot = [s for s in shots if s['t0'] <= t + 1e-6][-1]
            frame = crop_frame(srcf, shot)
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            shadow = shot.get('shadow', 0); CUR.clear(); CUR.update(shot)
            for ev in events:
                DRAW[ev['type']](layer, ev, t, shadow)
            base = Image.fromarray(frame).convert('RGBA'); base.alpha_composite(layer)
            frame = np.array(base.convert('RGB'))
            for tr in trans:
                if -6 <= (t - tr['t']) * FPS < 8:
                    frame = apply_transition(frame, tr, t)
            enc.stdin.write(frame.tobytes())
            fi += 1
            if fi % 60 == 0: print(f'{fi}/{nfr}', flush=True)
        dec.stdout.close(); dec.wait()
    enc.stdin.close(); enc.wait()

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
