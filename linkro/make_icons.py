#!/usr/bin/env python3
"""Generate the placeholder LINKRO icon/logo set into linkro/assets/.

Run again (or replace the files in linkro/assets/ by hand) when the real logo
is ready. Needs Pillow. Font: DejaVu Sans Bold (or pass --font).
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "assets"


def gradient_square(size, c1, c2, radius_ratio=0.22):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    grad = Image.new("RGBA", (size, size))
    px = grad.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * (size - 1) or 1)
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size - 1, size - 1), radius=int(size * radius_ratio), fill=255
    )
    img.paste(grad, (0, 0), mask)
    return img


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def draw_icon(size, brand, font_path):
    img = gradient_square(size, hex2rgb(brand["color1"]), hex2rgb(brand["color2"]))
    d = ImageDraw.Draw(img)
    letter = brand["icon_letter"]
    font = ImageFont.truetype(font_path, int(size * 0.66))
    bbox = d.textbbox((0, 0), letter, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((size - w) / 2 - bbox[0], (size - h) / 2 - bbox[1]), letter, font=font, fill="white")
    return img


def draw_logo(icon, text, color, font_path, w=300, h=60):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ic = icon.resize((h - 8, h - 8), Image.LANCZOS)
    img.paste(ic, (4, 4), ic)
    font = ImageFont.truetype(font_path, int(h * 0.55))
    d = ImageDraw.Draw(img)
    bbox = d.textbbox((0, 0), text, font=font)
    d.text((h + 8 - bbox[0], (h - (bbox[3] - bbox[1])) / 2 - bbox[1]), text, font=font, fill=color)
    return img


def svg_icon(brand):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{brand['color1']}"/><stop offset="1" stop-color="{brand['color2']}"/>
</linearGradient></defs>
<rect width="256" height="256" rx="56" fill="url(#g)"/>
<text x="128" y="128" dy="0.35em" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif"
 font-weight="700" font-size="170" fill="#fff">{brand['icon_letter']}</text>
</svg>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", default="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    args = ap.parse_args()
    brand = json.loads((HERE / "branding.json").read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)

    big = draw_icon(1024, brand, args.font)
    big.resize((512, 512), Image.LANCZOS).save(OUT / "icon.png")
    for s in (32, 64, 128, 256):
        big.resize((s, s), Image.LANCZOS).save(OUT / f"{s}x{s}.png")
    big.resize((256, 256), Image.LANCZOS).save(OUT / "128x128@2x.png")
    ico_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    big.save(OUT / "icon.ico", sizes=ico_sizes)
    big.save(OUT / "tray-icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64)])
    (OUT / "icon.svg").write_text(svg_icon(brand), encoding="utf-8")

    icon256 = big.resize((256, 256), Image.LANCZOS)
    draw_logo(icon256, brand["logo_text"], "#1B2430", args.font).save(OUT / "logo_light.png")
    draw_logo(icon256, brand["logo_text"], "#FFFFFF", args.font).save(OUT / "logo_dark.png")
    draw_logo(icon256, brand["logo_text"], "#1B2430", args.font).save(OUT / "logo.png")
    print("icons written to", OUT)


if __name__ == "__main__":
    main()
