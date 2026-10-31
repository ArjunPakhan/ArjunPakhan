#!/usr/bin/env python3
"""Static README header — dark-mode yin-yang reticle (assets/yinyang-header-dark.svg).

Hand-authored asset, tracked on `main`. This is NOT part of the daily Action
pipeline: `update-neural.yml` regenerates the contribution/PR SVGs into the
`output` branch, while this file writes a fixed banner straight into `assets/`.
Wiring it into `generators/` was deliberately avoided so a header edit cannot
trigger the scheduled workflow.

Design language taken from the Gather reference (gather.be-of-dao.com):
  ground #050506, ink #ECECE8, hairline rgba(236,236,232,.17),
  letterspaced uppercase micro-labels (9px, .3em), tabular numerals.

Self-contained: no external fonts, no script, no SMIL, no <image>.
Deterministic: fixed seed, so re-running reproduces the asset byte-for-byte
(sha256 dba076d7bfbf84724315ca5e3dd53bfa529456ab578d3ed323d3175567345ae2).

Usage:
    python generate-header.py                 # -> assets/yinyang-header-dark.svg
    python generate-header.py --out /tmp/x.svg
"""
import argparse
import xml.etree.ElementTree as ET
import hashlib
import math
import random
from pathlib import Path

W, H = 1280, 340
GROUND = "#050506"
INK = "#ECECE8"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
CX, CY, R = 640.0, 170.0, 92.0

rng = random.Random(20261031)


def f(v: float) -> str:
    """Compact number formatting."""
    return f"{v:.2f}".rstrip("0").rstrip(".")


def dist(x: float, y: float) -> float:
    return ((x - CX) ** 2 + (y - CY) ** 2) ** 0.5


# ---------------------------------------------------------------- components
def background() -> list[str]:
    return [
        f'  <rect width="{W}" height="{H}" fill="{GROUND}"/>',
        '  <defs>',
        '    <radialGradient id="halo" cx="50%" cy="50%" r="50%">',
        f'      <stop offset="0%" stop-color="{INK}" stop-opacity="0.075"/>',
        f'      <stop offset="55%" stop-color="{INK}" stop-opacity="0.022"/>',
        f'      <stop offset="100%" stop-color="{INK}" stop-opacity="0"/>',
        '    </radialGradient>',
        '    <radialGradient id="vignette" gradientUnits="userSpaceOnUse" '
        f'cx="{f(CX)}" cy="{f(CY)}" r="760">',
        '      <stop offset="0%" stop-color="#000000" stop-opacity="0"/>',
        '      <stop offset="100%" stop-color="#000000" stop-opacity="0.6"/>',
        '    </radialGradient>',
        '  </defs>',
        f'  <circle cx="{f(CX)}" cy="{f(CY)}" r="330" fill="url(#halo)"/>',
    ]


def grid() -> list[str]:
    out: list[str] = []
    # full-height hairlines (very faint), only in the outer field
    for x in range(64, W, 64):
        if abs(x - CX) < 150:
            continue
        out.append(
            f'  <line x1="{x}" y1="14" x2="{x}" y2="{H-14}" stroke="{INK}" '
            f'stroke-opacity="0.045" stroke-width="0.7"/>'
        )
    # top + bottom tick rows: 32px minor, 128px major
    for x in range(0, W + 1, 32):
        major = (x % 128 == 0)
        ln, op = (12, 0.34) if major else (6, 0.16)
        out.append(
            f'  <line x1="{x}" y1="0" x2="{x}" y2="{ln}" stroke="{INK}" stroke-opacity="{op}" stroke-width="0.8"/>'
        )
        out.append(
            f'  <line x1="{x}" y1="{H}" x2="{x}" y2="{H-ln}" stroke="{INK}" stroke-opacity="{op}" stroke-width="0.8"/>'
        )
    # left + right tick rows
    for y in range(0, H + 1, 32):
        major = (y % 64 == 0)
        ln, op = (12, 0.3) if major else (6, 0.14)
        out.append(
            f'  <line x1="0" y1="{y}" x2="{ln}" y2="{y}" stroke="{INK}" stroke-opacity="{op}" stroke-width="0.8"/>'
        )
        out.append(
            f'  <line x1="{W}" y1="{y}" x2="{W-ln}" y2="{y}" stroke="{INK}" stroke-opacity="{op}" stroke-width="0.8"/>'
        )
    return out


