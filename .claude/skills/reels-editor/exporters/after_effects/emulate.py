"""Render the After Effects script's own data on Linux, the way After Effects builds it.

    python3 emulate.py <file.jsx> <out.mp4> [--jobs N]      full video (parallel on N cores, default: all)
    python3 emulate.py <file.jsx> <sheet.jpg> t1 t2 ...     contact sheet of those times (one time: full-size frame)
    options: --source name=/local/path.mp4   (when the .jsx holds a path from another computer)

It reads `var D = {...}` from the .jsx (exactly what runtime.jsx gets in AE) and follows AE's rules:
layer order (first = bottom), anchor/position/scale/rotation, in/out points, keyframes with the
same cubic-bezier easing, text origin on the baseline, text animators with expression selectors,
effects by match name with parameters by index, masks, precomps, adjustment layers, layer motion
blur (shutter 180, phase -90). Expressions are run with real JavaScript (node), plain JS semantics:
an expression that only works by luck in one AE engine shows up here as an error.

It is an emulation, not After Effects. Checked here: what is placed where, when, in which order,
with which text and easing. Approximate: AE's own font rasteriser and the look of the effects
(blur strength, colour effects, Faux Italic slant). See README.md.
"""
import json, math, os, re, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

FAUX_ITALIC = 0.21          # tan(~12 deg), AE Faux Italic slant (approximate)
MB_SAMPLES = 8              # layer motion blur samples
ERRORS = []


def err(msg):
    if msg not in ERRORS:
        ERRORS.append(msg); print('[AE emulyator] XATO:', msg)


# ---------------- data ----------------

def load_jsx(path):
    s = open(path, encoding='utf-8').read()
    i = s.index('var D = ') + len('var D = ')
    D, _ = json.JSONDecoder().raw_decode(s[i:])
    return D


# ---------------- keyframes ----------------

def bezier_fn(x1, y1, x2, y2):
    def f(x):
        t = x
        for _ in range(12):
            fx = 3 * x1 * t * (1 - t) ** 2 + 3 * x2 * t * t * (1 - t) + t ** 3 - x
            dx = 3 * x1 * (1 - t) ** 2 + 6 * (x2 - x1) * t * (1 - t) + 3 * (1 - x2) * t * t
            if abs(dx) < 1e-7: break
            t = min(1, max(0, t - fx / dx))
        return 3 * y1 * t * (1 - t) ** 2 + 3 * y2 * t * t * (1 - t) + t ** 3
    return f


def lerp(a, b, k):
    if isinstance(a, list): return [lerp(x, y, k) for x, y in zip(a, b)]
    return a + (b - a) * k


def value(spec, t):
    """AE property value at time t. Bezier eases are the cubic curves the runtime converts to
    speed/influence (exact for these 1-D and spatial cases)."""
    if spec is None: return None
    if not isinstance(spec, dict): return spec
    if 'expr' in spec:
        err('effekt parametrida expression emulyatsiya qilinmaydi'); return 0
    k = spec['k']
    if t <= k[0][0]: return k[0][1]
    if t >= k[-1][0]: return k[-1][1]
    for i in range(len(k) - 1):
        if k[i][0] <= t < k[i + 1][0]:
            e = spec['e'][i] if spec.get('e') else 'linear'
            x = (t - k[i][0]) / (k[i + 1][0] - k[i][0])
            if e == 'hold': return k[i][1]
            y = x if e == 'linear' else bezier_fn(*e)(x)
            return lerp(k[i][1], k[i + 1][1], y)
    return k[-1][1]


# ---------------- expressions (node) ----------------

NODE = r"""
const jobs = JSON.parse(require('fs').readFileSync(0, 'utf8'));
function mul(a, k) { return Array.isArray(a) ? a.map(v => v * k) : a * k; }
const cache = {};
const out = jobs.map(j => {
  try {
    const f = cache[j.e] || (cache[j.e] = new Function('time', 'textIndex', 'textTotal', 'selectorValue', 'effect', 'value', 'mul',
                                                      'return eval(' + JSON.stringify(j.e) + ');'));
    const fx = j.fx || {};
    const r = f(j.t, j.i, j.n, [100, 100, 100], name => (idx => fx[name]), j.v, mul);
    return { r };
  } catch (e) { return { error: String(e) }; }
});
process.stdout.write(JSON.stringify(out));
"""


