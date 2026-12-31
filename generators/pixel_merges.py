"""
Pixel Merged Quests — reads data/merged-prs.json (verified merged only)
→ renders animated output/pixel-merges-{dark,light}.svg.

Pixel sprites are the MIT-licensed examples from alanfrigo/pixel-studio
(see assets/pixel/LICENSE-pixel-studio.txt). Each card reveals in a short
staggered animation; sprites idle-bob; sparkles twinkle. Falls back to static
cards under prefers-reduced-motion.
"""
import base64
import os
from .merged_prs import load_prs

SPRITE_DIR = "assets/pixel/merges"
SPRITES_BY_PR = {
    "data-privacy-stack/presidio#2084": "shield",
    "BerriAI/litellm#31453": "wizard",
    "BerriAI/litellm#34087": "ranger",
    "fivetran/great_expectations#12109": "spellbook",
    "deepspeedai/DeepSpeed#8905": "knight",
    "BerriAI/litellm#37438": "key",
}
FALLBACK = ["key", "shield", "wizard", "ranger", "spellbook", "knight"]

DARK = {
    "bg": "#0a0f14",
    "panel": "#111b22",
    "border": "#283d3b",
    "border_hi": "#3f6e63",
    "text": "#e8e2d0",
    "body": "#b9c8c3",
    "muted": "#93a6a0",
    "accent": "#5FBF8A",
    "gold": "#E0A84A",
    "violet": "#9C84D0",
    "coral": "#E87972",
    "badge_text": "#07110c",
    "grid": "#16242c",
    "shadow": "#060a0d",
}
LIGHT = {
    "bg": "#f2e7d2",
    "panel": "#fffaf0",
    "border": "#c9a86a",
    "border_hi": "#9b7b45",
    "text": "#2b2118",
    "body": "#57493a",
    "muted": "#6e5e49",
    "accent": "#2e7d55",
    "gold": "#a8721c",
    "violet": "#6b54a6",
    "coral": "#b9575d",
    "badge_text": "#fffaf0",
    "grid": "#e6d8bd",
    "shadow": "#cbb98f",
}

REPO_ACCENT = {
    "presidio": "coral",
    "litellm": "violet",
    "great_expectations": "gold",
    "DeepSpeed": "accent",
}


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;"))


def _sprite_data(name):
    path = os.path.join(SPRITE_DIR, f"{name}.png")
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def _sprite_name(pr, index):
    key = f"{pr.get('owner', '')}/{pr['repo']}#{pr['pr_number']}"
    return SPRITES_BY_PR.get(key, FALLBACK[index % len(FALLBACK)])


def _wrap_title(title, width=50, max_lines=2):
    """Word-wrap a PR title into at most two lines, ellipsizing the overflow."""
    words = title.split()
    lines = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if len(cand) <= width:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
    # any words left over after max_lines? redo simple check from joined length
    used = sum(len(l) for l in lines)
    if used + (len(lines) - 1) < len(title):
        lines = lines[:max_lines]
        last = lines[-1]
        if len(last) + 1 > width:
            last = last[:width - 1] + "…"
        else:
            last = last + "…"
        lines[-1] = last
    return lines


