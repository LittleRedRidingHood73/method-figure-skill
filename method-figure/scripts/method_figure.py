"""Draw a clean methods / pipeline overview figure from a JSON spec.

Usage:  python method_figure.py SPEC.json [OUTPUT_FOLDER]      (default output folder: ./figures)
Writes <name>.png (300 dpi), <name>.pdf and <name>.svg (text stays editable text) for spec["name"].

Everything is drawn with matplotlib shapes, so there are no external images or icon licenses.
Needs only matplotlib. See ../references/spec.md for the spec format and the icon list.
"""
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

# ---------------------------------------------------------------- defaults
PALETTE = {  # (light fill, mid, dark) per stage group: calm, distinct hues
    "green": ("#E1F5EE", "#1D9E75", "#085041"),
    "purple": ("#EEEDFE", "#7F77DD", "#3C3489"),
    "orange": ("#FAECE7", "#D85A30", "#712B13"),
    "blue": ("#E6F1FB", "#378ADD", "#0C447C"),
    "gray": ("#F1EFE8", "#888780", "#444441"),
    "teal": ("#E0F4F4", "#2A9D9D", "#0E4F4F"),
    "rose": ("#FBEAF0", "#C2557A", "#6B1F3A"),
}
INK, MUTED, LINE, ACCENT, FROZEN, TARGET = "#2C2C2A", "#5F5E5A", "#888780", "#EF9F27", "#D3D1C7", "#D85A30"
UNITS_PER_INCH = 20          # drawing units; a panel is 42 x 42 units (2.1 in)
PANEL, GAP, MARGIN = 42, 6, 3

ax = None


# ---------------------------------------------------------------- primitives
def rbox(x, y, w, h, fc, ec, lw=1.0, r=1.2, z=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, zorder=z))


def text(x, y, s, size=8, color=INK, weight="normal", ha="center", va="center", z=6):
    ax.text(x, y, s, fontsize=size, color=color, weight=weight, ha=ha, va=va, zorder=z, linespacing=1.1)


def arrow(x1, y1, x2, y2, color=INK, lw=1.2, z=4, ms=8):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw,
                                 zorder=z, shrinkA=0, shrinkB=0))


def line(xs, ys, color, lw=0.8, z=4):
    ax.plot(xs, ys, color=color, lw=lw, zorder=z, solid_capstyle="round")


# ---------------------------------------------------------------- icons
# Each icon is drawn centered at (cx, cy) inside a box of about s x s units. c = (light, mid, dark).
def ic_folders(cx, cy, s, c, labels=("Source A", "Source B"), **_):
    labels = list(labels)[:3]
    n = len(labels)
    w, h = 0.95 * s, min(0.48 * s, 1.1 * s / n)
    step = (s - h) / max(1, n - 1)
    for i, lab in enumerate(labels):
        x, y = cx - w / 2 + i * 0.1 * s, cy + s / 2 - h - i * step
        ax.add_patch(Polygon([(x, y + h), (x, y + h + 0.13 * s), (x + w * 0.38, y + h + 0.13 * s), (x + w * 0.48, y + h)],
                             closed=True, fc=c[1], ec=c[2], lw=0.6, zorder=3 + i * 0.1))
        rbox(x, y, w, h, c[1], c[2], lw=0.6, r=0.4, z=3 + i * 0.1)
        text(x + w / 2, y + h / 2, lab, size=5.6, color="white", weight="bold", z=6 + i * 0.1)


def ic_funnel(cx, cy, s, c, **_):
    w, h = 0.75 * s, 1.0 * s
    x, y = cx - w / 2, cy - h / 2
    ax.add_patch(Polygon([(x, y + h), (x + w, y + h), (x + 0.62 * w, y + 0.38 * h), (x + 0.62 * w, y),
                          (x + 0.38 * w, y), (x + 0.38 * w, y + 0.38 * h)], closed=True, fc=c[0], ec=c[2], lw=0.7, zorder=3))