def run_expressions(jobs):
    if not jobs: return []
    r = subprocess.run(['node', '-e', NODE], input=json.dumps(jobs), capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr)
    return json.loads(r.stdout)


# ---------------- pixels (premultiplied float32 RGBA) ----------------

def premul(rgb, a):
    return np.dstack([rgb * a[..., None], a]).astype(np.float32)


def over(dst, src):
    return src + dst * (1 - src[..., 3:4])


def blur(img, sigma, repeat_edge=False):
    if sigma < 0.3: return img
    return cv2.GaussianBlur(img, (0, 0), sigma, borderType=cv2.BORDER_REPLICATE if repeat_edge else cv2.BORDER_CONSTANT)


def affine(img, M, size):
    """Warp layer image to comp: M maps layer px -> comp px (2x3)."""
    return cv2.warpAffine(img, M, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def layer_matrix(anchor, pos, scale, rot):
    sx, sy = scale[0] / 100, scale[1] / 100
    r = math.radians(rot); c, s = math.cos(r), math.sin(r)
    a, b, cc, d = c * sx, -s * sy, s * sx, c * sy
    tx = pos[0] - (a * anchor[0] + b * anchor[1]); ty = pos[1] - (cc * anchor[0] + d * anchor[1])
    return np.array([[a, b, tx], [cc, d, ty]], np.float32)


def apply_M(M, p):
    return [M[0][0] * p[0] + M[0][1] * p[1] + M[0][2], M[1][0] * p[0] + M[1][1] * p[1] + M[1][2]]


# ---------------- effects ----------------

def straight(img):
    a = img[..., 3:4]
    return np.where(a > 1e-6, img[..., :3] / np.maximum(a, 1e-6), 0), img[..., 3]


def fx_apply(img, fx, t, ctx):
    """img: premultiplied comp-space (continuously rasterized) or layer-space image. ctx: M (layer->img), source alpha."""
    m = fx['match']
    # parameters by index ("1") or by match name ("ADBE Gaussian Blur 2-0001" -> "1")
    P = {(re.search(r'-(\d{4})$', k) and str(int(k[-4:])) or k): v for k, v in fx.get('p', {}).items()}
    g = lambda i, d=0: value(P.get(str(i), d), t)
    H, W = img.shape[:2]
    if m == 'ADBE Slider Control':
        return img
    if m == 'ADBE Gaussian Blur 2':
        if '3' not in P: err('Gaussian Blur: Repeat Edge Pixels aniq berilmagan (AE versiyasiga qarab yoqilgan bölişi mumkin)')
        if g(3, 0) and ctx.get('bounds') is not None:
            # AE: with Repeat Edge Pixels the blur stays inside the layer bounds -> hard box edge
            x0, y0, x1, y1 = ctx['bounds']
            inner = np.zeros_like(img); inner[y0:y1, x0:x1] = blur(img[y0:y1, x0:x1].copy(), g(1) / 2.0, True)
            return inner
        return blur(img, g(1) / 2.0, bool(g(3, 0)))
    if m == 'ADBE Drop Shadow':
        col, op, ang, dist, soft = g(1, [0, 0, 0]), g(2, 127) / 255, g(3, 135), g(4, 5), g(5, 0)
        dx, dy = math.sin(math.radians(ang)) * dist, -math.cos(math.radians(ang)) * dist
        a = cv2.warpAffine(img[..., 3], np.float32([[1, 0, dx], [0, 1, dy]]), (W, H))
        a = blur(a, soft / 2.0) * op
        return over(premul(np.ones((H, W, 3), np.float32) * np.float32(col), a), img)
    if m == 'ADBE Ramp':
        # AE: on text and shape layers effect points live on a comp-sized surface whose centre is the
        # layer origin (0, 0), so surface point p is layer point p - (compW/2, compH/2).
        so = ctx.get('surface', (0, 0))
        q1 = [g(1)[0] - so[0], g(1)[1] - so[1]]; q3 = [g(3)[0] - so[0], g(3)[1] - so[1]]
        p1, c1, p2, c2 = apply_M(ctx['M'], q1), np.float32(g(2)), apply_M(ctx['M'], q3), np.float32(g(4))
        d = np.float32([p2[0] - p1[0], p2[1] - p1[1]]); L2 = max(float(d @ d), 1e-6)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        k = np.clip(((xx - p1[0]) * d[0] + (yy - p1[1]) * d[1]) / L2, 0, 1)[..., None]
        return premul(c1 * (1 - k) + c2 * k, np.ones((H, W), np.float32))   # Ramp fills the whole layer
    if m == 'ADBE Set Matte3':
        if 'layer_self' in P:
            rgb, a = straight(img)
            # param 5 "Composite Matte with Original": keep the current alpha where the matte allows it
            return premul(rgb, ctx['src_alpha'] * a if g(5, 0) else ctx['src_alpha'])
        err('Set Matte: boşqa qatlamdan matte emulyatsiya qilinmaydi'); return img
    if m == 'ADBE Motion Blur':          # Directional Blur: 0 = vertical, 90 = horizontal; length each side
        ang, L = g(1, 0), g(2, 0)
        if L < 0.5: return img
        n = max(3, int(L))
        dx, dy = math.sin(math.radians(ang)), -math.cos(math.radians(ang))
        acc = np.zeros_like(img)
        for i in range(n):
            o = -L + 2 * L * i / (n - 1)
            acc += cv2.warpAffine(img, np.float32([[1, 0, dx * o], [0, 1, dy * o]]), (W, H))
        return acc / n
    if m == 'ADBE Mosaic':
        hb, vb = max(1, int(g(1, 10))), max(1, int(g(2, 10)))
        small = cv2.resize(img, (hb, vb), interpolation=cv2.INTER_NEAREST if g(3, 0) else cv2.INTER_AREA)
        return cv2.resize(small, (W, H), interpolation=cv2.INTER_NEAREST)
    if m == 'ADBE Linear Wipe':
        c, ang, fe = g(1, 0) / 100, g(2, 90), max(g(3, 0), 1e-3)
        d = (math.sin(math.radians(ang)), -math.cos(math.radians(ang)))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        proj = xx * d[0] + yy * d[1]
        lo, hi = float(proj.min()), float(proj.max())
        edge = lo + c * (hi - lo + fe)
        k = np.clip((proj - edge + fe) / fe, 0, 1)
        return img * k[..., None]
    if m == 'ADBE Brightness & Contrast 2':
        rgb, a = straight(img)
        rgb = np.clip((rgb - 0.5) * (1 + g(2, 0) / 100) + 0.5 + g(1, 0) / 100, 0, 1)
        return premul(rgb, a)
    if m == 'ADBE Vibrance':
        rgb, a = straight(img)
        hsv = cv2.cvtColor(rgb.astype(np.float32), cv2.COLOR_RGB2HSV)
        hsv[..., 1] = np.clip(hsv[..., 1] * (1 + g(2, 0) / 100), 0, 1)
        return premul(cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB), a)
    if m == 'ADBE Sharpen':
        amt = g(1, 0) / 20
        return np.clip(img + amt * (img - cv2.GaussianBlur(img, (0, 0), 2.5)), 0, 1)
    err(f'effekt emulyatsiya qilinmaydi: {m}')
    return img


