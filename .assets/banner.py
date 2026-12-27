from datetime import datetime, timezone
import seasonal

# Grafana-ish palette, same family as the EIT org page.
BLUE_L, BLUE, GREEN, PURPLE, ORANGE, YELLOW, RED = (
    "#8AB8FF",
    "#5794F2",
    "#73BF69",
    "#B877D9",
    "#FF9830",
    "#FADE2A",
    "#F2495C",
)
PALETTE = [BLUE, BLUE_L, GREEN, PURPLE, ORANGE, YELLOW, RED]

FONT = {  # 5x5 pixel letters
    "L": ["#....", "#....", "#....", "#....", "#####"],
    "B": ["####.", "#...#", "####.", "#...#", "####."],
    "S": [".####", "#....", ".###.", "....#", "####."],
    "K": ["#...#", "#..#.", "###..", "#..#.", "#...#"],
    "Y": ["#...#", ".#.#.", "..#..", "..#..", "..#.."],
    "E": ["#####", "#....", "####.", "#....", "#####"],
    "F": ["#####", "#....", "####.", "#....", "#...."],
    "U": ["#...#", "#...#", "#...#", "#...#", ".###."],
    "G": [".####", "#....", "#..##", "#...#", ".####"],
    "A": [".###.", "#...#", "#####", "#...#", "#...#"],
    "T": ["#####", "..#..", "..#..", "..#..", "..#.."],
}


def wordmark(text: str, x0: float, y0: float, cw: int, ch: int) -> str:
    rects, x = [], x0
    for c in text:
        if c == " ":
            x += cw * 3
            continue
        for r, row in enumerate(FONT[c]):
            for col, bit in enumerate(row):
                if bit == "#":
                    rects.append(
                        f'<rect x="{x + col * cw:g}" y="{y0 + r * ch:g}" width="{cw}" height="{ch}"/>'
                    )
        x += cw * 6
    return "".join(rects)


def text_width(text: str, cw: int) -> int:
    return sum(cw * 3 if c == " " else cw * 6 for c in text) - cw


def banner(today=None, theme="auto") -> str:
    today = today or datetime.now(timezone.utc).date()
    selected = (
        seasonal.pick_theme(today) if theme == "auto" else seasonal.by_name(theme)
    )
    accents = seasonal.render(selected)
    W, H, cw, ch, name = 760, 200, 10, 17, "FUGATE LABS"
    x0 = (W - text_width(name, cw)) / 2
    y0 = 30
    # Signal pulses: rings that grow out of two "nodes", like a ping.
    nodes = [(52, 70, BLUE), (708, 120, PURPLE)]
    pulses = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="4" fill="{c}"/>'
        f'<circle class="p" cx="{cx}" cy="{cy}" r="4" stroke="{c}" style="animation-delay:{i * 1.2}s"/>'
        f'<circle class="p" cx="{cx}" cy="{cy}" r="4" stroke="{c}" style="animation-delay:{i * 1.2 + 1.2}s"/>'
        for i, (cx, cy, c) in enumerate(nodes)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Fugate Labs">
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE_L}"/><stop offset=".5" stop-color="{BLUE}"/><stop offset="1" stop-color="{PURPLE}"/></linearGradient>
  <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="word">{wordmark(name, x0, y0, cw, ch)}</clipPath>
</defs>
<style>
  .s {{ font: 600 14px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; fill: #59636e; letter-spacing: 6px; }}
  .p {{ fill: none; stroke-width: 1.5; transform-box: fill-box; transform-origin: center; animation: ping 2.4s ease-out 3 both; }}
  .sweep {{ animation: sweep 3s ease-in-out 1s 2 both; }}
  @keyframes ping {{ from {{ transform: scale(1); opacity: .9; }} to {{ transform: scale(7); opacity: 0; }} }}
  @keyframes sweep {{ 0% {{ transform: translateX(-200px); opacity: 0; }} 15%, 85% {{ opacity: 1; }} 100% {{ transform: translateX({W}px); opacity: 0; }} }}
  @media (prefers-color-scheme: dark) {{ .s {{ fill: #9198a1; }} }}
  @media (prefers-reduced-motion: reduce) {{ .p, .sweep {{ animation: none; opacity: 0; }} }}
{seasonal.CSS if accents else ''}
</style>
<path d="M52 70 C 200 150, 560 20, 708 120" fill="none" stroke="url(#g)" stroke-width="1.5" stroke-dasharray="4 6" opacity=".5"/>
{pulses}
<g fill="{BLUE}" opacity=".35" shape-rendering="crispEdges" transform="translate(4 4)">{wordmark(name, x0, y0, cw, ch)}</g>
<g fill="url(#g)" shape-rendering="crispEdges">{wordmark(name, x0, y0, cw, ch)}</g>
<g clip-path="url(#word)"><rect class="sweep" opacity="0" x="0" y="0" width="160" height="{H}" fill="url(#shine)"/></g>
<text class="s" x="{W / 2}" y="{H - 34}" text-anchor="middle">─── BUILD · MEASURE · AUTOMATE ───</text>
{accents}
</svg>
"""


