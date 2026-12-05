"""After Effects exporter: timeline.json + style.json -> <name>.jsx

    python3 build_jsx.py <timeline.json> <out.jsx> [--source name=/path/on/your/computer.mp4 ...]

In After Effects: File > Scripts > Run Script File... -> choose the .jsx.
It builds an editable comp: footage layers, text layers with animators, shape badges,
transition layers. Positions and sizes are measured with the same font and layout code as the
Python renderer, easing uses the same cubic-bezier numbers from style.json.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'python'))
import render as R          # shared layout + style access
SL = R.SL

WARN = []


def rgb(ref):
    c = R.C(ref)
    return [round(c[0] / 255, 4), round(c[1] / 255, 4), round(c[2] / 255, 4)]

def bez(name):
    return list(R.ST['easing'][name])

def ps(weight):
    m = R.ST['fonts']['display'].get('postscript', {})
    if weight not in m:
        WARN.append(f'Şrift PostScript nomi yöq: {weight}')
    return m.get(weight, 'Manrope-Bold')

def blur_ae(px):  # PIL gaussian radius -> AE blurriness (approx.)
    return round(px * 2.0, 2)

def bezier_expr(b):
    """AE expression: function bz(x) = style cubic-bezier easing (same solver idea as stylelib.bezier)."""
    x1, y1, x2, y2 = b
    return ('function bz(x) { var t = x;\n'
            '  for (var i = 0; i < 10; i++) {\n'
            '    var fx = 3*%s*t*(1-t)*(1-t) + 3*%s*t*t*(1-t) + t*t*t - x;\n'
            '    var dx = 3*%s*(1-t)*(1-t) + 6*(%s-%s)*t*(1-t) + 3*(1-%s)*t*t;\n'
            '    if (Math.abs(dx) < 1e-6) break; t = Math.min(1, Math.max(0, t - fx / dx)); }\n'
            '  return 3*%s*t*(1-t)*(1-t) + 3*%s*t*t*(1-t) + t*t*t; }\n'
            % (x1, x2, x1, x2, x1, x2, y1, y2))

GB = 'ADBE Gaussian Blur 2'

def gblur(spec, repeat_edge=False):
    """Gaussian Blur with parameters by match name (stable across AE versions and languages).
    Repeat Edge Pixels is always set explicitly: when it is on, AE keeps the blur inside the
    layer bounds and the soft edge is cut into a box (Style Creator rule)."""
    return {'match': GB, 'p': {GB + '-0001': spec, GB + '-0003': 1 if repeat_edge else 0}}

def K(*pairs, e=None):
    return {'k': [[round(t, 4), v] for t, v in pairs], 'e': e or ['linear'] * (len(pairs) - 1)}

def shot_at(t):
    return R.shot_at(t)

def readability(t):
    return shot_at(t).get('readability', {})

def drop_shadow(strength):
    rd = R.ST['readability']['shadow']
    return {'match': 'ADBE Drop Shadow', 'p': {'1': [0, 0, 0], '2': round(strength * 255), '3': 180,
                                               '4': rd['offset_y'], '5': rd['radius'] * 2}}

def exit_keys(end, base_opacity=100):
    ex = R.comp('subtitle')['exit']
    return end, end + ex['duration'], ex


# ---------- subtitle ----------

def subtitle_layers(ev):
    cs = R.comp('subtitle'); ex = cs['exit']
    items = R.layout_lines(ev.get('line1', []), ev.get('line2', []), ev['cy'], ev.get('key'))
    rate_ev = R.subtitle_pace(ev, items)
    rd = readability(ev['t0'])
    out = []
    if rd.get('scrim'):
        sc = R.ST['readability']['scrim']
        h = sc['height_two_lines'] if ev.get('line2') else sc['height_one_line']
        cy = ev['cy'] + sc['dy']; a = rd['scrim'] * 100
        out.append({'type': 'solid', 'name': 'scrim', 'color': [0, 0, 0], 'in_t': ev['t0'], 'out_t': ev['end'] + ex['duration'],
                    'mask': {'box': [sc['margin_x'], cy - h / 2, R.W - sc['margin_x'], cy + h / 2], 'feather': sc['blur'] * 2},
                    'opacity': K((ev['t0'], 0), (ev['t0'] + 0.2, a), (ev['end'], a), (ev['end'] + ex['duration'], 0))})
    for it in items:
        f = it['f']; asc = f.getmetrics()[0]
        weight = it['weight']
        x, base_y, t0 = it['x'], it['y'] + asc, it['t']
        end, end2 = ev['end'], ev['end'] + ex['duration']
        L = {'type': 'text', 'name': it['w'], 'text': it['w'], 'font': ps(weight), 'size': f.size, 'color': rgb(cs['color']),
             'justify': 'left', 'in_t': t0, 'out_t': end2, 'fx': []}
        if ev['enter'] == 'typewriter':
            tw = cs['enter']['typewriter']; n = len(it['w']); rate = round(rate_ev, 3)
            L['pos'] = [x, base_y]
            # Letter i (from 1) appears at t0 + (i-1)/rate, then fades color_from -> color_to
            # over color_duration after color_delay, with the style's cubic-bezier (as render.py).
            ti = '(%s + (textIndex - 1) / %s)' % (round(t0, 4), rate)
            L['animators'] = [
                {'name': 'typewriter', 'opacity': 0,
                 'expr': 'mul(selectorValue, time < %s ? 1 : 0);' % ti},
                {'name': 'accent', 'fill': rgb(tw['color_from']),
                 'expr': bezier_expr(bez(tw['color_ease'])) +
                         'var k = Math.min(1, Math.max(0, (time - %s - %s) / %s));\nmul(selectorValue, 1 - bz(k));'
                         % (ti, tw['color_delay'], tw['color_duration'])},
            ]
            if R.C(tw['color_to'])[:3] != R.C(cs['color'])[:3]:
                WARN.append("Typewriter color_to matn rangidan farq qiladi: AE'da matn rangi işlatildi.")
            L['fx'].append(gblur(K((end, 0), (end2, blur_ae(ex['blur'])))))
            L['opacity'] = K((end, 100), (end2, 0))
        elif ev['enter'] == 'gather':
            # C2 C-uslub: x depends on every word of the line (re-centring), so it is baked per frame
            g = cs['enter']['gather']; d = it.get('dur', g['duration'])
            line_end = max(o['t'] + o.get('dur', d) for o in items if o['line'] == it['line'])
            fr = 1.0 / R.FPS; keys = []; tt = t0
            while tt < line_end + fr:
                keys.append((tt, [round(R.gather_pos(items, tt)[id(it)][0], 2), base_y])); tt += fr
            L['pos'] = K(*keys)
            L['opacity'] = K((t0, 0), (t0 + g['opacity_duration'], 100), (end, 100), (end2, 0))
            L['fx'].append(gblur(K((t0, blur_ae(g['blur'])), (t0 + d, 0), (end, 0), (end2, blur_ae(ex['blur'])),
                                                                           e=[bez(g['ease']), 'linear', 'linear'])))
        else:
            b = cs['enter']['blur_words']; d = b['duration']
            x0 = x + it['ww'] * b['offset_x_rel']
            L['pos'] = K((t0, [x0, base_y]), (t0 + d, [x, base_y]), e=[bez(b['ease'])])
            L['opacity'] = K((t0, 0), (t0 + d / b['opacity_speed'], 100), (end, 100), (end2, 0))
            L['fx'].append(gblur(K((t0, blur_ae(b['blur'])), (t0 + d, 0), (end, 0), (end2, blur_ae(ex['blur'])),
                                                                           e=[bez(b['ease']), 'linear', 'linear'])))
        if it.get('fill') == 'gradient':
            # C4 key word: palette gradient via Ramp + Set Matte, points on the comp-sized surface (+W/2, +H/2)
            g = it['grad']; _, ink_top, _, ink_bot = f.getbbox(it['w'], anchor='ls')
            L['fx'] = [{'match': 'ADBE Ramp', 'p': {'1': [R.W / 2, R.H / 2 + ink_top], '2': rgb(g[0]),
                                                    '3': [R.W / 2, R.H / 2 + ink_bot], '4': rgb(g[1])}},
                       {'match': 'ADBE Set Matte3', 'p': {'layer_self': 1}}] + L['fx']
        if rd.get('shadow'):
            L['fx'].append(drop_shadow(rd['shadow']))
        out.append(L)
    return out


# ---------- number ----------

def number_scale_keys(ev, first):
    en = R.comp('number')['enter']
    if en['scale_ease'] != 'elastic':
        return K((first['t'], [en['scale_from'] * 100] * 2), (first['t'] + first['dur'], [100, 100]), e=[bez(en['scale_ease'])])
    # C5 elastic pop (user 2026-12-05): baked per frame
    d = en['scale_elastic']['duration']; fr = 1.0 / R.FPS; keys = []; tt = first['t']
    while tt <= first['t'] + d + fr / 2:
        keys.append((tt, [round(R.number_scale(ev, tt) * 100, 2)] * 2)); tt += fr
    return K(*keys)

def number_layers(ev):
    cn = R.comp('number'); en = cn['enter']; ex = cn['exit']
    t0, end, end2 = ev['t0'], ev['end'], ev['end'] + ex['duration']
    counts = ev['counts']
    keys, eases = [], []
    for i, c in enumerate(counts):
        keys += [(c['t'], c['from']), (c['t'] + c['dur'], c['to'])]
        eases.append(bez(en['count_ease'] if i == 0 else cn['recount']['count_ease']))
        if i < len(counts) - 1: eases.append('hold')
    sep = cn['format']['thousands']; suffix = SL.glyphs(R.ST, ev.get('suffix', ''))
    expr = ('var n = Math.round(effect("Count")(1)); var s = n.toString().replace(/\\B(?=(\\d{3})+(?!\\d))/g, "%s"); s + "%s";'
            % (sep.replace('"', '\\"'), suffix.replace('"', '\\"')))
    first = counts[0]
    rd = readability(t0)
    nf = R.font(cn['size'], cn['weight'])
    _, ink_top, _, ink_bot = nf.getbbox(R.fmt_num(counts[-1]['to']) + suffix, anchor='ls')  # px from baseline
    fxl = [{'match': 'ADBE Slider Control', 'name': 'Count', 'p': {'1': K(*keys, e=eases)}},
           # text layer: effect points are on a comp-sized surface centred on the layer origin (+W/2, +H/2)
           {'match': 'ADBE Ramp', 'p': {'1': [R.W / 2, R.H / 2 + ink_top], '2': rgb(cn['gradient'][0]),
                                        '3': [R.W / 2, R.H / 2 + ink_bot], '4': rgb(cn['gradient'][1])}},
           {'match': 'ADBE Set Matte3', 'p': {'layer_self': 1}},
           gblur(K((first['t'], blur_ae(en['blur'])), (first['t'] + first['dur'], 0), (end, 0), (end2, blur_ae(ex['blur'])))),
           drop_shadow(max(rd.get('shadow', 0), cn['glow_shadow']['strength']))]
    if len(counts) > 1:
        mk = []; me = []
        # Python: one-sided smear of motion_blur*(1-p) px during each recount, 0 otherwise.
        # AE Directional Blur length is two-sided, so half of it.
        fr = 1.0 / R.FPS
        for c in counts[1:]:
            mk += [(c['t'] - fr, 0), (c['t'], cn['recount']['motion_blur'] / 2), (c['t'] + c['dur'], 0)]
            me += ['hold', 'linear']
            if c is not counts[-1]: me.append('linear')
        fxl.append({'match': 'ADBE Motion Blur', 'p': {'1': 90, '2': K(*mk, e=me)}})
    L = {'type': 'text', 'name': 'number', 'text': R.fmt_num(counts[-1]['to']) + suffix, 'font': ps(cn['weight']), 'size': cn['size'],
         'color': [1, 1, 1], 'justify': 'center', 'expr': expr,
         'anchor': ink_anchor(R.fmt_num(counts[-1]['to']) + suffix, R.font(cn['size'], cn['weight'])),
         'pos': [R.W / 2, ev['cy']], 'in_t': t0, 'out_t': end2,
         'scale': number_scale_keys(ev, first),
         'opacity': K((first['t'], 0), (first['t'] + first['dur'] / en['opacity_speed'], 100), (end, 100), (end2, 0)),
         'fx': fxl}
    out = [L]
    for cap in ev.get('captions', []):
        fake = {'enter': 'blur_words', 't0': cap['t0'], 'end': cap['end'], 'line2': cap['words'],
                'cy': ev['cy'] + cn['caption']['dy'] - R.comp('subtitle')['line2']['dy']}
        out += [l for l in subtitle_layers(fake) if l['name'] != 'scrim']
    WARN.append('Raqam gradienti Ramp + Set Matte bilan qilingan, oç qirra (rim) yöq.')
    return out


# ---------- badge / pill (precomp + fly-in on the precomp layer) ----------

def ink_anchor(txt, f, justify='center'):
    """Anchor point = centre of the glyph ink, in AE text-layer space (origin: baseline at the
    justification point). Same box the Python renderer centres, so placement matches exactly
    (sourceRectAtTime uses line metrics, not ink, and puts digits too high)."""
    l, t, r, b = f.getbbox(txt, anchor='ms' if justify == 'center' else 'ls')
    return [round((l + r) / 2, 2), round((t + b) / 2, 2)]

def text_w(txt, f):
    return f.getlength(txt)

def grad_rect(name, size, radius, fill_ref, grad, pos, Wc, Hc, inset):
    """Fill gradient as render.rounded (render.grad_colors: lighter top -> darker bottom).
    A stroke-less rect (inset by the stroke) with Ramp + Set Matte on itself, above the flat rect.
    Shape layer: effect points are on a comp-sized surface centred on the layer origin."""
    top, bot = R.grad_colors(R.C(fill_ref), grad)
    col = lambda v: [round(x / 255, 4) for x in v]
    w, h = size[0] - 2 * inset, size[1] - 2 * inset
    return {'type': 'rect', 'name': name + ' gradient', 'size': [w, h], 'radius': max(0, radius - inset), 'color': col(top),
            'pos': pos, 'fx': [{'match': 'ADBE Ramp', 'p': {'1': [Wc / 2, Hc / 2 - h / 2], '2': col(top),
                                                             '3': [Wc / 2, Hc / 2 + h / 2], '4': col(bot)}},
                               {'match': 'ADBE Set Matte3', 'p': {'layer_self': 1}}]}

def badge_precomp(ev):
    cb = R.comp('badge'); tl, lb = cb['tile'], cb['label']
    fill = rgb(cb['fill']); bc = R.C(cb['border']['color'])
    stroke = {'color': [bc[0] / 255, bc[1] / 255, bc[2] / 255], 'width': cb['border']['width'], 'opacity': round(bc[3] / 2.55)}
    num, label = ev['num'], SL.glyphs(R.ST, ev['label'])
    nsize = tl['num_size'] if len(num) < 3 else tl['num_size_long']
    nf = R.font(nsize, tl['num_weight']); lf = R.font(lb['size'], lb['weight'])
    tw = max(tl['size'], nf.getbbox(num)[2] - nf.getbbox(num)[0] + 56)
    lw = text_w(label, lf) + lb['size'] * lb['italic_shear']
    pw = lw + lb['pad_left'] + lb['pad_right']
    Wc = int(tw - lb['overlap'] + pw + 40); Hc = int(tl['size'] + 40)
    ox, oy = 20, 20
    py = oy + tl['size'] / 2
    lx = ox + tw - lb['overlap']
    layers = [
        {'type': 'rect', 'name': 'pill', 'size': [pw, lb['height']], 'radius': lb['radius'], 'color': fill, 'stroke': stroke, 'pos': [lx + pw / 2, py]},
        grad_rect('pill', [pw, lb['height']], lb['radius'], cb['fill'], cb['gradient_strength'], [lx + pw / 2, py], Wc, Hc, cb['border']['width'] / 2),
        {'type': 'rect', 'name': 'tile', 'size': [tw, tl['size']], 'radius': tl['radius'], 'color': fill, 'stroke': stroke, 'pos': [ox + tw / 2, py]},
        grad_rect('tile', [tw, tl['size']], tl['radius'], cb['fill'], cb['gradient_strength'], [ox + tw / 2, py], Wc, Hc, cb['border']['width'] / 2),
        {'type': 'text', 'name': 'num', 'text': num, 'font': ps(tl['num_weight']), 'size': nsize, 'color': rgb('text'), 'justify': 'center',
         'anchor': ink_anchor(num, nf), 'pos': [ox + tw / 2, py]},
        {'type': 'text', 'name': 'label', 'text': label, 'font': ps(lb['weight']), 'size': lb['size'], 'color': rgb('text'), 'justify': 'left',
         'italic': lb['italic_shear'] > 0,
         'anchor': [lf.getbbox(label, anchor='ls')[0], ink_anchor(label, lf, 'left')[1]],   # ink left edge, ink middle
         'pos': [lx + lb['pad_left'], py - 4]},
    ]
    return Wc, Hc, layers, cb['shadow']

def pill_precomp(ev):
    cp = R.comp('pill'); tx = cp['text']
    fill = rgb(cp['fill']); bc = R.C(cp['border']['color'])
    stroke = {'color': [bc[0] / 255, bc[1] / 255, bc[2] / 255], 'width': cp['border']['width'], 'opacity': round(bc[3] / 2.55)}
    label = SL.glyphs(R.ST, ev['label']); f = R.font(tx['size'], tx['weight'])
    ph = tx['size'] * cp['height_mul']; pw = text_w(label, f) + 2 * cp['pad_x']
    Wc, Hc = int(pw + 40), int(ph + 40)
    layers = [
        {'type': 'rect', 'name': 'pill', 'size': [pw, ph], 'radius': cp['radius'], 'color': fill, 'stroke': stroke, 'pos': [Wc / 2, Hc / 2]},
        grad_rect('pill', [pw, ph], cp['radius'], cp['fill'], cp['gradient_strength'], [Wc / 2, Hc / 2], Wc, Hc, cp['border']['width'] / 2),
        {'type': 'text', 'name': 'label', 'text': label, 'font': ps(tx['weight']), 'size': tx['size'], 'color': rgb('text'), 'justify': 'center',
         'anchor': ink_anchor(label, f), 'pos': [Wc / 2, Hc / 2]},
    ]
    return Wc, Hc, layers, cp['shadow']

def flyer_layers(ev):
    cb = R.comp('badge'); en, ex = cb['enter'], cb['exit']
    Wc, Hc, inner, sh = badge_precomp(ev) if ev['type'] == 'badge' else pill_precomp(ev)
    fr = en['from'][ev.get('from', 'right')]
    t0, end, end2 = ev['t0'], ev['end'], ev['end'] + ex['duration']
    cx, cy = ev.get('cx', R.W / 2), ev['cy']
    L = {'type': 'precomp', 'name': f"{ev['type']} {ev.get('num', '')} {ev['label']}".strip(), 'w': Wc, 'h': Hc, 'layers': inner,
         'in_t': t0, 'out_t': end2, 'motion_blur': True,
         'pos': K((t0, [cx + fr['dx'], cy + fr['dy']]), (t0 + en['duration'], [cx, cy]), e=[bez(en['ease'])]),
         'opacity': K((end, 100), (end2, 0)),
         'fx': [{'match': 'ADBE Drop Shadow', 'p': {'1': [0, 0, 0], '2': round(sh['strength'] * 255), '3': 180, '4': sh['offset_y'], '5': sh['radius'] * 2}}]}
    el = cb.get('enter_badge', {})
    if ev['type'] == 'badge' and el.get('type') == 'elastic':
        # C6 elastic entry from below (user 2026-12-05): spring curve baked per frame (position + scale)
        fr_t = 1.0 / R.FPS; pk, sk = [], []; tt = t0
        while tt <= t0 + el['duration'] + fr_t / 2:
            dy, sc, _ = R.elastic_state(ev, tt)
            pk.append((tt, [cx, round(cy + dy, 2)])); sk.append((tt, [round(sc * 100, 2)] * 2)); tt += fr_t
        L['pos'] = K(*pk); L['scale'] = K(*sk)
        L['opacity'] = K((t0, 0), (t0 + el['opacity_duration'], 100), (end, 100), (end2, 0))
        return [L]
    if fr['rot']:
        q = en['rotate_settle']
        L['rot'] = K((t0, fr['rot']), (t0 + q * 0.55, fr['rot'] * 0.45), (t0 + q * 0.78, en['overshoot_deg']), (t0 + q, 0),
                     e=['linear', bez('out'), bez('out')])
    return [L]


# ---------- hook card ----------

def hook_card_layers(ev):
    """Plate (border rect + fill rect + gradient overlay) and one text layer per line with a Ramp
    (text gradient) in a precomp; the precomp layer fades in from 0 while rising, then levitates,
    and is cut with the shot at ev['end'] (no exit animation). Same geometry as render.hook_card_layout."""
    ch = R.comp('hook_card'); tx, pl, en, fl = ch['text'], ch['plate'], ch['enter'], ch['float']
    f, lines, pw, ph, bases = R.hook_card_layout(ev)
    bw = pl['border']['width']; m = 40
    Wc, Hc = pw + 2 * m, ph + 2 * m
    cx0, cy0 = Wc / 2, Hc / 2
    inner = [
        {'type': 'rect', 'name': 'border', 'size': [pw, ph], 'radius': pl['radius'], 'color': rgb(pl['border']['color']), 'pos': [cx0, cy0],
         'opacity': round(pl['opacity'] * 100, 2)},
        dict(grad_rect('plate', [pw, ph], pl['radius'], pl['fill'], pl['gradient_strength'], [cx0, cy0], Wc, Hc, bw),
             opacity=round(pl['opacity'] * 100, 2)),
    ]
    sh = tx['shadow']
    for line, by in zip(lines, bases):
        _, it, _, ib = f.getbbox(line, anchor='ms')
        base_y = m + by
        inner.append({'type': 'text', 'name': line, 'text': line, 'font': ps(tx['weight']), 'size': f.size, 'color': [1, 1, 1],
                      'justify': 'center', 'pos': [cx0, base_y],
                      'fx': [{'match': 'ADBE Ramp', 'p': {'1': [Wc / 2, Hc / 2 + it], '2': rgb(tx['gradient'][0]),
                                                          '3': [Wc / 2, Hc / 2 + ib], '4': rgb(tx['gradient'][1])}},
                             {'match': 'ADBE Set Matte3', 'p': {'layer_self': 1}},
                             {'match': 'ADBE Drop Shadow', 'p': {'1': [0, 0, 0], '2': round(sh['strength'] * 255), '3': 180,
                                                                 '4': sh['offset_y'], '5': sh['radius'] * 2}}]})
    t0, end = ev['t0'], ev['end']
    cx, cy = R.W / 2, ev['cy']
    # position: rise (ease) then levitation, sampled every half period of the float with ease in-out
    keys, eases = [(t0, [cx, cy + en['dy']]), (t0 + en['duration'], [cx, cy])], [bez(en['ease'])]
    t, sgn = t0 + en['duration'], 1
    while t < end:
        t2 = min(end, t + fl['period'] / 2)
        keys.append((t2, [cx, cy - sgn * fl['amp'] * (1 if t2 - t >= fl['period'] / 2 - 1e-6 else (t2 - t) / (fl['period'] / 2))]))
        eases.append(bez('in_out')); t, sgn = t2, -sgn
    cs = ch['shadow']
    return [{'type': 'precomp', 'name': 'hook ' + ' '.join(lines), 'w': Wc, 'h': Hc, 'layers': inner,
             'in_t': t0, 'out_t': end, 'pos': K(*keys, e=eases),
             'opacity': K((t0, 0), (t0 + en['opacity_duration'], 100)),
             'fx': [{'match': 'ADBE Drop Shadow', 'p': {'1': [0, 0, 0], '2': round(cs['strength'] * 255), '3': 180,
                                                        '4': cs['offset_y'], '5': cs['radius'] * 2}}]}]


# ---------- transitions ----------

def diag_strip(c, hw):
    """Polygon (comp px) of the strip |p - c| < hw, p = ((W-1-x) + (H-1-y)) / (W+H-2): 0 at the bottom-right."""
    S = R.W + R.H - 2; M = 400
    a, b = S * (1 - c - hw), S * (1 - c + hw)          # x + y = a (top-left edge) .. x + y = b (bottom-right edge)
    pts = [[-M, a + M], [a + M, -M], [b + M, -M], [-M, b + M]]
    return [[round(x, 1), round(y, 1)] for x, y in pts]

def seam_wipes(layers):
    """mosaic_cut: the seam (band centre) separates the old shot (ahead, top-left) from the new one (behind,
    bottom-right). The source is one pre-cut video, so the other side of the seam is a short time-shifted
    copy of the neighbouring shot: before the cut, a copy of the new shot (playing from the cut onward) over
    the old one; after the cut, a copy of the old shot (ending at the cut) over the new one. Linear Wipe
    with feather 0 cuts each copy along the seam. Audio is untouched."""
    TR = R.ST['transitions']; rf = TR['ref_fps']
    S = R.W + R.H - 2
    def wipe(L, s, ft, frames, keep_behind):
        sw, sh = L['_src_size']; (ax, ay), (px, py) = L['anchor'], L['pos']
        sc = abs(L['scale'][1]) / 100; flip = L['scale'][0] < 0
        lo, hi = (-sw, sh) if flip else (0, sw + sh)
        keys = []
        for d in frames:
            v = (S * (1 - R.mosaic_seam(s, d)) - px - py) / sc + ((-ax + ay) if flip else (ax + ay))
            f = min(max((v - lo) / (hi - lo), 0), 1)          # share of the layer ahead of the seam (top-left)
            keys.append((ft(d), round(100 * (f if keep_behind else 1 - f), 3)))
        ang = (225 if flip else 135) if keep_behind else (45 if flip else 315)
        return {'match': 'ADBE Linear Wipe', 'p': {'1': K(*keys, e=['hold'] * (len(keys) - 1)), '2': ang, '3': 0}}
    for tr in R.TL['transitions']:
        if tr['type'] != 'mosaic_cut': continue
        s = TR['mosaic_cut']; tc = tr['t']; ft = lambda d: tc + d / rf
        t0, t1 = ft(-s['pre_frames']), ft(s['post_frames'] + 1)
        shots = [L for L in layers if L['type'] == 'footage' and L.get('video') is not False and L['name'].startswith('shot ')]
        new_l = next((L for L in shots if abs(L['in_t'] - tc) < 1e-3), None)
        old_l = next((L for L in shots if abs(L['out_t'] - tc) < 1e-3), None)
        if not new_l or not old_l:
            WARN.append(f'mosaic_cut {tc}: kesiş joyida kadr topilmadi'); continue
        pre = dict(new_l, name=new_l['name'] + ' (ötiş)', in_t=t0, out_t=tc, start=new_l['start'] - (tc - t0),
                   fx=[wipe(new_l, s, ft, range(-s['pre_frames'], 1), True)] + list(new_l.get('fx', [])))
        post = dict(old_l, name=old_l['name'] + ' (ötiş)', in_t=tc, out_t=t1, start=old_l['start'] + (t1 - tc),
                    fx=[wipe(old_l, s, ft, range(0, s['post_frames'] + 2), False)] + list(old_l.get('fx', [])))
        layers.insert(layers.index(old_l) + 1, pre)
        layers.insert(layers.index(new_l) + 1, post)

def transition_layers(tr):
    TR = R.ST['transitions']; s = TR[tr['type']]; rf = TR['ref_fps']; tc = tr['t']
    ft = lambda d: tc + d / rf
    white = rgb('flash'); out = []
    if tr['type'] == 'flash':
        post = s['post_white']
        keys = [(ft(-s['pre_frames'] - 1), 0)]
        for d in range(-s['pre_frames'], 0):
            keys.append((ft(d), round(100 * ((d + s['pre_frames'] + 1) / (s['pre_frames'] + 1)) ** s['pre_power'], 2)))
        keys.append((ft(0), 100))
        for i, a in enumerate(post): keys.append((ft(s['hold_frames'] + i), a * 100))
        keys.append((ft(s['hold_frames'] + len(post)), 0))
        lk = [(ft(s['hold_frames'] - 1), 0)] + [(ft(s['hold_frames'] + i), s['post_leak'] * a / post[0] * 100) for i, a in enumerate(post)] \
             + [(ft(s['hold_frames'] + len(post)), 0)]
        out.append({'type': 'solid', 'name': 'flash leak', 'color': rgb('leak'), 'in_t': lk[0][0], 'out_t': lk[-1][0] + 0.01,
                    'opacity': K(*lk, e=['hold'] * (len(lk) - 1)),
                    'fx': [{'match': 'ADBE Linear Wipe', 'p': {'1': 35, '2': 225, '3': 900}}]})
        out.append({'type': 'solid', 'name': 'flash', 'color': white, 'in_t': keys[0][0], 'out_t': keys[-1][0] + 0.01,
                    'opacity': K(*keys, e=['hold'] * (len(keys) - 1))})
    elif tr['type'] == 'pixel':
        post = s['post']; k = s['tint_strength']; pre = s['pre_frames']
        tint, wht, pix = [(ft(-pre - 1), 0)], [(ft(-pre - 1), 0)], [(ft(-pre - 1), 0)]
        for d in range(-pre, 0):
            a = (d + pre + 1) / (pre + 1)
            tint.append((ft(d), k * a * 100)); wht.append((ft(d), a * a * s['pre_white'] * 100))
            pix.append((ft(d), 100 if d >= s['pre_pixel_from'] else 0))
        tint.append((ft(0), 0)); wht.append((ft(0), 100)); pix.append((ft(0), 0))
        for i, a in enumerate(post):
            d = s['hold_frames'] + i
            tint.append((ft(d), k * a * 100)); wht.append((ft(d), a * a * s['post_white'] * 100))
            pix.append((ft(d), 100 if i < s['post_pixel_frames'] else 0))
        endk = ft(s['hold_frames'] + len(post))
        for arr in (tint, wht, pix): arr.append((endk, 0))
        hold = lambda arr: K(*arr, e=['hold'] * (len(arr) - 1))
        b = s['block']
        out.append({'type': 'adjust', 'name': 'pixel mosaic', 'in_t': pix[0][0], 'out_t': endk + 0.01, 'opacity': hold(pix),
                    'fx': [{'match': 'ADBE Mosaic', 'p': {'1': R.W // b, '2': R.H // b, '3': 1}}]})
        out.append({'type': 'solid', 'name': 'pixel tint', 'color': [1, 1, 1], 'in_t': tint[0][0], 'out_t': endk + 0.01, 'opacity': hold(tint),
                    'fx': [{'match': 'ADBE Ramp', 'p': {'1': [R.W / 2, 0], '2': rgb('pixel_tint_top'), '3': [R.W / 2, R.H], '4': rgb('pixel_tint_bottom')}}]})
        out.append({'type': 'solid', 'name': 'pixel white', 'color': white, 'in_t': wht[0][0], 'out_t': endk + 0.01, 'opacity': hold(wht)})
    elif tr['type'] == 'mosaic_cut':
        # Band of nested adjustment layers (Mosaic), each limited by a 45-degree strip mask that moves per frame
        # (hold keys). Outer strips: small blocks, partly see-through; inner: big blocks.
        n = s['pre_frames'] + s['post_frames']; nl = len(s['blocks'])
        frames = range(-s['pre_frames'], s['post_frames'] + 1)
        for i, (b, op) in enumerate(zip(s['blocks'], s['opacity'])):
            hw = s['half_width'] * (1 - i / nl)
            keys = [(ft(d), diag_strip(R.mosaic_seam(s, d), hw)) for d in frames]
            out.append({'type': 'adjust', 'name': f'mosaic cut {b}px', 'in_t': ft(-s['pre_frames']), 'out_t': ft(s['post_frames'] + 1),
                        'opacity': round(op * 100, 2),
                        'mask': {'poly': K(*keys, e=['hold'] * (len(keys) - 1)), 'feather': 0},
                        'fx': [{'match': 'ADBE Mosaic', 'p': {'1': max(1, R.W // b), '2': max(1, R.H // b), '3': 1}}]})
        # white wash only inside the band (its outer strip), rising to near white at the cut, then reversing
        wk = s['white']['keys']
        keys = [(ft(d), diag_strip(R.mosaic_seam(s, d), s['half_width'])) for d in frames]
        out.append({'type': 'solid', 'name': 'mosaic cut white', 'color': rgb(s['white']['color']),
                    'in_t': ft(wk[0][0]), 'out_t': ft(wk[-1][0]) + 0.001,
                    'opacity': K(*[(ft(d), round(a * 100, 2)) for d, a in wk]),
                    'mask': {'poly': K(*keys, e=['hold'] * (len(keys) - 1)), 'feather': 0}})
        # main-colour cubes: whole cells, only while the mosaic fills the screen
        full = [d for d in frames if R.mosaic_full(s, d)]
        if full:
            cu = s['cubes']
            out.append({'type': 'solid', 'name': 'mosaic cut cubes', 'color': rgb(cu['color']),
                        'in_t': ft(full[0]), 'out_t': ft(full[-1] + 1),
                        'mask': {'rects': [[round(v, 1) for v in r_] for r_ in R.mosaic_cubes(s)], 'feather': 0}})
    elif tr['type'] == 'diag':
        # Two Linear Wipes on one solid, feather 0 (sharp): 135 deg hides the part ahead of the leading edge
        # (from the top-left), 315 deg hides the part behind the trailing edge (from the bottom-right).
        lead, tail = [], []
        for d in range(-s['pre_frames'] - 1, s['hold_frames'] + s['post_frames'] + 1):
            e1, e2 = R.diag_edges(s, d)
            lead.append((ft(d), round(100 * (1 - min(e1, 1)), 3))); tail.append((ft(d), round(100 * min(e2, 1), 3)))
        hold = lambda arr: K(*arr, e=['hold'] * (len(arr) - 1))
        out.append({'type': 'solid', 'name': 'diagonal cut', 'color': rgb(s['color']), 'in_t': lead[1][0], 'out_t': lead[-1][0],
                    'fx': [{'match': 'ADBE Linear Wipe', 'p': {'1': hold(lead), '2': 135, '3': 0}},
                           {'match': 'ADBE Linear Wipe', 'p': {'1': hold(tail), '2': 315, '3': 0}}]})
    else:
        WARN.append(f"Ötiş turi AE eksportçisida yöq: {tr['type']}")
    return out


# ---------- footage ----------

def footage_layers(src_sizes):
    out = []
    clips = R.TL['clips']
    # output-time ranges of clips
    starts, acc = [], 0.0
    for c in clips:
        starts.append(acc); acc += c['out'] - c['in']
    total = acc
    shots = R.TL['shots']
    for ci, c in enumerate(clips):
        cs, ce = starts[ci], starts[ci] + c['out'] - c['in']
        sw, sh = src_sizes[c['source']]
        hflip = R.TL['sources'][c['source']].get('hflip', False)
        # audio
        out.append({'type': 'footage', 'name': f'audio {ci + 1}', 'source': c['source'], 'start': cs - c['in'], 'in_t': cs, 'out_t': ce, 'video': False})
        for si, s in enumerate(shots):
            a = max(s['t'], cs); b = min(shots[si + 1]['t'] if si + 1 < len(shots) else total, ce)
            if b <= a: continue
            cr = s.get('crop', {})
            base = {'type': 'footage', 'source': c['source'], 'start': cs - c['in'], 'in_t': a, 'out_t': b, 'audio': False,
                    '_src_size': (sw, sh)}
            if cr.get('mode') == 'wide_blur':
                wb = R.ST['footage']['wide_blur_bg']
                sc = R.H / sh * 100
                out.append(dict(base, name=f'shot {si + 1} bg', anchor=[sw / 2, sh / 2], pos=[R.W / 2, R.H / 2],
                                scale=[-sc if hflip else sc, sc],
                                fx=[gblur(wb['blur'] * 6, repeat_edge=True)]))   # full-frame background: edges repeated on purpose
                out.append({'type': 'solid', 'name': f'shot {si + 1} dim', 'color': [0, 0, 0], 'in_t': a, 'out_t': b,
                            'opacity': round((1 - wb['dim']) * 100, 2)})
                sc = R.W / sw * 100
                out.append(dict(base, name=f'shot {si + 1}', anchor=[sw / 2, sh / 2], pos=[R.W / 2, cr.get('fgy', 900)],
                                scale=[-sc if hflip else sc, sc]))
                continue
            z = cr.get('zoom', 1.0)
            ch = sh / z; cw = ch * R.W / R.H
            if cw > sw: cw = sw / z; ch = cw * R.H / R.W
            cx = cr.get('cx', sw / 2); fy = cr.get('fy', 0.40 * ch)
            top = min(max(fy - 0.40 * ch, 0), sh - ch); left = min(max(cx - cw / 2, 0), sw - cw)
            acx, acy = left + cw / 2, top + ch / 2
            if hflip: acx = sw - acx      # crop was chosen in the flipped picture
            sc = R.W / cw * 100
            out.append(dict(base, name=f"shot {si + 1}{' ' + s['label'] if s.get('label') else ''}", anchor=[acx, acy],
                            pos=[R.W / 2, R.H / 2], scale=[-sc if hflip else sc, sc]))
    g = R.ST['footage']['grade']
    out.append({'type': 'adjust', 'name': 'grade', 'in_t': 0, 'out_t': total,
                'fx': [{'match': 'ADBE Brightness & Contrast 2', 'p': {'1': round(g['brightness'] * 100, 2), '2': round((g['contrast'] - 1) * 100, 2)}},
                       {'match': 'ADBE Vibrance', 'p': {'2': round((g['saturation'] - 1) * 100, 2)}},
                       {'match': 'ADBE Sharpen', 'p': {'1': round(g['sharpen'] * 20)}}]})
    WARN.append('Rang korreksiyasi (grade) taxminiy: Brightness & Contrast + Vibrance + Sharpen.')
    return out, total


def main(timeline_path, out_path, overrides):
    R.setup(timeline_path)
    WARN.extend('Qoida: ' + r for r in R.RULES if r.startswith(('XATO', 'ESLATMA')))
    sources = {k: SL.source_path(R.TL, k) for k in R.TL['sources']}
    sizes = {k: R.probe_size(p) if os.path.exists(p) else (R.W, R.H) for k, p in sources.items()}
    sources.update(overrides)
    layers, total = footage_layers(sizes)
    for ev in R.TL['events']:
        layers += {'subtitle': subtitle_layers, 'number': number_layers, 'badge': flyer_layers, 'pill': flyer_layers,
                   'hook_card': hook_card_layers}[ev['type']](ev)
    seam_wipes(layers)
    for tr in R.TL['transitions']:
        layers += transition_layers(tr)
    WARN.append(f"Şrift örnatilgan bölişi kerak: {R.ST['fonts']['display']['fallback_family']} ({', '.join(R.ST['fonts']['display']['postscript'].values())}).")
    for L in layers: L.pop('_src_size', None)
    D = {'title': R.TL.get('title', 'Reels'), 'w': R.W, 'h': R.H, 'fps': R.FPS, 'duration': round(total, 4),
         'sources': sources, 'layers': layers, 'warnings': sorted(set(WARN)),
         # for emulate.py (Linux preview of this same data); AE itself uses the installed fonts
         'fonts': {ps_: {'file': SL.font_file(R.ST), 'weight': w} for w, ps_ in R.ST['fonts']['display'].get('postscript', {}).items()}}
    runtime = open(os.path.join(HERE, 'runtime.jsx'), encoding='utf-8').read()
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('// Generated by reels-editor/exporters/after_effects/build_jsx.py. Do not edit by hand:\n')
        f.write('// change style.json / timeline.json and build again.\n')
        f.write('var D = ' + json.dumps(D, ensure_ascii=True, indent=0) + ';\n\n')
        f.write(runtime)
    print(f'{out_path}: {len(layers)} layers, {total:.2f}s')


if __name__ == '__main__':
    args = sys.argv[1:]
    ov = {}
    if '--source' in args:
        i = args.index('--source')
        for a in args[i + 1:]:
            k, v = a.split('=', 1); ov[k] = v
        args = args[:i]
    main(args[0], args[1], ov)