# ---------------- layer sources ----------------

class Footage:
    def __init__(self, path):
        self.path = path
        o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                            '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
        self.w, self.h = int(o[0]), int(o[1]); n, d = o[2].split('/'); self.fps = float(n) / float(d)
        self.proc, self.next_i, self.last = None, None, None

    def frame(self, st):
        i = max(0, int(round(st * self.fps)))
        if self.last is not None and self.last[0] == i: return self.last[1]
        if self.proc is None or self.next_i is None or not (0 <= i - self.next_i < 15):
            if self.proc: self.proc.kill()
            self.proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(i / self.fps), '-i', self.path, '-f', 'rawvideo',
                                          '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self.next_i = i
        n = self.w * self.h * 3
        while True:
            buf = self.proc.stdout.read(n)
            if len(buf) < n:
                return self.last[1] if self.last else np.zeros((self.h, self.w, 4), np.float32)
            cur = self.next_i; self.next_i += 1
            if cur >= i: break
        rgb = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3).astype(np.float32) / 255
        img = premul(rgb, np.ones((self.h, self.w), np.float32))
        self.last = (i, img)
        return img


class Fonts:
    def __init__(self, D):
        self.map, self.cache = D.get('fonts', {}), {}

    def get(self, ps, size):
        k = (ps, size)
        if k not in self.cache:
            if ps not in self.map: err(f'şrift topilmadi: {ps}')
            m = self.map.get(ps) or next(iter(self.map.values()))
            f = ImageFont.truetype(m['file'], size)
            try: f.set_variation_by_name(m['weight'])
            except Exception: pass
            self.cache[k] = f
        return self.cache[k]


