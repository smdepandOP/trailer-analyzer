"""Phase 3b: shot-level analysis of local video files (trailers or films you legally have).

  python analyze_video.py VIDEO_OR_FOLDER [...]   # appends to video_shots.csv
  python analyze_video.py --test                   # self-check on a generated video

Per shot: start/end, scale (ECS/CS/MS/FS/LS, from the largest face's size), camera movement
(Static/Motion/Push/Pull/Multi_movement, from optical flow), and lighting/colour stats.
Scale/movement labels match MovieShots, so results line up with shots.py. Put the IMDb id
(tt1234567) in each file name to join with the catalog. Needs: pip install opencv-python numpy
"""
import csv, glob, os, re, sys, tempfile, urllib.request
import cv2
import numpy as np

YUNET = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models", "face_detection_yunet_2023mar.onnx")
YUNET_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
CUT, MIN_SHOT, SAMPLE = 0.45, 0.3, 0.5  # histogram distance for a cut; min shot secs; secs between face/colour samples
VIDEO_EXT = (".mp4", ".mkv", ".mov", ".avi", ".webm", ".m4v")
FIELDS = ["file", "imdb_id", "shot", "start", "end", "duration", "scale", "face_ratio", "movement",
          "flow_mag", "flow_trans", "flow_radial", "brightness", "contrast", "saturation", "warmth"]


def scale_label(r):
    """Largest face height / frame height -> MovieShots scale; '' when no face (inserts, eyes-only, landscapes).
    shortcut: rule-of-thumb thresholds, calibrate against MovieShots frames (its trailer.zip) before trusting."""
    if r <= 0:
        return ""
    return "ECS" if r >= .45 else "CS" if r >= .25 else "MS" if r >= .12 else "FS" if r >= .05 else "LS"


def movement_label(mag, trans, rad):
    """Shot medians of optical flow (px/frame at 160 px wide) -> MovieShots movement.
    mag = median pixel speed (camera motion moves most pixels; a walking actor does not),
    trans = shared translation (pan/tilt), rad = outward flow (push in) vs inward (pull out).
    shortcut: uncalibrated thresholds, calibrate with the scale ones."""
    if mag < .25:
        return "Static"
    if trans >= .6 * mag:
        return "Motion"
    if abs(rad) >= .5 * mag:
        return "Push" if rad > 0 else "Pull"
    return "Multi_movement"


def face_detector():
    if not os.path.exists(YUNET):
        os.makedirs(os.path.dirname(YUNET), exist_ok=True)
        urllib.request.urlretrieve(YUNET_URL, YUNET)
    return cv2.FaceDetectorYN.create(YUNET, "", (320, 320), 0.7)


