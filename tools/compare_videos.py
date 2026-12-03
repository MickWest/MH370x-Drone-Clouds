"""Compare two videos frame by frame: how much do their decoded pixels differ?

Use it to compare your own output of the full path (the grain removal, then the stabilization, made with the two
other repositories) with the video that this repository includes:

    python3 tools/compare_videos.py videos/stabilized_cleaned.mp4 \\
        ../MH370x-Camera-Shake/out/stabilize/stabilized_cleaned.mp4 --frames 280-416

Both files are decoded by the same FFmpeg (yuv420p, the planes as stored, frames in decode order, one decoder thread
each). FFmpeg and ffprobe must be on your PATH. For every frame the tool writes one row to out/compare_videos.csv:

  mad_y, mad_u, mad_v    mean absolute difference of the luma plane and of the two color planes, in 8-bit levels
  mad_y_pic              the same for luma in the picture area only (columns 160-1119; the rest is the black side
                         bars, which the stabilization moves)
  max_y, max_u, max_v    the largest absolute difference
  frac_y                 the share of luma pixels that differ at all
  psnr_y                 10 log10(255^2 / mean squared luma difference); inf when the planes are equal
  mad_rgb, max_rgb       the same after conversion to RGB (OpenCV COLOR_YUV2RGB_I420, as the other tools use)
  dx, dy, resp           every --shift-every frames: the shift of the second video against the first, by phase
                         correlation of the luma planes, with its peak response; empty on other frames

It writes a summary to out/compare_videos_summary.json: the number of identical frames, and the mean, median and
largest values over all frames and over --frames. Two encoders seldom give the same bytes. The search result is what
must agree (see docs/EXPECTED.md), not the pixels.
"""
import argparse
import csv
import json
import os
import subprocess
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIELDS = ("mad_y", "mad_y_pic", "mad_u", "mad_v", "mad_rgb", "max_y", "max_rgb", "frac_y", "psnr_y")