def text_raster(s, txt, t, fonts, sel_values, sel_index):
    """Text layer in layer space: origin = baseline at the justification point (AE point text).
    Returns premultiplied image, origin offset (ox, oy) of layer (0,0) inside it, and alpha."""
    f = fonts.get(s['font'], int(round(s['size'])))
    n = len(txt)
    if n == 0: return None
    total = f.getlength(txt)
    x0 = -total / 2 if s.get('justify') == 'center' else 0
    asc, desc = f.getmetrics()
    m = 8
    italic = FAUX_ITALIC if s.get('italic') else 0
    Wd = int(total + 2 * m + italic * asc) + 2; Hd = asc + desc + 2 * m
    ox, oy = -x0 + m, asc + m
    rgb = np.zeros((Hd, Wd, 3), np.float32); alpha = np.zeros((Hd, Wd), np.float32)
    base = np.float32(s['color'])
    for i, ch in enumerate(txt):
        if ch == ' ': continue
        op, col = 1.0, base.copy()
        for ai, A in enumerate(s.get('animators', [])):
            amt = sel_values.get((sel_index, ai, i + 1), 0) / 100.0
            if 'opacity' in A: op *= 1 - amt * (1 - A['opacity'] / 100.0)
            if 'fill' in A: col = col * (1 - amt) + np.float32(A['fill']) * amt
        if op <= 0: continue
        im = Image.new('L', (Wd, Hd), 0)
        ImageDraw.Draw(im).text((ox + x0 + f.getlength(txt[:i]), oy), ch, font=f, anchor='ls', fill=255)
        a = np.asarray(im, np.float32) / 255 * op
        rgb = rgb * (1 - a[..., None]) + col * a[..., None]
        alpha = alpha + a * (1 - alpha)
    if italic:
        M = np.float32([[1, -italic, italic * oy], [0, 1, 0]])      # lean right, baseline fixed
        rgb = cv2.warpAffine(rgb, M, (Wd, Hd)); alpha = cv2.warpAffine(alpha, M, (Wd, Hd))
    return premul(np.where(alpha[..., None] > 0, rgb / np.maximum(alpha[..., None], 1e-6), 0), alpha), (ox, oy)


def rect_raster(s):
    w, h = s['size']; r = s['radius']; sw = s.get('stroke', {}).get('width', 0) if s.get('stroke') else 0
    m = int(sw) + 4
    Wd, Hd = int(w + 2 * m), int(h + 2 * m)
    ss = 4
    def shape(inset):
        im = Image.new('L', (Wd * ss, Hd * ss), 0)
        ImageDraw.Draw(im).rounded_rectangle(((m + inset) * ss, (m + inset) * ss, (m + w - inset) * ss, (m + h - inset) * ss),
                                             max(0, r - inset) * ss, fill=255)
        return np.asarray(im.resize((Wd, Hd), Image.LANCZOS), np.float32) / 255
    fill = shape(0)
    img = premul(np.ones((Hd, Wd, 3), np.float32) * np.float32(s['color']), fill)
    if sw:   # AE stroke is centred on the path
        ring = np.clip(shape(-sw / 2) - shape(sw / 2), 0, 1) * s['stroke']['opacity'] / 100
        img = over(img, premul(np.ones((Hd, Wd, 3), np.float32) * np.float32(s['stroke']['color']), ring))
    return img, (m + w / 2, m + h / 2)          # rect centred on the layer origin


