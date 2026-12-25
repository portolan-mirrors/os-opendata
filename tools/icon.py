#!/usr/bin/env python3
"""Draw the catalog icon as a 64 px PNG: a 100 km grid square with contours.

Not an Ordnance Survey logo; OS's marks are not used. stac-js rejects SVG
icons, hence PNG.

    python3 tools/icon.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "catalog" / "_assets" / "icon.png"
S = 256  # drawn at 4x, saved at 64 px
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=48, fill=255)
card = Image.new("RGBA", (S, S), "#f3efe2")
d = ImageDraw.Draw(card)
for i, c in enumerate(["#c9dcb0", "#a9c78a", "#86ad66", "#5f8a45"]):
    k = 30 + i * 26
    d.ellipse([60 + k * 0.4, 70 + k * 0.3, 210 - k * 0.6, 220 - k * 0.7], outline=c, width=10)
for x in range(0, S, 64):  # the grid
    d.line([(x, 0), (x, S)], fill="#2f6fb0", width=4)
    d.line([(0, x), (S, x)], fill="#2f6fb0", width=4)
d.line([(20, 236), (236, 20)], fill="#c0392b", width=14)  # a road
img.paste(card, (0, 0), mask)
img.resize((64, 64), Image.LANCZOS).save(OUT)
print(OUT)