def _image(x, y, s, c, sparkle=False, z=3):
    rbox(x, y, s, s, "white", c[2], lw=0.7, r=0.4, z=z)
    ax.add_patch(Polygon([(x + 0.12 * s, y + 0.15 * s), (x + 0.42 * s, y + 0.62 * s), (x + 0.6 * s, y + 0.38 * s),
                          (x + 0.72 * s, y + 0.5 * s), (x + 0.9 * s, y + 0.15 * s)], closed=True, fc=c[1], ec="none",
                         zorder=z + 0.1))
    ax.add_patch(Circle((x + 0.72 * s, y + 0.76 * s), 0.09 * s, fc=c[2], ec="none", zorder=z + 0.1))
    if sparkle:
        px, py, r = x + s, y + s, 0.32 * s
        ax.add_patch(Polygon([(px, py + r), (px + 0.25 * r, py + 0.25 * r), (px + r, py), (px + 0.25 * r, py - 0.25 * r),
                              (px, py - r), (px - 0.25 * r, py - 0.25 * r), (px - r, py), (px - 0.25 * r, py + 0.25 * r)],
                             closed=True, fc=ACCENT, ec="#854F0B", lw=0.5, zorder=z + 0.3))


def ic_image(cx, cy, s, c, sparkle=False, **_):
    k = 0.8 * s
    _image(cx - k / 2, cy - k / 2, k, c, sparkle)


def ic_images(cx, cy, s, c, **_):
    k = 0.7 * s
    for i in range(3):
        _image(cx - k / 2 - 0.15 * s + i * 0.15 * s, cy - k / 2 - 0.15 * s + i * 0.15 * s, k, c, z=3 + i)


def ic_image_pair(cx, cy, s, c, labels=("original", "enhanced"), **_):
    """Two small images stacked: plain and enhanced (sparkle), labels to the right."""
    k = 0.44 * s
    for i, (lab, sp) in enumerate(zip(labels, (False, True))):
        y = cy + 0.06 * s if i == 0 else cy - 0.06 * s - k
        _image(cx - k * 0.9, y, k, c, sparkle=sp)
        text(cx + k * 0.35, y + k / 2, lab, size=5.6, color=MUTED, ha="left")


def ic_model_list(cx, cy, s, c, names=("Model A", "Model B", "Model C"), **_):
    names = list(names)[:5]
    n = len(names)
    w, gap = 1.5 * s, 0.08 * s
    h = min(0.3 * s, (1.15 * s - gap * (n - 1)) / n)
    top = cy + (n * h + (n - 1) * gap) / 2
    for i, nm in enumerate(names):
        y = top - (i + 1) * h - i * gap
        rbox(cx - w / 2, y, w, h, c[0], c[1], lw=0.8, r=0.5, z=3)
        text(cx, y + h / 2, nm, size=6.0, color=c[2])


def ic_layers(cx, cy, s, c, frozen=False, **_):
    """A stack of layers. frozen=True: gray body, only the top layer trained, with a snowflake."""
    w, n, dy = 0.55 * s, 4, 0.16 * s
    x0, y0 = cx - w / 2 - 0.07 * s, cy - (n * dy) / 2 - 0.05 * s
    for i in range(n):
        yy = y0 + i * dy
        col = c[1] if (not frozen or i == n - 1) else FROZEN
        ax.add_patch(Polygon([(x0, yy), (x0 + w, yy), (x0 + w + 0.14 * s, yy + 0.11 * s), (x0 + 0.14 * s, yy + 0.11 * s)],
                             closed=True, fc=col, ec="white", lw=0.6, zorder=3 + i * 0.01))
    if frozen:
        sx, sy, r = cx, y0 + n * dy + 0.2 * s, 0.13 * s
        for k in range(3):
            a = k * math.pi / 3
            line([sx - r * math.cos(a), sx + r * math.cos(a)], [sy - r * math.sin(a), sy + r * math.sin(a)], "#378ADD",
                 lw=0.8, z=6)


def ic_block(cx, cy, s, c, inner="FP32", **_):
    """A dense grid block: a full-precision model or tensor."""
    k = 1.0 * s
    x, y = cx - k / 2, cy - k / 2
    rbox(x, y, k, k, c[0], c[2], lw=0.8, r=0.5, z=3)
    for i in range(1, 4):
        line([x + i * k / 4, x + i * k / 4], [y + 0.05 * k, y + 0.95 * k], c[1], lw=0.4, z=3.5)
        line([x + 0.05 * k, x + 0.95 * k], [y + i * k / 4, y + i * k / 4], c[1], lw=0.4, z=3.5)
    rbox(x + k * 0.16, y + k * 0.36, k * 0.68, k * 0.28, "white", c[2], lw=0.5, r=0.3, z=4)
    text(cx, cy, inner, size=6.5, color=c[2], weight="bold")