def mask_alpha(mk, shape_hw):
    H, W = shape_hw
    f = mk.get('feather', 0)
    a = np.zeros((H, W), np.float32)
    if 'poly' in mk:
        pts = np.array(value(mk['poly'], mk.get('_t', 0)), np.float32)
        cv2.fillPoly(a, [np.round(pts).astype(np.int32)], 1.0, lineType=cv2.LINE_AA)
        if 'rects' in mk:      # boxes added together, then intersected with the polygon
            u = np.zeros((H, W), np.float32)
            for b in mk['rects']: u[int(round(b[1])):int(round(b[3])), int(round(b[0])):int(round(b[2]))] = 1
            a = a * u
        return blur(a, f / 4.0) if f else a
    if 'rects' in mk:
        for b in mk['rects']: a[int(round(b[1])):int(round(b[3])), int(round(b[0])):int(round(b[2]))] = 1
        return blur(a, f / 4.0) if f else a
    b = mk['box']
    cv2.rectangle(a, (int(b[0]), int(b[1])), (int(b[2]), int(b[3])), 1.0, -1)
    return blur(a, f / 4.0)          # AE feather = total soft width; ~4 sigma


# ---------------- comp rendering ----------------

class Comp:
    def __init__(self, D, w, h, layers, ctx):
        self.D, self.w, self.h, self.layers, self.ctx = D, w, h, layers, ctx

    def render(self, t):
        out = np.zeros((self.h, self.w, 4), np.float32)
        for li, s in enumerate(self.layers):
            if s.get('in_t') is not None and t < s['in_t'] - 1e-6: continue
            if s.get('out_t') is not None and t >= s['out_t'] - 1e-6: continue
            if s['type'] == 'footage' and s.get('video') is False: continue
            if s['type'] == 'adjust':
                op = value(s.get('opacity', 100), t) / 100
                if op <= 0: continue
                adj = out
                for fx in s.get('fx', []):
                    adj = fx_apply(adj, fx, t, {'M': np.float32([[1, 0, 0], [0, 1, 0]]), 'src_alpha': out[..., 3]})
                if s.get('mask'):      # the mask limits where the adjustment applies
                    op = op * mask_alpha(dict(s['mask'], _t=t), out.shape[:2])[..., None]
                out = out * (1 - op) + adj * op
                continue
            if s.get('motion_blur') and self.ctx['motion_blur']:
                ts = [t + (i / (MB_SAMPLES - 1) - 0.5) * 0.5 / self.D['fps'] for i in range(MB_SAMPLES)]
                ims = [self.layer(s, li, x, t) for x in ts]
                ims = [i for i in ims if i is not None]
                img = sum(ims) / len(ims) if ims else None
            else:
                img = self.layer(s, li, t, t)
            if img is not None: out = over(out, img)
        return out

    def layer(self, s, li, tt, t):
        """One layer in comp space. tt: time for transforms (motion blur samples), t: frame time."""
        W, H = self.w, self.h
        anchor = value(s.get('anchor'), tt); pos = value(s.get('pos'), tt)
        scale = value(s.get('scale', [100, 100]), tt); rot = value(s.get('rot', 0), tt)
        op = value(s.get('opacity', 100), tt) / 100
        if op <= 0: return None
        typ = s['type']; cont = typ in ('text', 'rect')       # continuously rasterized: transform, then effects
        if typ == 'footage':
            src = self.ctx['footage'][s['source']]
            img = src.frame(t - s.get('start', 0))
            default_anchor = [src.w / 2, src.h / 2]
        elif typ == 'solid':
            sw, sh = s.get('w') or W, s.get('h') or H
            img = premul(np.ones((sh, sw, 3), np.float32) * np.float32(s['color']), np.ones((sh, sw), np.float32))
            default_anchor = [sw / 2, sh / 2]
        elif typ == 'precomp':
            key = id(s)
            if key not in self.ctx['precomps']:
                self.ctx['precomps'][key] = Comp(self.D, s['w'], s['h'], s['layers'], self.ctx)
            img = self.ctx['precomps'][key].render(t)
            default_anchor = [s['w'] / 2, s['h'] / 2]
        elif typ == 'text':
            txt = s['text']
            if s.get('expr'):
                txt = self.ctx['exprs'].get(('src', id(s), round(t, 4)), txt)
            r = text_raster(s, txt, t, self.ctx['fonts'], self.ctx['sel'].get(round(t, 4), {}), id(s))
            if r is None: return None
            img, (ox, oy) = r
            if s.get('center_anchor') is not None:
                err(f'"{s.get("name")}": center_anchor (sourceRectAtTime) ishlatilgan, ink markazi emas')
            default_anchor = [0, 0]
        elif typ == 'rect':
            img, (ox, oy) = rect_raster(s)
            default_anchor = [0, 0]
        else:
            err(f'qatlam turi: {typ}'); return None
        if anchor is None: anchor = default_anchor
        if pos is None: pos = [W / 2, H / 2]
        if s.get('mask'):
            mk = s['mask']
            if cont:      # mask is in layer space; the raster's origin is (ox, oy) for layer point (0, 0)
                b = mk['box']; mk = dict(mk, box=[b[0] + ox, b[1] + oy, b[2] + ox, b[3] + oy])
            img = img * mask_alpha(dict(mk, _t=t), img.shape[:2])[..., None]
        M = layer_matrix(anchor, pos, scale, rot)
        if cont:      # image origin is (ox, oy) for layer point (0, 0)
            M = M @ np.float32([[1, 0, -ox], [0, 1, -oy], [0, 0, 1]])
        if not cont:
            src_alpha = img[..., 3]
            for fx in s.get('fx', []):
                img = fx_apply(img, fx, t, {'M': np.float32([[1, 0, 0], [0, 1, 0]]), 'src_alpha': src_alpha})
        img = affine(img, M, (W, H))
        if cont:
            src_alpha = img[..., 3].copy()
            Mlayer = layer_matrix(anchor, pos, scale, rot)
            ys, xs = np.nonzero(src_alpha > 0.01)
            bounds = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1) if len(xs) else None
            for fx in s.get('fx', []):
                img = fx_apply(img, fx, t, {'M': Mlayer, 'src_alpha': src_alpha, 'bounds': bounds, 'surface': (W / 2, H / 2)})
        return img * op