def render_svg(prs, palette, label="dark"):
    W = 868
    PAD = 16
    GAP = 16
    COLS = 2
    CARD_W = 410
    CARD_H = 102
    ROW_GAP = 10
    TOP = 64
    n = len(prs)
    rows = max(1, (n + COLS - 1) // COLS)
    H = TOP + rows * CARD_H + max(0, rows - 1) * ROW_GAP + 28

    def p(key):
        return palette[key]

    parts = []
    parts.append(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Merged quests — {n} upstream pull requests in pixel art">
<title>Merged quests — {n} upstream pull requests in pixel art</title>
<desc>Pixel-art merged PR cards. Sprites from alanfrigo/pixel-studio (MIT).</desc>
<defs>
  <pattern id="pxgrid" width="8" height="8" patternUnits="userSpaceOnUse">
    <rect width="1.4" height="1.4" fill="{p("grid")}"/>
  </pattern>
  <style>
    .q {{ animation: qin .55s steps(4, end) both; }}
    @keyframes qin {{ from {{ opacity: .35; transform: translateX(-8px); }} to {{ opacity: 1; transform: translateX(0); }} }}
    .bob {{ animation: bob 1.8s ease-in-out infinite alternate; }}
    @keyframes bob {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-3px); }} }}
    .spark {{ animation: twinkle 3.2s steps(2, end) infinite; }}
    @keyframes twinkle {{ 0%, 100% {{ opacity: .15; }} 50% {{ opacity: .9; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .q, .bob, .spark {{ animation: none !important; }}
    }}
  </style>
</defs>
<rect width="{W}" height="{H}" fill="{p("bg")}"/>
<rect width="{W}" height="{H}" fill="url(#pxgrid)" opacity=".55"/>
''')

    # header: little pixel pennant + title + counts
    repos = len({(pr.get("owner", ""), pr["repo"]) for pr in prs})
    parts.append(f'''<g shape-rendering="crispEdges">
  <rect x="18" y="14" width="3" height="26" fill="{p("gold")}"/>
  <rect x="21" y="14" width="17" height="4" fill="{p("accent")}"/>
  <rect x="21" y="18" width="13" height="4" fill="{p("accent")}"/>
  <rect x="21" y="22" width="9" height="4" fill="{p("accent")}"/>
  <rect x="21" y="26" width="5" height="4" fill="{p("accent")}"/>
</g>
<text x="46" y="31" fill="{p("text")}" font-family="JetBrains Mono, ui-monospace, 'Courier New', monospace" font-size="15" font-weight="700" letter-spacing="2.2">MERGED QUESTS</text>
<text x="{W - PAD}" y="27" text-anchor="end" fill="{p("gold")}" font-family="JetBrains Mono, ui-monospace, monospace" font-size="9.5" letter-spacing="1">{n} UPSTREAM PULLS</text>
<text x="{W - PAD}" y="40" text-anchor="end" fill="{p("muted")}" font-family="JetBrains Mono, ui-monospace, monospace" font-size="9.5" letter-spacing="1">{repos} REPOS · VERIFIED</text>
<line x1="{PAD}" y1="54" x2="{W - PAD}" y2="54" stroke="{p("border")}" stroke-width="2" stroke-dasharray="4 4"/>
''')

    # sparkles around the edges
    spark_pos = [(8, 70), (858, 78), (10, 180), (856, 250), (12, 300),
                 (852, 344), (210, 8), (760, 10), (420, 50), (585, 50)]
    for i, (sx, sy) in enumerate(spark_pos):
        color = (p("gold"), p("violet"), p("accent"))[i % 3]
        parts.append(f'<rect class="spark" x="{sx}" y="{sy}" width="2.4" height="2.4" fill="{color}" style="animation-delay:{i * 0.31:.2f}s"/>')

    if n == 0:
        parts.append(f'<text x="{W/2}" y="{H/2}" text-anchor="middle" fill="{p("muted")}" font-family="JetBrains Mono, monospace" font-size="12">No merged quests yet — waiting for the first banner</text>')
    else:
        for i, pr in enumerate(prs):
            row, col = divmod(i, COLS)
            x = PAD + col * (CARD_W + GAP)
            y = TOP + row * (CARD_H + ROW_GAP)
            accent = p(REPO_ACCENT.get(pr["repo"], "accent"))
            sprite = _sprite_data(_sprite_name(pr, i))
            repo = esc(f"{pr.get('owner', '')}/{pr['repo']}#{pr['pr_number']}" if pr.get("owner") else f"{pr['repo']}#{pr['pr_number']}")
            title_full = pr["title"]
            title_lines = _wrap_title(title_full)
            date = esc(pr["merged_date"])
            url = esc(pr["url"])
            delay = 0.06 + i * 0.11
            bob_delay = -(i * 0.27) % 1.8
            bob_dur = 1.65 + (i % 3) * 0.14
            title_svg = ""
            for li, line in enumerate(title_lines):
                title_svg += (
                    f'<text x="{x + 90}" y="{y + 40 + li * 13}" fill="{p("body")}" '
                    f'font-family="Inter, ui-sans-serif, system-ui, sans-serif" font-size="10.5">{esc(line)}</text>\n  '
                )
            parts.append(f'''<a href="{url}" xlink:href="{url}" target="_blank">
<title>{esc(title_full)} — merged {date}</title>
<g class="q" style="animation-delay:{delay:.2f}s">
  <g shape-rendering="crispEdges">
    <rect x="{x}" y="{y}" width="{CARD_W}" height="{CARD_H}" fill="{p("panel")}" stroke="{p("border")}" stroke-width="3"/>
    <rect x="{x + 5}" y="{y + 5}" width="{CARD_W - 10}" height="{CARD_H - 10}" fill="none" stroke="{p("border_hi")}" stroke-width="1" opacity=".35"/>
    <rect x="{x}" y="{y + 10}" width="3" height="{CARD_H - 20}" fill="{accent}"/>
    <rect x="{x + 1}" y="{y + 1}" width="4" height="4" fill="{accent}"/>
    <rect x="{x + CARD_W - 5}" y="{y + 1}" width="4" height="4" fill="{accent}"/>
    <rect x="{x + 1}" y="{y + CARD_H - 5}" width="4" height="4" fill="{accent}"/>
    <rect x="{x + CARD_W - 5}" y="{y + CARD_H - 5}" width="4" height="4" fill="{accent}"/>
  </g>
  <g transform="translate({x + 12},{y + 16})">
    <rect x="6" y="66" width="56" height="4" fill="{p("shadow")}" opacity=".55"/>
    <g class="bob" style="animation-delay:{bob_delay:.2f}s; animation-duration:{bob_dur:.2f}s">
      <image x="0" y="0" width="64" height="64" href="{sprite}" xlink:href="{sprite}" style="image-rendering:pixelated"/>
    </g>
  </g>
  <text x="{x + 90}" y="{y + 24}" fill="{p("text")}" font-family="JetBrains Mono, ui-monospace, monospace" font-size="12" font-weight="700">{repo}</text>
  {title_svg}<rect x="{x + 90}" y="{y + 64}" width="52" height="15" fill="{accent}"/>
  <text x="{x + 95}" y="{y + 75}" fill="{p("badge_text")}" font-family="JetBrains Mono, ui-monospace, monospace" font-size="8.5" font-weight="700" letter-spacing=".5">MERGED</text>
  <text x="{x + CARD_W - 12}" y="{y + 75}" text-anchor="end" fill="{p("muted")}" font-family="JetBrains Mono, ui-monospace, monospace" font-size="9">{date}</text>
</g>
</a>''')

    parts.append(f'<text x="{W/2:.0f}" y="{H - 10}" text-anchor="middle" fill="{p("muted")}" font-family="Inter, ui-sans-serif, sans-serif" font-size="9.5" letter-spacing=".8">MERGED — verified upstream pulls</text>')
    parts.append(f'<text x="{W - PAD}" y="{H - 10}" text-anchor="end" fill="{p("muted")}" font-family="Inter, ui-sans-serif, sans-serif" font-size="8" opacity=".75">sprites: Pixel Studio (MIT)</text>')
    parts.append('</svg>')
    return "\n".join(parts)


def generate(out_dir="output", data_path="data/merged-prs.json"):
    os.makedirs(out_dir, exist_ok=True)
    prs = load_prs(data_path)
    for palette, label in [(DARK, "dark"), (LIGHT, "light")]:
        svg = render_svg(prs, palette, label)
        path = os.path.join(out_dir, f"pixel-merges-{label}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"wrote {path} ({len(prs)} PRs, pixel quests)")
    return prs


if __name__ == "__main__":
    generate()