def corner_brackets() -> list[str]:
    arm, op, sw = 26, 0.32, 1.0
    pads = [
        (16, 16, 1, 1),
        (W - 16, 16, -1, 1),
        (16, H - 16, 1, -1),
        (W - 16, H - 16, -1, -1),
    ]
    out = []
    for x, y, sx, sy in pads:
        out.append(
            f'  <path d="M {f(x)} {f(y + sy*arm)} L {f(x)} {f(y)} L {f(x + sx*arm)} {f(y)}" '
            f'fill="none" stroke="{INK}" stroke-opacity="{op}" stroke-width="{sw}"/>'
        )
    return out


def crosshair(x: float, y: float, s: float = 9, op: float = 0.26) -> list[str]:
    return [
        f'  <line x1="{f(x-s)}" y1="{f(y)}" x2="{f(x+s)}" y2="{f(y)}" stroke="{INK}" stroke-opacity="{op}" stroke-width="0.8"/>',
        f'  <line x1="{f(x)}" y1="{f(y-s)}" x2="{f(x)}" y2="{f(y+s)}" stroke="{INK}" stroke-opacity="{op}" stroke-width="0.8"/>',
    ]


def point_cloud() -> list[str]:
    """Particle field with a soft clearing around the symbol."""
    out: list[str] = []
    placed = 0
    while placed < 122:
        x, y = rng.uniform(12, W - 12), rng.uniform(10, H - 10)
        d = dist(x, y)
        if d < 118:
            continue
        if d < 190 and rng.random() < 0.55:  # soft taper instead of a hard edge
            continue
        r = rng.uniform(0.5, 1.4)
        op = rng.uniform(0.07, 0.32)
        out.append(f'  <circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{INK}" fill-opacity="{f(op)}"/>')
        placed += 1

    placed = 0
    while placed < 26:
        x, y = rng.uniform(20, W - 20), rng.uniform(16, H - 16)
        if dist(x, y) < 152:
            continue
        r = rng.uniform(1.5, 2.1)
        op = rng.uniform(0.34, 0.58)
        out.append(f'  <circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{INK}" fill-opacity="{f(op)}"/>')
        out.append(f'  <circle cx="{f(x)}" cy="{f(y)}" r="{f(r*3.1)}" fill="none" stroke="{INK}" stroke-opacity="{f(op*0.28)}" stroke-width="0.6"/>')
        placed += 1

    placed = 0
    while placed < 22:  # a few particle marks rendered as survey crosses
        x, y = rng.uniform(24, W - 24), rng.uniform(18, H - 18)
        if dist(x, y) < 158:
            continue
        a = 2.6
        out.append(
            f'  <path d="M {f(x-a)} {f(y)} L {f(x+a)} {f(y)} M {f(x)} {f(y-a)} L {f(x)} {f(y+a)}" '
            f'stroke="{INK}" stroke-opacity="0.24" stroke-width="0.7"/>'
        )
        placed += 1

    # faint constellation hairlines between a few bright particles (kept short + sparse)
    return out


def reticle() -> list[str]:
    out: list[str] = []
    ring = 132.0
    out.append(
        f'  <circle cx="{f(CX)}" cy="{f(CY)}" r="{f(ring)}" fill="none" stroke="{INK}" '
        f'stroke-opacity="0.16" stroke-width="0.8" stroke-dasharray="1.5 6"/>'
    )
    # solid sweep arc on the ring
    a0, a1 = 208.0, 332.0
    x0 = CX + ring * math.cos(math.radians(a0))
    y0 = CY + ring * math.sin(math.radians(a0))
    x1 = CX + ring * math.cos(math.radians(a1))
    y1 = CY + ring * math.sin(math.radians(a1))
    out.append(
        f'  <path d="M {f(x0)} {f(y0)} A {f(ring)} {f(ring)} 0 0 1 {f(x1)} {f(y1)}" '
        f'fill="none" stroke="{INK}" stroke-opacity="0.34" stroke-width="1.1"/>'
    )
    # radial ticks on the ring
    for a in range(0, 360, 15):
        major = (a % 90 == 0)
        r1 = ring + 4
        r2 = ring + (11 if major else 6)
        op = 0.32 if major else 0.16
        rad = math.radians(a)
        out.append(
            f'  <line x1="{f(CX + r1*math.cos(rad))}" y1="{f(CY + r1*math.sin(rad))}" '
            f'x2="{f(CX + r2*math.cos(rad))}" y2="{f(CY + r2*math.sin(rad))}" '
            f'stroke="{INK}" stroke-opacity="{op}" stroke-width="0.8"/>'
        )
    # three orbit nodes
    for a, op in ((26.0, 0.6), (146.0, 0.5), (263.0, 0.55)):
        rad = math.radians(a)
        x = CX + ring * math.cos(rad)
        y = CY + ring * math.sin(rad)
        out.append(f'  <circle cx="{f(x)}" cy="{f(y)}" r="5.4" fill="none" stroke="{INK}" stroke-opacity="{f(op*0.22)}" stroke-width="0.7"/>')
        out.append(f'  <circle cx="{f(x)}" cy="{f(y)}" r="2.1" fill="{INK}" fill-opacity="{f(op)}"/>')
    return out