# ---------------- expressions for the needed times ----------------

def walk(layers):
    for s in layers:
        yield s
        if s['type'] == 'precomp': yield from walk(s['layers'])


def precompute(D, times):
    jobs, keys = [], []
    for s in walk(D['layers']):
        if s['type'] != 'text': continue
        tin, tout = s.get('in_t', -1e9), s.get('out_t', 1e9)
        ts = [t for t in times if tin - 0.5 / D['fps'] <= t < tout + 0.5 / D['fps']]
        if s.get('expr'):
            for t in ts:
                fxv = {fx.get('name'): value(fx['p'].get('1'), t) for fx in s.get('fx', []) if fx.get('name')}
                jobs.append({'e': s['expr'], 't': t, 'fx': fxv, 'v': s['text']}); keys.append(('src', id(s), round(t, 4)))
        txt = s['text']
        for ai, A in enumerate(s.get('animators', [])):
            if not A.get('expr'): continue
            for t in ts:
                for i in range(1, len(txt) + 1):
                    jobs.append({'e': A['expr'], 't': t, 'i': i, 'n': len(txt)}); keys.append(('sel', id(s), ai, i, round(t, 4)))
    res = run_expressions(jobs)
    exprs, sel = {}, {}
    for k, r in zip(keys, res):
        if 'error' in r:
            err(f'expression xatosi: {r["error"]}'); continue
        v = r['r']
        if k[0] == 'src':
            if not isinstance(v, str): err(f'Source Text expression matn qaytarmadi: {v!r}'); continue
            exprs[k] = v
        else:
            if not (isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) for x in v)):
                err(f'selector expression 3 ta son qaytarişi kerak, qaytardi: {v!r}'); continue
            sel.setdefault(k[4], {})[(k[1], k[2], k[3])] = v[0]
    return exprs, sel


def setup(D, overrides):
    srcs = dict(D['sources']); srcs.update(overrides)
    for k, p in srcs.items():
        if not os.path.exists(p): raise SystemExit(f'Manba topilmadi: {p}  (--source {k}=/yöl bilan bering)')
    ctx = {'footage': {k: Footage(p) for k, p in srcs.items()}, 'fonts': Fonts(D), 'precomps': {}, 'motion_blur': True}
    return ctx, srcs


