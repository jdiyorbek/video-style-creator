"""Sinov: xom1 ga full screen motion (vaziyat/obyekt-markazda, ref01 asosida, Mars ranglarida).
build_jsx bilan oddiy .jsx yasaydi, keyin D ga motion precomp'ini qöşadi."""
import json, subprocess, sys, os
from PIL import ImageFont

REPO = '/home/user/video-style-creator'
EXP = REPO + '/.claude/skills/reels-editor/exporters'
sys.path.insert(0, EXP + '/after_effects'); sys.path.insert(0, EXP + '/python'); sys.path.insert(0, EXP)
T0, T1 = 18.42, 23.12
ET = 0.5   # enter_total: butun gap 0.5 s da çiqadi (foydalanuvçi, 2026-12-05)
def pace(t0, n): return [round(t0 + ET * i / max(1, n - 1), 3) for i in range(n)]
tA = pace(18.42, 4); tB = pace(20.74, 4)
W, H = 1080, 1920

# 1) timeline: shu oraliqdagi subtitrlar olib taşlanadi (1.9: motion payti subtitr yöq)
tl = json.load(open(REPO + '/sinovlar/xom1/timeline.json'))
tl['events'] = [e for e in tl['events'] if not (e['type'] == 'subtitle' and T0 - 0.01 <= e['t0'] < T1)]
tl['notes'] = tl['notes'] + ['Sinov: %.2f–%.2f s full screen motion (vaziyat/obyekt-markazda, ref01), subtitr örniga.' % (T0, T1)]
tlp = REPO + '/sinovlar/xom1/timeline_motion.json'
json.dump(tl, open(tlp, 'w'), ensure_ascii=False, indent=1)
out = sys.argv[1]
subprocess.run([sys.executable, EXP + '/after_effects/build_jsx.py', tlp, out], check=True, cwd=EXP)

import build_jsx as B
R = B.R
R.setup(tlp)
rgb, K, bez, ps, gblur = B.rgb, B.K, B.bez, B.ps, B.gblur
s = open(out, encoding='utf-8').read()
i = s.index('var D = ') + len('var D = ')
D, end = json.JSONDecoder().raw_decode(s[i:])
fontfile = D['fonts']['Manrope-Bold']['file']

def font(weight, size):
    f = ImageFont.truetype(fontfile, size); f.set_variation_by_name(weight); return f

def fit(text, weight, size, maxw):
    while font(weight, size).getlength(text) > maxw and size > 40: size -= 2
    return size

OUT_E = bez('out'); EXPO = bez('out_expo'); INOUT = bez('in_out')
white = [1, 1, 1]

def word_layers(words, weight, size, base_y, color, final_op=100, grad=None):
    """Söz-söz: har söz blurdan aniq, pastdan 24 px kötarilib çiqadi (ref01)."""
    f = font(weight, size); sp = f.getlength(' ')
    text = ' '.join(w for w, _ in words); x = W / 2 - f.getlength(text) / 2
    Ls = []
    for w, t in words:
        ww = f.getlength(w)
        L = {'type': 'text', 'name': 'söz ' + w, 'text': w, 'font': ps(weight), 'size': size, 'color': color,
             'justify': 'left', 'in_t': T0, 'out_t': T1,
             'pos': K((t, [x, base_y + 24]), (t + 0.35, [x, base_y]), e=[OUT_E]),
             'opacity': K((t, 0), (t + 0.2, final_op)),
             'fx': [gblur(K((t, 24), (t + 0.3, 0)))]}
        if grad:
            _, it, _, ib = f.getbbox(w, anchor='ls')
            L['fx'] = [{'match': 'ADBE Ramp', 'p': {'1': [W / 2, H / 2 + it], '2': rgb(grad[0]), '3': [W / 2, H / 2 + ib], '4': rgb(grad[1])}},
                       {'match': 'ADBE Set Matte3', 'p': {'layer_self': 1}}] + L['fx']
        Ls.append(L); x += ww + sp
    return Ls

def key_word(word, t, base_y, maxw):
    """Kalit söz: katta, gradient, kiçikdan kattalaşib çiqadi."""
    size = fit(word, 'ExtraBold', 150, maxw); f = font('ExtraBold', size)
    tw = f.getlength(word); _, it, _, ib = f.getbbox(word, anchor='ls')
    return {'type': 'text', 'name': 'kalit ' + word, 'text': word, 'font': ps('ExtraBold'), 'size': size, 'color': white,
            'justify': 'left', 'in_t': T0, 'out_t': T1,
            'anchor': [tw / 2, (it + ib) / 2], 'pos': [W / 2, base_y + (it + ib) / 2],
            'scale': K((t, [55, 55]), (t + 0.45, [100, 100]), e=[EXPO]),
            'opacity': K((t, 0), (t + 0.15, 100)),
            'fx': [{'match': 'ADBE Ramp', 'p': {'1': [W / 2, H / 2 + it], '2': rgb('number_top'), '3': [W / 2, H / 2 + ib], '4': rgb('number_bottom')}},
                   {'match': 'ADBE Set Matte3', 'p': {'layer_self': 1}},
                   gblur(K((t, 30), (t + 0.3, 0)))]}, size, it

