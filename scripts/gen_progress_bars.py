"""Generate progress bar PNGs for the GTM slide deck."""

import os
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = os.path.dirname(__file__)
FONT_PATH = os.path.join(SCRIPT_DIR, "fonts", "Quicksand-Bold.ttf")
OUT_DIR = os.path.join(SCRIPT_DIR, "..", "plots")

ACTIVE_COLOR = "#ff6b00"
INACTIVE_COLOR = "#666666"
TEXT_COLOR = "#ffffff"
BG_COLOR = "#ffffff"

WIDTH = 900
HEIGHT = 56
GAP = 10
FONT_SIZE = 24
NOTCH = 14  # how deep the angled cut is on each end

LABELS = ["The Problem", "The Solution", "The Ask"]

VARIANTS = [
    ("progress_bar_problem.png", 0),
    ("progress_bar_solution.png", 1),
    ("progress_bar_ask.png", 2),
]


def draw_tag(draw, x0, y0, x1, y1, fill, notch):
    """Draw a dog-tag shape: left arrow notch, right arrow point."""
    mid_y = (y0 + y1) / 2
    points = [
        (x0 + notch, y0),       # top-left after notch
        (x1 - notch, y0),       # top-right before point
        (x1, mid_y),            # right arrow tip
        (x1 - notch, y1),       # bottom-right before point
        (x0 + notch, y1),       # bottom-left after notch
        (x0, mid_y),            # left arrow notch
    ]
    draw.polygon(points, fill=fill)


def draw_bar(active_idx: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)

    n = len(LABELS)
    total_gap = GAP * (n - 1)
    tag_w = (WIDTH - total_gap) // n

    for i, label in enumerate(LABELS):
        x0 = i * (tag_w + GAP)
        x1 = x0 + tag_w
        y0 = 0
        y1 = HEIGHT

        fill = ACTIVE_COLOR if i == active_idx else INACTIVE_COLOR
        draw_tag(draw, x0, y0, x1, y1, fill, NOTCH)

        pass  # no text, shape only

    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for filename, active_idx in VARIANTS:
        img = draw_bar(active_idx)
        out_path = os.path.join(OUT_DIR, filename)
        img.save(out_path, "PNG")
        print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