def render_part(D, ctx, times, out):
    """Frames -> video-only mp4 (one worker)."""
    ctx['exprs'], ctx['sel'] = precompute(D, times)
    comp = Comp(D, D['w'], D['h'], D['layers'], ctx)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f"{D['w']}x{D['h']}",
                            '-r', str(D['fps']), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                            '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i, t in enumerate(times):
        enc.stdin.write(np.clip(comp.render(t)[..., :3] * 255, 0, 255).astype(np.uint8).tobytes())
        if i % 100 == 0: print(f'{out}: {i}/{len(times)}', flush=True)
    enc.stdin.close(); enc.wait()


def main():
    args = sys.argv[1:]
    opts = {}
    for name in ('--jobs', '--part'):
        if name in args:
            i = args.index(name); opts[name] = args[i + 1]; del args[i:i + 2]
    ov = {}
    if '--source' in args:
        i = args.index('--source')
        for a in args[i + 1:]:
            if '=' not in a: break
            k, v = a.split('=', 1); ov[k] = v
        args = args[:i]
    D = load_jsx(args[0]); out = args[1]
    ctx, srcs = setup(D, ov)
    n = int(round(D['duration'] * D['fps']))
    if '--part' in opts:                       # worker: frames a..b-1
        a, b = map(int, opts['--part'].split(':'))
        render_part(D, ctx, [round(i / D['fps'], 4) for i in range(a, b)], out)
        print('xatolar:', len(ERRORS)); return
    if out.endswith(('.jpg', '.png')):
        times = [float(x) for x in args[2:]]
        ctx['exprs'], ctx['sel'] = precompute(D, [round(t, 4) for t in times])
        comp = Comp(D, D['w'], D['h'], D['layers'], ctx)
        tiles = []
        for t in times:
            f = np.clip(comp.render(round(t, 4))[..., :3] * 255, 0, 255).astype(np.uint8)
            if len(times) == 1:          # one time: full-size frame
                Image.fromarray(f).save(out, quality=92); return
            tiles.append(Image.fromarray(f).resize((360, 640)))
        cols = min(6, len(tiles)); rows = (len(tiles) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 360, rows * 640))
        for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 360, (i // cols) * 640))
        sheet.save(out, quality=88)
        print('xatolar:', len(ERRORS)); return
    # full video: split into parts on all CPU cores, then join and add the audio layers
    jobs = max(1, int(opts.get('--jobs', os.cpu_count() or 1)))
    tmp = out + '.parts'; os.makedirs(tmp, exist_ok=True)
    bounds = [round(n * k / jobs) for k in range(jobs + 1)]
    me = os.path.abspath(__file__)
    procs = []
    for k in range(jobs):
        cmd = [sys.executable, me, args[0], os.path.join(tmp, f'p{k}.mp4'), '--part', f'{bounds[k]}:{bounds[k + 1]}']
        for name, p in ov.items(): cmd += ['--source', f'{name}={p}']
        procs.append(subprocess.Popen(cmd))
    bad = [p.wait() for p in procs]
    if any(bad): raise SystemExit('render böläklaridan biri xato bilan tugadi')
    with open(os.path.join(tmp, 'list.txt'), 'w') as f:
        for k in range(jobs): f.write(f"file 'p{k}.mp4'\n")
    aud = [s for s in D['layers'] if s['type'] == 'footage' and s.get('video') is False]
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'list.txt')]
    filt = []
    for j, a in enumerate(aud):
        cmd += ['-i', srcs[a['source']]]
        s0 = a['in_t'] - a.get('start', 0); s1 = a['out_t'] - a.get('start', 0)
        filt.append(f"[{j + 1}:a]atrim={s0}:{s1},asetpts=PTS-STARTPTS,adelay={int(a['in_t'] * 1000)}:all=1[a{j}]")
    if aud:
        filt.append(''.join(f'[a{j}]' for j in range(len(aud))) + f'amix=inputs={len(aud)}:normalize=0[aout]')
        cmd += ['-filter_complex', ';'.join(filt), '-map', '0:v', '-map', '[aout]', '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-c:v', 'copy', '-t', str(D['duration']), '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    for k in range(jobs): os.remove(os.path.join(tmp, f'p{k}.mp4'))
    os.remove(os.path.join(tmp, 'list.txt')); os.rmdir(tmp)
    print(out, 'tayyor')


if __name__ == '__main__':
    main()
