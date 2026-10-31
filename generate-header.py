#!/usr/bin/env python3
"""Static README header — dark-mode yin-yang header in the Gather visual language.

Design language lifted from gather.be-of-dao.com (read off the live page):
  ground #050506, ink #ECECE8, --dim .64, --faint .40, --hair .17
  brand 15px weight 500 letter-spacing .6em; status 9px uppercase .3em tabular
  hint 10px .42em centred; corner icons 28px/22px + 8.5px .3em label
  bottom HUD 10px .32em spread edge to edge, 38px frame padding

Two variants:
  solid (default)  crisp taiji, the asset the README already points at
  cloud            the taiji sampled as Gather's 262,144-point depth cloud

Hand-authored asset, tracked on `main`. NOT part of the daily Action pipeline:
update-neural.yml regenerates the contribution/PR SVGs into the `output`
branch, while this writes a fixed banner into `assets/`. Kept out of
generators/ on purpose so a header edit cannot trigger the scheduled workflow.

Self-contained: no external fonts, no script, no SMIL, no <image>.
Deterministic: fixed seed per variant, so re-running reproduces each asset
byte-for-byte.

Usage:
    python generate-header.py                     # -> assets/yinyang-header-dark.svg
    python generate-header.py --variant cloud --out assets/yinyang-header-cloud.svg
"""
import argparse
import hashlib
import math
import random
import xml.etree.ElementTree as ET
from pathlib import Path

W, H = 1280, 340
PAD = 38
GROUND = "#050506"
INK = "#ECECE8"
SANS = "Manrope, Inter, 'Helvetica Neue', Arial, sans-serif"
CX, CY, R = 640.0, 170.0, 88.0
RING = 118.0
EYE_R = R / 6

DIM = 0.64
FAINT = 0.40
HAIR = 0.17


def n(v: float) -> str:
    """Compact number formatting."""
    return f"{v:.2f}".rstrip("0").rstrip(".")


# --------------------------------------------------------------- HUD helpers
def brand_block() -> list[str]:
    """Top-left: name + two 9px uppercase status lines (Gather .brand/.name/.status)."""
    out = [
        f'  <text x="{PAD}" y="53" font-family="{SANS}" font-size="15" font-weight="500" '
        f'letter-spacing="9" fill="{INK}" fill-opacity="0.95">ARJUN PAKHAN</text>',
    ]
    for i, line in enumerate((
        "AI SECURITY · GOVERNANCE · SYSTEMS THINKING",
        "OSS: PRESIDIO · LITELLM — MERGED ONLY",
    )):
        out.append(
            f'  <text x="{PAD}" y="{81 + i*17}" font-family="{SANS}" font-size="9" letter-spacing="2.7" '
            f'fill="{INK}" fill-opacity="{FAINT}" font-variant-numeric="tabular-nums">{line}</text>'
        )
    return out


def hint_block() -> list[str]:
    """Top-centre hint line (Gather .hint)."""
    return [
        f'  <text x="{n(CX)}" y="31" text-anchor="middle" font-family="{SANS}" font-size="10" '
        f'letter-spacing="4.2" fill="{INK}" fill-opacity="{DIM}">'
        'CONTRIBUTION DATA · RENDERED AS A FIRING NETWORK</text>'
    ]


def corner_block() -> list[str]:
    """Top-right: the two small marks + a faint label (Gather .corner stack)."""
    out = taiji_solid(1228.0, 94.0, 14.0)
    # second mark: a 22px bracket frame, echoing Gather's control glyph
    x0, y0, s, arm = 1217.0, 126.0, 22.0, 6.0
    out.append(
        f'  <path d="M {n(x0)} {n(y0+arm)} L {n(x0)} {n(y0)} L {n(x0+arm)} {n(y0)} '
        f'M {n(x0+s-arm)} {n(y0)} L {n(x0+s)} {n(y0)} L {n(x0+s)} {n(y0+arm)} '
        f'M {n(x0+s)} {n(y0+s-arm)} L {n(x0+s)} {n(y0+s)} L {n(x0+s-arm)} {n(y0+s)} '
        f'M {n(x0+arm)} {n(y0+s)} L {n(x0)} {n(y0+s)} L {n(x0)} {n(y0+s-arm)}" '
        f'fill="none" stroke="{INK}" stroke-opacity="0.5" stroke-width="1.3"/>'
    )
    for i, line in enumerate(("STATIC SVG", "NO JS · NO WEBGL")):
        out.append(
            f'  <text x="{W-PAD}" y="{172 + i*14}" text-anchor="end" font-family="{SANS}" font-size="8.5" '
            f'letter-spacing="2.55" fill="{INK}" fill-opacity="{FAINT}">{line}</text>'
        )
    return out


