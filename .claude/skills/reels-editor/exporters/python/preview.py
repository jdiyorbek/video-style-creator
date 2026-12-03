"""Still frames for checking a timeline before the full render.

    python3 preview.py <timeline.json> <sheet.jpg> t1 t2 ...   (t = output time in seconds)
"""
import os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R

def source_time(t):
    acc = 0.0
    for c in R.TL['clips']:
        d = c['out'] - c['in']
        if t < acc + d: return c, c['in'] + (t - acc)
        acc += d
    c = R.TL['clips'][-1]; return c, c['out'] - 0.04

def frame_at(t):
    c, st = source_time(t)
    path = R.SL.source_path(R.TL, c['source']); sw, sh = R.probe_size(path)
    buf = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(st), '-i', path, '-frames:v', '1', '-vf', R.decode_filter(c['source']),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return R.compose(np.frombuffer(buf, np.uint8).reshape(sh, sw, 3), t)

if __name__ == '__main__':
    R.setup(sys.argv[1])
    tiles = [Image.fromarray(frame_at(float(t))).resize((360, 640)) for t in sys.argv[3:]]
    cols = min(6, len(tiles)); rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 360, rows * 640))
    for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 360, (i // cols) * 640))
    sheet.save(sys.argv[2], quality=88)
