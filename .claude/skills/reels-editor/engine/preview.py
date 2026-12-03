"""Render still frames at given times: preview.py cfg.json out.jpg t1 t2 ... (contact sheet)."""
import json, subprocess, sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mars_render as M

cfg = json.load(open(sys.argv[1])); M.FPS = cfg.get('fps', M.FPS); M.L2W = cfg.get('l2_weight', M.L2W)
sw, sh = M.probe_size(cfg['src'])
vf = cfg.get('grade', 'eq=contrast=1.06:saturation=1.2:brightness=0.005,unsharp=5:5:0.5')
if cfg.get('hflip'): vf = 'hflip,' + vf
tiles = []
for t in map(float, sys.argv[3:]):
    src_t = cfg['ranges'][0][0] + t
    buf = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(src_t), '-i', cfg['src'], '-frames:v', '1', '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    srcf = np.frombuffer(buf, np.uint8).reshape(sh, sw, 3)
    shot = [s for s in cfg['shots'] if s['t0'] <= t + 1e-6][-1]
    frame = M.crop_frame(srcf, shot)
    layer = Image.new('RGBA', (M.W, M.H), (0, 0, 0, 0)); M.CUR.clear(); M.CUR.update(shot)
    for ev in cfg['events']:
        M.DRAW[ev['type']](layer, ev, t, shot.get('shadow', 0))
    base = Image.fromarray(frame).convert('RGBA'); base.alpha_composite(layer)
    frame = np.array(base.convert('RGB'))
    for tr in cfg['transitions']:
        if -6 <= (t - tr['t']) * M.FPS < 8: frame = M.apply_transition(frame, tr, t)
    im = Image.fromarray(frame).resize((360, 640))
    tiles.append(im)
cols = min(6, len(tiles)); rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * 360, rows * 640))
for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 360, (i // cols) * 640))
sheet.save(sys.argv[2], quality=88)