def ic_chip(cx, cy, s, c, inner="INT8", **_):
    """A microchip: a compact / quantized model, or hardware."""
    k = 0.7 * s
    x, y = cx - k / 2, cy - k / 2
    for i in range(4):
        t = (i + 1) / 5
        for (x1, y1, x2, y2) in ((x + t * k, y, x + t * k, y - 0.11 * s), (x + t * k, y + k, x + t * k, y + k + 0.11 * s),
                                 (x, y + t * k, x - 0.11 * s, y + t * k), (x + k, y + t * k, x + k + 0.11 * s, y + t * k)):
            line([x1, x2], [y1, y2], c[2], lw=0.8, z=3)
    rbox(x, y, k, k, c[1], c[2], lw=0.8, r=0.5, z=4)
    text(cx, cy, inner, size=6.5, color="white", weight="bold")


def ic_words(cx, cy, s, c, words=("Method A", "Method B"), **_):
    """Stacked bold words, e.g. the alternatives being compared."""
    words = list(words)[:4]
    step = 0.27 * s
    top = cy + (len(words) - 1) * step / 2
    for i, wd in enumerate(words):
        text(cx, top - i * step, wd, size=5.8, color=c[2], weight="bold")


def ic_monitor(cx, cy, s, c, screen="", scale=1.0, **_):
    """A PC monitor; scale it up for larger devices."""
    w = 0.95 * s * scale
    h = w * 0.68
    base = cy - (h + 0.22 * s) / 2
    rbox(cx - w / 2, base + 0.22 * s, w, h, c[2], c[2], lw=0.6, r=0.5, z=3)
    rbox(cx - w / 2 + 0.06 * s, base + 0.28 * s, w - 0.12 * s, h - 0.12 * s, c[0], c[0], lw=0, r=0.3, z=3.5)
    ax.add_patch(Polygon([(cx - 0.08 * s, base + 0.22 * s), (cx + 0.08 * s, base + 0.22 * s), (cx + 0.12 * s, base + 0.07 * s),
                          (cx - 0.12 * s, base + 0.07 * s)], closed=True, fc=c[1], ec="none", zorder=3))
    rbox(cx - w * 0.28, base, w * 0.56, 0.08 * s, c[1], c[1], lw=0, r=0.3, z=3)
    if screen:
        text(cx, base + 0.28 * s + (h - 0.12 * s) / 2, screen, size=5.8, color=c[2])


def ic_target(cx, cy, s, c, **_):
    """A bullseye with an arrow in the center: accuracy, or how many cases are caught."""
    r = 0.48 * s
    for i, (rr, col) in enumerate(((r, "white"), (0.72 * r, TARGET), (0.46 * r, "white"), (0.22 * r, TARGET))):
        ax.add_patch(Circle((cx, cy), rr, fc=col, ec=c[2] if i == 0 else "none", lw=0.9, zorder=3 + i * 0.1))
    tx, ty = cx + 0.95 * r, cy + 0.95 * r
    line([tx, cx + 0.06 * r], [ty, cy + 0.06 * r], c[2], lw=1.1, z=5)
    for back in (0.0, 0.2 * r):
        bx, by = tx - back * 0.707, ty - back * 0.707
        line([bx, bx + 0.26 * r], [by, by], c[2], lw=1.0, z=5)
        line([bx, bx], [by, by + 0.26 * r], c[2], lw=1.0, z=5)


def ic_stopwatch(cx, cy, s, c, **_):
    """A stopwatch: time, latency."""
    r = 0.44 * s
    ax.add_patch(Circle((cx, cy), r, fc="white", ec=c[2], lw=0.9, zorder=3))
    ax.add_patch(Rectangle((cx - 0.06 * s, cy + r), 0.12 * s, 0.1 * s, fc=c[2], ec="none", zorder=3))
    line([cx, cx], [cy, cy + 0.7 * r], c[2], lw=0.9)
    line([cx, cx + 0.5 * r], [cy, cy + 0.15 * r], ACCENT, lw=0.9)