def foot_block() -> list[str]:
    """Bottom HUD: four clusters spread edge to edge (Gather .foot)."""
    items = [
        (PAD, "start", "NEURAL GRID", "53 × 7 · 371 NODES"),
        (465, "start", "AEGIS · TRiSM_OS", "POLICY-AS-CODE"),
        (890, "start", "MERGED PRS", "02 VERIFIED"),
        (W - PAD, "end", "REGEN", "04:00 UTC"),
    ]
    out = []
    for x, anchor, word, key in items:
        a = f' text-anchor="{anchor}"' if anchor == "end" else ""
        out.append(
            f'  <text x="{x}" y="290"{a} font-family="{SANS}" font-size="10" letter-spacing="3.2" '
            f'fill="{INK}" fill-opacity="{DIM}">{word}</text>'
        )
        out.append(
            f'  <text x="{x}" y="303"{a} font-family="{SANS}" font-size="9" letter-spacing="2.6" '
            f'fill="{INK}" fill-opacity="0.36" font-variant-numeric="tabular-nums">{key}</text>'
        )
    return out


# ------------------------------------------------------------ ground + field
def ground_layers() -> list[str]:
    return [
        f'  <rect width="{W}" height="{H}" fill="{GROUND}"/>',
        '  <defs>',
        f'    <radialGradient id="halo" gradientUnits="userSpaceOnUse" cx="{n(CX)}" cy="{n(CY)}" r="266">',
        f'      <stop offset="0%" stop-color="{INK}" stop-opacity="0.06"/>',
        f'      <stop offset="60%" stop-color="{INK}" stop-opacity="0.016"/>',
        f'      <stop offset="100%" stop-color="{INK}" stop-opacity="0"/>',
        '    </radialGradient>',
        f'    <radialGradient id="vignette" gradientUnits="userSpaceOnUse" cx="{n(CX)}" cy="{n(CY)}" r="772">',
        '      <stop offset="0%" stop-color="#000000" stop-opacity="0"/>',
        '      <stop offset="100%" stop-color="#000000" stop-opacity="0.62"/>',
        '    </radialGradient>',
        '  </defs>',
        f'  <circle cx="{n(CX)}" cy="{n(CY)}" r="266" fill="url(#halo)"/>',
    ]


def grid_ticks() -> list[str]:
    """Barely-there survey ticks — decoration, not a chart grid."""
    out = []
    for x in range(0, W + 1, 64):
        major = (x % 256 == 0)
        ln, op = (10, 0.13) if major else (5, 0.06)
        out.append(f'  <line x1="{x}" y1="0" x2="{x}" y2="{ln}" stroke="{INK}" stroke-opacity="{op}" stroke-width="0.8"/>')
        out.append(f'  <line x1="{x}" y1="{H}" x2="{x}" y2="{H-ln}" stroke="{INK}" stroke-opacity="{op}" stroke-width="0.8"/>')
    for y in range(0, H + 1, 64):
        out.append(f'  <line x1="0" y1="{y}" x2="5" y2="{y}" stroke="{INK}" stroke-opacity="0.06" stroke-width="0.8"/>')
        out.append(f'  <line x1="{W}" y1="{y}" x2="{W-5}" y2="{y}" stroke="{INK}" stroke-opacity="0.06" stroke-width="0.8"/>')
    # corner brackets at the 38px frame inset
    arm, op = 18, 0.22
    for x, y, sx, sy in ((PAD, PAD, 1, 1), (W-PAD, PAD, -1, 1), (PAD, H-PAD, 1, -1), (W-PAD, H-PAD, -1, -1)):
        out.append(
            f'  <path d="M {n(x)} {n(y+sy*arm)} L {n(x)} {n(y)} L {n(x+sx*arm)} {n(y)}" '
            f'fill="none" stroke="{INK}" stroke-opacity="{op}" stroke-width="0.9"/>'
        )
    return out


