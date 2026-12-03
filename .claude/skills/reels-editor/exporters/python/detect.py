"""Find the main objects (faces, hands) in the cropped output frames -> objects.json next to the timeline.

    python3 detect.py <timeline.json> [--fps 5] [--models <dir with hand_landmarker.task, pose_landmarker_full.task>]

Needs: pip install mediapipe. Models (Google MediaPipe):
  https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
  https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task

render.enforce_rules() reads objects.json (timeline "objects" key) and keeps text off these boxes
during each element's time on screen (Reels Editor rule 1.5).
"""
import argparse, json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

PAD_HAND, PAD_FACE = 30, 20      # px around landmarks (canvas px)
FACE_IDX = range(0, 11)          # pose: nose, eyes, ears, mouth
HAND_IDX = range(15, 23)         # pose: wrists, pinky, index, thumb


def box(pts, pad):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return [round(max(0, min(xs) - pad)), round(max(0, min(ys) - pad)), round(min(R.W, max(xs) + pad)), round(min(R.H, max(ys) + pad))]


def detect(frame, pose, hands):
    img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(frame))
    out = []
    for lm in pose.detect(img).pose_landmarks:
        pts = lambda idx: [(lm[i].x * R.W, lm[i].y * R.H) for i in idx if lm[i].visibility > 0.5]
        f = pts(FACE_IDX)
        if f:
            b = box(f, PAD_FACE)
            h = b[3] - b[1]; b[1] = max(0, round(b[1] - h * 1.2)); b[3] = min(R.H, round(b[3] + h * 0.6))   # forehead + chin
            out.append({'name': 'yuz', 'box': b})
        for side in ((15, 17, 19, 21), (16, 18, 20, 22)):
            hp = pts(side)
            if hp: out.append({'name': 'qöl', 'box': box(hp, PAD_HAND * 2)})
    for lm in hands.detect(img).hand_landmarks:
        out.append({'name': 'qöl', 'box': box([(p.x * R.W, p.y * R.H) for p in lm], PAD_HAND)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('timeline'); ap.add_argument('--fps', type=float, default=5)
    ap.add_argument('--models', default=os.environ.get('MP_MODELS', '.'))
    a = ap.parse_args()
    R.setup(a.timeline, rules=False)
    pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=os.path.join(a.models, 'pose_landmarker_full.task')), num_poses=2))
    hands = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=os.path.join(a.models, 'hand_landmarker.task')), num_hands=4,
        min_hand_detection_confidence=0.3))
    samples, acc = [], 0.0
    for c in R.TL['clips']:
        path = R.SL.source_path(R.TL, c['source']); sw, sh = R.probe_size(path)
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(c['in']), '-i', path, '-t', str(c['out'] - c['in']),
                                '-vf', ('hflip,' if R.TL['sources'][c['source']].get('hflip') else '') + 'fps=%s' % a.fps,
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        i = 0
        while True:
            buf = dec.stdout.read(sw * sh * 3)
            if len(buf) < sw * sh * 3: break
            t = round(acc + i / a.fps, 3); i += 1
            frame = R.crop_frame(np.frombuffer(buf, np.uint8).reshape(sh, sw, 3), R.shot_at(t))
            samples.append({'t': t, 'objects': detect(frame, pose, hands)})
        acc += c['out'] - c['in']
    out = os.path.join(os.path.dirname(os.path.abspath(a.timeline)), 'objects.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump({'format': 'video-objects/1', 'canvas': [R.W, R.H], 'fps': a.fps, 'samples': samples}, f, ensure_ascii=False, separators=(',', ':'))
    print(out, len(samples), 'kadr')


if __name__ == '__main__':
    main()
