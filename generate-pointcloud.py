#!/usr/bin/env python3
"""Animated point-cloud taiji — the Gather depth-cloud technique, sized for a README.

Gather (gather.be-of-dao.com) renders its subject as a depth point cloud. This
does the same to the taiji already shipped as the static header, at 1280x340 so
it can sit exactly where that header sits, monochrome, with no third-party UI in
frame. The motion is a seamless 3s loop: a whole-cloud breath (gather in / let
go), a per-point drift, and a radial brightness pulse sweeping outward.

Outputs (into assets/):
  taiji-pointcloud.gif   36 frames @ 12fps, autoplays in any README
  taiji-pointcloud.webp  same loop, ~6x smaller (Chrome/Firefox; Safari's
                         animated-WebP slowdown bug applies)
  taiji-pointcloud.mp4   h264 yuv420p, for a link (markdown cannot embed video)

Not part of the daily Action: kept at the repo root beside generate-header.py so
a push cannot trigger update-neural.yml (which fires on generators/**).

Deterministic geometry and brightness (fixed seed): the GIF and WebP come out
identical for the same Pillow version. The MP4 depends on the local x264 build,
so treat its bytes as reproducible-in-practice, not bit-exact.

Usage:
    python generate-pointcloud.py [--frames 36] [--fps 12]
"""
import argparse
import hashlib
import math
import random
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

W, H = 1280, 340
SS = 2                                  # supersample, then downscale for soft dots
CX, CY, R = 640.0, 170.0, 88.0
GROUND_RGB, INK_RGB = (5, 5, 6), (236, 236, 232)
HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
FRAME_CACHE = HERE / "dist" / "pointcloud-frames"     # gitignored build dir


def in_black(x: float, y: float) -> bool:
    """Taiji region test — must match the static header's geometry.

    Black = (right half of the disc, minus the upper bulge) plus the lower bulge;
    the upper eye re-adds black inside the white half, the lower eye punches
    white out of the black half.
    """
    dx, dy = x - CX, y - CY
    if math.hypot(dx, dy) > R:
        return False
    h = R / 2
    upper = dx * dx + (y - (CY - h)) ** 2 <= h * h
    lower = dx * dx + (y - (CY + h)) ** 2 <= h * h
    black = (dx >= 0 and not upper) or lower
    e = R / 6
    if dx * dx + (y - (CY - h)) ** 2 <= e * e:
        black = True
    if dx * dx + (y - (CY + h)) ** 2 <= e * e:
        black = False
    return black


def sample_points(step: float = 2.1, jitter: float = 0.32, seed: int = 31):
    """Jittered lattice inside the taiji, each point carrying depth + phase."""
    rng = random.Random(seed)
    pts = []
    rows = int(2 * R / step) + 1
    for j in range(rows):
        for i in range(rows):
            x = CX - R + i * step + rng.uniform(-jitter, jitter)
            y = CY - R + j * step + rng.uniform(-jitter, jitter)
            d = math.hypot(x - CX, y - CY)
            if d > R - 0.6:
                continue
            pts.append((x, y, 1.0 - d / R, rng.random(), in_black(x, y)))
    return pts


PTS = sample_points()
LUT = tuple(
    [int(GROUND_RGB[c] + (INK_RGB[c] - GROUND_RGB[c]) * i / 255) for i in range(256)]
    for c in range(3)
)


def decoration(frame: Image.Image) -> None:
    """Static survey ticks + dashed reticle, drawn under the cloud."""
    d = ImageDraw.Draw(frame)
    for x in range(0, W + 1, 64):
        ln = 20 if x % 256 == 0 else 10
        v = 34 if x % 256 == 0 else 18
        d.rectangle((x * SS, 0, x * SS + SS - 1, ln), fill=v)
        d.rectangle((x * SS, (H - ln) * SS + 1, x * SS + SS - 1, H * SS), fill=v)
    ring, steps = 118.0, 240
    for k in range(steps):
        if (k // 3) % 2:
            continue
        a = 2 * math.pi * k / steps
        x, y = (CX + ring * math.cos(a)) * SS, (CY + ring * math.sin(a)) * SS
        d.rectangle((x, y, x + SS - 1, y + SS - 1), fill=30)
    for a in range(0, 360, 15):
        major = a % 90 == 0
        r1, r2 = ring + 5, ring + (13 if major else 8)
        rad = math.radians(a)
        d.line(((CX + r1 * math.cos(rad)) * SS, (CY + r1 * math.sin(rad)) * SS,
                (CX + r2 * math.cos(rad)) * SS, (CY + r2 * math.sin(rad)) * SS),
               fill=60 if major else 30, width=SS)


def render(t: float) -> Image.Image:
    """One frame at loop position t in [0, 1)."""
    frame = Image.new("L", (W * SS, H * SS), 5)
    decoration(frame)
    d = ImageDraw.Draw(frame)
    breath = 1.0 + 0.030 * math.sin(2 * math.pi * t)      # whole-cloud gather/let-go
    for (x0, y0, dep, ph, blk) in PTS:
        bx = CX + (x0 - CX) * breath
        by = CY + (y0 - CY) * breath
        dx = 2.6 * math.sin(2 * math.pi * (t + ph))
        dy = 2.6 * math.cos(2 * math.pi * (2 * t + ph))
        wave = 0.5 + 0.5 * math.sin(2 * math.pi * (2 * t - dep * 1.7))
        if blk:
            v = int(9 + 16 * wave)                        # faint dust silhouette
        else:
            v = int(255 * (0.42 + 0.58 * dep ** 1.10) * (0.40 + 0.60 * wave))
        x, y = (bx + dx) * SS, (by + dy) * SS
        r = 1.7 * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill=v)
    frame = frame.resize((W, H), Image.Resampling.LANCZOS)
    return Image.merge("RGB", tuple(frame.point(LUT[c]) for c in range(3)))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description="Animated point-cloud taiji")
    ap.add_argument("--frames", type=int, default=36)
    ap.add_argument("--fps", type=int, default=12)
    args = ap.parse_args()

    ASSETS.mkdir(exist_ok=True)
    if FRAME_CACHE.exists():
        shutil.rmtree(FRAME_CACHE)
    FRAME_CACHE.mkdir(parents=True)
    ms = int(round(1000 / args.fps))

    frames = []
    for n in range(args.frames):
        img = render(n / args.frames)
        img.save(FRAME_CACHE / f"f{n:04d}.png")
        frames.append(img)
    print(f"rendered {len(frames)} frames ({len(PTS)} points) into {FRAME_CACHE}")

    gif = ASSETS / "taiji-pointcloud.gif"
    pal = [f.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
    pal[0].save(gif, save_all=True, append_images=pal[1:], duration=ms, loop=0,
                optimize=True, disposal=2)

    webp = ASSETS / "taiji-pointcloud.webp"
    frames[0].save(webp, save_all=True, append_images=frames[1:], duration=ms, loop=0,
                   format="WEBP", quality=82, method=6)

    mp4 = ASSETS / "taiji-pointcloud.mp4"
    if shutil.which("ffmpeg"):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(args.fps),
                        "-i", str(FRAME_CACHE / "f%04d.png"), "-c:v", "libx264",
                        "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart",
                        str(mp4)], check=True)
    else:
        print("ffmpeg not found — skipped the MP4", file=sys.stderr)

    for p in (gif, webp, mp4):
        if p.exists():
            print(f"{p.relative_to(HERE)}  {p.stat().st_size:,} bytes  sha256 {sha(p)[:16]}…")


if __name__ == "__main__":
    main()