def dust(seed: int = 7) -> list[str]:
    """Point-cloud dust in the black, held clear of the symbol."""
    rng = random.Random(seed)
    out = []
    placed = 0
    while placed < 74:
        x, y = rng.uniform(12, W - 12), rng.uniform(10, H - 12)
        d = math.hypot(x - CX, y - CY)
        if d < 168 or (d < 250 and rng.random() < 0.5):
            continue
        out.append(
            f'  <circle cx="{n(x)}" cy="{n(y)}" r="{n(rng.uniform(0.5, 1.2))}" '
            f'fill="{INK}" fill-opacity="{n(rng.uniform(0.03, 0.12))}"/>'
        )
        placed += 1
    placed = 0
    while placed < 12:
        x, y = rng.uniform(20, W - 20), rng.uniform(16, H - 16)
        if math.hypot(x - CX, y - CY) < 210:
            continue
        r, o = rng.uniform(1.2, 1.8), rng.uniform(0.18, 0.3)
        out.append(f'  <circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{INK}" fill-opacity="{n(o)}"/>')
        out.append(f'  <circle cx="{n(x)}" cy="{n(y)}" r="{n(r*3.4)}" fill="none" stroke="{INK}" stroke-opacity="{n(o*0.22)}" stroke-width="0.6"/>')
        placed += 1
    return out


def reticle() -> list[str]:
    out = [
        f'  <circle cx="{n(CX)}" cy="{n(CY)}" r="{n(RING)}" fill="none" stroke="{INK}" '
        f'stroke-opacity="0.14" stroke-width="0.8" stroke-dasharray="1.5 7"/>'
    ]
    for a in range(0, 360, 15):
        major = (a % 90 == 0)
        r1, r2 = RING + 5, RING + (11 if major else 7)
        op = 0.26 if major else 0.12
        rad = math.radians(a)
        out.append(
            f'  <line x1="{n(CX + r1*math.cos(rad))}" y1="{n(CY + r1*math.sin(rad))}" '
            f'x2="{n(CX + r2*math.cos(rad))}" y2="{n(CY + r2*math.sin(rad))}" '
            f'stroke="{INK}" stroke-opacity="{op}" stroke-width="0.8"/>'
        )
    for x, y in ((CX - RING - 46, CY), (CX + RING + 46, CY)):
        out.append(f'  <line x1="{n(x-8)}" y1="{n(y)}" x2="{n(x+8)}" y2="{n(y)}" stroke="{INK}" stroke-opacity="0.2" stroke-width="0.8"/>')
        out.append(f'  <line x1="{n(x)}" y1="{n(y-8)}" x2="{n(x)}" y2="{n(y+8)}" stroke="{INK}" stroke-opacity="0.2" stroke-width="0.8"/>')
    return out


# ------------------------------------------------------------------ the mark
def s_path(cx: float, cy: float, r: float) -> str:
    """Authentic taiji S-curve: outer right arc, left-bulging lower arc, right-bulging upper arc."""
    h = r / 2
    return (
        f"M {n(cx)} {n(cy-r)} "
        f"A {n(r)} {n(r)} 0 0 1 {n(cx)} {n(cy+r)} "
        f"A {n(h)} {n(h)} 0 0 1 {n(cx)} {n(cy)} "
        f"A {n(h)} {n(h)} 0 0 0 {n(cx)} {n(cy-r)} Z"
    )


