"""The stats board: one SVG in four variants (wide/narrow x dark/light).

Pure functions only; build.py fetches the data and writes the files.

Motion, in order, all on one easing curve:
  1. every text line decodes from random glyphs into its real value
  2. the weekly bars grow up from the baseline, one after another
  3. the language bar slides out sideways
Then the board goes still, except the current week's bar, which breathes
because that week is still in progress.

No JavaScript (GitHub strips it from SVGs). Each line is drawn FRAMES times
with more characters resolved per copy, and each copy is shown for STEP
seconds. The real text is the default state: with animation off, or in a
viewer that ignores CSS animation, the board is complete and still.

Green and red stay reserved for up and down; the other accents are decoration.
"""

from __future__ import annotations

import random
from collections import Counter
from html import escape

FRAMES = 14
STEP = 0.05  # seconds each decode copy is visible
GLYPHS = "0123456789ABCDEF#%&*+=/<>$"
EASE = "cubic-bezier(.16,1,.3,1)"  # fast start, soft landing
CHAR = 0.6  # monospace advance width, in em
MONO = (
    "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
)
WEEKDAYS = ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")  # GitHub weekday 0 = Sun

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "line": "#30363d",
        "fg": "#e6edf3",
        "mu": "#9198a1",
        "up": "#3fb950",
        "dn": "#f85149",
        "acc": ["#5794F2", "#B877D9", "#FF9830", "#5AC8FA", "#FF7383", "#FADE2A"],
        "grad": ["#8AB8FF", "#5794F2", "#B877D9", "#FF7383"],
        "now": "#FF9830",
    },
    "light": {
        "bg": "#ffffff",
        "line": "#d0d7de",
        "fg": "#1f2328",
        "mu": "#59636e",
        "up": "#1a7f37",
        "dn": "#d1242f",
        "acc": ["#1F60C4", "#8F3BB8", "#C4580E", "#0B7FA8", "#C4306A", "#9A6700"],
        "grad": ["#5794F2", "#1F60C4", "#8F3BB8", "#C4306A"],
        "now": "#E55400",
    },
}

# GitHub linguist colours: here colour means "which language".
LANG_COLORS = {
    "Python": "#3572A5",
    "HTML": "#e34c26",
    "CSS": "#663399",
    "Shell": "#89e051",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Kotlin": "#A97BFF",
    "Ruby": "#701516",
    "Go": "#00ADD8",
    "PowerShell": "#012456",
}

DELTA_KEYS = ("total", "commits", "prs", "reviews", "issues", "followers", "stars")


# ---------- decode ----------


def frames(text: str, n: int = FRAMES) -> list[str]:
    """n scrambled copies of text, resolving left to right. Frame 0 is all
    glyphs; the real text itself is drawn separately as the final state.
    Seeded by the text, so an unchanged board renders byte-identical."""
    rng = random.Random(text)
    out = []
    for k in range(n):
        keep = len(text) * k // n
        out.append(
            "".join(
                c if i < keep or c == " " else rng.choice(GLYPHS)
                for i, c in enumerate(text)
            )
        )
    return out


class Board:
    def __init__(self, w: int, h: int, theme: str):
        self.w, self.h, self.t = w, h, THEMES[theme]
        self.body: list[str] = []
        self.lines = 0

    def text(
        self,
        s: str,
        x: float,
        y: float,
        cls: str,
        size: float,
        end: bool = False,
        fill: str | None = None,
        mid: bool = False,
    ) -> float:
        """One decoding line. Returns the line's estimated width in px."""
        start = 0.05 + min(self.lines, 30) * 0.025
        self.lines += 1
        anchor = (
            ' text-anchor="end"' if end else (' text-anchor="middle"' if mid else "")
        )
        paint = f' fill="{fill or (self.t["fg"] if cls in ("v", "fv") else self.t["mu"])}"'
        pos = f'x="{x:g}" y="{y:g}" font-size="{size:g}" font-family="monospace"{anchor}{paint}'
        for i, f in enumerate(frames(s)):
            self.body.append(
                f'<text class="f {cls}" {pos} opacity="0" style="animation-delay:{start + i * STEP:.2f}s">{escape(f)}</text>'
            )
        done = start + FRAMES * STEP
        self.body.append(
            f'<text class="r {cls}" {pos} style="animation-delay:{done:.2f}s">{escape(s)}</text>'
        )
        return len(s) * size * CHAR

    def css(self) -> str:
        t = self.t
        return f"""<style>
text {{ font-family: {MONO}; }}
.sk {{ font-size: 10px; font-weight: 600; }}
.ll {{ font-size: 7px; fill: {t["mu"]}; }}
.s {{ font-size: 11px; fill: {t["mu"]}; }}
.fv {{ font-size: 10px; fill: {t["fg"]}; }}
.lb {{ font-size: 9px; font-weight: 600; letter-spacing: 1px; }}
.v {{ font-size: 18px; font-weight: 600; fill: {t["fg"]}; }}
.d {{ font-size: 10px; font-weight: 600; }}
.n {{ font-size: 9px; fill: {t["mu"]}; }}
.up {{ fill: {t["up"]}; }} .dn {{ fill: {t["dn"]}; }} .mu {{ fill: {t["mu"]}; }}
.f {{ animation: flash {STEP}s linear; }}
.r {{ animation: in .01s linear backwards; }}
.b {{ transform-box: fill-box; transform-origin: 50% 100%; animation: grow .55s {EASE} backwards; }}
.b.now {{ animation: grow .55s {EASE} backwards, breathe 1.6s {EASE} 2.8s infinite alternate; }}
.lg {{ transform-box: fill-box; transform-origin: 0 50%; animation: slide .6s {EASE} backwards; }}
@keyframes flash {{ from, to {{ opacity: 1; }} }}
@keyframes in {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
@keyframes grow {{ from {{ transform: scaleY(0); }} }}
@keyframes slide {{ from {{ transform: scaleX(0); }} }}
@keyframes breathe {{ to {{ opacity: .35; }} }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>"""



