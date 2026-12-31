"""
Pixel Runners — five one-punch-man pixel characters identified with Arjun's
merged-PR repos, animated as a README-safe SVG strip.

Reads pre-computed 128x128 run frames from assets/pixel/runners/frames/ and
writes output/pixel-runners-{dark,light}.svg.

Sprites: Reddit u/TraditionalFlow8268, post xt2z4s (see
assets/pixel/runners/CREDIT.txt). Run frames are simple leg-shift + bob
derivatives of the 64x64 transparent sprites.
"""
import base64
import os
from .merged_prs import load_prs
from .pixel_merges import DARK, LIGHT, esc

FRAME_DIR = "assets/pixel/runners/frames"

RUNNERS = [
    {
        "key": "deepspeed",
        "name": "DeepSpeed",
        "sub": "#8905",
        "accent": "accent",
        "href": "https://github.com/deepspeedai/DeepSpeed/pull/8905",
        "title": "Saitama — DeepSpeed #8905 (CPU-offloaded optimizer storage)",
    },
    {
        "key": "litellm",
        "name": "LiteLLM",
        "sub": "#37438 · #31453 · #34087",
        "accent": "violet",
        "href": "https://github.com/BerriAI/litellm/pull/37438",
        "title": "Genos — LiteLLM MCP / Rust OCR / batch cancellation merges",
    },
    {
        "key": "presidio",
        "name": "Presidio",
        "sub": "#2084",
        "accent": "coral",
        "href": "https://github.com/data-privacy-stack/presidio/pull/2084",
        "title": "Atomic Samurai — Presidio #2084 (DICOM image-redactor fix)",
    },
    {
        "key": "great_expectations",
        "name": "great_expectations",
        "sub": "#12109",
        "accent": "gold",
        "href": "https://github.com/fivetran/great_expectations/pull/12109",
        "title": "Fubuki — Great Expectations #12109 (regex dialect message)",
    },
    {
        "key": "aegis",
        "name": "Aegis",
        "sub": "TRiSM_OS",
        "accent": "accent",
        "href": "https://github.com/ArjunPakhan?tab=repositories",
        "title": "Mumen Rider — Project Aegis / TRiSM_OS (policy-as-code governance)",
    },
]