def taiji_solid(cx: float, cy: float, r: float, ink_op: float = 1.0) -> list[str]:
    return [
        f'  <circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{INK}" fill-opacity="{n(ink_op)}"/>',
        f'  <path d="{s_path(cx, cy, r)}" fill="{GROUND}"/>',
        f'  <circle cx="{n(cx)}" cy="{n(cy+r/2)}" r="{n(r/6)}" fill="{INK}" fill-opacity="{n(ink_op)}"/>',
        f'  <circle cx="{n(cx)}" cy="{n(cy-r/2)}" r="{n(r/6)}" fill="{GROUND}"/>',
    ]


def in_black(x: float, y: float) -> bool:
    """Point-in-region test for the taiji, mirroring the solid path geometry.

    Black = (right half of the disc, minus the upper bulge) plus the lower bulge;
    the upper eye re-adds black inside the white half, the lower eye punches
    white out of the black half.
    """
    dx, dy = x - CX, y - CY
    if math.hypot(dx, dy) > R:
        return False
    h = R / 2
    in_upper_bulge = dx * dx + (y - (CY - h)) ** 2 <= h * h
    in_lower_bulge = dx * dx + (y - (CY + h)) ** 2 <= h * h
    black = (dx >= 0 and not in_upper_bulge) or in_lower_bulge
    e = R / 6
    if dx * dx + (y - (CY - h)) ** 2 <= e * e:      # upper eye sits in the white half
        black = True
    if dx * dx + (y - (CY + h)) ** 2 <= e * e:      # lower eye sits in the black half
        black = False
    return black


def taiji_cloud(step: float = 2.6, jitter: float = 0.35, seed: int = 31) -> list[str]:
    """Gather's move: the mark sampled as a depth point cloud (262,144-point look)."""
    rng = random.Random(seed)
    buckets: dict[float, list[tuple[float, float]]] = {}
    rows = int(2 * R / step) + 1
    for j in range(rows):
        for i in range(rows):
            x = CX - R + i * step + rng.uniform(-jitter, jitter)
            y = CY - R + j * step + rng.uniform(-jitter, jitter)
            d = math.hypot(x - CX, y - CY)
            if d > R - 0.6:
                continue
            if in_black(x, y):
                buckets.setdefault(0.055, []).append((x, y))
            else:
                depth = 1.0 - d / R
                o = 0.34 + 0.6 * (depth ** 1.15)
                o = round(round(o / 0.13) * 0.13, 2)
                buckets.setdefault(o, []).append((x, y))
    out = []
    for o in sorted(buckets):
        pts = buckets[o]
        w = 1.45 if o > 0.2 else 1.0
        d = "".join(f"M{n(x)} {n(y)}h0.01" for x, y in pts)
        out.append(
            f'  <path d="{d}" fill="none" stroke="{INK}" stroke-opacity="{n(o)}" '
            f'stroke-width="{n(w)}" stroke-linecap="round"/>'
        )
    return out


def build(variant: str) -> str:
    body: list[str] = []
    body += ground_layers()
    body += grid_ticks()
    body += dust()
    body += reticle()
    if variant == "cloud":
        body += taiji_cloud()
    else:
        body += taiji_solid(CX, CY, R)
    body.append(f'  <rect width="{W}" height="{H}" fill="url(#vignette)"/>')
    body += brand_block()
    body += hint_block()
    body += corner_block()
    body += foot_block()

    label = ("Monochrome yin-yang rendered as a depth point cloud, with grid ticks and HUD labels"
             if variant == "cloud" else
             "Monochrome yin-yang reticle with grid ticks and HUD labels")
    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="{label}">'
    )
    return "\n".join([head, *body, "</svg>", ""])


DEFAULT_OUT = {
    "solid": "assets/yinyang-header-dark.svg",
    "cloud": "assets/yinyang-header-cloud.svg",
}


def main() -> None:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description="Static README header generator")
    ap.add_argument("--variant", choices=("solid", "cloud"), default="solid")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    out = Path(args.out) if args.out else here / DEFAULT_OUT[args.variant]
    svg = build(args.variant)
    ET.fromstring(svg)  # fail loudly rather than write a malformed asset
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    print(f"wrote {out} ({len(svg.encode())} bytes) variant={args.variant}")
    print(f"sha256 {hashlib.sha256(svg.encode()).hexdigest()}")


if __name__ == "__main__":
    main()