def ic_ram(cx, cy, s, c, **_):
    """A RAM stick: memory use."""
    w, h = 1.15 * s, 0.5 * s
    x, y = cx - w / 2, cy - h / 2
    rbox(x, y, w, h, c[0], c[2], lw=0.8, r=0.3, z=3)
    for i in range(4):
        ax.add_patch(Rectangle((x + 0.09 * s + i * (w - 0.18 * s) / 4 + 0.03 * s, y + h * 0.3),
                               (w - 0.18 * s) / 4 - 0.06 * s, h * 0.45, fc=c[1], ec="none", zorder=4))
    for i in range(7):
        ax.add_patch(Rectangle((x + 0.07 * s + i * (w - 0.14 * s) / 7, y - 0.08 * s), (w - 0.14 * s) / 7 - 0.04 * s,
                               0.08 * s, fc=ACCENT, ec="none", zorder=3))


def ic_barchart(cx, cy, s, c, **_):
    """A small bar chart: scores, results."""
    w, h = 0.9 * s, 0.8 * s
    x, y = cx - w / 2, cy - h / 2
    line([x, x, x + w], [y + h, y, y], c[2], lw=0.8)
    for i, f in enumerate((0.55, 0.85, 0.7)):
        rbox(x + 0.1 * s + i * w * 0.3, y, w * 0.2, f * (h - 0.05 * s), c[2] if i == 1 else c[1], "none", lw=0, r=0.25, z=3)


def ic_database(cx, cy, s, c, **_):
    """A database cylinder: a dataset or a store of records."""
    w, h = 0.75 * s, 0.85 * s
    x, y, e = cx - w / 2, cy - h / 2, 0.14 * s
    ax.add_patch(Rectangle((x, y + e / 2), w, h - e, fc=c[1], ec="none", zorder=3))
    for k, yy in enumerate((y + e / 2, y + h / 2, y + h - e / 2)):
        ax.add_patch(matplotlib.patches.Ellipse((cx, yy), w, e, fc=c[1] if k < 2 else c[0], ec=c[2], lw=0.6, zorder=3.2 + k))
    line([x, x], [y + e / 2, y + h - e / 2], c[2], lw=0.6)
    line([x + w, x + w], [y + e / 2, y + h - e / 2], c[2], lw=0.6)


def ic_document(cx, cy, s, c, **_):
    """A page with lines: a protocol, report or text data."""
    w, h = 0.7 * s, 0.9 * s
    x, y, f = cx - w / 2, cy - h / 2, 0.2 * s
    ax.add_patch(Polygon([(x, y), (x + w, y), (x + w, y + h - f), (x + w - f, y + h), (x, y + h)], closed=True,
                         fc="white", ec=c[2], lw=0.7, zorder=3))
    for i in range(4):
        yy = y + h - 0.3 * s - i * 0.14 * s
        line([x + 0.1 * s, x + w - 0.12 * s], [yy, yy], c[1], lw=0.7)


def ic_person(cx, cy, s, c, **_):
    """A person: participants, annotators, clinicians."""
    ax.add_patch(Circle((cx, cy + 0.22 * s), 0.16 * s, fc=c[1], ec="none", zorder=3))
    ax.add_patch(FancyBboxPatch((cx - 0.3 * s, cy - 0.45 * s), 0.6 * s, 0.45 * s,
                                boxstyle=f"round,pad=0,rounding_size={0.2 * s}", fc=c[1], ec="none", zorder=3))


def ic_gear(cx, cy, s, c, **_):
    """A gear: processing, a pipeline step, configuration."""
    r, n = 0.32 * s, 8
    pts = []
    for k in range(n * 2):
        a = k * math.pi / n
        rr = r * (1.25 if k % 2 == 0 else 1.0)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    ax.add_patch(Polygon(pts, closed=True, fc=c[1], ec=c[2], lw=0.6, zorder=3))
    ax.add_patch(Circle((cx, cy), 0.12 * s, fc="white", ec=c[2], lw=0.6, zorder=3.2))


ICONS = {name[3:]: fn for name, fn in globals().items() if name.startswith("ic_")}


# ---------------------------------------------------------------- layout
def panel_origins(n, cols):
    """Snake order: row 0 left to right, row 1 right to left, ... Returns [(x, y)] and the canvas size."""
    rows = math.ceil(n / cols)
    width = 2 * MARGIN + cols * PANEL + (cols - 1) * GAP
    height = 2 * MARGIN + rows * PANEL + (rows - 1) * GAP
    out = []
    for i in range(n):
        r, k = divmod(i, cols)
        col = k if r % 2 == 0 else cols - 1 - k
        out.append((MARGIN + col * (PANEL + GAP), height - MARGIN - (r + 1) * PANEL - r * GAP))
    return out, width, height


