import json, sys

SRC = '/mnt/user-data/uploads/c713c42e-39e5-48d3-afc5-4c3f765b524d/Reels 5.mp4'

# shot types: M = man (dark polo), C = woman close (cream jacket), W = woman wide (table below)
CY = {'M': 1250, 'C': 1150, 'W': 1490}
SH = {'M': 0.0, 'C': 0.5, 'W': 0.45}
SCRIM = {'M': 0.0, 'C': 0.38, 'W': 0.0}
WIDE = dict(zoom=1.15, cx=640, fy=918)

cuts = [(0.0, 'M'), (4.76, 'C'), (12.04, 'C'), (16.16, 'W'), (19.96, 'C'), (24.36, 'W'),
        (29.2, 'C'), (31.76, 'C'), (32.68, 'W'), (37.24, 'W', 1.3), (42.08, 'C'), (44.2, 'C'), (48.52, 'W')]

shots = []
for c in cuts:
    t0, k = c[0], c[1]
    d = dict(t0=t0, kind=k, shadow=SH[k], scrim=SCRIM[k])
    if k == 'W': d.update(WIDE)
    if len(c) > 2:
        d.update(zoom=c[2], cx=640, fy=921)
    shots.append(d)

def kind_at(t):
    return [s for s in shots if s['t0'] <= t + 1e-6][-1]['kind']

def lines(mode, t0, end, l1, l2=()):
    return dict(type='lines', mode=mode, t0=t0, end=end, l1=list(l1), l2=list(l2), cy=CY[kind_at(t0)])

def badge(t0, end, num, label, frm='right'):
    return dict(type='badge', kind='badge', t0=t0, end=end, num=num, label=label, cy=CY[kind_at(t0)], **{'from': frm})

def pill(t0, end, label, cy, frm='bottom'):
    return dict(type='pill', kind='pill', t0=t0, end=end, label=label, cy=cy, **{'from': frm})

events = [
    # HOOK: savol (erkak)
    lines('type', 0.0, 2.30, [('Hisobotni', 0.0)], [('topshirsak,', 0.9)]),
    lines('blur', 2.40, 4.70, [('Bank', 2.44), ('nimalarga', 2.90)], [('qaraydi?', 3.98)]),
    # BODY
    lines('type', 4.90, 7.55, [('Juda', 4.90), ('yaxshi', 5.05)], [('savol', 5.30)]),
    lines('blur', 7.70, 11.95, [('Hisobot', 7.96), ('va', 8.74), ('soliqlarni', 9.52)], [('tayyorlab', 10.42), ('beramiz', 11.40)]),
    lines('type', 12.10, 14.30, [('Eng', 12.10), ('ko‘p', 12.40), ('e’tibor', 12.90)], [('beriladigan', 13.44), ('narsalar', 13.86)]),
    badge(14.40, 16.05, '1', 'Hisobdagi pul'),
    lines('type', 16.30, 19.90, [('Bankda', 16.30)], [('doimiy', 18.00), ('pul', 18.64), ('turishi', 19.10), ('kerak', 19.36)]),
    lines('type', 20.05, 22.60, [('Mavsumga', 20.05), ('qarab', 20.66)], [('pul', 21.38), ('goh', 21.54), ('tushadi,', 21.70), ('goh', 22.08), ('yo‘q', 22.22)]),
    lines('blur', 22.70, 24.30, [('Har', 22.72), ('xil', 22.90)], [('vaziyatlar', 23.06), ('bo‘ladi', 23.54)]),
    lines('type', 24.50, 26.20, [('Buni', 24.50), ('ko‘rsatish', 24.68)], [('kerak', 25.94)]),
    lines('blur', 26.28, 29.15, [('Har', 26.28), ('oy', 26.44), ('oxirida', 26.82)], [('bankda', 27.86), ('pul', 28.20), ('qolishi', 28.36), ('kerak', 28.68)]),
    badge(29.40, 32.55, '2', 'Sof foyda'),
    dict(type='counter', t0=33.10, end=36.45, cy=1420, suffix=' mln', sep=' ',
         counts=[[33.10, 0, 200, 0.48, 200], [35.40, 200, 150, 0.60, 200]],
         subs=[dict(t0=33.70, end=35.25, words=[('bu', 33.70), ('yil', 33.85)]),
               dict(t0=35.55, end=36.45, words=[('keyingi', 35.55), ('yil', 35.75)])]),
    pill(36.55, 38.60, 'Red flag', 1470, 'bottom'),
    lines('type', 39.20, 42.00, [('Har', 39.28), ('yili', 39.45)], [('o‘sish', 40.18), ('ko‘rinishi', 40.48), ('kerak', 41.12)]),
    badge(42.25, 44.12, '3', 'Credit score'),
    lines('type', 44.30, 46.40, [('Credit', 44.30), ('score', 44.55), ('yaxshi', 45.20)]),
    lines('blur', 46.50, 48.40, [('Foiz', 46.86)], [('shunchalik', 47.10), ('yaxshi', 47.50)]),
    lines('type', 48.70, 51.40, [('Soliqlar', 48.70)], [('to‘g‘ri', 50.64), ('hisoblanganmi', 50.92)]),
    lines('blur', 51.50, 53.84, [('Raqamlar', 51.50)], [('to‘g‘ri', 52.48), ('joydami', 52.78)]),
]

transitions = [
    dict(kind='pixel', t=4.76),
    dict(kind='flash', t=16.16),
    dict(kind='flash', t=29.2),
    dict(kind='pixel', t=32.68),
    dict(kind='flash', t=42.08),
    dict(kind='flash', t=48.52),
]

cfg = dict(src=SRC, fps=25, l2_weight='SemiBold', ranges=[[0.0, 53.84]], shots=shots, events=events, transitions=transitions)
json.dump(cfg, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
