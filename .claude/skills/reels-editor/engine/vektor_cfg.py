import json, sys

SRC = '/mnt/user-data/uploads/47ceb972-bfd9-49b3-afc0-20b3c13d00a5/Kesilmagan.mp4'
AUD = '/tmp/claude-0/-home-user-video-style-creator/87e79b6a-c488-5327-9935-4ea87ff2ee5d/scratchpad/v2/audio_cut.m4a'

L = dict(cx=520, fy=430)
R = dict(cx=1440, fy=480, shadow=0.55)

def shot(t0, who, zoom=1.0, **kw):
    d = dict(t0=t0, zoom=zoom, **kw)
    if who == 'L': d.update(L)
    elif who == 'R': d.update(R)
    return d

shots = [
    shot(0.0, 'R'),
    shot(7.75, 'L'),
    shot(17.40, 'L', 1.18),
    shot(24.15, 'L'),
    shot(29.62, 'R', 1.18),
    shot(34.82, 'R'),
    shot(42.88, 'R', 1.18),
    shot(48.06, 'R'),
    shot(51.02, 'L', 1.18),
    shot(53.22, 'R', 1.18),
    shot(54.70, 'L', 1.18),
    shot(56.32, 'W', wide=True, shadow=0.0),
]
transitions = [
    dict(kind='pixel', t=7.75),
    dict(kind='flash', t=17.40),
    dict(kind='flash', t=24.15),
    dict(kind='pixel', t=29.62),
    dict(kind='flash', t=34.82),
    dict(kind='flash', t=42.88),
    dict(kind='pixel', t=48.06),
    dict(kind='flash', t=51.02),
    dict(kind='flash', t=53.22),
    dict(kind='flash', t=54.70),
    dict(kind='pixel', t=56.32),
]

def who_at(t):
    s = [x for x in shots if x['t0'] <= t + 1e-6][-1]
    return 'W' if s.get('wide') else ('R' if s['cx'] > 960 else 'L')

def lines(mode, t0, end, l1, l2=()):
    w = who_at(t0)
    cy = {'L': 1340, 'R': 1290, 'W': 1390}[w]
    return dict(type='lines', mode=mode, t0=t0, end=end, l1=list(l1), l2=list(l2), cy=cy)

def badge(t0, end, num, label, frm='right', cy=None):
    return dict(type='badge', kind='badge', t0=t0, end=end, num=num, label=label, cy=cy or (1320 if who_at(t0) == 'L' else 1270), **{'from': frm})

def pill(t0, end, label, cy, frm='bottom'):
    return dict(type='pill', kind='pill', t0=t0, end=end, label=label, cy=cy, **{'from': frm})

events = [
    # hook
    lines('type', 1.80, 4.20, [('Biz', 1.80), ('Vektor', 2.04), ('AI', 2.40)], [('ekotizimini', 2.74), ('qurmoqdamiz', 3.58)]),
    lines('blur', 4.30, 7.55, [('Vektor', 4.30), ('AI', 4.60)], [('karyera', 5.10), ('rivojlantirish', 6.06), ('platformasi', 6.96)]),
    # muammolar
    lines('type', 7.78, 11.10, [('Hozir', 7.78), ('IT', 8.54), ('davrida', 8.84)], [('karyera', 9.34), ('muammolari', 10.06), ('ko‘p', 10.46)]),
    badge(11.48, 13.10, '1', 'Soha tanlash'),
    lines('blur', 14.34, 17.25, [('Bozor', 14.60), ('talablarini', 15.04)], [('bilish', 16.24), ('kerak', 16.52)]),
    pill(18.06, 20.35, 'Ishga joylashish', 1290),
    pill(19.06, 20.35, 'Ishga tayyorlanish', 1440),
    lines('type', 21.82, 24.05, [('Bir', 21.82), ('joyda', 22.16), ('qolmaslik', 22.40)], [('uchun', 23.08), ('road', 23.30), ('map', 23.46), ('kerak', 23.62)]),
    lines('type', 25.04, 27.70, [('Kompaniyalarga', 25.04)], [('mos', 26.56), ('ishchini', 26.72), ('topish', 27.18), ('kerak', 27.48)]),
    lines('blur', 27.78, 29.50, [('Va', 27.78), ('rivojlantirish', 28.62)], [('kerak', 29.20)]),
    # segmentlar
    lines('type', 31.90, 32.80, [('Ikki', 31.90), ('qism', 32.16)]),
    pill(32.88, 34.65, 'B2C', 1270),
    pill(33.48, 34.65, 'B2B', 1410),
    badge(35.20, 36.00, 'B2C', 'Siz uchun', frm='bottomleft'),
    lines('blur', 36.06, 38.30, [('Xodim,', 36.56), ('bitiruvchi', 37.28)], [('yoki', 37.82), ('talaba', 38.10)]),
    lines('type', 38.38, 40.62, [('O‘zingizga', 38.38), ('mos', 39.02)], [('qadamdan', 39.24), ('boshlab', 39.84)]),
    lines('blur', 40.70, 42.80, [('Karyerangizda', 40.90)], [('rivojlanasiz', 41.86)]),
    badge(43.40, 44.20, 'B2B', 'Kompaniyalar uchun', frm='right'),
    lines('blur', 44.28, 46.35, [('Mos', 45.48), ('xodimni', 45.64)], [('topadi', 45.94)]),
    lines('type', 46.42, 47.98, [('Test', 46.42), ('qiladi', 46.76)], [('va', 47.18), ('rivojlantiradi', 47.32)]),
    # CTA
    lines('type', 48.54, 50.25, [('Ish', 49.22), ('kerakmi?', 49.55)]),
    pill(50.36, 50.95, 'Vektor AI', 1290, 'right'),
    lines('type', 51.76, 52.55, [('O‘rganish', 51.76), ('kerakmi?', 52.22)]),
    pill(52.64, 53.15, 'Vektor AI', 1340, 'right'),
    lines('type', 53.24, 53.95, [('Xodim', 53.24), ('kerakmi?', 53.64)]),
    pill(54.02, 54.65, 'Vektor AI', 1290, 'right'),
    lines('type', 54.72, 55.55, [('O‘sish', 54.72), ('kerakmi?', 55.14)]),
    pill(55.62, 56.25, 'Vektor AI', 1340, 'right'),
    lines('type', 56.40, 57.40, [('Biz', 56.40), ('boshladik!', 56.66)]),
]

cfg = dict(src=SRC, audio=AUD, hflip=True, fps=30, ranges=[[0.0, 57.45]], shots=shots, events=events, transitions=transitions)
json.dump(cfg, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