def draw_panel(i, x, y, p, pal):
    c = pal[p.get("color", "gray")]
    W = H = PANEL
    rbox(x, y, W, H, "white", LINE, lw=0.9, r=1.6, z=1)
    rbox(x, y + H - 8, W, 8, c[0], LINE, lw=0.9, r=1.6, z=1.1)
    ax.add_patch(Rectangle((x + 0.45, y + H - 8), W - 0.9, 1.7, fc=c[0], ec="none", zorder=1.2))
    line([x, x + W], [y + H - 8, y + H - 8], LINE, lw=0.9, z=1.3)
    ax.add_patch(Circle((x + 4.5, y + H - 4), 2.2, fc=c[1], ec="none", zorder=2))
    text(x + 4.5, y + H - 4, str(i + 1), size=8, color="white", weight="bold")
    text(x + 8.2, y + H - 4, p["title"], size=9, color=c[2], weight="bold", ha="left")
    caps = p.get("captions", [])
    for j, cap in enumerate(caps):
        text(x + W / 2, y + 7.8 + (len(caps) - 1) * 2.2 - j * 4.4, cap, size=7.6, color=INK)
    icons = p.get("icons", [])
    if not icons:
        return
    # icons sit in equal slots across the panel, centered at height y + 24, labels underneath
    widths = [float(ic.get("width", 1)) for ic in icons]
    inner = W - 4
    unit = inner / sum(widths)
    cx = x + 2
    centers = []
    for ic, wd in zip(icons, widths):
        centers.append(cx + unit * wd / 2)
        cx += unit * wd
    for k, (ic, ccx, wd) in enumerate(zip(icons, centers, widths)):
        s = min(ic.get("size", min(unit * wd * 0.62, 10.5)), 12)
        args = {kk: v for kk, v in ic.items() if kk not in ("icon", "label", "width", "size", "arrow_after")}
        ICONS[ic["icon"]](ccx, y + 24.6, s, c, **args)
        if ic.get("label"):
            text(ccx, y + 16.6, ic["label"], size=5.8, color=MUTED)
        if p.get("connect", False) and k < len(icons) - 1 and ic.get("arrow_after", True):
            a = ccx + unit * wd / 2 - 1.4
            arrow(a, y + 24.6, a + 2.8, y + 24.6, color=c[2], ms=6)


def main():
    global ax
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(os.getcwd(), "figures")
    pal = dict(PALETTE, **{k: tuple(v) for k, v in spec.get("palette", {}).items()})
    plt.rcParams.update({"font.family": spec.get("font", "Arial"), "font.size": 8})
    panels = spec["panels"]
    cols = spec.get("columns", min(3, len(panels)))
    origins, width, height = panel_origins(len(panels), cols)
    fig = plt.figure(figsize=(width / UNITS_PER_INCH, height / UNITS_PER_INCH))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_aspect("equal")
    ax.axis("off")
    for i, ((x, y), p) in enumerate(zip(origins, panels)):
        draw_panel(i, x, y, p, pal)
    for (x1, y1), (x2, y2) in zip(origins, origins[1:]):  # arrows between consecutive panels
        if abs(y1 - y2) < 1e-6:
            if x2 > x1:
                arrow(x1 + PANEL + 0.4, y1 + PANEL / 2, x2 - 0.4, y1 + PANEL / 2)
            else:
                arrow(x1 - 0.4, y1 + PANEL / 2, x2 + PANEL + 0.4, y1 + PANEL / 2)
        else:
            arrow(x1 + PANEL / 2, y1 - 0.4, x1 + PANEL / 2, y2 + PANEL + 0.4)
    name = spec.get("name", "fig_method")
    os.makedirs(out, exist_ok=True)
    fig.savefig(os.path.join(out, name + ".png"), dpi=300, facecolor="white")
    fig.savefig(os.path.join(out, name + ".pdf"), facecolor="white")
    with plt.rc_context({"svg.fonttype": "none"}):  # text stays editable (Inkscape, PowerPoint)
        fig.savefig(os.path.join(out, name + ".svg"), facecolor="white")
    print("wrote", os.path.join(out, name), "(.png .pdf .svg)", f"{width / UNITS_PER_INCH:.1f} x {height / UNITS_PER_INCH:.1f} in")


if __name__ == "__main__":
    main()