# --- bank ikonkasi (600x600 precomp) ---
def bank_icon():
    c = 300; L = []
    L.append({'type': 'solid', 'name': 'tom', 'color': white, 'w': 600, 'h': 600,
              'mask': {'poly': {'k': [[0, [[60, 235], [300, 85], [540, 235]]]]}, 'feather': 0}})
    L.append({'type': 'rect', 'name': 'tanga', 'size': [74, 74], 'radius': 37, 'color': rgb('primary'), 'pos': [c, 182]})
    L.append({'type': 'rect', 'name': 'balka', 'size': [470, 30], 'radius': 8, 'color': white, 'pos': [c, 262]})
    for dx in (-165, -55, 55, 165):
        L.append({'type': 'rect', 'name': 'ustun', 'size': [56, 186], 'radius': 10, 'color': white, 'pos': [c + dx, 380]})
    L.append({'type': 'rect', 'name': 'asos', 'size': [490, 34], 'radius': 8, 'color': white, 'pos': [c, 494]})
    L.append({'type': 'rect', 'name': 'zina', 'size': [540, 28], 'radius': 8, 'color': white, 'pos': [c, 536]})
    return L

CY = 930; RAD = 330
L = []
# fon
L.append({'type': 'solid', 'name': 'fon', 'color': rgb('plate')})
L.append({'type': 'rect', 'name': 'fon nuri', 'size': [1100, 1100], 'radius': 550, 'color': rgb('primary'), 'pos': [W / 2, CY],
          'opacity': 22, 'fx': [gblur(400)]})
# watermark: katta xira "%"
fw = font('ExtraBold', 1200); _, it, _, ib = fw.getbbox('%', anchor='ls')
L.append({'type': 'text', 'name': 'watermark %', 'text': '%', 'font': ps('ExtraBold'), 'size': 1200, 'color': rgb('primary'),
          'justify': 'center', 'anchor': [0, (it + ib) / 2], 'pos': [W / 2, CY],
          'scale': K((T0, [100, 100]), (T1, [108, 108])), 'opacity': 7})
# nuqtali doira: nuqtalar ketma-ket çiqadi (çizilgandek)
N = 48; dots = []
import math
for k in range(N):
    a = -math.pi / 2 + 2 * math.pi * k / N; t = T0 + 0.5 + 0.7 * k / N
    dots.append({'type': 'rect', 'name': 'nuqta', 'size': [13, 13], 'radius': 6.5, 'color': rgb('primary'),
                 'pos': [W / 2 + RAD * math.cos(a), CY + RAD * math.sin(a)], 'opacity': K((t, 0), (t + 0.08, 100))})
L.append({'type': 'precomp', 'name': 'nuqtali doira', 'w': W, 'h': H, 'layers': dots, 'anchor': [W / 2, CY], 'pos': [W / 2, CY],
          'rot': K((T0, 0), (T1, 25))})
# bank: pastki çapdan aylanib uçib keladi, soya bilan töxtaydi, keyin sekin suzadi
ta = T0 + 0.05
L.append({'type': 'precomp', 'name': 'bank ikonka', 'w': 600, 'h': 600, 'layers': bank_icon(), 'anchor': [300, 310],
          'pos': K((ta, [180, 1650]), (ta + 0.5, [W / 2, CY]), (T1, [W / 2, CY - 18]), e=[OUT_E, 'linear']),
          'rot': K((ta, -28), (ta + 0.5, 0)), 'scale': K((ta, [60, 60]), (ta + 0.5, [100, 100]), (T1, [104, 104]), e=[OUT_E, 'linear']),
          'motion_blur': True,
          'fx': [{'match': 'ADBE Drop Shadow', 'p': {'1': [0, 0, 0], '2': 150, '3': 180, '4': 28, '5': 70}}]})
# matn: tepada kiçik + katta kalit söz, pastda kiçik + katta
SMALL = 56; MAXW = W - 2 * 150
kw, ksize, kit = key_word('TO‘LOVLARSIZ', tA[3], CY - RAD - 70, MAXW)
top_small_y = CY - RAD - 70 + kit - 34
L += word_layers([('Hech', tA[0]), ('qanday', tA[1]), ('abonent', tA[2])], 'Medium', SMALL, top_small_y, white, 80)
L.append(kw)
bot_small_y = CY + RAD + 100
L += word_layers([('bank', tB[0]), ('xizmatlaridan', tB[1])], 'Medium', SMALL, bot_small_y, white, 80)
bsize = fit('foydalansa bo‘ladi', 'Bold', 100, MAXW)
L += word_layers([('foydalansa', tB[2]), ('bo‘ladi', tB[3])], 'Bold', bsize, bot_small_y + int(bsize * 1.15), white)

motion = {'type': 'precomp', 'name': 'Full screen motion: obyekt-markazda', 'w': W, 'h': H, 'layers': L,
          'in_t': T0, 'out_t': T1,
          'opacity': K((T0, 0), (T0 + 0.1, 100)),
          'scale': K((T0, [112, 112]), (T0 + 0.4, [100, 100]), (T1 - 0.3, [100, 100]), (T1, [135, 135]), e=[EXPO, 'linear', bez('in_out')]),
          'fx': [gblur(K((T0, 30), (T0 + 0.25, 0), (T1 - 0.3, 0), (T1, 40)))]}
D['layers'].append(motion)
s2 = s[:i] + json.dumps(D, ensure_ascii=True, indent=0) + s[i + end:]
open(out, 'w', encoding='utf-8').write(s2)
print('ok', out)
