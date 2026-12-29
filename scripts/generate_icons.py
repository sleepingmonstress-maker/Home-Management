#!/usr/bin/env python3
"""Generate simple Children Behaviour Management PNG icons with the Python standard library."""

import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "icons"
OUT.mkdir(exist_ok=True)

PURPLE = (124, 60, 255, 255)
PINK = (255, 78, 205, 255)
WHITE = (255, 255, 255, 255)
GOLD = (255, 214, 74, 255)


def write_png(path, width, height, pixels):
    raw = b"".join(b"\x00" + bytes(pixels[y * width * 4:(y + 1) * width * 4]) for y in range(height))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def set_px(pixels, size, x, y, color):
    if 0 <= x < size and 0 <= y < size:
        i = (y * size + x) * 4
        pixels[i:i + 4] = color


def fill_circle(pixels, size, cx, cy, radius, color):
    r2 = radius * radius
    for y in range(size):
        for x in range(size):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                set_px(pixels, size, x, y, color)


def fill_rect(pixels, size, x0, y0, x1, y1, color):
    for y in range(y0, y1):
        for x in range(x0, x1):
            set_px(pixels, size, x, y, color)


def draw_letter(pixels, size, letter, x, y, scale, color):
    glyphs = {
        "C": [
            "01111",
            "10000",
            "10000",
            "10000",
            "01111",
        ],
        "B": [
            "11110",
            "10001",
            "11110",
            "10001",
            "11110",
        ],
    }
    for row, line in enumerate(glyphs[letter]):
        for col, bit in enumerate(line):
            if bit == "1":
                fill_rect(
                    pixels,
                    size,
                    x + col * scale,
                    y + row * scale,
                    x + (col + 1) * scale,
                    y + (row + 1) * scale,
                    color,
                )


def make_icon(size, maskable=False):
    pixels = [0] * (size * size * 4)
    cx = cy = size // 2
    radius = int(size * (0.46 if maskable else 0.48))
    fill_circle(pixels, size, cx, cy, radius, PURPLE)
    fill_circle(pixels, size, cx, cy, int(radius * 0.78), PINK)
    fill_circle(pixels, size, cx, cy, int(radius * 0.70), PURPLE)

    star_r = int(size * 0.10)
    fill_circle(pixels, size, cx, int(size * 0.30), star_r, GOLD)

    scale = max(2, size // 28)
    text_w = 11 * scale
    text_h = 5 * scale
    draw_letter(pixels, size, "C", cx - text_w // 2, cy - text_h // 2 + size // 18, scale, WHITE)
    draw_letter(pixels, size, "B", cx - text_w // 2 + 6 * scale, cy - text_h // 2 + size // 18, scale, WHITE)
    return pixels


def main():
    specs = [
        (ROOT / "favicon.png", 32, False),
        (OUT / "apple-touch-icon.png", 180, False),
        (OUT / "icon-192.png", 192, False),
        (OUT / "icon-512.png", 512, False),
        (OUT / "icon-512-maskable.png", 512, True),
    ]
    for path, size, maskable in specs:
        write_png(path, size, size, make_icon(size, maskable))
        print(path)


if __name__ == "__main__":
    main()
