"""Small, dependency-free SVG writer for the course's original figures.

Why not matplotlib? Its SVG files are large (every glyph and tick becomes a path) and change with every
version. These figures are plain text, a few kilobytes each, readable in a diff and identical on every run.

Two kinds of drawing:
- Chart: axes with ticks, grid, lines, points, bars, labels and a legend, in data coordinates.
- Canvas: boxes, arrows and text for schematics, in pixel coordinates.
"""
from __future__ import annotations

import math
from html import escape
from pathlib import Path

PALETTE = ["#1f6fb2", "#d1495b", "#2a9d8f", "#e9a03b", "#6a4c93", "#4d4d4d"]
INK, GRID, MUTED, FONT = "#222222", "#e3e3e3", "#666666", "Helvetica, Arial, sans-serif"


def _f(x: float) -> str:
    # Compact number formatting for coordinates.
    return f"{x:.1f}".rstrip("0").rstrip(".") if abs(x - round(x)) > 1e-9 else str(int(round(x)))


class Canvas:
    """Pixel-coordinate drawing with a white background (readable in dark mode too)."""

    def __init__(self, width: int, height: int, title: str = ""):
        self.w, self.h, self.items = width, height, []
        self.title = title

    # ---- primitives -------------------------------------------------------------------------------
    def rect(self, x, y, w, h, fill="#ffffff", stroke=INK, sw=1.2, rx=4, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<rect x="{_f(x)}" y="{_f(y)}" width="{_f(w)}" height="{_f(h)}" rx="{rx}" '
                          f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def line(self, x1, y1, x2, y2, stroke=INK, sw=1.2, dash=None, arrow=False):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        a = ' marker-end="url(#arrow)"' if arrow else ""
        self.items.append(f'<line x1="{_f(x1)}" y1="{_f(y1)}" x2="{_f(x2)}" y2="{_f(y2)}" stroke="{stroke}" '
                          f'stroke-width="{sw}"{d}{a}/>')

    def polyline(self, pts, stroke=INK, sw=1.6, dash=None, fill="none", arrow=False):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        a = ' marker-end="url(#arrow)"' if arrow else ""
        p = " ".join(f"{_f(x)},{_f(y)}" for x, y in pts)
        self.items.append(f'<polyline points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                          f'stroke-linejoin="round"{d}{a}/>')

    def polygon(self, pts, fill="#ffffff", stroke=INK, sw=1.2):
        p = " ".join(f"{_f(x)},{_f(y)}" for x, y in pts)
        self.items.append(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def circle(self, x, y, r=3.5, fill=INK, stroke="none"):
        self.items.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{_f(r)}" fill="{fill}" stroke="{stroke}"/>')

    def text(self, x, y, s, size=12, anchor="start", color=INK, weight="normal", rotate=None, italic=False):
        r = f' transform="rotate({rotate} {_f(x)} {_f(y)})"' if rotate is not None else ""
        st = ' font-style="italic"' if italic else ""
        w = f' font-weight="{weight}"' if weight != "normal" else ""
        self.items.append(f'<text x="{_f(x)}" y="{_f(y)}" font-size="{size}" text-anchor="{anchor}" '
                          f'fill="{color}"{w}{st}{r}>{escape(s)}</text>')

    def box(self, x, y, w, h, label, fill="#f4f8fc", size=12, sub=None):
        # A labelled box; label lines split on "\n".
        self.rect(x, y, w, h, fill=fill)
        lines = label.split("\n") + ([sub] if sub else [])
        top = y + h / 2 - (len(lines) - 1) * size * 0.6 + size * 0.35
        for i, s in enumerate(lines):
            self.text(x + w / 2, top + i * size * 1.2, s, size=size - (1 if sub and i == len(lines) - 1 else 0),
                      anchor="middle", color=MUTED if sub and i == len(lines) - 1 else INK)

    # ---- output -----------------------------------------------------------------------------------
    def svg(self) -> str:
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" font-family="{FONT}">\n')
        defs = ('<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
                'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/>'
                '</marker></defs>\n')
        title = f"<title>{escape(self.title)}</title>\n" if self.title else ""
        bg = f'<rect width="{self.w}" height="{self.h}" fill="#ffffff"/>\n'
        return head + title + defs + bg + "\n".join(self.items) + "\n</svg>\n"

    def save(self, path: str | Path) -> Path:
        path = Path(path)
        path.write_text(self.svg(), encoding="utf-8")
        return path


def nice_ticks(lo: float, hi: float, n: int = 6) -> list[float]:
    # Round tick values covering [lo, hi].
    span = hi - lo
    raw = span / max(n - 1, 1)
    mag = 10 ** math.floor(math.log10(raw))
    step = min((s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw), default=10 * mag)
    first = math.ceil(lo / step - 1e-9) * step
    ticks, t = [], first
    while t <= hi + 1e-9 * step:
        ticks.append(round(t, 10))
        t += step
    return ticks


class Chart(Canvas):
    """A Canvas with one set of axes in data coordinates."""

    def __init__(self, width, height, xlim, ylim, xlabel, ylabel, title="", margin=(62, 22, 30, 52),
                 xticks=None, yticks=None, xfmt="{:g}", yfmt="{:g}"):
        super().__init__(width, height, title)
        self.ml, self.mr, self.mt, self.mb = margin
        self.xlim, self.ylim = xlim, ylim
        x0, y0, x1, y1 = self.ml, self.mt, width - self.mr, height - self.mb
        self.items.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#ffffff" '
                          f'stroke="none"/>')
        for t in (xticks if xticks is not None else nice_ticks(*xlim)):
            X = self.X(t)
            self.line(X, y0, X, y1, stroke=GRID, sw=1)
            self.text(X, y1 + 16, xfmt.format(t), size=11, anchor="middle", color=MUTED)
        for t in (yticks if yticks is not None else nice_ticks(*ylim)):
            Y = self.Y(t)
            self.line(x0, Y, x1, Y, stroke=GRID, sw=1)
            self.text(x0 - 6, Y + 4, yfmt.format(t), size=11, anchor="end", color=MUTED)
        self.line(x0, y1, x1, y1, sw=1.2)
        self.line(x0, y0, x0, y1, sw=1.2)
        self.text((x0 + x1) / 2, height - 12, xlabel, size=12, anchor="middle")
        self.text(16, (y0 + y1) / 2, ylabel, size=12, anchor="middle", rotate=-90)
        self._legend = []

    def X(self, v):
        a, b = self.xlim
        return self.ml + (v - a) / (b - a) * (self.w - self.ml - self.mr)

    def Y(self, v):
        a, b = self.ylim
        return self.h - self.mb - (v - a) / (b - a) * (self.h - self.mt - self.mb)

    def plot(self, xs, ys, color=PALETTE[0], sw=2, dash=None, label=None):
        self.polyline([(self.X(x), self.Y(y)) for x, y in zip(xs, ys)], stroke=color, sw=sw, dash=dash)
        if label:
            self._legend.append(("line", color, dash, label))

    def points(self, xs, ys, color=PALETTE[1], r=3.5, label=None):
        for x, y in zip(xs, ys):
            self.circle(self.X(x), self.Y(y), r=r, fill=color)
        if label:
            self._legend.append(("point", color, None, label))

    def bars(self, xs, heights, width, color=PALETTE[0], bottom=None, label=None):
        bottom = bottom if bottom is not None else [0] * len(xs)
        for x, h, b in zip(xs, heights, bottom):
            X0, X1 = self.X(x - width / 2), self.X(x + width / 2)
            Yt, Yb = self.Y(b + h), self.Y(b)
            self.items.append(f'<rect x="{_f(X0)}" y="{_f(Yt)}" width="{_f(X1 - X0)}" height="{_f(Yb - Yt)}" '
                              f'fill="{color}"/>')
        if label:
            self._legend.append(("bar", color, None, label))

    def label(self, x, y, s, dx=6, dy=-6, size=11, color=INK, anchor="start"):
        self.text(self.X(x) + dx, self.Y(y) + dy, s, size=size, color=color, anchor=anchor)

    def legend(self, x=None, y=None):
        x = self.ml + 12 if x is None else x
        y = self.mt + 14 if y is None else y
        for i, (kind, color, dash, s) in enumerate(self._legend):
            yy = y + i * 17
            if kind == "line":
                self.line(x, yy - 4, x + 22, yy - 4, stroke=color, sw=2.2, dash=dash)
            elif kind == "point":
                self.circle(x + 11, yy - 4, r=4, fill=color)
            else:
                self.items.append(f'<rect x="{_f(x + 4)}" y="{_f(yy - 10)}" width="14" height="11" fill="{color}"/>')
            self.text(x + 28, yy, s, size=11)