def yinyang() -> list[str]:
    """Authentic taiji: outer disc, S-curve halves, counter-coloured eyes."""
    out: list[str] = []
    # soft contact glow behind the symbol
    out.append(f'  <circle cx="{f(CX)}" cy="{f(CY)}" r="{f(R+30)}" fill="url(#halo)"/>')
    # outer hairline ring
    out.append(
        f'  <circle cx="{f(CX)}" cy="{f(CY)}" r="{f(R+8)}" fill="none" stroke="{INK}" '
        f'stroke-opacity="0.18" stroke-width="0.8"/>'
    )
    # white half: the full disc, with the black S-region drawn over it
    out.append(f'  <circle cx="{f(CX)}" cy="{f(CY)}" r="{f(R)}" fill="{INK}"/>')
    s_path = (
        f"M {f(CX)} {f(CY-R)} "
        f"A {f(R)} {f(R)} 0 0 1 {f(CX)} {f(CY+R)} "
        f"A {f(R/2)} {f(R/2)} 0 0 1 {f(CX)} {f(CY)} "
        f"A {f(R/2)} {f(R/2)} 0 0 0 {f(CX)} {f(CY-R)} Z"
    )
    out.append(f'  <path d="{s_path}" fill="{GROUND}"/>')
    # eyes: white eye inside the black head (lower), black eye inside the white head (upper)
    out.append(f'  <circle cx="{f(CX)}" cy="{f(CY+R/2)}" r="{f(R/6)}" fill="{INK}"/>')
    out.append(f'  <circle cx="{f(CX)}" cy="{f(CY-R/2)}" r="{f(R/6)}" fill="{GROUND}"/>')
    # cardinal ticks just outside the ring
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        x1 = CX + dx * (R + 14)
        y1 = CY + dy * (R + 14)
        x2 = CX + dx * (R + 22)
        y2 = CY + dy * (R + 22)
        out.append(
            f'  <line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{INK}" '
            f'stroke-opacity="0.3" stroke-width="0.9"/>'
        )
    return out


def labels() -> list[str]:
    base = (
        f'font-family="{MONO}" font-size="9" fill="{INK}" letter-spacing="3.2" '
        f'font-variant-numeric="tabular-nums"'
    )
    return [
        f'  <g fill-opacity="0.4">',
        f'    <text x="40" y="32" {base}>SEC.00 / HEADER</text>',
        f'    <text x="{W-40}" y="32" text-anchor="end" {base}>REGEN 04:00 UTC</text>',
        f'    <text x="40" y="{H-22}" {base}>X 0000 - 1280</text>',
        f'    <text x="{W-40}" y="{H-22}" text-anchor="end" {base}>Y 0000 - 0340</text>',
        f'    <text x="{f(CX)}" y="{H-52}" text-anchor="middle" fill-opacity="0.34" {base}>TAIJI - R 0092 - MONOCHROME</text>',
        '  </g>',
    ]


def build() -> str:
    body: list[str] = []
    body += background()          # ground rect + defs + halo live at the bottom layer
    body += grid()
    body += point_cloud()
    body += reticle()
    body += yinyang()
    body += corner_brackets()
    for x, y in ((168, 170), (W - 168, 170)):
        body += crosshair(x, y)
    body += labels()
    body.append(f'  <rect width="{W}" height="{H}" fill="url(#vignette)"/>')

    head = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}" role="img" '
        f'aria-label="Monochrome yin-yang reticle with grid ticks and a point-cloud particle field">'
    )
    return "\n".join([head, *body, "</svg>", ""])


def main() -> None:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(here / "assets" / "yinyang-header-dark.svg"),
                    help="output path (default: assets/yinyang-header-dark.svg next to this script)")
    args = ap.parse_args()

    svg = build()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    # fail loudly rather than commit a malformed asset
    ET.fromstring(svg)

    out.write_text(svg, encoding="utf-8")
    digest = hashlib.sha256(svg.encode()).hexdigest()
    print(f"wrote {out} ({len(svg.encode())} bytes)")
    print(f"sha256 {digest}")


if __name__ == "__main__":
    main()