def probe(path):
    """Stream data of the first video stream, from ffprobe."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,avg_frame_rate,nb_frames,"
                          "duration,bit_rate", "-of", "json", path], capture_output=True, text=True, check=True).stdout
    return json.loads(out)["streams"][0]


def frames(path, w, h):
    """Yield each decoded frame as one flat yuv420p array."""
    size = w * h * 3 // 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-threads", "1", "-i", path, "-pix_fmt", "yuv420p",
                          "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    try:
        while True:
            b = p.stdout.read(size)
            if len(b) < size:
                return
            yield np.frombuffer(b, np.uint8)
    finally:
        p.stdout.close()
        p.wait()


def stats(values):
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    if not len(v):
        return None
    return dict(mean=round(float(v.mean()), 4), median=round(float(np.median(v)), 4), max=round(float(v.max()), 4))


def parse_frames(text):
    lo, _, hi = text.partition("-")
    return int(lo), int(hi or lo)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("first", help="the first video, for example videos/stabilized_cleaned.mp4")
    ap.add_argument("second", help="the second video, for example your own output of the full path")
    ap.add_argument("--frames", default="280-416", help="frame range for the second summary (default 280-416)")
    ap.add_argument("--shift-every", type=int, default=8, help="measure the shift every N frames (0: never)")
    ap.add_argument("--out", default=os.path.join(ROOT, "out"), help="output folder (default: out/)")
    a = ap.parse_args()
    cv2.setNumThreads(1)
    lo, hi = parse_frames(a.frames)
    pa, pb = probe(a.first), probe(a.second)
    w, h = int(pa["width"]), int(pa["height"])
    if (w, h) != (int(pb["width"]), int(pb["height"])):
        sys.exit("FAIL: the two videos differ in size: %sx%s and %sx%s" % (w, h, pb["width"], pb["height"]))
    n_y, n_c = w * h, (w // 2) * (h // 2)
    win = cv2.createHanningWindow((w, h), cv2.CV_64F)
    rows = []
    for i, (fa, fb) in enumerate(zip(frames(a.first, w, h), frames(a.second, w, h))):
        d = np.abs(fa.astype(np.int16) - fb.astype(np.int16))
        d_y, d_u, d_v = d[:n_y].reshape(h, w), d[n_y:n_y + n_c], d[n_y + n_c:]
        mse = float((d_y.astype(np.float64) ** 2).mean())
        ra = cv2.cvtColor(fa.reshape(h * 3 // 2, w), cv2.COLOR_YUV2RGB_I420)
        rb = cv2.cvtColor(fb.reshape(h * 3 // 2, w), cv2.COLOR_YUV2RGB_I420)
        d_rgb = np.abs(ra.astype(np.int16) - rb.astype(np.int16))
        row = dict(frame=i, mad_y=d_y.mean(), mad_u=d_u.mean(), mad_v=d_v.mean(), mad_y_pic=d_y[:, 160:1120].mean(),
                   max_y=int(d_y.max()), max_u=int(d_u.max()), max_v=int(d_v.max()), frac_y=float((d_y > 0).mean()),
                   psnr_y=(10 * np.log10(255.0 ** 2 / mse)) if mse > 0 else float("inf"),
                   mad_rgb=d_rgb.mean(), max_rgb=int(d_rgb.max()), dx="", dy="", resp="")
        if a.shift_every and i % a.shift_every == 0:
            # OpenCV 5.0.0 writes into the arrays that phaseCorrelate gets: always pass copies.
            ya = fa[:n_y].reshape(h, w).astype(np.float64).copy()
            yb = fb[:n_y].reshape(h, w).astype(np.float64).copy()
            (sx, sy), resp = cv2.phaseCorrelate(ya, yb, win.copy())
            row.update(dx=round(sx, 4), dy=round(sy, 4), resp=round(resp, 4))
        rows.append(row)
        if i % 200 == 0:
            print("compare: frame %d  mad_y %.3f  max_y %d" % (i, row["mad_y"], row["max_y"]), flush=True)
    if not rows:
        sys.exit("FAIL: no frame was decoded")
    os.makedirs(a.out, exist_ok=True)
    csv_path = os.path.join(a.out, "compare_videos.csv")
    with open(csv_path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        for r in rows:
            wr.writerow({k: (("%.5f" % v) if isinstance(v, float) else v) for k, v in r.items()})
    sel = [r for r in rows if lo <= r["frame"] <= hi]
    shifts = [r for r in rows if r["dx"] != ""]
    n_a, n_b = pa.get("nb_frames"), pb.get("nb_frames")
    summary = dict(first=os.path.basename(a.first), second=os.path.basename(a.second), probe_first=pa,
                   probe_second=pb, frames_compared=len(rows),
                   identical_frames=sum(1 for r in rows if r["max_y"] == 0 and r["max_u"] == 0 and r["max_v"] == 0),
                   all_frames={k: stats([r[k] for r in rows]) for k in FIELDS},
                   range=[lo, hi], range_frames={k: stats([r[k] for r in sel]) for k in FIELDS},
                   shift={"frames": len(shifts),
                          "dx": stats([r["dx"] for r in shifts]), "dy": stats([r["dy"] for r in shifts]),
                          "abs_dx_max": round(max(abs(r["dx"]) for r in shifts), 4) if shifts else None,
                          "abs_dy_max": round(max(abs(r["dy"]) for r in shifts), 4) if shifts else None},
                   opencv=cv2.__version__, numpy=np.__version__)
    with open(os.path.join(a.out, "compare_videos_summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    if n_a and n_b and n_a != n_b:
        print("NOTE: the videos have %s and %s frames; the tool compared the first %d" % (n_a, n_b, len(rows)))
    print(json.dumps({k: summary[k] for k in ("frames_compared", "identical_frames", "range_frames", "shift")},
                     indent=1))
    print("wrote %s and compare_videos_summary.json" % csv_path)


if __name__ == "__main__":
    main()