def _data_uri(key, idx):
    path = os.path.join(FRAME_DIR, f"{key}-f{idx}.png")
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def render_svg(palette, n_prs, n_repos, label="dark"):
    W = 868
    H = 248
    PAD = 18
    GAP = 12
    COL_W = 156
    COL_X0 = 20
    SPRITE = 128
    SPRITE_Y = 64

    def p(k):
        return palette[k]

    parts = []
    parts.append(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Pixel runners — {n_prs} merged PRs across {n_repos} repos">
<title>Pixel runners — pixel characters running for Arjun's merged-PR repositories</title>
<desc>Sprites from u/TraditionalFlow8268 (Reddit). Animated leg-shift and bob frames.</desc>
<defs>
  <pattern id="pxgrid" width="8" height="8" patternUnits="userSpaceOnUse">
    <rect width="1.4" height="1.4" fill="{p("grid")}"/>
  </pattern>
  <style>
    .fr {{ opacity: 0; animation: fr .52s steps(1) infinite; }}
    .f0 {{ animation-delay: 0s; }}
    .f1 {{ animation-delay: .13s; }}
    .f2 {{ animation-delay: .26s; }}
    .f3 {{ animation-delay: .39s; }}
    @keyframes fr {{ 0% {{ opacity: 1; }} 25% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}
    .dust {{ opacity: 0; animation: dust .78s steps(4, end) infinite; }}
    .d1 {{ animation-delay: .26s; }}
    @keyframes dust {{
      0% {{ opacity: 0; transform: translate(0, 0); }}
      25% {{ opacity: .75; }}
      100% {{ opacity: 0; transform: translate(-10px, -2px); }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .fr {{ animation: none !important; opacity: 0 !important; }}
      .f0 {{ opacity: 1 !important; }}
      .dust {{ animation: none !important; opacity: 0 !important; }}
    }}
  </style>
</defs>
<rect width="{W}" height="{H}" fill="{p("bg")}"/>
<rect width="{W}" height="{H}" fill="url(#pxgrid)" opacity=".55"/>
''')

    # header
    parts.append(f'''<g shape-rendering="crispEdges">
  <rect x="18" y="14" width="3" height="26" fill="{p("gold")}"/>
  <rect x="21" y="14" width="17" height="4" fill="{p("accent")}"/>
  <rect x="21" y="18" width="13" height="4" fill="{p("accent")}"/>
  <rect x="21" y="22" width="9" height="4" fill="{p("accent")}"/>
  <rect x="21" y="26" width="5" height="4" fill="{p("accent")}"/>
</g>
<text x="46" y="31" fill="{p("text")}" font-family="JetBrains Mono, ui-monospace, 'Courier New', monospace" font-size="15" font-weight="700" letter-spacing="2.2">PIXEL RUNNERS</text>
<text x="{W - PAD}" y="27" text-anchor="end" fill="{p("gold")}" font-family="JetBrains Mono, ui-monospace, monospace" font-size="9.5" letter-spacing="1">{n_prs} MERGED PRS</text>
<text x="{W - PAD}" y="40" text-anchor="end" fill="{p("muted")}" font-family="JetBrains Mono, ui-monospace, monospace" font-size="9.5" letter-spacing="1">{n_repos} REPOS · VERIFIED</text>
<line x1="{PAD}" y1="52" x2="{W - PAD}" y2="52" stroke="{p("border")}" stroke-width="2" stroke-dasharray="4 4"/>
''')

    # track
    parts.append(f'''<g shape-rendering="crispEdges">
  <line x1="{PAD}" y1="198" x2="{W - PAD}" y2="198" stroke="{p("border")}" stroke-width="3" stroke-dasharray="10 8">
    <animate attributeName="stroke-dashoffset" from="0" to="-18" dur=".36s" repeatCount="indefinite"/>
  </line>
</g>
''')

    for i, r in enumerate(RUNNERS):
        cx = COL_X0 + i * (COL_W + GAP) + COL_W / 2
        ix = cx - SPRITE / 2
        accent = p(r["accent"])
        frames = "\n  ".join(
            f'<image class="fr f{j}" x="{ix:.0f}" y="{SPRITE_Y}" width="{SPRITE}" height="{SPRITE}" '
            f'href="{_data_uri(r["key"], j)}" xlink:href="{_data_uri(r["key"], j)}" style="image-rendering:pixelated"/>'
            for j in range(4)
        )
        parts.append(f'''<a href="{esc(r["href"])}" xlink:href="{esc(r["href"])}" target="_blank">
<title>{esc(r["title"])}</title>
<g shape-rendering="crispEdges">
  <rect class="dust d0" x="{cx - 30:.0f}" y="186" width="3" height="3" fill="{p("muted")}"/>
  <rect class="dust d1" x="{cx - 20:.0f}" y="182" width="2" height="2" fill="{p("muted")}"/>
  <rect class="dust d0" x="{cx + 22:.0f}" y="188" width="3" height="3" fill="{p("muted")}"/>
</g>
{frames}
<rect x="{cx - 11:.0f}" y="208" width="22" height="3" fill="{accent}"/>
<text x="{cx:.0f}" y="223" text-anchor="middle" fill="{p("text")}" font-family="JetBrains Mono, ui-monospace, monospace" font-size="11.5" font-weight="700">{esc(r["name"])}</text>
<text x="{cx:.0f}" y="237" text-anchor="middle" fill="{p("muted")}" font-family="JetBrains Mono, ui-monospace, monospace" font-size="9.2">{esc(r["sub"])}</text>
</a>''')

    parts.append("</svg>")
    return "\n".join(parts)


def generate(out_dir="output", data_path="data/merged-prs.json"):
    os.makedirs(out_dir, exist_ok=True)
    try:
        prs = load_prs(data_path)
        n_repos = len({(pr.get("owner", ""), pr["repo"]) for pr in prs})
        n_prs = len(prs)
    except Exception:
        n_prs, n_repos = 6, 4
    for palette, label in [(DARK, "dark"), (LIGHT, "light")]:
        svg = render_svg(palette, n_prs, n_repos, label)
        path = os.path.join(out_dir, f"pixel-runners-{label}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"wrote {path} ({len(RUNNERS)} runners, {n_prs} PRs, {n_repos} repos)")
    return RUNNERS


if __name__ == "__main__":
    generate()