def analyze(path, faces):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise RuntimeError(f"cannot open {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    every = max(1, round(fps * SAMPLE))
    shots, cur, prev_hist, prev_gray, units, i = [], None, None, None, None, 0

    def close(end):
        f = np.median(cur["flow"], axis=0) if cur["flow"] else (0.0, 0.0, 0.0)
        found = [r for r in cur["face"] if r > 0]
        r = float(np.median(found)) if found and 2 * len(found) >= len(cur["face"]) else 0.0
        shots.append({"start": round(cur["start"], 2), "end": round(end, 2), "duration": round(end - cur["start"], 2),
                      "scale": scale_label(r), "face_ratio": round(r, 3), "movement": movement_label(*f),
                      "flow_mag": round(f[0], 2), "flow_trans": round(f[1], 2), "flow_radial": round(f[2], 2),
                      **dict(zip(FIELDS[-4:], np.round(np.mean(cur["color"], axis=0), 3)))})

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        t = i / fps
        small = cv2.resize(frame, (160, max(1, 160 * frame.shape[0] // frame.shape[1])))
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        hist = cv2.normalize(cv2.calcHist([hsv], [0, 1], None, [16, 16], [0, 180, 0, 256]), None).flatten()
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        if cur is None or (cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA) > CUT
                           and t - cur["start"] >= MIN_SHOT):
            if cur:
                close(t)
            cur, prev_gray = {"start": t, "n": 0, "flow": [], "face": [], "color": []}, None
        if prev_gray is not None:
            fl = cv2.calcOpticalFlowFarneback(prev_gray, gray, None, .5, 3, 15, 3, 5, 1.2, 0)
            if units is None:  # unit vectors pointing away from the frame centre
                yy, xx = np.mgrid[:gray.shape[0], :gray.shape[1]].astype(np.float32)
                v = np.dstack([xx - xx.mean(), yy - yy.mean()])
                units = v / (np.linalg.norm(v, axis=2, keepdims=True) + 1e-6)
            fx, fy = fl[..., 0], fl[..., 1]
            cur["flow"].append((float(np.median(np.hypot(fx, fy))), float(np.hypot(fx.mean(), fy.mean())),
                                float((fl * units).sum(axis=2).mean())))
        if cur["n"] % every == 0:
            b, g, r = (small[..., k].mean() / 255 for k in range(3))
            cur["color"].append((hsv[..., 2].mean() / 255, gray.std() / 255, hsv[..., 1].mean() / 255, r - b))
            if faces is not None:
                h = round(640 * frame.shape[0] / frame.shape[1])
                faces.setInputSize((640, h))
                _, dets = faces.detect(cv2.resize(frame, (640, h)))
                cur["face"].append(float(dets[:, 3].max()) / h if dets is not None else 0.0)
        cur["n"] += 1
        prev_hist, prev_gray, i = hist, gray, i + 1
    cap.release()
    if cur:
        close(i / fps)
    return shots


def files(args):
    for a in args:
        if os.path.isdir(a):
            yield from sorted(p for p in glob.glob(os.path.join(a, "**", "*"), recursive=True)
                              if p.lower().endswith(VIDEO_EXT))
        else:
            yield a


def main(args, out="video_shots.csv"):
    faces, new = face_detector(), not os.path.exists(out)
    with open(out, "a", newline="", encoding="utf-8-sig" if new else "utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        for p in files(args):
            try:
                shots = analyze(p, faces)
            except (RuntimeError, cv2.error) as e:  # one bad file must not stop a batch
                print(f"skipped {p}: {e}", file=sys.stderr)
                continue
            m = re.search(r"tt\d{7,8}", os.path.basename(p))
            for n, s in enumerate(shots, 1):
                w.writerow({"file": os.path.basename(p), "imdb_id": m.group() if m else "", "shot": f"{n:04d}", **s})
            f.flush()  # each finished file is saved even if a long batch dies
            print(f"{p}: {len(shots)} shots", file=sys.stderr)


def selftest():
    assert [scale_label(r) for r in (0, .02, .08, .2, .3, .6)] == ["", "LS", "FS", "MS", "CS", "ECS"]
    assert movement_label(.1, .1, 0) == "Static" and movement_label(2, 1.9, 0) == "Motion"
    assert movement_label(1, .1, .8) == "Push" and movement_label(1, .1, -.8) == "Pull"
    rng = np.random.default_rng(0)

    def texture(tint):
        t = cv2.GaussianBlur(rng.random((400, 720)).astype(np.float32), (0, 0), 3)
        t = (t - t.min()) / (t.max() - t.min())
        return (np.dstack([t * c for c in tint]) * 255).astype(np.uint8)

    a, b, c = texture((1, .3, .3)), texture((.3, 1, .3)), texture((.3, .3, 1))
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "test_tt0000001.avi")
        vw = cv2.VideoWriter(p, cv2.VideoWriter_fourcc(*"MJPG"), 24, (320, 180))
        for k in range(36):
            vw.write(a[110:290, 200:520])                     # static
        for k in range(36):
            vw.write(b[110:290, 40 + 6 * k:360 + 6 * k])       # pan right
        for k in range(36):
            s = 1.02 ** k                                       # push in
            hh, ww = int(180 / s), int(320 / s)
            vw.write(cv2.resize(c[200 - hh // 2:200 - hh // 2 + hh, 360 - ww // 2:360 - ww // 2 + ww], (320, 180)))
        vw.release()
        shots = analyze(p, None)
    got = [(round(s["start"], 1), s["movement"], s["scale"]) for s in shots]
    assert got == [(0.0, "Static", ""), (1.5, "Motion", ""), (3.0, "Push", "")], got
    print("self-check ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        selftest()
    elif sys.argv[1:]:
        main(sys.argv[1:])
    else:
        sys.exit(__doc__)
